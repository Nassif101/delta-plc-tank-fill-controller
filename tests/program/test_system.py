from sim.ladder.ast import ALWAYS, Set, rung
from sim.plant import Plant
from sim.program import addresses as A
from sim.program.build import build_program
from sim.program.sections.outputs import output_rungs
from sim.program.params import PARAMS, param_addr
from sim.rig import Rig


def forced(*bits):
    """Program with the given command bits forced on just before the output rungs."""
    prog = build_program()
    cut = len(prog) - len(output_rungs())
    return prog[:cut] + [rung(ALWAYS, *[Set(b) for b in bits])] + prog[cut:]


def test_param_defaults_loaded_on_first_power_up():
    rig = Rig()
    rig.run(1)
    for p in PARAMS:
        assert rig.plc.word(p.addr) == p.default, p.name


def test_params_survive_power_cycle():
    rig = Rig()
    rig.run(1)
    rig.plc.write_word("D509", 4)
    rig.power_cycle()
    rig.run(1)
    assert rig.plc.word("D509") == 4


def test_rig_params_by_name():
    rig = Rig(params={"max_starts_per_hour": 3})
    assert rig.plc.word(param_addr("max_starts_per_hour")) == 3


def test_bad_param_replaced_by_default():
    rig = Rig()
    rig.run(1)
    rig.plc.write_word("D509", 0)
    rig.plc.write_word("D503", 0)
    rig.plc.write_word("D501", -5)
    rig.run(0.1)
    assert rig.plc.word("D509") == 6
    assert rig.plc.word("D503") == 250
    assert rig.plc.word("D501") == 50


def test_mode_bits():
    expected = {
        "auto": (True, False, False, False),
        "manual": (False, True, False, False),
        "off": (False, False, True, False),
        "both": (False, False, False, True),
    }
    rig = Rig()
    for mode, bits in expected.items():
        rig.plant.mode = mode
        rig.run(0.2)
        got = tuple(rig.bit(b) for b in (A.M_AUTO, A.M_MANUAL, A.M_OFF, A.M_SEL_BOTH))
        assert got == bits, mode


def test_hard_stop_sources():
    rig = Rig()
    rig.run(0.2)
    assert rig.bit(A.M_HARD_STOP) is False
    for attr, value in [("mode", "manual"), ("mode", "both"), ("estop_ok", False), ("mains", False)]:
        rig = Rig(plant=Plant(**{attr: value}))
        rig.run(0.2)
        assert rig.bit(A.M_HARD_STOP) is True, (attr, value)
    rig = Rig(plant=Plant(mode="off"))
    rig.run(0.2)
    assert rig.bit(A.M_HARD_STOP) is False


def test_mains_stable_needs_60s():
    rig = Rig(plant=Plant(mains=False))
    rig.run(1)
    rig.plant.mains = True
    rig.run(59.9)
    assert rig.bit(A.M_MAINS_STABLE) is False
    rig.run(0.1)
    assert rig.bit(A.M_MAINS_STABLE) is True


def test_outputs_off_in_hard_stop():
    rig = Rig(program=forced(A.M_CMD_PUMP, A.M_CMD_VALVE_IRR, A.M_CMD_VALVE_HOME, A.M_CMD_VALVE_POOL))
    rig.run(0.2)
    assert all(rig.y(y) for y in (A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL))
    rig.plant.mode = "manual"
    rig.run(0.1)
    assert not any(rig.y(y) for y in (A.CONTACTOR, A.VALVE_IRR, A.VALVE_HOME, A.VALVE_POOL))


def test_plant_contactor_and_flow():
    rig = Rig(plant=Plant(pump_switch=True), program=forced(A.M_CMD_PUMP, A.M_CMD_VALVE_HOME))
    rig.run(0.3)
    assert rig.bit(A.CONTACTOR_AUX) and rig.bit(A.FLOW_PUMP) and rig.bit(A.FLOW_HOME)
    assert not rig.bit(A.FLOW_IRR) and not rig.bit(A.FLOW_POOL)
    rig.plant.well_dry = True
    rig.run(0.1)
    assert not rig.bit(A.FLOW_PUMP) and not rig.bit(A.FLOW_HOME)


def test_invariant_trips_on_pump_without_valve():
    rig = Rig(program=forced(A.M_CMD_PUMP))
    try:
        rig.run(0.5)
    except AssertionError as e:
        assert "no valve" in str(e)
    else:
        raise AssertionError("invariant did not trip")
