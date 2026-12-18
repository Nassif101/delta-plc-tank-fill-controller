"""Zone request logic and zone state machines (spec §7.1–§7.3)."""
from __future__ import annotations

from dataclasses import dataclass

from sim.ladder.ast import NC, NO, Cmp, Cond, Inc, Mov, Out, Rise, Rst, Rung, Set, Tmr, all_, any_, rung
from sim.program import addresses as A
from sim.program.params import param_addr
from sim.program.sections.faults import fault_latch_rungs
from sim.program.states import CLOSING, FILLING, IDLE, OPENING, PROVING, ZONE_FAULT, K

NEVER = NC("M1000")


@dataclass(frozen=True)
class ZoneSpec:
    name: str
    state_d: str
    valve_cmd: str
    float_in: str | None
    flow_in: str | None
    flow_installed_param: str | None   # None: pipe switch always installed
    refill_param: str | None
    overrun_param: str | None
    timeout_param: str | None
    flow_fault_code: int
    timeout_fault_code: int | None


ZONES: dict[str, ZoneSpec] = {
    "irr": ZoneSpec("irr", A.STATE_IRR, A.M_CMD_VALVE_IRR, A.FLOAT_IRR, A.FLOW_IRR,
                    param_addr("irr_flow_switch_installed"), param_addr("refill_delay_irr"),
                    param_addr("overrun_irr"), param_addr("fill_timeout_irr"), 7, 9),
    "home": ZoneSpec("home", A.STATE_HOME, A.M_CMD_VALVE_HOME, A.FLOAT_HOME, A.FLOW_HOME,
                     None, param_addr("refill_delay_home"), param_addr("overrun_home"),
                     param_addr("fill_timeout_home"), 8, 10),
    "pool": ZoneSpec("pool", A.STATE_POOL, A.M_CMD_VALVE_POOL, None, A.FLOW_POOL,
                     param_addr("pool_flow_switch_installed"), None, None, None, 11, None),
}

D_FLOAT_DEBOUNCE = param_addr("float_debounce")
D_VALVE_OPEN = param_addr("valve_open_delay")
D_PUMP_SWITCH = param_addr("pump_flow_switch_installed")


def state_is(z: ZoneSpec, *states: int) -> Cond:
    if len(states) == 1:
        return Cmp("=", z.state_d, K(states[0]))
    return any_(*[Cmp("=", z.state_d, K(s)) for s in states])


def proof_cond(z: ZoneSpec) -> Cond:
    """Own pipe switch; without one the pump switch; with neither, the pump running is enough."""
    if z.flow_installed_param is None:
        return NO(z.flow_in)
    no_pipe_switch = Cmp("=", z.flow_installed_param, K(0))
    return any_(all_(Cmp("=", z.flow_installed_param, K(1)), NO(z.flow_in)),
                all_(no_pipe_switch, Cmp("=", D_PUMP_SWITCH, K(1)), NO(A.FLOW_PUMP)),
                all_(no_pipe_switch, Cmp("=", D_PUMP_SWITCH, K(0)), NO(A.M_PUMP_RUNNING)))


def flow_source_rungs() -> list[Rung]:
    """What counts as "water is moving", and whether any installed switch can see it now."""
    def installed(z: ZoneSpec) -> list[Cond]:
        return [] if z.flow_installed_param is None else [Cmp("=", z.flow_installed_param, K(1))]
    zones = list(ZONES.values())
    return [
        rung(any_(all_(Cmp("=", D_PUMP_SWITCH, K(1)), NO(A.FLOW_PUMP)),
                  *[all_(Cmp("=", D_PUMP_SWITCH, K(0)), *installed(z), NO(z.valve_cmd), NO(z.flow_in))
                    for z in zones]),
             Out(A.M_WATER_MOVING),
             comment="water moving: pump switch if installed, else the pipe switch of an open valve"),
        rung(any_(Cmp("=", D_PUMP_SWITCH, K(1)),
                  *[all_(*installed(z), NO(A.M_KEEP[z.name])) for z in zones]),
             Out(A.M_FLOW_CHECK),
             comment="dry-well check active: pump switch installed, or an open valve has a pipe switch"),
    ]


