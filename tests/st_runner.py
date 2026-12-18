"""Test-side runner for the Structured Text that sim/ladder/export_st.py generates.

It translates that ST subset to Python and executes it with the same time model as the ladder
engine (each scan = 100 ms elapsed), so the ST text can be run in lockstep with the engine.
Only the constructs the exporter emits are supported; anything else raises.
"""
from __future__ import annotations

import re

from sim.ladder.engine import Plc, wrap16

DECL = re.compile(r"^\s*(\w+)\s*:\s*(\w+)\s*(?::=\s*(\w+))?\s*;\s*(?:\(\*\s*(\S+).*\*\))?\s*$")
TOKEN = re.compile(r"\s*(T#\d+ms|\w+\.\w+|\w+|<>|>=|<=|:=|[=<>+\-*/(),])")
FUNCS = {"DINT_TO_TIME", "INT_TO_DINT", "TIME_TO_DINT"}
WORDS = {"AND": "and", "OR": "or", "NOT": "not", "TRUE": "True", "FALSE": "False"}


class TON:
    """iec=False: Delta TMR timing (the scan that enables the timer already counts 100 ms; Q
    re-checked every call) - used for lockstep logic comparison with the ladder engine.
    iec=True: IEC 61131-3 / CODESYS TON (ET = 0 on the enabling scan; Q latches once done)."""

    def __init__(self, iec: bool = False):
        self.iec = iec
        self.running, self.elapsed, self.Q, self.ET = False, 0, False, 0

    def __call__(self, IN, PT):
        if not IN:
            self.running, self.elapsed, self.Q, self.ET = False, 0, False, 0
        elif self.iec:
            self.elapsed = self.elapsed + 100 if self.running else 0
            self.running = True
            if not self.Q:
                self.Q = self.elapsed >= PT
                self.ET = PT if self.Q else self.elapsed
        else:
            self.elapsed = min(self.elapsed + 100, 10 ** 9)
            self.Q, self.ET = self.elapsed >= PT, min(self.elapsed, PT)


class R_TRIG:
    def __init__(self):
        self.M = self.Q = False

    def __call__(self, CLK):
        self.Q, self.M = bool(CLK) and not self.M, bool(CLK)


class F_TRIG:
    def __init__(self):
        self.M = self.Q = False

    def __call__(self, CLK):
        self.Q, self.M = (not CLK) and not self.M, not CLK


FB_TYPES = {"TON": TON, "R_TRIG": R_TRIG, "F_TRIG": F_TRIG}


def _expr(text: str) -> str:
    out, pos = [], 0
    text = text.strip()
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"cannot tokenize ST expression at: {text[pos:]!r}")
        tok, pos = m.group(1), m.end()
        if tok in WORDS:
            out.append(WORDS[tok])
        elif tok in FUNCS:
            out.append("_id")
        elif tok.startswith("T#"):
            out.append(tok[2:-2])
        elif tok == "=":
            out.append("==")
        elif tok == "<>":
            out.append("!=")
        elif tok == "/":
            out.append("//")
        elif re.fullmatch(r"\d+", tok) or tok in "()+-*<>" or tok in (">=", "<="):
            out.append(tok)
        elif "." in tok:
            inst, field = tok.split(".")
            out.append(f'v["{inst}"].{field}')
        elif re.fullmatch(r"\w+", tok):
            out.append(f'v["{tok}"]')
        else:
            raise ValueError(f"unsupported token {tok!r}")
    return " ".join(out)


