"""Pump controller and pump protection (spec §7.3 rule 4, §7.4)."""
from __future__ import annotations

from sim.ladder.ast import ALWAYS, NC, NO, Cmp, Cond, Inc, Mov, Out, Rise, Rst, Rung, Set, Tmr, all_, any_, rung
from sim.program import addresses as A
from sim.program.params import param_addr
from sim.program.sections.faults import PUMP_BLOCKING_CODES, fault_latch_rungs
from sim.program.sections.zones import ZONES, state_is
from sim.program.states import (
    DRY_WAIT, F_CONTACTOR_OPEN, F_CONTACTOR_WELDED, F_DRY_WELL, FILLING, LOCKOUT, OPENING, PROVING,
    PUMP_OFF, RUNNING, STARTING, K,
)

P = A.STATE_PUMP
NEVER = NC("M1000")


def pump_is(*states: int) -> Cond:
    if len(states) == 1:
        return Cmp("=", P, K(states[0]))
    return any_(*[Cmp("=", P, K(s)) for s in states])


def pump_request_rung() -> Rung:
    terms = []
    for n, z in ZONES.items():
        terms.append(state_is(z, PROVING, FILLING))
        terms.append(all_(state_is(z, OPENING), any_(NO(A.M_VALVE_EST[n]), NO(A.M_PUMP_ON))))
    return rung(any_(*terms), Out(A.M_PUMP_REQ),
                comment="pump needed: a zone proving/filling, or opening with its valve established")


def contactor_fault_rungs() -> list[Rung]:
    return [
        rung(all_(NO(A.M_CMD_PUMP), NC(A.CONTACTOR_AUX), NO(A.MAINS), NC(A.OVERLOAD)),
             Tmr(A.T_CONTACTOR, param_addr("contactor_feedback")), comment="contactor should have closed"),
        *fault_latch_rungs(F_CONTACTOR_OPEN, NO(A.T_CONTACTOR), NO(A.T_CONTACTOR)),
        rung(all_(any_(NO(A.M_AUTO), NO(A.M_OFF)), NC(A.M_CMD_PUMP), NO(A.CONTACTOR_AUX)),
             Tmr(A.T_WELDED, param_addr("welded_check")), comment="contactor closed with coil off (not in MANUAL)"),
        *fault_latch_rungs(F_CONTACTOR_WELDED, NO(A.T_WELDED), NO(A.T_WELDED)),
    ]


def start_permit_rungs() -> list[Rung]:
    ages = A.D_START_AGE
    rungs = [
        rung(NO("M1002"), *[Mov(K(60), d) for d in ages], comment="power-up: no recent starts"),
    ]
    rungs += [rung(all_(Rise("M1014"), Cmp("<", d, K(60))), Inc(d), comment=f"age start #{i + 1}")
              for i, d in enumerate(ages)]
    rungs.append(rung(ALWAYS, Mov(K(0), A.D_STARTS_LAST_HOUR), comment="count starts in the last hour"))
    rungs += [rung(Cmp("<", d, K(60)), Inc(A.D_STARTS_LAST_HOUR), comment=f"start #{i + 1} within the hour")
              for i, d in enumerate(ages)]
    rungs += [
        rung(Cmp("<", A.D_STARTS_LAST_HOUR, param_addr("max_starts_per_hour")), Out(A.M_STARTS_OK),
             comment="starts per hour below the limit"),
        rung(NC(A.M_CMD_PUMP), Tmr(A.T_MIN_OFF, param_addr("min_off")), comment="minimum off timer"),
        rung(any_(NO(A.T_MIN_OFF), NC(A.M_EVER_RAN)), Out(A.M_OFF_TIME_OK), comment="minimum off time satisfied"),
        rung(all_(NO(A.M_AUTO), NO(A.M_MAINS_STABLE), NC(A.M_PUMP_BLOCK), NC(A.M_HARD_STOP),
                  NO(A.M_OFF_TIME_OK), NO(A.M_STARTS_OK)),
             Out(A.M_START_OK), comment="start permitted"),
    ]
    return rungs


