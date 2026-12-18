"""Readable names for every Delta address: PascalCase for Structured Text, short UPPER names for
the ladder drawings."""
from __future__ import annotations

from sim.program.addresses import ADDRESSES
from sim.program.params import PARAM_INIT_MARK, PARAMS

SPECIAL_ST = {"M8000": "TRUE", "M8002": "FirstScan", "M8013": "Clock1s", "M8014": "Clock1min"}
# internal bits whose plain name would collide with a physical output
OVERRIDE_ST = {"M22": "BuzzerRequest"}
SPECIAL_SHORT = {"M8000": "ALWAYS", "M8002": "FIRST_SCAN", "M8013": "CLOCK_1S", "M8014": "CLOCK_1MIN"}

_BY_ADDR = {a.addr: a for a in ADDRESSES}
_PARAM_BY_ADDR = {p.addr: p for p in PARAMS}


def _pascal(snake: str) -> str:
    return "".join(part[:1].upper() + part[1:].lower() for part in snake.split("_") if part)


def _strip_prefix(name: str) -> str:
    head, _, rest = name.partition("_")
    return rest if head in ("M", "T", "D") and rest else name


def st_name(addr: str) -> str:
    if addr in SPECIAL_ST:
        return SPECIAL_ST[addr]
    if addr in OVERRIDE_ST:
        return OVERRIDE_ST[addr]
    if addr == PARAM_INIT_MARK:
        return "ParInitMark"
    if addr in _PARAM_BY_ADDR:
        return "Par" + _pascal(_PARAM_BY_ADDR[addr].name)
    base = _pascal(_strip_prefix(_BY_ADDR[addr].name))
    return "tm" + base if addr.startswith("T") else base


def short_name(addr: str) -> str:
    if addr.startswith("K"):
        return ""
    if addr in SPECIAL_SHORT:
        return SPECIAL_SHORT[addr]
    if addr == PARAM_INIT_MARK:
        return "PARAM_INIT_MARK"
    if addr in _PARAM_BY_ADDR:
        return _PARAM_BY_ADDR[addr].name.upper()
    return _strip_prefix(_BY_ADDR[addr].name)


def description(addr: str) -> str:
    if addr in _PARAM_BY_ADDR:
        p = _PARAM_BY_ADDR[addr]
        return f"{p.description} ({p.unit}, default {p.default}, range {p.lo}..{p.hi})"
    if addr == PARAM_INIT_MARK:
        return "12345 = parameter defaults loaded"
    return _BY_ADDR[addr].description


def program_st(program) -> str:
    from sim.ladder.export_st import to_st
    from sim.program.params import is_retentive
    return to_st(program, st_name, description, is_retentive)
