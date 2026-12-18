"""Print rungs as IEC 61131-3 Structured Text, statement for statement equivalent to the ladder.

Delta TMR -> TON (preset in 0.1 s units), LDP/LDF -> R_TRIG/F_TRIG primed on the first scan so
they never pulse on it (Delta behaviour), M8000 -> TRUE, M8002 -> FirstScan.
"""
from __future__ import annotations

from typing import Callable

from .ast import NC, NO, Add, All, Any, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Rung, Set, Sub, Tmr
from .export_il import ascii_fold

Namer = Callable[[str], str]
CONDITIONAL = (Set, Rst, Mov, Add, Sub, Inc)
SYSTEM = {"M8000", "M8002", "M8013", "M8014"}


class _Rung:
    """Per-rung emitter; numbers the edge detectors in tree-walk order like the engine."""

    def __init__(self, n: int, namer: Namer):
        self.n, self.namer = n, namer
        self.edges: list[tuple[str, str, str]] = []  # (instance, type, clk expression)

    def operand(self, a: str) -> str:
        if a.startswith("K"):
            return a[1:]
        if a.startswith("T"):
            return f"TIME_TO_DINT({self.namer(a)}.ET) / 100"
        return self.namer(a)

    def bit(self, a: str) -> str:
        if a == "M8000":
            return "TRUE"
        return f"{self.namer(a)}.Q" if a.startswith("T") else self.namer(a)

    def expr(self, c, top: bool = True) -> str:
        if isinstance(c, NO):
            return self.bit(c.addr)
        if isinstance(c, NC):
            return f"NOT {self.bit(c.addr)}"
        if isinstance(c, (Rise, Fall)):
            kind = "rt" if isinstance(c, Rise) else "ft"
            inst = f"{kind}{self.n}_{len(self.edges)}"
            self.edges.append((inst, "R_TRIG" if kind == "rt" else "F_TRIG", self.bit(c.addr)))
            return f"{inst}.Q"
        if isinstance(c, Cmp):
            return f"({self.operand(c.a)} {c.op} {self.operand(c.b)})"
        if isinstance(c, All):
            return " AND ".join(self.expr(x, top=False) if not isinstance(x, Any) else
                                f"({self.expr(x, top=False)})" for x in c.items)
        if isinstance(c, Any):
            return " OR ".join(self.expr(x, top=False) for x in c.items)
        raise TypeError(f"unknown condition {c!r}")

    def preset(self, p: str) -> str:
        if p.startswith("K"):
            return f"T#{int(p[1:]) * 100}ms"
        return f"DINT_TO_TIME(INT_TO_DINT({self.namer(p)}) * 100)"

    def timer_call(self, t: Tmr, power: str) -> str:
        return f"{self.namer(t.timer)}(IN := {power}, PT := {self.preset(t.preset)});"

    def conditional(self, i) -> str:
        if isinstance(i, Set):
            return f"{self.namer(i.addr)} := TRUE;"
        if isinstance(i, Rst):
            if i.addr.startswith("T"):
                return f"{self.namer(i.addr)}(IN := FALSE, PT := T#0ms);"
            return f"{self.namer(i.addr)} := {'0' if i.addr.startswith('D') else 'FALSE'};"
        if isinstance(i, Mov):
            return f"{self.namer(i.dst)} := {self.operand(i.src)};"
        if isinstance(i, Add):
            return f"{self.namer(i.dst)} := {self.operand(i.a)} + {self.operand(i.b)};"
        if isinstance(i, Sub):
            return f"{self.namer(i.dst)} := {self.operand(i.a)} - {self.operand(i.b)};"
        if isinstance(i, Inc):
            return f"{self.namer(i.dst)} := {self.namer(i.dst)} + 1;"
        raise TypeError(f"unknown instruction {i!r}")

    def emit(self, r: Rung) -> list[str]:
        cond = self.expr(r.cond)
        out: list[str] = []
        for inst, _, clk in self.edges:
            out += ["IF FirstScan THEN", f"    {inst}(CLK := {clk});", "END_IF;", f"{inst}(CLK := {clk});"]
        outs = r.outputs
        if len(outs) == 1 and isinstance(outs[0], Out):
            return out + [f"{self.namer(outs[0].addr)} := {cond};"]
        if len(outs) == 1 and isinstance(outs[0], Tmr):
            return out + [self.timer_call(outs[0], cond)]
        if all(isinstance(i, CONDITIONAL) for i in outs):
            return out + [f"IF {cond} THEN"] + [f"    {self.conditional(i)}" for i in outs] + ["END_IF;"]
        out.append(f"Pwr := {cond};")
        group: list[str] = []

        def flush():
            if group:
                out.extend(["IF Pwr THEN", *[f"    {g}" for g in group], "END_IF;"])
                group.clear()
        for i in outs:
            if isinstance(i, Out):
                flush()
                out.append(f"{self.namer(i.addr)} := Pwr;")
            elif isinstance(i, Tmr):
                flush()
                out.append(self.timer_call(i, "Pwr"))
            else:
                group.append(self.conditional(i))
        flush()
        return out


