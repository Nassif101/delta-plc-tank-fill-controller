from sim.program import addresses as A
from sim.program.states import DRY_WAIT, FILLING, IDLE, LOCKOUT, PUMP_OFF, RUNNING

Y0, Y1, Y2, Y3 = A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL


def fill_irr(rig, max_s=15):
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, max_s)


def finish_irr(rig):
    rig.plant.float_irr = False
    rig.run_until(lambda r: r.zone("irr") == IDLE, 10)


def transitions(seq):
    return sum(1 for a, b in zip(seq, seq[1:]) if a != b)


def test_min_off_time(make_rig):
    rig = make_rig()
    fill_irr(rig)
    rig.plant.float_irr = False
    rig.run_until(lambda r: not r.y(Y0), 5)
    rig.run(10)
    rig.plant.float_irr = True
    t = rig.run_until(lambda r: r.y(Y0), 200)
    assert 169.5 <= t <= 171  # 180 s after the stop, 10 s already gone


def test_starts_per_hour(make_rig):
    rig = make_rig(max_starts_per_hour=2, min_off=0)
    start_times = []
    elapsed = 0.0
    for _ in range(3):
        rig.plant.float_irr = True
        elapsed += rig.run_until(lambda r: r.y(Y0), 65 * 60)
        start_times.append(elapsed)
        elapsed += rig.run_until(lambda r: r.zone("irr") == FILLING, 10)
        rig.plant.float_irr = False
        elapsed += rig.run_until(lambda r: r.zone("irr") == IDLE, 10)
        rig.run(40)
        elapsed += 40
    assert start_times[1] - start_times[0] < 120
    assert 58 * 60 <= start_times[2] - start_times[0] <= 61.5 * 60


def test_contactor_did_not_close(make_rig):
    rig = make_rig()
    rig.plant.contactor_dead = True
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.y(Y0), 10)
    t = rig.run_until(lambda r: r.fault() == 3, 3)
    assert 0.9 <= t <= 1.3
    rig.run(0.2)
    assert rig.pump() == LOCKOUT and not rig.y(Y0)
    rig.run(3.2)
    assert not rig.y(Y1)
    assert rig.y(A.BUZZER)


def test_contactor_welded_opens_pool_valve(make_rig):
    rig = make_rig()
    fill_irr(rig)
    finish_irr(rig)
    rig.plant.contactor_welded = True
    t = rig.run_until(lambda r: r.fault() == 4, 4)
    assert 1.9 <= t <= 2.4
    rig.step()
    assert rig.y(Y3) and rig.y(A.BUZZER)
    assert rig.pump() == LOCKOUT
    rig.press("reset_btn")
    assert rig.fault() == 4 and rig.y(Y3)
    rig.plant.contactor_welded = False
    rig.run(0.5)
    rig.press("reset_btn")
    assert rig.fault() == 0 and not rig.y(Y3)
    assert rig.pump() == PUMP_OFF


def test_welded_not_checked_in_manual(make_rig):
    rig = make_rig()
    rig.plant.mode = "manual"
    rig.plant.manual_pump = True
    rig.run(10)
    assert rig.fault() == 0


def test_overload_mid_run(make_rig):
    rig = make_rig()
    fill_irr(rig)
    rig.plant.overload = True
    t = rig.run_until(lambda r: not r.y(Y0), 1)
    assert t <= 0.3
    assert rig.fault() == 2
    assert rig.y(Y1)
    t = rig.run_until(lambda r: not r.y(Y1), 5)
    assert 2.7 <= t <= 3.3
    assert rig.pump() == LOCKOUT


def test_dry_well_retry_then_lockout(make_rig):
    rig = make_rig(dry_retry_delay=600, min_off=0)
    rig.plant.well_dry = True
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.pump() == RUNNING, 15)
    t = rig.run_until(lambda r: r.pump() == DRY_WAIT, 30)
    assert 24.5 <= t <= 25.5
    rig.run(0.2)
    assert rig.fault() == 20 and not rig.y(Y0) and not rig.y(A.BUZZER)
    assert rig.plc.word(A.DRY_RETRIES) == 1
    light = []
    for _ in range(80):
        rig.step()
        light.append(rig.y(A.FAULT_LIGHT))
    assert 3 <= transitions(light) <= 5
    t = rig.run_until(lambda r: r.y(Y0), 120)
    assert t <= 60
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 40)
    rig.run_until(lambda r: r.y(Y0), 120)
    t = rig.run_until(lambda r: r.pump() == LOCKOUT, 40)
    rig.run(0.2)
    assert rig.fault() == 6 and rig.y(A.BUZZER)
    rig.plant.well_dry = False
    rig.press("reset_btn")
    assert rig.plc.word(A.DRY_RETRIES) == 0 and rig.fault() == 0
    rig.run_until(lambda r: r.zone("irr") == FILLING, 20)


def test_dry_well_counter_resets_after_good_run(make_rig):
    rig = make_rig(dry_retry_delay=600, min_off=0)
    rig.plant.well_dry = True
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 60)
    assert rig.plc.word(A.DRY_RETRIES) == 1
    rig.plant.well_dry = False
    rig.run_until(lambda r: r.zone("irr") == FILLING, 120)
    rig.run(4 * 60)
    assert rig.plc.word(A.DRY_RETRIES) == 1
    rig.run(61)
    assert rig.plc.word(A.DRY_RETRIES) == 0


def test_flow_lost_mid_run(make_rig):
    rig = make_rig()
    fill_irr(rig)
    rig.run(30)
    rig.plant.well_dry = True
    t = rig.run_until(lambda r: not r.y(Y0), 10)
    assert 4.9 <= t <= 5.4
    assert rig.pump() == DRY_WAIT


def test_mains_dip_no_fault(make_rig):
    rig = make_rig(mains_stable=600)
    rig.run(61)
    fill_irr(rig)
    rig.run(10)
    rig.plant.mains = False
    rig.run(0.5)
    rig.plant.mains = True
    elapsed = 0.5
    while not rig.y(Y0):
        rig.step()
        elapsed += 0.1
        assert rig.fault() == 0
        assert elapsed < 300
    assert elapsed >= 180


def test_welded_contactor_never_dead_heads_with_short_close_delay(make_rig):
    rig = make_rig(valve_close_delay=0)
    fill_irr(rig)
    rig.run(5)
    rig.plant.contactor_welded = True
    rig.plant.float_irr = False
    for _ in range(100):
        rig.step()
        open_valves = [z for z in ("irr", "home", "pool") if rig.plant.valve_open(rig.plc, z)]
        assert not (rig.plant.contactor_closed(rig.plc) and not open_valves), rig.plc.scans
    assert rig.fault() == 4 and rig.y(Y3)
