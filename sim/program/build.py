"""Assemble the whole PLC program in scan order."""
from __future__ import annotations

from sim.ladder.ast import Rung
from sim.program.sections.faults import fault_alarm_rungs, fault_detect_rungs
from sim.program.sections.outputs import output_rungs
from sim.program.sections.pool import pool_rungs
from sim.program.sections.pump import hard_stop_rungs, pump_rungs
from sim.program.sections.zones import zone_rungs
from sim.program.sections.system import system_rungs


def build_program() -> list[Rung]:
    return [
        *system_rungs(),
        *fault_detect_rungs(),
        *pool_rungs(),
        *zone_rungs(),
        *pump_rungs(),
        *hard_stop_rungs(),
        *fault_alarm_rungs(),
        *output_rungs(),
    ]
