"""Print rungs as a readable rung-by-rung listing (Markdown) for hand entry as ladder."""
from __future__ import annotations

from typing import Callable

from .ast import NC, NO, Add, All, Any, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Rung, Set, Sub, Tmr
from .export_il import ascii_fold, instr_text, rung_il

Namer = Callable[[str], str]

# A block is a list of equal-width rows; the wire runs along row 1.
WIRE = 1


def _center(text: str, width: int, fill: str = " ") -> str:
    left = (width - len(text)) // 2
    return fill * left + text + fill * (width - len(text) - left)


def _element(above: str, core: str, below: str) -> list[str]:
    width = max(len(core) + 2, len(above), len(below)) + 2
    return [_center(above, width), _center(core, width, "-"), _center(below, width)]


def _names(namer: Namer, *addrs: str) -> str:
    return " ".join(n for n in (namer(a) for a in addrs) if n)


def _pad(block: list[str], height: int, width: int) -> list[str]:
    rows = [r + ("-" if i == WIRE else " ") * (width - len(r)) for i, r in enumerate(block)]
    return rows + [" " * width] * (height - len(rows))


def _leaf(c, namer: Namer) -> list[str]:
    if isinstance(c, Cmp):
        return _element("", f"[{c.op} {c.a} {c.b}]", _names(namer, c.a, c.b))
    core = {NO: "| |", NC: "|/|", Rise: "|P|", Fall: "|F|"}[type(c)]
    return _element(c.addr, core, namer(c.addr))


def _stack(blocks: list[list[str]]) -> list[str]:
    """Parallel branches joined by + / | connector columns on both sides."""
    width = max(len(b[0]) for b in blocks)
    rows: list[str] = []
    wires: list[int] = []
    for b in blocks:
        wires.append(len(rows) + WIRE)
        rows += _pad(b, len(b), width)
    out = []
    for i, r in enumerate(rows):
        if i in wires:
            edge = "+"
        elif wires[0] < i < wires[-1]:
            edge = "|"
        else:
            edge = " "
        out.append(edge + r + edge)
    return out


def _cond_block(c, namer: Namer) -> list[str]:
    if isinstance(c, All):
        parts = [_cond_block(x, namer) for x in c.items]
        height = max(len(p) for p in parts)
        parts = [_pad(p, height, len(p[0])) for p in parts]
        return ["".join(p[i] for p in parts) for i in range(height)]
    if isinstance(c, Any):
        return _stack([_cond_block(x, namer) for x in c.items])
    return _leaf(c, namer)


def _output(i, namer: Namer) -> list[str]:
    if isinstance(i, (Out, Set, Rst)):
        core = {Out: "( )", Set: "(S)", Rst: "(R)"}[type(i)]
        return _element(i.addr, core, namer(i.addr))
    if isinstance(i, Tmr):
        return _element(i.timer, f"[TMR {i.timer} {i.preset}]", _names(namer, i.timer, i.preset))
    if isinstance(i, Mov):
        return _element(i.dst, f"[MOV {i.src} {i.dst}]", _names(namer, i.src, i.dst))
    if isinstance(i, (Add, Sub)):
        return _element(i.dst, f"[{type(i).__name__.upper()} {i.a} {i.b} {i.dst}]", _names(namer, i.a, i.b, i.dst))
    if isinstance(i, Inc):
        return _element(i.dst, f"[INC {i.dst}]", namer(i.dst))
    raise TypeError(f"unknown instruction {i!r}")


def _outputs_block(outputs, namer: Namer) -> tuple[list[str], list[int]]:
    """Output column (right-aligned) and the rows its wires run along."""
    blocks = [_output(i, namer) for i in outputs]
    width = max(len(b[0]) for b in blocks)
    # right-align every output against the right rail
    blocks = [[("-" if k == WIRE else " ") * (width - len(r)) + r for k, r in enumerate(b)] for b in blocks]
    if len(blocks) == 1:
        return blocks[0], [WIRE]
    rows: list[str] = []
    wires: list[int] = []
    for b in blocks:
        wires.append(len(rows) + WIRE)
        rows += b
    return [("+" if i in wires else "|" if wires[0] < i < wires[-1] else " ") + r
            for i, r in enumerate(rows)], wires


def draw_rung(r: Rung, namer: Namer) -> list[str]:
    """Classic rail-and-rung drawing, ASCII only."""
    cond = _cond_block(r.cond, namer)
    outs, out_wires = _outputs_block(r.outputs, namer)
    height = max(len(cond), len(outs))
    cw, ow = len(cond[0]), len(outs[0])
    gap = max(3, 72 - cw - ow)
    cond = _pad(cond, height, cw)
    outs = outs + [" " * ow] * (height - len(outs))
    lines = []
    for i in range(height):
        wire = i == WIRE
        lines.append("|" + ("-" if wire else " ") + cond[i] + ("-" if wire else " ") * gap
                     + outs[i] + ("-" if i in out_wires else " ") + "|")
    return [ascii_fold(line) for line in lines]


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


LEGEND = [
    "Legend: `-| |-` normally open contact, `-|/|-` normally closed, `-|P|-` rising edge,",
    "`-|F|-` falling edge, `-[= D103 K1]-` compare contact, `-( )-` coil, `-(S)-` set,",
    "`-(R)-` reset, `-[TMR ...]-` / `-[MOV ...]-` instructions. The address is above each",
    "element and its name below. Parallel branches join at `+`.",
]


def to_ladder_md(program: list[Rung], title: str, namer: Namer = lambda a: "") -> str:
    out = [f"# {title}", "",
           "Generated file: do not edit. Each rung shows the ladder drawing, the condition as text",
           "(↑ = rising edge, ↓ = falling edge, [a op b] = compare contact), its outputs, and the",
           "same rung as instruction list.", "", *LEGEND, ""]
    for n, r in enumerate(program, start=1):
        out.append(f"### Rung {n}" + (f" — {r.comment}" if r.comment else ""))
        out.append("")
        out.append("```text")
        out += draw_rung(r, namer)
        out.append("```")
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