def tank_request_rungs(z: ZoneSpec) -> list[Rung]:
    n, db, req = z.name, A.M_FLOAT_DB[z.name], A.M_REQ[z.name]
    refill, over = A.D_REFILL[n], A.D_OVERRUN[n]
    return [
        rung(NO(z.float_in), Tmr(A.T_FLOAT_ON[n], D_FLOAT_DEBOUNCE), comment=f"{n}: float on debounce"),
        rung(NC(z.float_in), Tmr(A.T_FLOAT_OFF[n], D_FLOAT_DEBOUNCE), comment=f"{n}: float off debounce"),
        rung(NO(A.T_FLOAT_ON[n]), Set(db), comment=f"{n}: float calls"),
        rung(NO(A.T_FLOAT_OFF[n]), Rst(db), comment=f"{n}: float satisfied"),
        rung(all_(NO(db), NC(req), Rise("M1014")), Inc(refill), comment=f"{n}: count refill minutes"),
        rung(NC(db), Mov(K(0), refill), comment=f"{n}: refill count reset"),
        rung(all_(NO(db), any_(Cmp(">=", refill, z.refill_param), NO(A.M_PUMP_ON))), Set(req),
             comment=f"{n}: request after refill delay, or at once if the pump already runs"),
        rung(all_(NC(db), NO(req), Rise("M1014")), Inc(over), comment=f"{n}: count overrun minutes"),
        rung(NO(db), Mov(K(0), over), comment=f"{n}: overrun count reset"),
        rung(all_(NC(db), Cmp(">=", over, z.overrun_param)), Rst(req), comment=f"{n}: request ends after overrun"),
    ]


def zone_fault_codes(z: ZoneSpec) -> list[int]:
    return [c for c in (z.flow_fault_code, z.timeout_fault_code) if c is not None]


def has_pipe_switch(z: ZoneSpec) -> Cond:
    if z.flow_installed_param is None:
        return NO("M1000")
    return Cmp("=", z.flow_installed_param, K(1))


def zone_fault_rungs(z: ZoneSpec) -> list[Rung]:
    n = z.name
    prove, loss = A.T_PIPE_PROVE[n], A.T_PIPE_LOSS[n]
    rungs = [
        rung(all_(state_is(z, PROVING), has_pipe_switch(z), NC(z.flow_in)),
             Tmr(prove, param_addr("flow_prove")), comment=f"{n}: pipe flow must appear"),
        rung(all_(state_is(z, FILLING), has_pipe_switch(z), NC(z.flow_in), NO(A.M_WATER_MOVING)),
             Tmr(loss, param_addr("flow_loss")), comment=f"{n}: pipe flow lost while water moves elsewhere"),
        *fault_latch_rungs(z.flow_fault_code,
                           any_(all_(NO(prove), NO(A.M_FLOW_PROVEN)), NO(loss)),
                           any_(NO(prove), NO(loss))),
    ]
    if z.timeout_param is not None:
        fill_min = A.D_FILL_MIN[n]
        rungs += [
            rung(all_(state_is(z, FILLING), Rise("M1014")), Inc(fill_min), comment=f"{n}: count fill minutes"),
            rung(Cmp("<>", z.state_d, K(FILLING)), Mov(K(0), fill_min), comment=f"{n}: fill minutes reset"),
            *fault_latch_rungs(z.timeout_fault_code,
                               all_(state_is(z, FILLING), Cmp(">=", fill_min, z.timeout_param)), NEVER),
        ]
    rungs.append(rung(any_(*[NO(A.fault_bit(c)) for c in zone_fault_codes(z)]), Out(A.M_ZONE_FAULT[n]),
                      comment=f"{n}: zone fault latched"))
    return rungs


