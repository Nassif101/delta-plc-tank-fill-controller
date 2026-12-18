from sim.plant import Plant
from sim.program import addresses as A
from sim.program.states import DRY_WAIT, FILLING, IDLE, PROVING, ZONE_FAULT

Y0, Y1, Y2 = A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME


def test_home_valve_stuck_while_irr_runs(make_rig):
    rig = make_rig(plant=Plant(valve_stuck={"home"}))
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == PROVING, 15)
    t = rig.run_until(lambda r: r.fault() == 8, 30)
    assert 24 <= t <= 26
    rig.run(1)
    assert rig.zone("home") == ZONE_FAULT and not rig.y(Y2)
    assert rig.zone("irr") == FILLING and rig.y(Y0) and rig.y(Y1)
    assert rig.y(A.BUZZER)


def test_irr_pipe_fault_ignored_when_not_installed(make_rig):
    rig = make_rig(plant=Plant(pipe_switches={"home"}), irr_flow_switch_installed=0)
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.run(60)
    assert rig.fault() == 0 and rig.zone("irr") == FILLING


def test_irr_pipe_fault_when_installed_but_silent(make_rig_with_pump_switch):
    rig = make_rig_with_pump_switch(plant=Plant(pipe_switches={"home"}))  # D520 = 1 but nothing wired to X21
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == PROVING, 15)
    t = rig.run_until(lambda r: r.fault() == 7, 30)
    assert 24 <= t <= 26
    rig.run(5)
    assert rig.zone("irr") == ZONE_FAULT and not rig.y(Y0) and not rig.y(Y1)


def test_irr_pipe_switch_installed_and_working(make_rig):
    rig = make_rig(plant=Plant(pipe_switches={"home", "irr"}), irr_flow_switch_installed=1)
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.run(60)
    assert rig.fault() == 0


def test_pipe_flow_lost_while_filling(make_rig):
    rig = make_rig()
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING and r.zone("irr") == FILLING, 15)
    rig.plant.pipe_switches = {"irr"}  # home pipe switch stops reporting flow
    t = rig.run_until(lambda r: r.fault() == 8, 10)
    assert 4.9 <= t <= 5.3
    rig.run(1)
    assert rig.zone("irr") == FILLING and rig.y(Y0)


def test_single_zone_stuck_valve_reads_as_dry_well(make_rig):
    rig = make_rig(plant=Plant(valve_stuck={"irr"}, pipe_switches={"home", "irr"}),
                   irr_flow_switch_installed=1)
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.pump() == DRY_WAIT, 60)
    rig.run(0.2)
    assert rig.fault() == 20
    assert not rig.bit(A.fault_bit(7))


def test_fill_timeout_home(make_rig):
    rig = make_rig(fill_timeout_home=5)
    rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING, 15)
    t = rig.run_until(lambda r: r.fault() == 10, 6 * 60)
    assert 4 * 60 <= t <= 5 * 60 + 1
    rig.run(5)
    assert rig.zone("home") == ZONE_FAULT and not rig.y(Y0) and not rig.y(Y2)


def test_zone_fault_ignores_requests_until_reset(make_rig):
    rig = make_rig(plant=Plant(valve_stuck={"home"}))
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == ZONE_FAULT, 60)
    rig.run(30)
    assert rig.zone("home") == ZONE_FAULT and not rig.y(Y2)
    rig.plant.valve_stuck = set()
    rig.press("reset_btn")
    assert rig.fault() == 0
    rig.run_until(lambda r: r.zone("home") == FILLING, 20)
    assert rig.zone("irr") == FILLING
