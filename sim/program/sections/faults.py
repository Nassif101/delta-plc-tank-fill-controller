"""Fault latching, reset, buzzer, fault light and fault code (spec §8)."""
from __future__ import annotations

from sim.ladder.ast import ALWAYS, NC, NO, Cmp, Cond, Mov, Out, Rise, Rst, Rung, Set, Tmr, all_, any_, rung
from sim.program import addresses as A
from sim.program.states import F_ESTOP, F_OVERLOAD, F_SELECTOR, INFO_DRY_WAIT, INFO_SURGE, K

PUMP_BLOCKING_CODES = (1, 2, 3, 4, 5, 6)


def fault_latch_rungs(code: int, condition: Cond, still_present: Cond) -> list[Rung]:
    """Set fault `code` on `condition`; reset clears it only once `still_present` is false."""
    bit, present = A.fault_bit(code), A.FAULT_PRESENT[code]
    return [
        rung(condition, Set(bit), comment=f"fault {code}: {A.FAULT_NAMES[code]}"),
        rung(still_present, Out(present), comment=f"fault {code}: condition still present"),
        rung(all_(NO(A.M_RESET_PULSE), NC(present)), Rst(bit), comment=f"fault {code}: cleared by reset"),
    ]


def fault_detect_rungs() -> list[Rung]:
    return [
        rung(Rise(A.RESET), Out(A.M_RESET_PULSE), comment="reset button pressed"),
        *fault_latch_rungs(F_ESTOP, NC(A.ESTOP), NC(A.ESTOP)),
        *fault_latch_rungs(F_OVERLOAD, NO(A.OVERLOAD), NO(A.OVERLOAD)),
        rung(NO(A.M_SEL_BOTH), Out(A.fault_bit(F_SELECTOR)), comment="fault 5: selector both on (not latched)"),
    ]


def fault_alarm_rungs() -> list[Rung]:
    bits = [A.fault_bit(c) for c in sorted(A.FAULT_NAMES)]
    rungs = [
        rung(NO(A.M_RESET_PULSE), Rst(A.M_BUZZER), Rst(A.M_UNACK), comment="reset: silence and acknowledge"),
    ]
    for code, bit in zip(sorted(A.FAULT_NAMES), bits):
        rungs.append(rung(Rise(bit), Set(A.M_BUZZER), Set(A.M_UNACK), comment=f"new fault {code}: alarm"))
    rungs += [
        rung(any_(*[NO(b) for b in bits]), Out(A.M_ANY_FAULT), comment="any fault"),
        rung(ALWAYS, Mov(K(0), A.FAULT_CODE), comment="fault code: none"),
        rung(NO(A.M_INFO_DRY_WAIT), Mov(K(INFO_DRY_WAIT), A.FAULT_CODE), comment="fault code: info 20"),
        rung(NO(A.M_INFO_SURGE), Mov(K(INFO_SURGE), A.FAULT_CODE), comment="fault code: info 21"),
    ]
    for code in sorted(A.FAULT_NAMES, reverse=True):
        rungs.append(rung(NO(A.fault_bit(code)), Mov(K(code), A.FAULT_CODE),
                          comment=f"fault code {code} (lower codes overwrite)"))
    rungs += [
        rung(NC(A.T_BLINK), Tmr(A.T_BLINK, K(40)), comment="slow blink timer, 4 s period"),
        rung(any_(all_(NO(A.M_ANY_FAULT), NO(A.M_UNACK), NO("M1013")),
                  all_(NO(A.M_ANY_FAULT), NC(A.M_UNACK)),
                  all_(NC(A.M_ANY_FAULT), NO(A.M_INFO_DRY_WAIT), Cmp("<", A.T_BLINK, K(20)))),
             Out(A.M_LIGHT), comment="fault light: fast flash unacked, steady acked, slow blink info 20"),
    ]
    return rungs
