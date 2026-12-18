"""Scan-by-scan executor with DVP semantics for the instruction subset in ast.py.

One call to scan() is 100 ms of PLC time: 100 ms timers advance by one count.
"""
from __future__ import annotations

from typing import Callable

from .ast import (
    NC, NO, Add, All, Any, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Rung, Set, Sub, Tmr,
)

WORD_PREFIXES = ("D", "T", "C")


def wrap16(v: int) -> int:
    return ((v + 32768) % 65536) - 32768


class Plc:
    def __init__(self, program: list[Rung], retentive: Callable[[str], bool] = lambda a: False):
        self.program = list(program)
        self.retentive = retentive
        self._bits: dict[str, bool] = {}
        self._words: dict[str, int] = {}
        self._inputs: dict[str, bool] = {}
        self._edge_prev: dict[tuple, bool] = {}
        self._ticks = 0          # scans since power-up
        self.scans = 0

    # ---- monitor-table style access ------------------------------------
    def set_input(self, addr: str, value: bool) -> None:
        if not addr.startswith("X"):
            raise ValueError(f"not an input: {addr}")
        self._inputs[addr] = bool(value)

    def bit(self, addr: str) -> bool:
        return self._bits.get(addr, False)

    def word(self, addr: str) -> int:
        if addr.startswith("K"):
            return int(addr[1:])
        return self._words.get(addr, 0)

    def write_word(self, addr: str, value: int) -> None:
        self._words[addr] = wrap16(int(value))

    def power_cycle(self) -> None:
        self._bits = {a: v for a, v in self._bits.items() if self.retentive(a)}
        self._words = {a: v for a, v in self._words.items() if self.retentive(a)}
        self._edge_prev = {}
        self._ticks = 0

    # ---- scan ------------------------------------------------------------
    def scan(self) -> None:
        for a, v in self._inputs.items():
            self._bits[a] = v
        t = self._ticks
        self._bits["M1000"] = True
        self._bits["M1002"] = t == 0
        self._bits["M1013"] = (t % 10) < 5
        self._bits["M1014"] = (t % 600) < 300
        for i, r in enumerate(self.program):
            counter = [0]
            power = self._eval(r.cond, i, counter)
            for instr in r.outputs:
                self._exec(instr, power)
        self._ticks += 1
        self.scans += 1

    def _eval(self, c, rung_idx: int, counter: list) -> bool:
        # Every leaf is evaluated (no short circuit) so edge memories update like a PLC.
        if isinstance(c, NO):
            return self.bit(c.addr)
        if isinstance(c, NC):
            return not self.bit(c.addr)
        if isinstance(c, (Rise, Fall)):
            key = (rung_idx, counter[0])
            counter[0] += 1
            cur = self.bit(c.addr)
            prev = self._edge_prev.get(key, cur)
            self._edge_prev[key] = cur
            return (cur and not prev) if isinstance(c, Rise) else (prev and not cur)
        if isinstance(c, Cmp):
            a, b = self.word(c.a), self.word(c.b)
            return {
                "=": a == b, "<>": a != b, ">": a > b,
                "<": a < b, ">=": a >= b, "<=": a <= b,
            }[c.op]
        if isinstance(c, All):
            results = [self._eval(x, rung_idx, counter) for x in c.items]
            return all(results)
        if isinstance(c, Any):
            results = [self._eval(x, rung_idx, counter) for x in c.items]
            return any(results)
        raise TypeError(f"unknown condition {c!r}")

    def _exec(self, instr, power: bool) -> None:
        if isinstance(instr, Out):
            self._bits[instr.addr] = power
        elif isinstance(instr, Tmr):
            if power:
                v = min(self._words.get(instr.timer, 0) + 1, 32767)
                self._words[instr.timer] = v
                self._bits[instr.timer] = v >= self.word(instr.preset)
            else:
                self._words[instr.timer] = 0
                self._bits[instr.timer] = False
        elif not power:
            return
        elif isinstance(instr, Set):
            self._bits[instr.addr] = True
        elif isinstance(instr, Rst):
            if instr.addr.startswith(WORD_PREFIXES):
                self._words[instr.addr] = 0
            self._bits[instr.addr] = False
        elif isinstance(instr, Mov):
            self._words[instr.dst] = self.word(instr.src)
        elif isinstance(instr, Add):
            self._words[instr.dst] = wrap16(self.word(instr.a) + self.word(instr.b))
        elif isinstance(instr, Sub):
            self._words[instr.dst] = wrap16(self.word(instr.a) - self.word(instr.b))
        elif isinstance(instr, Inc):
            self._words[instr.dst] = wrap16(self.word(instr.dst) + 1)
        else:
            raise TypeError(f"unknown instruction {instr!r}")
