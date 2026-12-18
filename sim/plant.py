"""Model of everything wired to the PLC: selector, buttons, floats, pump, contactor, valves,
flow switches. apply() writes the PLC inputs from the plant state and the PLC's outputs."""
from __future__ import annotations

from dataclasses import dataclass, field

from sim.ladder.engine import Plc
from sim.program import addresses as A

VALVES = {"irr": A.VALVE_IRR, "home": A.VALVE_HOME, "pool": A.VALVE_POOL}
PIPE_SWITCH = {"irr": A.FLOW_IRR, "home": A.FLOW_HOME, "pool": A.FLOW_POOL}


@dataclass
class Plant:
    estop_ok: bool = True
    mode: str = "auto"  # "auto" | "manual" | "off" | "both"
    mains: bool = True
    float_irr: bool = False
    float_home: bool = False
    well_dry: bool = False
    valve_stuck: set = field(default_factory=set)
    pipe_switches: set = field(default_factory=lambda: {"home", "irr"})  # wired pipe flow switches
    pump_switch: bool = False  # pump discharge flow switch (X24) wired
    overload: bool = False
    contactor_welded: bool = False
    contactor_dead: bool = False
    manual_pump: bool = False
    reset_btn: bool = False
    pool_btn: bool = False

    def contactor_closed(self, plc: Plc) -> bool:
        if self.contactor_welded:
            return True
        coil = plc.bit(A.CONTACTOR) or (self.mode == "manual" and self.manual_pump)
        return (not self.contactor_dead and self.mains and self.estop_ok
                and not self.overload and coil)

    def valve_open(self, plc: Plc, zone: str) -> bool:
        return plc.bit(VALVES[zone]) and zone not in self.valve_stuck

    def apply(self, plc: Plc) -> None:
        closed = self.contactor_closed(plc)
        pumping = (closed and self.mains and not self.well_dry
                   and any(self.valve_open(plc, z) for z in VALVES))
        inputs = {
            A.ESTOP: self.estop_ok,
            A.SEL_AUTO: self.mode in ("auto", "both"),
            A.SEL_MANUAL: self.mode in ("manual", "both"),
            A.MAINS: self.mains,
            A.FLOAT_IRR: self.float_irr,
            A.FLOAT_HOME: self.float_home,
            A.RESET: self.reset_btn,
            A.POOL_BTN: self.pool_btn,
            A.OVERLOAD: self.overload,
            A.CONTACTOR_AUX: closed,
            A.FLOW_PUMP: pumping and self.pump_switch,
        }
        for zone, x in PIPE_SWITCH.items():
            inputs[x] = pumping and self.valve_open(plc, zone) and zone in self.pipe_switches
        for x, v in inputs.items():
            plc.set_input(x, v)
