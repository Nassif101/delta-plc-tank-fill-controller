import random

import pytest

from sim.plant import Plant
from sim.program.states import FILLING, IDLE, LOCKOUT
from sim.rig import Rig
from tests.st_runner import DualPlc

FAST = {"refill_delay_irr": 0, "refill_delay_home": 0, "mains_stable": 0}


def dual(plant=None, **params):
    return Rig(plant=plant, params={**FAST, **params}, plc_factory=DualPlc)


def test_dual_normal_fill_and_pool():
    rig = dual()
    rig.plant.float_irr = rig.plant.float_home = True
    rig.run_until(lambda r: r.zone("irr") == FILLING and r.zone("home") == FILLING, 20)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("pool") == FILLING and r.zone("irr") == IDLE, 20)
    rig.press("pool_btn")
    rig.run_until(lambda r: r.zone("irr") == FILLING, 20)
    rig.plant.float_irr = rig.plant.float_home = False
    rig.run(10)
    assert rig.pump() == 0


def test_dual_faults():
    rig = dual(dry_retry_delay=600, min_off=0)
    rig.plant.well_dry = True
    rig.plant.float_irr = True
    rig.run_until(lambda r: r.pump() == LOCKOUT, 400)
    rig.plant.well_dry = False
    rig.press("reset_btn")
    rig.run_until(lambda r: r.zone("irr") == FILLING, 30)
    rig.plant.overload = True
    rig.run(5)
    rig.plant.overload = False
    rig.press("reset_btn")
    rig.plant.contactor_welded = True
    rig.run(5)
    rig.plant.contactor_welded = False
    rig.plant.estop_ok = False
    rig.run(2)
    rig.plant.estop_ok = True
    rig.press("reset_btn")
    rig.plant.mode = "both"
    rig.run(1)
    rig.plant.mode = "auto"
    rig.run(30)


def test_dual_power_cycle_and_inputs_on_at_power_up():
    rig = dual(plant=Plant(float_irr=True, reset_btn=True, pool_btn=True, estop_ok=False))
    rig.run(5)
    rig.plant.reset_btn = rig.plant.pool_btn = False
    rig.plant.estop_ok = True
    rig.run(2)
    rig.press("reset_btn")
    rig.run_until(lambda r: r.zone("irr") == FILLING, 30)
    rig.plc.write_word("D509", 4)
    rig.power_cycle()
    rig.run(70)
    assert rig.plc.word("D509") == 4


@pytest.mark.parametrize("seed", range(6))
def test_dual_random_fuzz(seed):
    rnd = random.Random(seed)
    rig = dual(dry_retry_delay=600, min_off=rnd.choice([0, 300]), refill_delay_irr=rnd.choice([0, 1]),
               fill_timeout_home=5, pool_max_run=5, good_run=600, overrun_home=rnd.choice([0, 1]),
               irr_flow_switch_installed=rnd.choice([0, 1]), pool_flow_switch_installed=rnd.choice([0, 1]),
               pump_flow_switch_installed=rnd.choice([0, 1]))
    p = rig.plant
    p.pump_switch = rnd.random() < 0.5
    p.pipe_switches = {"home", "irr", "pool"} if rnd.random() < 0.5 else {"home"}
    for _ in range(30):
        event = rnd.choice(["float_irr", "float_home", "pool", "reset", "mains", "mode", "estop",
                            "dry", "stuck", "overload", "weld", "power"])
        if event in ("float_irr", "float_home"):
            setattr(p, event, not getattr(p, event))
        elif event == "pool":
            rig.press("pool_btn")
        elif event == "reset":
            rig.press("reset_btn")
        elif event == "mains":
            p.mains = not p.mains if rnd.random() < 0.5 else p.mains
        elif event == "mode":
            p.mode = rnd.choice(["auto", "auto", "off", "manual", "both"])
            p.manual_pump = p.mode == "manual" and rnd.random() < 0.5
        elif event == "estop":
            p.estop_ok = not p.estop_ok
        elif event == "dry":
            p.well_dry = not p.well_dry
        elif event == "stuck":
            p.valve_stuck = {rnd.choice(["irr", "home", "pool"])} if rnd.random() < 0.5 else set()
        elif event == "overload":
            p.overload = not p.overload
        elif event == "weld" and rnd.random() < 0.3:
            p.contactor_welded = not p.contactor_welded
        elif event == "power":
            rig.power_cycle()
        rig.run(rnd.choice([0.5, 3, 10, 30, 90]))


def test_dual_detects_a_wrong_st_line():
    from sim.ladder.engine import Plc
    from sim.program.build import build_program
    from sim.program.names import program_st
    from sim.program.params import is_retentive
    from tests.st_runner import StPlc

    good = "Contactor := CmdPump AND NOT HardStop;"
    st_text = program_st(build_program())
    assert good in st_text

    class Broken(DualPlc):
        def __init__(self, program, retentive):
            self.ladder = Plc(program, retentive=retentive)
            self.st = StPlc(st_text.replace(good, "Contactor := CmdPump OR HardStop;"))

    rig = Rig(plant=Plant(float_irr=True), params=FAST, plc_factory=Broken)
    rig.run_until(lambda r: r.zone("irr") == FILLING, 20)
    rig.plant.mode = "manual"
    with pytest.raises(AssertionError, match="Y0"):
        rig.run(1)


def test_iec_ton_semantics():
    from tests.st_runner import TON
    t = TON(iec=True)
    seq = []
    for _ in range(4):
        t(IN=True, PT=200)
        seq.append((t.ET, t.Q))
    assert seq == [(0, False), (100, False), (200, True), (200, True)]
    t(IN=True, PT=5000)          # raising PT after done does not drop Q (IEC/CODESYS behaviour)
    assert t.Q
    t(IN=False, PT=200)
    assert (t.ET, t.Q) == (0, False)


def test_behaviour_scenarios_pass_with_st_on_an_iec_runtime():
    """Run the tank, pump, pool and zone-fault scenarios with the generated ST as the PLC and
    IEC-standard TON timers (one scan later than the Delta TMR)."""
    import os
    import subprocess
    import sys
    env = {**os.environ, "SIM_PLC": "st-iec"}
    files = ["tests/program/test_tank_fill.py", "tests/program/test_pump_protection.py",
             "tests/program/test_pool.py", "tests/program/test_zone_faults.py",
             "tests/program/test_tank_switches_only.py", "tests/program/test_surging.py"]
    r = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *files],
                       env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]
    assert "st-iec" in r.stdout