def want_rung(z: ZoneSpec) -> Rung:
    blocks = [NC(A.M_ZONES_BLOCKED), NC(A.M_ZONE_FAULT[z.name])]
    if z.name != "pool":
        blocks.append(NC(A.M_TANKS_MASKED))
    return rung(all_(NO(A.M_REQ[z.name]), NO(A.M_AUTO), NC(A.M_HARD_STOP), *blocks),
                Out(A.M_WANT[z.name]), comment=f"{z.name}: request allowed now")


def zone_state_rungs(z: ZoneSpec) -> list[Rung]:
    n, s = z.name, z.state_d
    want, est = A.M_WANT[n], A.M_VALVE_EST[n]
    others = [A.M_KEEP[o] for o in ZONES if o != n]
    return [
        *zone_fault_rungs(z),
        want_rung(z),
        rung(proof_cond(z), Out(A.M_PROOF[n]), comment=f"{n}: flow proof"),
        rung(all_(state_is(z, IDLE), NO(want)), Mov(K(OPENING), s), comment=f"{n}: IDLE -> OPENING"),
        rung(all_(state_is(z, OPENING), NO(est), NO(A.M_PUMP_RUNNING)), Mov(K(PROVING), s),
             comment=f"{n}: OPENING -> PROVING (valve open, pump running)"),
        rung(all_(state_is(z, PROVING), NO(A.M_PROOF[n])), Mov(K(FILLING), s), comment=f"{n}: PROVING -> FILLING"),
        rung(all_(state_is(z, OPENING, PROVING, FILLING), NC(want)), Mov(K(CLOSING), s),
             comment=f"{n}: request gone -> CLOSING"),
        rung(all_(state_is(z, CLOSING), NO(want)), Mov(K(OPENING), s), comment=f"{n}: request back while closing"),
        rung(any_(*[NO(o) for o in others],
                  all_(NC(A.M_PUMP_ON), NO(A.M_PUMP_STOPPED_FOR_CLOSE),
                       any_(NC(A.CONTACTOR_AUX), NO(A.fault_bit(4))))),
             Out(A.M_CLOSE_OK[n]),
             comment=f"{n}: another valve stays open, or pump stopped for the close delay and the contactor "
                     f"really open (or welded fault holds the pool valve open)"),
        rung(all_(state_is(z, CLOSING), NO(A.M_CLOSE_OK[n]), NC(A.M_ZONE_FAULT[n])), Mov(K(IDLE), s),
             comment=f"{n}: CLOSING -> IDLE"),
        rung(all_(state_is(z, CLOSING), NO(A.M_CLOSE_OK[n]), NO(A.M_ZONE_FAULT[n])), Mov(K(ZONE_FAULT), s),
             comment=f"{n}: CLOSING -> FAULT"),
        rung(all_(state_is(z, ZONE_FAULT), NC(A.M_ZONE_FAULT[n])), Mov(K(IDLE), s),
             comment=f"{n}: fault cleared by reset -> IDLE"),
        rung(state_is(z, OPENING, PROVING, FILLING, CLOSING), Out(z.valve_cmd), comment=f"{n}: valve command"),
        rung(NO(z.valve_cmd), Tmr(A.T_VALVE_EST[n], D_VALVE_OPEN), comment=f"{n}: valve-open delay"),
        rung(NO(A.T_VALVE_EST[n]), Out(est), comment=f"{n}: valve established"),
        rung(all_(NO(est), state_is(z, OPENING, PROVING, FILLING)), Out(A.M_KEEP[n]),
             comment=f"{n}: valve established and staying open"),
    ]


def zone_rungs() -> list[Rung]:
    rungs: list[Rung] = flow_source_rungs()
    for n in ("irr", "home"):
        rungs += tank_request_rungs(ZONES[n])
    for z in ZONES.values():
        rungs += zone_state_rungs(z)
    return rungs
