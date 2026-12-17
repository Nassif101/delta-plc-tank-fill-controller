from sim.plant import Plant
from sim.program import addresses as A
from sim.rig import Rig


def sample(rig: Rig, addr: str, seconds: float) -> list[bool]:
    out = []
    for _ in range(round(seconds * 10)):
        rig.step()
        out.append(rig.y(addr))
    return out


def transitions(seq: list[bool]) -> int:
    return sum(1 for a, b in zip(seq, seq[1:]) if a != b)


def test_estop_latches_code1():
    rig = Rig()
    rig.run(1)
    assert rig.fault() == 0 and not rig.y(A.BUZZER) and not rig.y(A.FAULT_LIGHT)
    rig.plant.estop_ok = False
    rig.run(0.2)
    assert rig.fault() == 1
    assert rig.y(A.BUZZER)
    light = sample(rig, A.FAULT_LIGHT, 2)
    assert 3 <= transitions(light) <= 5  # 1 Hz flash: toggles every 0.5 s
    rig.plant.estop_ok = True
    rig.run(0.5)
    assert rig.fault() == 1
    rig.press("reset_btn")
    assert rig.fault() == 0
    assert not rig.y(A.BUZZER)
    assert not rig.y(A.FAULT_LIGHT)


def test_reset_while_estop_still_pressed():
    rig = Rig()
    rig.plant.estop_ok = False
    rig.run(1)
    rig.press("reset_btn")
    assert rig.fault() == 1
    assert not rig.y(A.BUZZER)
    assert all(sample(rig, A.FAULT_LIGHT, 2))  # steady
    assert not any(rig.y(y) for y in (A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL))


def test_selector_both_not_latched():
    rig = Rig()
    rig.plant.mode = "both"
    rig.run(0.5)
    assert rig.fault() == 5
    assert rig.y(A.BUZZER)
    rig.plant.mode = "auto"
    rig.run(0.5)
    assert rig.fault() == 0
    assert rig.y(A.BUZZER)
    rig.press("reset_btn")
    assert not rig.y(A.BUZZER)


def test_overload_code2_reset_only_when_cleared():
    rig = Rig()
    rig.plant.overload = True
    rig.run(0.5)
    assert rig.fault() == 2
    rig.press("reset_btn")
    assert rig.fault() == 2
    rig.plant.overload = False
    rig.run(0.5)
    assert rig.fault() == 2
    rig.press("reset_btn")
    assert rig.fault() == 0


def test_lowest_code_shown():
    rig = Rig(plant=Plant(estop_ok=False, overload=True))
    rig.run(0.5)
    assert rig.fault() == 1
    assert rig.bit(A.fault_bit(2))


def test_pump_block_bit():
    rig = Rig()
    rig.run(0.5)
    assert not rig.bit(A.M_PUMP_BLOCK)
    rig.plant.overload = True
    rig.run(0.2)
    assert rig.bit(A.M_PUMP_BLOCK)


def test_reset_held_does_not_hide_new_fault():
    rig = Rig()
    rig.run(0.5)
    rig.plant.reset_btn = True
    rig.run(1)
    rig.plant.estop_ok = False
    rig.run(0.5)
    assert rig.fault() == 1
    assert rig.y(A.BUZZER)
    rig.plant.estop_ok = True
    rig.run(2)  # reset still held: nothing clears
    assert rig.fault() == 1
    assert rig.y(A.BUZZER)
    rig.plant.reset_btn = False
    rig.run(0.2)
    rig.press("reset_btn")
    assert rig.fault() == 0
    assert not rig.y(A.BUZZER)
