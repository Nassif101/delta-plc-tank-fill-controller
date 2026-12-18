"""Ladder program description: the small DVP instruction subset this project uses.

Operands are strings: "X0", "Y5", "M200", "T3", "D500", or "K50" (a constant).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Union

CmpOp = Literal["=", "<>", ">", "<", ">=", "<="]


# ---- conditions -----------------------------------------------------------
@dataclass(frozen=True)
class NO:
    """Normally open contact (LD / AND / OR)."""
    addr: str


@dataclass(frozen=True)
class NC:
    """Normally closed contact (LDI / ANI / ORI)."""
    addr: str


@dataclass(frozen=True)
class Rise:
    """Rising-edge contact (LDP / ANDP / ORP)."""
    addr: str


@dataclass(frozen=True)
class Fall:
    """Falling-edge contact (LDF / ANDF / ORF)."""
    addr: str


@dataclass(frozen=True)
class Cmp:
    """Compare contact (LD= / AND= / OR= ... on 16-bit words)."""
    op: CmpOp
    a: str
    b: str


@dataclass(frozen=True)
class All:
    """Contacts in series."""
    items: tuple


@dataclass(frozen=True)
class Any:
    """Contacts in parallel."""
    items: tuple


Cond = Union[NO, NC, Rise, Fall, Cmp, All, Any]


# ---- instructions ---------------------------------------------------------
@dataclass(frozen=True)
class Out:
    addr: str


@dataclass(frozen=True)
class Set:
    addr: str


@dataclass(frozen=True)
class Rst:
    addr: str


@dataclass(frozen=True)
class Tmr:
    timer: str
    preset: str


@dataclass(frozen=True)
class Mov:
    src: str
    dst: str


@dataclass(frozen=True)
class Add:
    a: str
    b: str
    dst: str


@dataclass(frozen=True)
class Sub:
    a: str
    b: str
    dst: str


@dataclass(frozen=True)
class Inc:
    dst: str


Instr = Union[Out, Set, Rst, Tmr, Mov, Add, Sub, Inc]


@dataclass(frozen=True)
class Rung:
    cond: Cond
    outputs: tuple = field(default_factory=tuple)
    comment: str = ""


# ---- helpers --------------------------------------------------------------
def all_(*items: Cond) -> All:
    return All(tuple(items))


def any_(*items: Cond) -> Any:
    return Any(tuple(items))


def rung(cond: Cond, *outs: Instr, comment: str = "") -> Rung:
    return Rung(cond, tuple(outs), comment)


ALWAYS = NO("M1000")
