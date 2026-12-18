from sim.plant import Plant
from sim.program import addresses as A
from sim.program.states import FILLING, IDLE

Y0, Y1, Y2, Y3 = A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL


def test_pool_toggle(make_rig):
    rig = make_rig()
    rig.press("pool_btn")
    assert rig.y(Y3) and not rig.y(Y0)
    t = rig.run_until(lambda r: r.y(Y0), 6)
    assert 4.3 <= t <= 5.0  # 5 s valve-open delay, 0.5 s already spent in press()
    rig.run_until(lambda r: r.zone("pool") == FILLING, 5)
    rig.run(20)
    rig.press("pool_btn")
    assert not rig.y(Y0) and rig.y(Y3)
    t = rig.run_until(lambda r: not r.y(Y3), 5)
    assert 2.3 <= t <= 3.0
    assert rig.zone("pool") == IDLE and rig.fault() == 0


def test_pool_takes_over_from_tanks(make_rig):
    rig = make_rig()
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.press("pool_btn")
    assert rig.y(Y3) and rig.y(Y1)
    open_for = 0.5
    while rig.y(Y1):
        rig.step()
        open_for += 0.1
        assert rig.y(Y0) and rig.y(Y3)
        assert open_for < 10
    assert 4.9 <= open_for <= 5.4
    for _ in range(100):
        rig.step()
        assert rig.y(Y0)
    assert rig.zone("pool") == FILLING and rig.zone("irr") == IDLE


def test_tanks_resume_after_pool(make_rig):
    rig = make_rig()
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING and not r.y(Y1), 15)
    rig.run(10)
    rig.press("pool_btn")
    assert rig.y(Y1) and rig.y(Y3)
    while rig.y(Y3):
        rig.step()
        assert rig.y(Y0) and rig.y(Y1)
    rig.run_until(lambda r: r.zone("irr") == FILLING, 10)
    assert rig.y(Y0)


def test_pool_max_run(make_rig):
    rig = make_rig(pool_max_run=5)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    t = rig.run_until(lambda r: not r.y(Y0), 6 * 60)
    assert 4 * 60 <= t <= 5 * 60 + 1
    rig.run(5)
    assert rig.zone("pool") == IDLE and not rig.y(Y3) and rig.fault() == 0


def test_pool_pipe_fault(make_rig_with_pump_switch):
    rig = make_rig_with_pump_switch(pool_flow_switch_installed=1)  # pool switch configured, not reporting
    rig.press("pool_btn")
    t = rig.run_until(lambda r: r.fault() == 11, 40)
    assert 29 <= t <= 31
    rig.run(5)
    assert not rig.y(Y0) and not rig.y(Y3)


def test_pool_pipe_switch_working(make_rig):
    rig = make_rig(plant=Plant(pipe_switches={"home", "pool"}), pool_flow_switch_installed=1)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    rig.run(60)
    assert rig.fault() == 0


def test_pool_cancelled_by_mains_loss(make_rig):
    rig = make_rig()
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    rig.plant.mains = False
    rig.run(2)
    rig.plant.mains = True
    for _ in range(5 * 60 * 10):
        rig.step()
        assert not rig.y(Y3)


def test_pool_cancelled_by_estop(make_rig):
    rig = make_rig()
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING, 10)
    rig.plant.estop_ok = False
    rig.run(1)
    rig.plant.estop_ok = True
    rig.run(1)
    rig.press("reset_btn")
    for _ in range(5 * 60 * 10):
        rig.step()
        assert not rig.y(Y3)


def test_pool_press_held_during_min_off(make_rig):
    rig = make_rig()
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)
    rig.plant.float_irr = False
    rig.run_until(lambda r: not r.y(Y0), 5)
    rig.run(10)
    rig.press("pool_btn")
    assert rig.y(Y3) and not rig.y(Y0)
    t = rig.run_until(lambda r: r.y(Y0), 200)
    assert 169 <= t <= 170.5   # 180 s after the stop
    rig.run_until(lambda r: r.zone("pool") == FILLING, 5)


def test_pool_press_ignored_outside_auto(make_rig):
    for mode in ("manual", "off"):
        rig = make_rig()
        rig.plant.mode = mode
        rig.press("pool_btn")
        rig.run(1)
        rig.plant.mode = "auto"
        for _ in range(300):
            rig.step()
            assert not rig.y(Y3) and not rig.y(Y0), mode


def test_pool_fault_releases_tanks(make_rig_with_pump_switch):
    rig = make_rig_with_pump_switch(pool_flow_switch_installed=1)  # pool switch configured, not reporting
    rig.press("pool_btn")
    rig.run_until(lambda r: r.fault() == 11, 40)
    rig.plant.float_home = True
    rig.run_until(lambda r: r.y(Y2), 10)                      # tanks no longer masked
    rig.run_until(lambda r: r.zone("home") == FILLING, 200)   # after the 3 min minimum off time
    rig.press("reset_btn")
    rig.run(60)
    assert rig.fault() == 0 and rig.zone("pool") == IDLE and not rig.y(Y3)
