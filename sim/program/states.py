"""State numbers and fault codes (spec §7.2, §7.4, §8)."""

# zone states
IDLE = 0
OPENING = 1
PROVING = 2
FILLING = 3
CLOSING = 4
ZONE_FAULT = 9

# pump states
PUMP_OFF = 0
STARTING = 1
RUNNING = 2
DRY_WAIT = 3
LOCKOUT = 9

# fault codes
F_ESTOP = 1
F_OVERLOAD = 2
F_CONTACTOR_OPEN = 3
F_CONTACTOR_WELDED = 4
F_SELECTOR = 5
F_DRY_WELL = 6
F_FLOW_IRR = 7
F_FLOW_HOME = 8
F_TIMEOUT_IRR = 9
F_TIMEOUT_HOME = 10
F_FLOW_POOL = 11
INFO_DRY_WAIT = 20
INFO_SURGE = 21


def K(n: int) -> str:
    """Constant operand."""
    return f"K{n}"
