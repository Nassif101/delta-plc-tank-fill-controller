"""Parameter init and range check, mode bits, hard stop, mains-stable (spec §6, §7.5, §9)."""
from __future__ import annotations

from sim.ladder.ast import NC, NO, Cmp, Mov, Out, Rung, Tmr, all_, any_, rung
from sim.program import addresses as A
from sim.program.params import PARAM_INIT_MARK, PARAM_INIT_VALUE, PARAMS
from sim.program.states import K


def system_rungs() -> list[Rung]:
    rungs = [
        rung(all_(NO("M1002"), Cmp("<>", PARAM_INIT_MARK, K(PARAM_INIT_VALUE))),
             *[Mov(K(p.default), p.addr) for p in PARAMS],
             Mov(K(PARAM_INIT_VALUE), PARAM_INIT_MARK),
             comment="first power-up: load parameter defaults"),
    ]
    for p in PARAMS:
        rungs.append(rung(any_(Cmp("<", p.addr, K(p.lo)), Cmp(">", p.addr, K(p.hi))),
                          Mov(K(p.default), p.addr),
                          comment=f"{p.name} out of range {p.lo}..{p.hi}: restore default"))
    rungs += [
        rung(all_(NO(A.SEL_AUTO), NC(A.SEL_MANUAL)), Out(A.M_AUTO), comment="mode AUTO"),
        rung(all_(NC(A.SEL_AUTO), NO(A.SEL_MANUAL)), Out(A.M_MANUAL), comment="mode MANUAL"),
        rung(all_(NC(A.SEL_AUTO), NC(A.SEL_MANUAL)), Out(A.M_OFF), comment="mode OFF"),
        rung(all_(NO(A.SEL_AUTO), NO(A.SEL_MANUAL)), Out(A.M_SEL_BOTH), comment="selector fault"),
        rung(any_(NO(A.M_MANUAL), NO(A.M_SEL_BOTH), NC(A.ESTOP), NC(A.MAINS)),
             Out(A.M_HARD_STOP), comment="hard stop: outputs off at once"),
        rung(NO(A.MAINS), Tmr(A.T_MAINS, "D507"), comment="mains-stable timer"),
        rung(NO(A.T_MAINS), Out(A.M_MAINS_STABLE), comment="mains stable"),
    ]
    return rungs
