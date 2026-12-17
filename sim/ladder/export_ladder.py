"""Print rungs as a readable rung-by-rung listing (Markdown) for hand entry as ladder."""
from __future__ import annotations

from .ast import NC, NO, All, Any, Cmp, Fall, Rise, Rung
from .export_il import instr_text, rung_il


def cond_text(c, top: bool = True) -> str:
    if isinstance(c, NO):
        return c.addr
    if isinstance(c, NC):
        return f"NOT {c.addr}"
    if isinstance(c, Rise):
        return f"↑{c.addr}"
    if isinstance(c, Fall):
        return f"↓{c.addr}"
    if isinstance(c, Cmp):
        return f"[{c.a} {c.op} {c.b}]"
    if isinstance(c, (All, Any)):
        joiner = " AND " if isinstance(c, All) else " OR "
        text = joiner.join(cond_text(x, top=False) for x in c.items)
        return text if top else f"({text})"
    raise TypeError(f"unknown condition {c!r}")


def to_ladder_md(program: list[Rung], title: str) -> str:
    out = [f"# {title}", "",
           "Generated file: do not edit. Each rung shows its condition (contacts left to right),",
           "its outputs, and the same rung as instruction list. ↑ = rising edge, ↓ = falling edge,",
           "[a op b] = compare contact.", ""]
    for n, r in enumerate(program, start=1):
        out.append(f"### Rung {n}" + (f" — {r.comment}" if r.comment else ""))
        out.append("")
        out.append(f"`{cond_text(r.cond)}`")
        out.append("")
        for i in r.outputs:
            out.append(f"- → {instr_text(i)}")
        out.append("")
        out.append("```")
        out += rung_il(r)
        out.append("```")
        out.append("")
    return "\n".join(out)
