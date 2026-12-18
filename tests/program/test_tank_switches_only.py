"""The panel as first installed: flow switches on the irrigation and home pipes only."""
import pytest

from sim.plant import Plant
from sim.program import addresses as A
from sim.program.params import param_addr
from sim.program.states import DRY_WAIT, FILLING, IDLE, LOCKOUT, RUNNING, ZONE_FAULT
from sim.rig import Rig

Y0, Y1, Y2, Y3 = A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL


def test_defaults_match_the_first_installation():
    rig = Rig()
    got = {n: rig.plc.word(param_addr(n)) for n in (
        "irr_flow_switch_installed", "pool_flow_switch_installed", "pump_flow_switch_installed", "pool_max_run")}
    assert got == {"irr_flow_switch_installed": 1, "pool_flow_switch_installed": 0,
                   "pump_flow_switch_installed": 0, "pool_max_run": 30}


@pytest.mark.parametrize("tank", ["irr", "home"])
def test_tank_fills_without_pump_switch(make_rig_tanks_only, tank):
    rig = make_rig_tanks_only()
    setattr(rig.plant, f"float_{tank}", True)
    rig.run_until(lambda r: r.zone(tank) == FILLING, 15)
    for _ in range(6000):
        rig.step()
        assert rig.y(Y0) and rig.fault() == 0


@pytest.mark.parametrize("tank", ["irr", "home"])
def test_dry_well_stops_retries_and_locks_out(make_rig_tanks_only, tank):
    rig = make_rig_tanks_only(dry_retry_delay=600, min_off=0)
    rig.plant.well_dry = True
    setattr(rig.plant, f"float_{tank}", True)
    rig.run_until(lambda r: r.pump() == RUNNING, 15)
    t = rig.run_until(lambda r: r.pump() == DRY_WAIT, 30)
    assert 24.5 <= t <= 25.6
    rig.run(0.2)
    assert rig.fault() == 20
    rig.run_until(lambda r: r.pump() == LOCKOUT, 300)
    rig.run(0.2)
    assert rig.fault() == 6 and not rig.y(Y0)


def test_flow_lost_mid_fill_stops_the_pump(make_rig_tanks_only):
    rig = make_rig_tanks_only()
    rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING, 15)
    rig.run(30)
    rig.plant.well_dry = True
    assert 4.9 <= rig.run_until(lambda r: not r.y(Y0), 10) <= 5.4
    assert rig.pump() == DRY_WAIT


def test_both_tanks_one_silent_pipe_faults_only_that_tank(make_rig_tanks_only):
    rig = make_rig_tanks_only(plant=Plant(valve_stuck={"irr"}))
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("irr") == ZONE_FAULT, 60)
    assert rig.fault() == 7
    rig.run(60)
    assert rig.zone("home") == FILLING and rig.y(Y0)


def test_pool_is_timed_only_even_with_a_dry_well(make_rig_tanks_only):
    """Accepted by the owner: no switch can see pool flow, so only the time limit ends the run."""
    rig = make_rig_tanks_only()
    rig.plant.well_dry = True
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    t = rig.run_until(lambda r: not r.y(Y0), 31 * 60)
    assert 29 * 60 <= t <= 30 * 60 + 1
    rig.run(5)
    assert rig.zone("pool") == IDLE and rig.fault() == 0


def test_pool_hand_over_and_back_raises_no_false_dry_well(make_rig_tanks_only):
    rig = make_rig_tanks_only()
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.plant.pipe_switches = {"home"}     # the open pool pipe takes all the water at once
    rig.press("pool_btn")
    for _ in range(1200):
        rig.step()
        assert rig.y(Y0) and rig.fault() == 0
    assert rig.zone("pool") == FILLING
    rig.press("pool_btn")
    for _ in range(200):                   # irrigation pipe needs 20 s to show flow again
        rig.step()
        assert rig.y(Y0) and rig.fault() == 0
    rig.plant.pipe_switches = {"home", "irr"}
    rig.run(60)
    assert rig.zone("irr") == FILLING and rig.fault() == 0


def test_well_that_ran_dry_during_pool_is_caught_when_a_tank_resumes(make_rig_tanks_only):
    rig = make_rig_tanks_only()
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.press("pool_btn")
    rig.run(60)
    rig.plant.well_dry = True
    rig.run(60)
    rig.press("pool_btn")
    assert rig.run_until(lambda r: r.pump() == DRY_WAIT, 60) <= 31


def test_flow_switch_stuck_on_at_a_closed_valve_is_not_proof(make_rig_tanks_only):
    class StuckOnIrrSwitch(Plant):
        def apply(self, plc):
            super().apply(plc)
            plc.set_input(A.FLOW_IRR, True)

    rig = make_rig_tanks_only(plant=StuckOnIrrSwitch(well_dry=True, float_home=True))
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 60)


def test_pump_switch_added_later_protects_the_pool(make_rig_with_pump_switch):
    rig = make_rig_with_pump_switch()
    rig.plant.well_dry = True
    rig.press("pool_btn")
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 40)


def test_pool_switch_alone_protects_the_pool(make_rig_tanks_only):
    rig = make_rig_tanks_only(plant=Plant(pipe_switches={"home", "irr", "pool"}), pool_flow_switch_installed=1)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    rig.run(60)
    assert rig.fault() == 0
    rig.plant.well_dry = True
    assert rig.run_until(lambda r: r.pump() == DRY_WAIT, 10) <= 5.4