def _addresses(program: list[Rung]) -> set[str]:
    used: set[str] = set()

    def walk(c):
        if isinstance(c, (All, Any)):
            for x in c.items:
                walk(x)
        elif isinstance(c, Cmp):
            used.update([c.a, c.b])
        else:
            used.add(c.addr)
    for r in program:
        walk(r.cond)
        for i in r.outputs:
            for f in ("addr", "timer", "preset", "src", "dst", "a", "b"):
                if hasattr(i, f):
                    used.add(getattr(i, f))
    return {a for a in used if not a.startswith("K") and a != "M8000"}


def _sort_key(a: str) -> tuple:
    return (a[0], int(a[1:]))


def to_st(program: list[Rung], namer: Namer, describe: Callable[[str], str] = lambda a: "",
          retentive: Callable[[str], bool] = lambda a: False,
          name: str = "TankFillController") -> str:
    bodies, edges = [], []
    for n, r in enumerate(program, start=1):
        em = _Rung(n, namer)
        lines = em.emit(r)
        edges += [(inst, typ) for inst, typ, _ in em.edges]
        bodies.append((n, r.comment, lines))

    addrs = sorted(_addresses(program), key=_sort_key)

    def decl(a: str, typ: str, init: str = "") -> str:
        comment = f"{a} - {describe(a)}" if describe(a) else a
        return f"    {namer(a)} : {typ}{init}; (* {comment} *)"

    groups = [
        ("Physical inputs (Delta X)", [a for a in addrs if a[0] == "X"], "BOOL"),
        ("Physical outputs (Delta Y)", [a for a in addrs if a[0] == "Y"], "BOOL"),
        ("Internal bits (Delta M)", [a for a in addrs if a[0] == "M" and a not in SYSTEM], "BOOL"),
        ("Words (Delta D)", [a for a in addrs if a[0] == "D" and not retentive(a)], "INT"),
        ("Timers (Delta T, 100 ms)", [a for a in addrs if a[0] == "T"], "TON"),
    ]
    out = [
        f"(* {name}: generated by `python -m sim.export` - do not edit by hand.",
        "   Source: sim/program/ (the same rungs as plc/program.il and plc/ladder.md).",
        "   Every variable comment gives its Delta DVP address.",
        "   Run in a cyclic task. Clock1s / Clock1min are the Delta system clock relays M8013 / M8014;",
        "   on another PLC drive them from its 1 s and 1 min clock bits (50 % duty). *)",
        "",
        f"PROGRAM {name}",
        "VAR_INPUT",
        "    Clock1s : BOOL; (* M8013 - 1 s clock pulse *)",
        "    Clock1min : BOOL; (* M8014 - 1 min clock pulse *)",
        "END_VAR",
        "VAR RETAIN",
        "    (* Adjustable parameters: keep their values through power-off *)",
        *[decl(a, "INT") for a in addrs if a[0] == "D" and retentive(a)],
        "END_VAR",
        "VAR",
        "    FirstScan : BOOL := TRUE; (* M8002 - first scan after power-up *)",
        "    Pwr : BOOL; (* power of the current rung when it has several outputs *)",
    ]
    for title, items, typ in groups:
        out.append(f"    (* {title} *)")
        out += [decl(a, typ) for a in items]
    out.append("    (* Edge detectors, one per rising/falling-edge contact *)")
    out += [f"    {inst} : {typ};" for inst, typ in edges]
    out += ["END_VAR", ""]
    for n, comment, lines in bodies:
        out.append(f"(* rung {n}: {comment} *)")
        out += lines
    out += ["", "FirstScan := FALSE;", "END_PROGRAM"]
    return ascii_fold("\n".join(out)) + "\n"
