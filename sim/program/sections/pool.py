"""Pool request: push-button toggle, priority over the tanks, max run time (spec §7.1)."""
from __future__ import annotations

from sim.ladder.ast import NC, NO, Cmp, Inc, Mov, Out, Rise, Rst, Rung, Set, all_, any_, rung
from sim.program import addresses as A
from sim.program.params import param_addr
from sim.program.states import FILLING, LOCKOUT, K

REQ = A.M_REQ["pool"]
MINUTES = A.D_FILL_MIN["pool"]


def pool_rungs() -> list[Rung]:
    return [
        rung(all_(Rise(A.POOL_BTN), NO(A.M_AUTO), NO(A.ESTOP)), Out(A.M_POOL_PRESS),
             comment="pool: button pressed (AUTO only)"),
        rung(all_(NO(A.M_POOL_PRESS), NO(REQ)), Out(A.M_POOL_PRESS_OFF), comment="pool: press while running"),
        rung(all_(NO(A.M_POOL_PRESS), NC(REQ)), Set(REQ), comment="pool: start request"),
        rung(all_(Cmp("=", A.STATE_POOL, K(FILLING)), Rise("M1014")), Inc(MINUTES), comment="pool: count run minutes"),
        rung(NC(REQ), Mov(K(0), MINUTES), comment="pool: run minutes reset"),
        rung(any_(NO(A.M_POOL_PRESS_OFF),
                  Cmp(">=", MINUTES, param_addr("pool_max_run")),
                  NC(A.M_AUTO), NC(A.MAINS), NC(A.ESTOP),
                  NO(A.M_DRY_EVENT), Cmp("=", A.STATE_PUMP, K(LOCKOUT)),
                  NO(A.M_ZONE_FAULT["pool"])),
             Rst(REQ), comment="pool: request ends (press, max time, mode, mains, e-stop, dry well, lockout, pool fault)"),
        rung(NO(REQ), Out(A.M_TANKS_MASKED), comment="pool has priority: tanks yield"),
    ]
