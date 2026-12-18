"""Every device and instruction in the IL must exist on a DVP-SS2.

Ranges are from Delta's DVP-ES2/EX2/SS2/SA2/SX2 programming manual, device tables. The simulator
would happily run a program full of another maker's addresses, so this is checked separately.
"""
import re

from sim.ladder.export_il import to_il
from sim.program.build import build_program
from sim.program.params import PARAMS, PARAM_INIT_MARK

SPECIAL = {"M1000", "M1002", "M1013", "M1014"}  # running, first scan, 1 s clock, 1 min clock
BASIC = {"LD", "LDI", "LDP", "LDF", "AND", "ANI", "ANDP", "ANDF", "OR", "ORI", "ORP", "ORF",
         "ANB", "ORB", "OUT", "SET", "RST", "TMR", "MOV", "INC", "END"}
COMPARE = {a + b for a in ("LD", "AND", "OR") for b in ("=", "<>", ">", "<", ">=", "<=")}


def instructions() -> list[list[str]]:
    lines = [ln.split(";")[0].split() for ln in to_il(build_program()).splitlines()]
    return [ln for ln in lines if ln]


def device_exists(dev: str) -> bool:
    kind, num = dev[0], int(dev[1:])
    if kind == "X":
        return dev in {f"X{n:o}" for n in (*range(8), *range(0o20, 0o30))}   # 14SS2 + 16SP
    if kind == "Y":
        return dev in {f"Y{n:o}" for n in (*range(6), *range(0o20, 0o30))}
    if kind == "M":
        return num <= 999 or dev in SPECIAL
    if kind == "T":
        return num <= 126           # 100 ms timers
    if kind == "D":
        return num <= 999           # D1000+ are special registers
    return kind == "K" and -32768 <= num <= 32767


def test_all_devices_exist_on_the_ss2():
    used = {op for ins in instructions() for op in ins[1:]}
    assert all(re.fullmatch(r"[XYMTDK]-?\d+", d) for d in used)
    assert sorted(d for d in used if not device_exists(d)) == []


def test_all_instructions_exist_on_the_ss2():
    assert sorted({ins[0] for ins in instructions()} - BASIC - COMPARE) == []


def test_parameters_survive_power_off():
    """D408-D599 are latched by default; everything else in D0-D999 is not."""
    regs = [p.addr for p in PARAMS] + [PARAM_INIT_MARK]
    assert [r for r in regs if not 408 <= int(r[1:]) <= 599] == []
