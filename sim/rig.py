"""Test harness: PLC program + plant, stepped in 100 ms scans, with the dead-head invariant
checked on every scan."""
from __future__ import annotations

from sim.ladder.ast import Rung
from sim.ladder.engine import Plc
from sim.plant import Plant
from sim.program import addresses as A
from sim.program.build import build_program
from sim.program.params import is_retentive, param_addr

ZONE_STATE = {"irr": A.STATE_IRR, "home": A.STATE_HOME, "pool": A.STATE_POOL}


class Rig:
    def __init__(self, plant: Plant | None = None, params: dict[str, int] | None = None,
                 program: list[Rung] | None = None, plc_factory=None):
        self.plant = plant or Plant()
        factory = plc_factory or Plc
        self.plc = factory(program if program is not None else build_program(), retentive=is_retentive)
        self._pump_no_valve = 0
        self.step()
        for name, value in (params or {}).items():
            self.plc.write_word(param_addr(name), value)

    def step(self) -> None:
        self.plant.apply(self.plc)
        self.plc.scan()
        self._check_invariant()

    def _check_invariant(self) -> None:
        y = self.plc.bit
        if y(A.CONTACTOR) and not (y(A.VALVE_IRR) or y(A.VALVE_HOME) or y(A.VALVE_POOL)) \
                and not y(A.fault_bit(4)):
            self._pump_no_valve += 1
            if self._pump_no_valve > 1:
                raise AssertionError(f"pump on with no valve open at scan {self.plc.scans}")
        else:
            self._pump_no_valve = 0

    def run(self, seconds: float) -> None:
        for _ in range(round(seconds * 10)):
            self.step()

    def run_until(self, predicate, max_seconds: float) -> float:
        """Run until predicate(rig) is true; return the seconds it took. Fails on timeout."""
        for n in range(round(max_seconds * 10) + 1):
            if predicate(self):
                return n / 10
            self.step()
        raise AssertionError(f"condition not reached within {max_seconds} s")

    def press(self, name: str) -> None:
        setattr(self.plant, name, True)
        self.run(0.3)
        setattr(self.plant, name, False)
        self.run(0.2)

    def bit(self, addr: str) -> bool:
        return self.plc.bit(addr)

    y = bit

    def zone(self, z: str) -> int:
        return self.plc.word(ZONE_STATE[z])

    def pump(self) -> int:
        return self.plc.word(A.STATE_PUMP)

    def fault(self) -> int:
        return self.plc.word(A.FAULT_CODE)

    def power_cycle(self) -> None:
        self.plc.power_cycle()
        self._pump_no_valve = 0
