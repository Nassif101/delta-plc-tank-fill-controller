"""The only rungs that write physical outputs."""
from __future__ import annotations

from sim.ladder.ast import NC, NO, Out, Rung, all_, any_, rung
from sim.program import addresses as A


def output_rungs() -> list[Rung]:
    pairs = [
        (A.M_CMD_PUMP, A.CONTACTOR, "contactor"),
        (A.M_CMD_VALVE_IRR, A.VALVE_IRR, "irrigation valve"),
        (A.M_CMD_VALVE_HOME, A.VALVE_HOME, "home valve"),
    ]
    rungs = [rung(all_(NO(cmd), NC(A.M_HARD_STOP)), Out(y), comment=f"output: {name}")
             for cmd, y, name in pairs]
    rungs += [
        rung(any_(all_(NO(A.M_CMD_VALVE_POOL), NC(A.M_HARD_STOP)),
                  all_(NO(A.fault_bit(4)), NC(A.M_MANUAL))),
             Out(A.VALVE_POOL), comment="output: pool valve (also forced open by a welded contactor)"),
        rung(NO(A.M_BUZZER), Out(A.BUZZER), comment="output: buzzer"),
        rung(NO(A.M_LIGHT), Out(A.FAULT_LIGHT), comment="output: fault light"),
    ]
    return rungs
