"""Every PLC address the program uses, with its meaning. Source for docs/io-map.md and
docs/register-map.md. Bit ranges: M0–M99 system/mode, M100–M199 zones/pump, M200–M219 faults.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Addr:
    addr: str
    name: str
    description: str
    group: str


ADDRESSES: list[Addr] = []


def _a(addr: str, name: str, description: str, group: str) -> str:
    if any(x.addr == addr for x in ADDRESSES):
        raise ValueError(f"address {addr} allocated twice")
    ADDRESSES.append(Addr(addr, name, description, group))
    return addr


# ---- physical inputs (spec §4) ---------------------------------------------
ESTOP = _a("X0", "ESTOP", "Emergency stop, NC. 1 = healthy (not pressed)", "input")
SEL_AUTO = _a("X1", "SEL_AUTO", "Mode selector: Auto. 1 = Auto selected", "input")
SEL_MANUAL = _a("X2", "SEL_MANUAL", "Mode selector: Manual. 1 = Manual selected", "input")
MAINS = _a("X3", "MAINS", "Mains sense relay. 1 = pump mains present", "input")
FLOW_HOME = _a("X4", "FLOW_HOME", "Flow switch, home tank pipe. 1 = water flowing to home tank", "input")
FLOAT_IRR = _a("X5", "FLOAT_IRR", "Float switch, irrigation tank. 1 = needs filling", "input")
FLOAT_HOME = _a("X6", "FLOAT_HOME", "Float switch, home tank. 1 = needs filling", "input")
RESET = _a("X7", "RESET", "Reset push button, NO. 1 = pressed", "input")
POOL_BTN = _a("X20", "POOL_BTN", "Pool fill push button, NO. 1 = pressed", "input")
FLOW_IRR = _a("X21", "FLOW_IRR", "Flow switch, irrigation tank pipe. 1 = water flowing to irrigation tank", "input")
OVERLOAD = _a("X22", "OVERLOAD", "Thermal overload auxiliary, NO. 1 = overload tripped", "input")
CONTACTOR_AUX = _a("X23", "CONTACTOR_AUX", "Contactor auxiliary, NO. 1 = contactor closed", "input")
FLOW_PUMP = _a("X24", "FLOW_PUMP", "Flow switch, pump discharge (later: not installed yet, D522 = 0). 1 = pump delivering water", "input")
FLOW_POOL = _a("X25", "FLOW_POOL", "Flow switch, pool pipe (later: not installed yet, D521 = 0). 1 = water flowing to pool", "input")

# ---- physical outputs -------------------------------------------------------
CONTACTOR = _a("Y0", "CONTACTOR", "Contactor coil relay. 1 = pump on", "output")
VALVE_IRR = _a("Y1", "VALVE_IRR", "Irrigation tank valve relay. 1 = open", "output")
VALVE_HOME = _a("Y2", "VALVE_HOME", "Home tank valve relay. 1 = open", "output")
VALVE_POOL = _a("Y3", "VALVE_POOL", "Pool valve relay. 1 = open", "output")
BUZZER = _a("Y4", "BUZZER", "Buzzer. 1 = sounding", "output")
FAULT_LIGHT = _a("Y5", "FAULT_LIGHT", "Fault light. 1 = lit", "output")

# ---- owner-visible words -----------------------------------------------------
STATE_IRR = _a("D100", "STATE_IRR", "Irrigation zone state (0 idle,1 opening,2 proving,3 filling,4 closing,9 fault)", "state")
STATE_HOME = _a("D101", "STATE_HOME", "Home zone state (same numbers)", "state")
STATE_POOL = _a("D102", "STATE_POOL", "Pool zone state (same numbers)", "state")
STATE_PUMP = _a("D103", "STATE_PUMP", "Pump state (0 off,1 starting,2 running,3 dry-well wait,9 lockout)", "state")
FAULT_CODE = _a("D110", "FAULT_CODE", "Lowest active fault code (0 = none, 20 = dry well waiting to retry, 21 = surging well waiting to retry)", "state")
DRY_RETRIES = _a("D111", "DRY_RETRIES", "Dry-well or surging stops since last good run or reset", "state")
SURGE_GAPS = _a("D112", "SURGE_GAPS", "Flow gaps counted in the current window (D525)", "state")

# ---- system / mode bits (M0–M99) ------------------------------------------------
M_AUTO = _a("M0", "M_AUTO", "Mode AUTO", "system")
M_MANUAL = _a("M1", "M_MANUAL", "Mode MANUAL", "system")
M_OFF = _a("M2", "M_OFF", "Mode OFF", "system")
M_SEL_BOTH = _a("M3", "M_SEL_BOTH", "Selector reads Auto and Manual together (fault 5)", "system")
M_HARD_STOP = _a("M4", "M_HARD_STOP", "Drop Y0–Y3 at once: manual, selector fault, e-stop or mains loss", "system")
M_MAINS_STABLE = _a("M5", "M_MAINS_STABLE", "Mains present for the mains-stable time", "system")
M_CMD_PUMP = _a("M10", "M_CMD_PUMP", "Command: contactor on", "system")
M_CMD_VALVE_IRR = _a("M11", "M_CMD_VALVE_IRR", "Command: irrigation valve open", "system")
M_CMD_VALVE_HOME = _a("M12", "M_CMD_VALVE_HOME", "Command: home valve open", "system")
M_CMD_VALVE_POOL = _a("M13", "M_CMD_VALVE_POOL", "Command: pool valve open", "system")
T_MAINS = _a("T0", "T_MAINS", "Mains-stable timer (preset D507)", "system")

# ---- fault bits (M200 + code) ----------------------------------------------------
FAULT_NAMES = {
    1: "Emergency stop",
    2: "Thermal overload",
    3: "Contactor did not close",
    4: "Contactor welded",
    5: "Mode selector both on",
    6: "Dry well, lockout after retries",
    7: "Irrigation pipe no flow",
    8: "Home pipe no flow",
    9: "Irrigation fill timeout",
    10: "Home fill timeout",
    11: "Pool pipe no flow",
}
FAULT_BITS: dict[int, str] = {
    code: _a(f"M{200 + code}", f"M_FAULT_{code}", f"Fault {code}: {name}", "fault")
    for code, name in FAULT_NAMES.items()
}


def fault_bit(code: int) -> str:
    return FAULT_BITS[code]

# ---- alarm handling (M20–M29, M220, M241–M251) ------------------------------------
M_RESET_PULSE = _a("M20", "M_RESET_PULSE", "Reset button pressed (one scan)", "system")
M_UNACK = _a("M21", "M_UNACK", "A fault has not been acknowledged with reset", "system")
M_BUZZER = _a("M22", "M_BUZZER", "Buzzer request", "system")
M_ANY_FAULT = _a("M23", "M_ANY_FAULT", "Any fault bit set", "system")
M_PUMP_BLOCK = _a("M24", "M_PUMP_BLOCK", "A fault that stops the pump is set (codes 1–6)", "system")
M_LIGHT = _a("M25", "M_LIGHT", "Fault light request", "system")
M_INFO_DRY_WAIT = _a("M220", "M_INFO_DRY_WAIT", "Info 20: dry well, waiting to retry", "fault")
FAULT_PRESENT: dict[int, str] = {
    code: _a(f"M{240 + code}", f"M_FAULT_{code}_PRESENT", f"Fault {code} condition still present", "fault")
    for code in FAULT_NAMES
}
T_BLINK = _a("T1", "T_BLINK", "Slow-blink timer for info 20 (4 s period)", "system")

# ---- zones (M100–M139, T10–T39, D120–D129) ---------------------------------------------
ZONE_LABEL = {"irr": "irrigation", "home": "home", "pool": "pool"}
ZONE_INDEX = {"irr": 0, "home": 1, "pool": 2}


def _zone(z: str, offset: int, name: str, desc: str) -> str:
    i = ZONE_INDEX[z]
    return _a(f"M{100 + 10 * i + offset}", f"M_{name}_{z.upper()}", f"{ZONE_LABEL[z]}: {desc}", "zone")


def _zone_t(z: str, offset: int, name: str, desc: str) -> str:
    i = ZONE_INDEX[z]
    return _a(f"T{10 + 10 * i + offset}", f"T_{name}_{z.upper()}", f"{ZONE_LABEL[z]}: {desc}", "zone")


def _zone_d(z: str, offset: int, name: str, desc: str) -> str:
    i = ZONE_INDEX[z]
    return _a(f"D{120 + i + 3 * offset}", f"D_{name}_{z.upper()}", f"{ZONE_LABEL[z]}: {desc}", "zone")


M_REQ = {z: _zone(z, 0, "REQ", "wants water (after refill delay / overrun, or pool request)") for z in ZONE_INDEX}
M_VALVE_EST = {z: _zone(z, 1, "VALVE_EST", "valve commanded open for the valve-open delay") for z in ZONE_INDEX}
M_PROOF = {z: _zone(z, 2, "PROOF", "flow proven for this zone") for z in ZONE_INDEX}
M_FLOAT_DB = {z: _zone(z, 3, "FLOAT_DB", "debounced float: needs filling") for z in ("irr", "home")}
M_WANT = {z: _zone(z, 4, "WANT", "request allowed now (AUTO, not masked, not blocked)") for z in ZONE_INDEX}
M_KEEP = {z: _zone(z, 5, "KEEP", "valve established and staying open (states 1–3)") for z in ZONE_INDEX}
M_CLOSE_OK = {z: _zone(z, 6, "CLOSE_OK", "valve may close now") for z in ZONE_INDEX}
T_FLOAT_ON = {z: _zone_t(z, 0, "FLOAT_ON", "float on debounce (D500)") for z in ("irr", "home")}
T_FLOAT_OFF = {z: _zone_t(z, 1, "FLOAT_OFF", "float off debounce (D500)") for z in ("irr", "home")}
T_VALVE_EST = {z: _zone_t(z, 2, "VALVE_EST", "valve-open delay (D501)") for z in ZONE_INDEX}
D_REFILL = {z: _zone_d(z, 0, "REFILL_MIN", "minutes the float has called (refill delay)") for z in ("irr", "home")}
D_OVERRUN = {z: _zone_d(z, 1, "OVERRUN_MIN", "minutes since float satisfied (overrun)") for z in ("irr", "home")}
D_FILL_MIN = {z: _zone_d(z, 2, "FILL_MIN", "minutes in FILLING") for z in ZONE_INDEX}
M_CMD_VALVE = {"irr": M_CMD_VALVE_IRR, "home": M_CMD_VALVE_HOME, "pool": M_CMD_VALVE_POOL}
ZONE_STATE = {"irr": STATE_IRR, "home": STATE_HOME, "pool": STATE_POOL}

# shared zone blocks (set by later sections)
M_TANKS_MASKED = _a("M140", "M_TANKS_MASKED", "Pool request active: tank zones yield", "zone")
M_ZONES_BLOCKED = _a("M141", "M_ZONES_BLOCKED", "Dry well: all zones close and wait", "zone")

# ---- pump (M150–M169, T40–T49) --------------------------------------------------------
M_PUMP_REQ = _a("M150", "M_PUMP_REQ", "Some zone needs the pump", "pump")
M_START_OK = _a("M151", "M_START_OK", "Pump start permitted", "pump")
M_PUMP_STOPPED_FOR_CLOSE = _a("M152", "M_PUMP_STOPPED_FOR_CLOSE", "Pump off for the valve-close delay", "pump")
M_PUMP_ON = _a("M153", "M_PUMP_ON", "Pump state STARTING or RUNNING", "pump")
M_PUMP_RUNNING = _a("M154", "M_PUMP_RUNNING", "Pump state RUNNING", "pump")
T_PUMP_OFF = _a("T40", "T_PUMP_OFF", "Pump-off timer for valve-close delay (D502)", "pump")
M_OFF_TIME_OK = _a("M155", "M_OFF_TIME_OK", "Minimum off time satisfied", "pump")
M_EVER_RAN = _a("M156", "M_EVER_RAN", "Pump has started since PLC power-up", "pump")
M_FLOW_PROVEN = _a("M157", "M_FLOW_PROVEN", "Pump flow proven in this run", "pump")
M_DRY_EVENT = _a("M158", "M_DRY_EVENT", "Dry-well stop happened this scan", "pump")
M_STARTS_OK = _a("M159", "M_STARTS_OK", "Fewer than the maximum starts in the last 60 min", "pump")
T_MIN_OFF = _a("T41", "T_MIN_OFF", "Minimum off timer (D508)", "pump")
T_CONTACTOR = _a("T42", "T_CONTACTOR", "Contactor feedback timer (D505)", "pump")
T_WELDED = _a("T43", "T_WELDED", "Welded contactor timer (D506)", "pump")
T_FLOW_PROVE = _a("T44", "T_FLOW_PROVE", "Pump flow prove timer (D503)", "pump")
T_FLOW_LOSS = _a("T45", "T_FLOW_LOSS", "Pump flow loss timer (D504)", "pump")
T_DRY_WAIT = _a("T46", "T_DRY_WAIT", "Dry-well retry delay timer (D510)", "pump")
T_GOOD_RUN = _a("T47", "T_GOOD_RUN", "Good-run timer (D512)", "pump")
D_START_AGE = [_a(f"D{130 + i}", f"D_START_AGE_{i}", f"Minutes since start #{i + 1} back (max 60)", "pump")
               for i in range(10)]
D_STARTS_LAST_HOUR = _a("D140", "D_STARTS_LAST_HOUR", "Pump starts in the last 60 minutes", "pump")
M_ZONE_FAULT = {z: _zone(z, 7, "ZONE_FAULT", "a fault of this zone is latched") for z in ZONE_INDEX}
T_PIPE_PROVE = {z: _zone_t(z, 3, "PIPE_PROVE", "pipe flow prove timer (D503)") for z in ZONE_INDEX}
T_PIPE_LOSS = {z: _zone_t(z, 4, "PIPE_LOSS", "pipe flow loss timer (D504)") for z in ZONE_INDEX}
M_POOL_PRESS = _a("M142", "M_POOL_PRESS", "Pool button pressed in AUTO (one scan)", "zone")
M_POOL_PRESS_OFF = _a("M143", "M_POOL_PRESS_OFF", "Pool button pressed while pool running (one scan)", "zone")
M_WATER_MOVING = _a("M160", "M_WATER_MOVING", "Flow seen: pump switch if installed, else an open valve's pipe switch", "pump")
M_FLOW_CHECK = _a("M161", "M_FLOW_CHECK", "An installed flow switch can see the water now: dry-well check active", "pump")
T_SURGE_GAP = _a("T48", "T_SURGE_GAP", "Flow gap timer (D523)", "pump")
T_SURGE_WINDOW = _a("T49", "T_SURGE_WINDOW", "Gap-counting window timer (D525)", "pump")
M_SURGE_STOP = _a("M162", "M_SURGE_STOP", "The last dry-well stop was caused by surging flow", "pump")
M_INFO_SURGE = _a("M221", "M_INFO_SURGE", "Info 21: surging well, waiting to retry", "fault")