class StPlc:
    def __init__(self, st_text: str, iec_timers: bool = False):
        self.iec_timers = iec_timers
        self.types: dict[str, str] = {}
        self.inits: dict[str, str | None] = {}
        self.retain: set[str] = set()
        self.addr_to_name: dict[str, str] = {}
        lines = st_text.splitlines()
        i = lines.index(next(l for l in lines if l.startswith("PROGRAM ")))
        block = None
        body_start = None
        for j in range(i + 1, len(lines)):
            line = lines[j].strip()
            if line.startswith("VAR"):
                block = line
                continue
            if line == "END_VAR":
                block = None
                continue
            if block is None and line.startswith("(* rung 1:"):
                body_start = j
                break
            if block and not line.startswith("(*"):
                m = DECL.match(lines[j])
                if not m:
                    raise ValueError(f"cannot parse declaration: {lines[j]!r}")
                name, typ, init, addr = m.groups()
                self.types[name], self.inits[name] = typ, init
                if block == "VAR RETAIN":
                    self.retain.add(name)
                if addr and re.fullmatch(r"[XYMDT]\d+", addr):
                    self.addr_to_name[addr] = name
        body = lines[body_start:lines.index("END_PROGRAM")]
        self._fn = self._compile(body)
        self.v: dict = {}
        self._inputs: dict[str, bool] = {}
        self._reset(keep_retain=False)
        self.scans = 0

    def _compile(self, body: list[str]):
        py, indent = ["def _scan(v, _id, wrap):"], 1
        for raw in body:
            line = raw.strip()
            if not line or (line.startswith("(*") and line.endswith("*)")):
                continue
            if line.startswith("IF ") and line.endswith(" THEN"):
                py.append("    " * indent + f"if {_expr(line[3:-5])}:")
                indent += 1
            elif line == "END_IF;":
                indent -= 1
            elif m := re.fullmatch(r"(\w+)\((.*)\);", line):
                args = re.split(r",\s*(?=\w+\s*:=)", m.group(2))
                kw = ", ".join(f"{k.strip()}={_expr(e)}" for k, e in (a.split(":=", 1) for a in args))
                py.append("    " * indent + f'v["{m.group(1)}"]({kw})')
            elif m := re.fullmatch(r"(\w+)\s*:=\s*(.*);", line):
                name, e = m.groups()
                if self.types.get(name) == "INT":
                    py.append("    " * indent + f'v["{name}"] = wrap({_expr(e)})')
                else:
                    py.append("    " * indent + f'v["{name}"] = bool({_expr(e)})')
            else:
                raise ValueError(f"unsupported ST statement: {line!r}")
        ns: dict = {}
        exec("\n".join(py), ns)  # noqa: S102 - test-only translation of generated code
        return ns["_scan"]

    def _reset(self, keep_retain: bool):
        old = self.v
        self.v = {}
        for name, typ in self.types.items():
            if keep_retain and name in self.retain:
                self.v[name] = old[name]
            elif typ == "TON":
                self.v[name] = TON(iec=self.iec_timers)
            elif typ in FB_TYPES:
                self.v[name] = FB_TYPES[typ]()
            elif typ == "BOOL":
                self.v[name] = self.inits[name] == "TRUE"
            else:
                self.v[name] = int(self.inits[name] or 0)
        self._ticks = 0

    # ---- Plc-compatible interface ----
    def set_input(self, addr: str, value: bool) -> None:
        self._inputs[addr] = bool(value)

    def scan(self) -> None:
        for addr, val in self._inputs.items():
            self.v[self.addr_to_name[addr]] = val
        t = self._ticks
        self.v["Clock1s"] = (t % 10) < 5
        self.v["Clock1min"] = (t % 600) < 300
        self._fn(self.v, lambda x: x, wrap16)
        self._ticks += 1
        self.scans += 1

    def bit(self, addr: str) -> bool:
        if addr == "M1000":
            return True
        val = self.v[self.addr_to_name[addr]]
        return val.Q if addr.startswith("T") else bool(val)

    def word(self, addr: str) -> int:
        return self.v[self.addr_to_name[addr]]

    def write_word(self, addr: str, value: int) -> None:
        self.v[self.addr_to_name[addr]] = wrap16(int(value))

    def power_cycle(self) -> None:
        self._reset(keep_retain=True)


class DualPlc:
    """Runs the ladder engine and the generated ST side by side; any difference fails."""

    def __init__(self, program, retentive):
        from sim.program.names import program_st
        self.ladder = Plc(program, retentive=retentive)
        self.st = StPlc(program_st(program))

    @property
    def scans(self):
        return self.ladder.scans

    def set_input(self, addr, value):
        self.ladder.set_input(addr, value)
        self.st.set_input(addr, value)

    def write_word(self, addr, value):
        self.ladder.write_word(addr, value)
        self.st.write_word(addr, value)

    def power_cycle(self):
        self.ladder.power_cycle()
        self.st.power_cycle()

    def bit(self, addr):
        return self.ladder.bit(addr)

    def word(self, addr):
        return self.ladder.word(addr)

    def scan(self):
        self.ladder.scan()
        self.st.scan()
        for addr, name in self.st.addr_to_name.items():
            if addr in ("M1002", "M1013", "M1014"):
                continue  # system bits: FirstScan is cleared at the end of the ST scan by design
            if addr[0] == "D":
                a, b = self.ladder.word(addr), self.st.word(addr)
            else:
                a, b = self.ladder.bit(addr), self.st.bit(addr)
            if a != b:
                raise AssertionError(f"ladder/ST mismatch at scan {self.ladder.scans}: "
                                     f"{addr} ({name}) ladder={a} st={b}")
