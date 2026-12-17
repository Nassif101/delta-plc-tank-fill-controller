"""Print rungs as DVP instruction-list (mnemonic) text."""
from __future__ import annotations

from .ast import NC, NO, Add, All, Any, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Rung, Set, Sub, Tmr

# (first-in-block, in series, in parallel)
_LEAF_OPS = {
    NO: ("LD", "AND", "OR"),
    NC: ("LDI", "ANI", "ORI"),
    Rise: ("LDP", "ANDP", "ORP"),
    Fall: ("LDF", "ANDF", "ORF"),
}
_LEAF = tuple(_LEAF_OPS) + (Cmp,)


def _leaf(c, form: int) -> str:
    if isinstance(c, Cmp):
        return f"{('LD', 'AND', 'OR')[form]}{c.op} {c.a} {c.b}"
    return f"{_LEAF_OPS[type(c)][form]} {c.addr}"


def _block(c) -> list[str]:
    """Instructions that leave the value of c on top of the logic stack (starting with an LD form)."""
    if isinstance(c, _LEAF):
        return [_leaf(c, 0)]
    if isinstance(c, (All, Any)):
        series = isinstance(c, All)
        out = _block(c.items[0])
        for item in c.items[1:]:
            if isinstance(item, _LEAF):
                out.append(_leaf(item, 1 if series else 2))
            else:
                out += _block(item)
                out.append("ANB" if series else "ORB")
        return out
    raise TypeError(f"unknown condition {c!r}")


def instr_text(i) -> str:
    if isinstance(i, (Out, Set, Rst)):
        return f"{type(i).__name__.upper()} {i.addr}"
    if isinstance(i, Tmr):
        return f"TMR {i.timer} {i.preset}"
    if isinstance(i, Mov):
        return f"MOV {i.src} {i.dst}"
    if isinstance(i, (Add, Sub)):
        return f"{type(i).__name__.upper()} {i.a} {i.b} {i.dst}"
    if isinstance(i, Inc):
        return f"INC {i.dst}"
    raise TypeError(f"unknown instruction {i!r}")


def rung_il(r: Rung) -> list[str]:
    return _block(r.cond) + [instr_text(i) for i in r.outputs]


_ASCII = {"—": "-", "–": "-", "→": "->", "↑": "^", "↓": "v"}


def ascii_fold(text: str) -> str:
    """PLC software may reject non-ASCII text in an IL paste."""
    for k, v in _ASCII.items():
        text = text.replace(k, v)
    return text.encode("ascii", "replace").decode("ascii")


def to_il(program: list[Rung]) -> str:
    lines: list[str] = []
    for n, r in enumerate(program, start=1):
        lines.append(ascii_fold(f"; rung {n}: {r.comment}"))
        lines += rung_il(r)
    lines.append("END")
    return "\n".join(lines) + "\n"