def dry_well_rungs() -> list[Rung]:
    return [
        rung(all_(pump_is(RUNNING), NO(A.M_WATER_MOVING)), Set(A.M_FLOW_PROVEN), comment="pump flow proven"),
        rung(any_(Cmp("<>", P, K(RUNNING)), NC(A.M_FLOW_CHECK)), Rst(A.M_FLOW_PROVEN),
             comment="flow proof resets when not running or when no switch can see the water"),
        rung(all_(pump_is(RUNNING), NO(A.M_FLOW_CHECK), NC(A.M_FLOW_PROVEN)), Tmr(A.T_FLOW_PROVE, param_addr("flow_prove")),
             comment="pump flow must appear"),
        rung(all_(pump_is(RUNNING), NO(A.M_FLOW_CHECK), NO(A.M_FLOW_PROVEN), NC(A.M_WATER_MOVING)),
             Tmr(A.T_FLOW_LOSS, param_addr("flow_loss")), comment="pump flow lost"),
        rung(all_(pump_is(RUNNING), NO(A.M_FLOW_CHECK), NO(A.M_FLOW_PROVEN), NC(A.M_WATER_MOVING)),
             Tmr(A.T_SURGE_GAP, param_addr("surge_gap_time")), comment="surging: time one flow gap"),
        rung(Rise(A.T_SURGE_GAP), Inc(A.SURGE_GAPS), comment="surging: count the gap"),
        rung(Cmp(">", A.SURGE_GAPS, K(0)), Tmr(A.T_SURGE_WINDOW, param_addr("surge_window")),
             comment="surging: window from the first gap"),
        rung(any_(NO(A.T_SURGE_WINDOW), Cmp("<>", P, K(RUNNING)), NC(A.M_FLOW_CHECK)), Mov(K(0), A.SURGE_GAPS),
             comment="surging: forget gaps after the window, or when not running / not checking"),
        rung(any_(NO(A.T_FLOW_PROVE), NO(A.T_FLOW_LOSS)), Rst(A.M_SURGE_STOP), comment="stop cause: no water"),
        rung(Cmp(">=", A.SURGE_GAPS, param_addr("surge_max_gaps")), Set(A.M_SURGE_STOP),
             comment="stop cause: surging"),
        rung(any_(NO(A.T_FLOW_PROVE), NO(A.T_FLOW_LOSS), Cmp(">=", A.SURGE_GAPS, param_addr("surge_max_gaps"))),
             Out(A.M_DRY_EVENT), Inc(A.DRY_RETRIES),
             Mov(K(DRY_WAIT), P), comment="dry well or surging: stop and wait"),
        *fault_latch_rungs(F_DRY_WELL,
                           all_(NO(A.M_DRY_EVENT), Cmp(">=", A.DRY_RETRIES, param_addr("dry_max_retries"))),
                           NEVER),
        rung(all_(NO(A.M_DRY_EVENT), Cmp(">=", A.DRY_RETRIES, param_addr("dry_max_retries"))),
             Mov(K(LOCKOUT), P), comment="dry well: too many retries -> LOCKOUT"),
        rung(pump_is(DRY_WAIT), Tmr(A.T_DRY_WAIT, param_addr("dry_retry_delay")), comment="dry-well retry delay"),
        rung(all_(pump_is(DRY_WAIT), NO(A.T_DRY_WAIT)), Mov(K(PUMP_OFF), P), comment="dry well: retry allowed"),
        rung(pump_is(DRY_WAIT), Out(A.M_INFO_DRY_WAIT), comment="info 20"),
        rung(all_(pump_is(DRY_WAIT), NO(A.M_SURGE_STOP)), Out(A.M_INFO_SURGE), comment="info 21"),
        rung(all_(pump_is(RUNNING), NO(A.M_WATER_MOVING)), Tmr(A.T_GOOD_RUN, param_addr("good_run")),
             comment="good-run timer"),
        rung(any_(NO(A.T_GOOD_RUN), NO(A.M_RESET_PULSE)), Mov(K(0), A.DRY_RETRIES),
             comment="good run or reset: clear dry-well count"),
    ]


def pump_rungs() -> list[Rung]:
    return [
        *contactor_fault_rungs(),
        rung(any_(*[NO(A.fault_bit(c)) for c in PUMP_BLOCKING_CODES]), Out(A.M_PUMP_BLOCK),
             comment="faults that block the pump (codes 1–6)"),
        pump_request_rung(),
        *start_permit_rungs(),
        rung(all_(pump_is(PUMP_OFF), NO(A.M_PUMP_REQ), NO(A.M_START_OK)),
             *[Mov(A.D_START_AGE[i - 1], A.D_START_AGE[i]) for i in range(9, 0, -1)],
             Mov(K(0), A.D_START_AGE[0]), Set(A.M_EVER_RAN), Mov(K(STARTING), P),
             comment="pump OFF -> STARTING (record the start)"),
        rung(all_(pump_is(STARTING), NO(A.CONTACTOR_AUX)), Mov(K(RUNNING), P), comment="pump STARTING -> RUNNING"),
        rung(all_(pump_is(STARTING, RUNNING), any_(NC(A.M_PUMP_REQ), NC(A.M_AUTO))),
             Mov(K(PUMP_OFF), P), comment="pump stop: no request or not AUTO"),
        rung(all_(NO(A.M_PUMP_BLOCK), Cmp("<>", P, K(LOCKOUT))), Mov(K(LOCKOUT), P),
             comment="blocking fault -> LOCKOUT"),
        rung(all_(pump_is(LOCKOUT), NC(A.M_PUMP_BLOCK)), Mov(K(PUMP_OFF), P),
             comment="LOCKOUT cleared by reset -> OFF"),
        *dry_well_rungs(),
        rung(pump_is(STARTING, RUNNING), Out(A.M_PUMP_ON), Out(A.M_CMD_PUMP), comment="pump command"),
        rung(pump_is(RUNNING), Out(A.M_PUMP_RUNNING), comment="pump running"),
        rung(any_(pump_is(DRY_WAIT, LOCKOUT), NO(A.M_PUMP_BLOCK)), Out(A.M_ZONES_BLOCKED),
             comment="pump unavailable: zones close and wait"),
        rung(NC(A.M_CMD_PUMP), Tmr(A.T_PUMP_OFF, param_addr("valve_close_delay")), comment="pump-off timer"),
        rung(NO(A.T_PUMP_OFF), Out(A.M_PUMP_STOPPED_FOR_CLOSE), comment="pump off for the valve-close delay"),
    ]


def hard_stop_rungs() -> list[Rung]:
    return [rung(NO(A.M_HARD_STOP), *[Mov(K(0), d) for d in (A.STATE_IRR, A.STATE_HOME, A.STATE_POOL, P)],
                 comment="hard stop: every state to 0")]
