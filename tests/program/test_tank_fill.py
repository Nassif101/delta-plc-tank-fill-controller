from sim.plant import Plant
from sim.program import addresses as A
from sim.program.states import CLOSING, FILLING, IDLE, OPENING
from sim.rig import Rig

Y0, Y1, Y2, Y3 = A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL


def no_outputs(rig):
    return not any(rig.y(y) for y in (Y0, Y1, Y2, Y3))


def start_irr_fill(rig):
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.zone("irr") == FILLING, 15)


def test_irr_normal_fill(make_rig):
    rig = make_rig()
    rig.plant.float_irr = True
    t_valve = rig.run_until(lambda r: r.y(Y1), 5)
    assert 2.9 <= t_valve <= 3.2
    assert rig.zone("irr") == OPENING and not rig.y(Y0)
    t_pump = rig.run_until(lambda r: r.y(Y0), 7)
    assert 4.9 <= t_pump <= 5.3          # valve-open delay before the pump
    rig.run_until(lambda r: r.zone("irr") == FILLING, 2)
    rig.run(10)
    rig.plant.float_irr = False
    t_stop = rig.run_until(lambda r: not r.y(Y0), 5)
    assert 2.9 <= t_stop <= 3.3          # float debounce
    assert rig.y(Y1)                     # pump stops first
    t_close = rig.run_until(lambda r: not r.y(Y1), 5)
    assert 2.9 <= t_close <= 3.2         # valve-close delay
    assert rig.zone("irr") == IDLE
    assert rig.fault() == 0


def test_home_normal_fill(make_rig):
    rig = make_rig()
    rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING, 15)
    assert rig.y(Y2) and rig.y(Y0) and not rig.y(Y1)
    assert rig.bit(A.FLOW_HOME)
    rig.plant.float_home = False
    rig.run_until(lambda r: r.zone("home") == IDLE, 10)
    assert no_outputs(rig)


def test_both_tanks_fill_together(make_rig):
    rig = make_rig()
    rig.plant.float_irr = rig.plant.float_home = True
    starts = 0
    prev = False
    for _ in range(200):
        rig.step()
        if rig.y(Y0) and not prev:
            starts += 1
        prev = rig.y(Y0)
    assert rig.zone("irr") == FILLING and rig.zone("home") == FILLING
    assert rig.y(Y1) and rig.y(Y2)
    assert starts == 1


def test_one_finishes_other_continues(make_rig):
    rig = make_rig()
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("irr") == FILLING and r.zone("home") == FILLING, 15)
    rig.plant.float_irr = False
    for _ in range(100):
        rig.step()
        assert rig.y(Y0)
    assert not rig.y(Y1)
    assert rig.zone("irr") == IDLE and rig.zone("home") == FILLING


def test_float_bounce_ignored(make_rig):
    rig = make_rig()
    rig.plant.float_irr = True
    rig.run(2)
    rig.plant.float_irr = False
    for _ in range(100):
        rig.step()
        assert not rig.y(Y1)


def test_float_wave_during_fill(make_rig):
    rig = make_rig()
    start_irr_fill(rig)
    rig.plant.float_irr = False
    rig.run(2)
    rig.plant.float_irr = True
    for _ in range(50):
        rig.step()
        assert rig.y(Y0) and rig.zone("irr") == FILLING


def test_refill_delay(make_rig):
    rig = make_rig(refill_delay_irr=15)
    rig.plant.float_irr = True
    rig.run(13 * 60)
    assert not rig.y(Y1)
    rig.run(2 * 60 + 4)
    assert rig.y(Y1)


def test_refill_delay_skipped_when_pump_running(make_rig):
    rig = make_rig(refill_delay_irr=15)
    rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("home") == FILLING, 15)
    rig.plant.float_irr = True
    t = rig.run_until(lambda r: r.y(Y1), 5)
    assert t <= 3.2


def test_refill_cancelled_by_float(make_rig):
    rig = make_rig(refill_delay_irr=15)
    rig.plant.float_irr = True
    rig.run(5 * 60)
    rig.plant.float_irr = False
    for _ in range(15 * 600):
        rig.step()
        assert not rig.y(Y1)


def test_overrun(make_rig):
    rig = make_rig(overrun_irr=2)
    start_irr_fill(rig)
    rig.plant.float_irr = False
    rig.run(60)
    assert rig.y(Y0)
    rig.run(63.5)
    assert not rig.y(Y0)


def test_off_mode_orderly_stop(make_rig):
    rig = make_rig()
    start_irr_fill(rig)
    rig.plant.mode = "off"
    t_stop = rig.run_until(lambda r: not r.y(Y0), 1)
    assert t_stop <= 0.3
    assert rig.y(Y1)
    t_close = rig.run_until(lambda r: not r.y(Y1), 5)
    assert 2.9 <= t_close <= 3.2
    rig.run(5)
    assert no_outputs(rig) and rig.fault() == 0


def test_manual_mid_fill_drops_everything(make_rig):
    rig = make_rig()
    start_irr_fill(rig)
    rig.plant.mode = "manual"
    rig.plant.manual_pump = True
    rig.step()
    assert no_outputs(rig)
    rig.run(10)
    assert no_outputs(rig)
    assert rig.bit(A.CONTACTOR_AUX)
    assert rig.fault() == 0


def test_mains_loss_mid_fill(make_rig):
    rig = make_rig(mains_stable=600)
    rig.run(61)
    start_irr_fill(rig)
    rig.plant.mains = False
    rig.step()
    assert no_outputs(rig)
    assert (rig.zone("irr"), rig.pump()) == (IDLE, 0)
    assert rig.fault() == 0
    rig.run(5)
    rig.plant.mains = True
    rig.run(59)
    assert not rig.y(Y0)
    rig.run_until(lambda r: r.y(Y0), 130)  # minimum off time (3 min from the stop) also applies
    assert rig.fault() == 0


def test_no_start_without_mains_stable():
    rig = Rig(plant=Plant(float_irr=True), params={"refill_delay_irr": 0})
    t = rig.run_until(lambda r: r.y(Y0), 70)
    assert 59.9 <= t <= 60.5
