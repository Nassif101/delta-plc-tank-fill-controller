"""A weak well: flow comes and goes as the level sits at the pump intake."""
from sim.plant import Plant
from sim.program import addresses as A
from sim.program.params import param_addr
from sim.program.states import DRY_WAIT, FILLING, LOCKOUT, RUNNING


def surge(rig, on, off, cycles):
    """Alternate flow / no flow; return (seconds, gaps) when the pump stops, else None."""
    t = 0.0
    for n in range(1, cycles + 1):
        for dry, secs in ((False, on), (True, off)):
            rig.plant.well_dry = dry
            for _ in range(round(secs * 10)):
                rig.step()
                t += 0.1
                if rig.pump() != RUNNING:
                    return t, n
    return None


def start_home(rig):
    rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING, 20)


def test_surging_defaults(make_rig):
    rig = make_rig()
    got = [rig.plc.word(param_addr(n)) for n in ("surge_gap_time", "surge_max_gaps", "surge_window")]
    assert got == [10, 5, 1200]


def test_surging_flow_stops_the_pump_at_the_fifth_gap(make_rig):
    rig = make_rig()
    start_home(rig)
    t, gaps = surge(rig, 3, 4.5, 50)
    assert gaps == 5 and t < 40
    assert rig.pump() == DRY_WAIT
    rig.run(0.2)
    assert rig.fault() == 21 and not rig.y(A.CONTACTOR) and not rig.y(A.BUZZER)
    assert rig.plc.word(A.DRY_RETRIES) == 1
    rig.run(5)
    assert not rig.y(A.VALVE_HOME)


def test_short_flickers_are_ignored(make_rig):
    rig = make_rig()
    start_home(rig)
    assert surge(rig, 1, 0.8, 300) is None
    assert rig.fault() == 0


def test_rare_gaps_are_ignored(make_rig):
    rig = make_rig()
    start_home(rig)
    assert surge(rig, 40, 2, 20) is None
    assert rig.fault() == 0


def test_no_water_at_all_still_shows_20_after_a_surge_stop(make_rig):
    rig = make_rig(dry_retry_delay=600, min_off=0)
    start_home(rig)
    assert surge(rig, 3, 3, 50)
    rig.plant.well_dry = True
    rig.run_until(lambda r: r.pump() == RUNNING, 100)
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 40)
    rig.run(0.2)
    assert rig.fault() == 20


def test_surging_three_times_in_a_row_locks_out(make_rig):
    rig = make_rig(dry_retry_delay=600, min_off=0)
    start_home(rig)
    for _ in range(3):
        rig.plant.well_dry = False
        rig.run_until(lambda r: r.pump() == RUNNING and r.zone("home") == FILLING, 100)
        assert surge(rig, 3, 3, 50)
    rig.run(0.2)
    assert rig.pump() == LOCKOUT and rig.fault() == 6 and rig.y(A.BUZZER)


def test_slow_well_fills_in_batches_without_lockout(make_rig):
    rig = make_rig(dry_retry_delay=600, min_off=0)
    start_home(rig)
    for _ in range(6):
        rig.plant.well_dry = False
        rig.run_until(lambda r: r.pump() == RUNNING and r.zone("home") == FILLING, 100)
        rig.run(330)                       # steady flow clears the failure count
        assert surge(rig, 3, 3, 50)
        assert rig.pump() == DRY_WAIT and rig.plc.word(A.DRY_RETRIES) == 1


def test_pool_surging_is_caught_with_the_pump_switch(make_rig_with_pump_switch):
    rig = make_rig_with_pump_switch()
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    assert surge(rig, 3, 3, 50)
    rig.run(0.2)
    assert rig.fault() == 21


def test_one_weak_pipe_is_not_a_surging_well(make_rig):
    rig = make_rig()
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("irr") == FILLING and r.zone("home") == FILLING, 20)
    for _ in range(40):
        for switches in ({"home", "irr"}, {"irr"}):
            rig.plant.pipe_switches = switches
            rig.run(3)
    assert rig.fault() == 0 and rig.pump() == RUNNING
