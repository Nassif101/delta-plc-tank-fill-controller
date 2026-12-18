"""Owner-adjustable parameters (spec §9). Retentive D500–D599."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Param:
    name: str
    addr: str
    default: int
    lo: int
    hi: int
    unit: str
    description: str


PARAMS: list[Param] = [
    Param("float_debounce", "D500", 30, 0, 600, "0.1 s", "Float must hold this long before it counts"),
    Param("valve_open_delay", "D501", 50, 10, 600, "0.1 s", "Valve open this long before pump start / hand-over"),
    Param("valve_close_delay", "D502", 30, 0, 600, "0.1 s", "Valve closes this long after the pump stops"),
    Param("flow_prove", "D503", 250, 50, 1800, "0.1 s", "Flow must appear within this time"),
    Param("flow_loss", "D504", 50, 10, 600, "0.1 s", "Flow missing this long once proven = fault"),
    Param("contactor_feedback", "D505", 10, 5, 100, "0.1 s", "Contactor aux must follow the coil within this time"),
    Param("welded_check", "D506", 20, 5, 100, "0.1 s", "Aux on with coil off this long = welded"),
    Param("mains_stable", "D507", 600, 0, 6000, "0.1 s", "Mains present this long before a start"),
    Param("min_off", "D508", 1800, 0, 18000, "0.1 s", "Minimum pump off time between stop and start"),
    Param("max_starts_per_hour", "D509", 6, 1, 10, "starts", "Maximum pump starts in any 60 minutes"),
    Param("dry_retry_delay", "D510", 18000, 600, 32000, "0.1 s", "Wait after a dry-well stop before retrying"),
    Param("dry_max_retries", "D511", 3, 1, 10, "count", "Dry-well failures before lockout"),
    Param("good_run", "D512", 3000, 100, 32000, "0.1 s", "Continuous pump flow that resets the dry-well count"),
    Param("refill_delay_irr", "D513", 15, 0, 240, "min", "Irrigation: wait after float calls before filling"),
    Param("refill_delay_home", "D514", 15, 0, 240, "min", "Home: wait after float calls before filling"),
    Param("overrun_irr", "D515", 0, 0, 60, "min", "Irrigation: keep filling after float is satisfied"),
    Param("overrun_home", "D516", 0, 0, 60, "min", "Home: keep filling after float is satisfied"),
    Param("fill_timeout_irr", "D517", 180, 5, 1440, "min", "Irrigation: longest allowed fill"),
    Param("fill_timeout_home", "D518", 120, 5, 1440, "min", "Home: longest allowed fill"),
    Param("pool_max_run", "D519", 30, 5, 1440, "min", "Pool: stops by itself after this long"),
    Param("irr_flow_switch_installed", "D520", 1, 0, 1, "flag", "1 = irrigation pipe flow switch (X21) installed"),
    Param("pool_flow_switch_installed", "D521", 0, 0, 1, "flag", "1 = pool pipe flow switch (X25) installed"),
    Param("pump_flow_switch_installed", "D522", 0, 0, 1, "flag", "1 = pump discharge flow switch (X24) installed"),
    Param("surge_gap_time", "D523", 10, 5, 50, "0.1 s", "Flow missing this long counts as one gap (surging well)"),
    Param("surge_max_gaps", "D524", 5, 2, 50, "count", "This many gaps within the window stops the pump"),
    Param("surge_window", "D525", 1200, 100, 18000, "0.1 s", "Window for counting gaps, from the first gap"),
]

PARAM_INIT_MARK = "D549"
PARAM_INIT_VALUE = 12345

_BY_NAME = {p.name: p for p in PARAMS}


def param_addr(name: str) -> str:
    return _BY_NAME[name].addr


def is_retentive(addr: str) -> bool:
    return addr.startswith("D") and 500 <= int(addr[1:]) <= 599
