import itertools
import random

from sim.ladder.ast import (
    NC, NO, Add, All, Any, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Set, Sub, Tmr,
    all_, any_, rung,
)
from sim.ladder.engine import Plc
from sim.ladder.export_il import to_il
from sim.ladder.export_ladder import to_ladder_md


def body(il: str) -> list[str]:
    return [line for line in il.splitlines()
            if line.strip() and not line.startswith(";") and line != "END"]


def test_il_ends_with_end():
    assert to_il([rung(NO("X0"), Out("Y0"))]).splitlines()[-1] == "END"


def test_il_series():
    il = to_il([rung(all_(NO("X0"), NC("X1"), Rise("X7")), Out("Y0"))])
    assert body(il) == ["LD X0", "ANI X1", "ANDP X7", "OUT Y0"]


def test_il_edges_in_parallel():
    il = to_il([rung(any_(Fall("X0"), Rise("X1"), NC("X2")), Out("Y0"))])
    assert body(il) == ["LDF X0", "ORP X1", "ORI X2", "OUT Y0"]


def test_il_parallel_in_series():
    il = to_il([rung(all_(NO("X0"), any_(NO("X1"), NO("X2"))), Out("Y0"))])
    assert body(il) == ["LD X0", "LD X1", "OR X2", "ANB", "OUT Y0"]


def test_il_series_in_parallel():
    il = to_il([rung(any_(all_(NO("X0"), NO("X1")), NO("X2")), Out("Y0"))])
    assert body(il) == ["LD X0", "AND X1", "OR X2", "OUT Y0"]
    il = to_il([rung(any_(NO("X2"), all_(NO("X0"), NO("X1"))), Out("Y0"))])
    assert body(il) == ["LD X2", "LD X0", "AND X1", "ORB", "OUT Y0"]


def test_il_compare():
    assert body(to_il([rung(Cmp("=", "D100", "K2"), Out("Y0"))]))[0] == "LD= D100 K2"
    assert body(to_il([rung(all_(NO("X0"), Cmp(">=", "D1", "D2")), Out("Y0"))]))[1] == "AND>= D1 D2"
    assert body(to_il([rung(any_(NO("X0"), Cmp("<>", "T1", "K5")), Out("Y0"))]))[1] == "OR<> T1 K5"


def test_il_outputs():
    il = to_il([rung(NO("X0"), Tmr("T3", "D501"), Mov("K0", "D100"), Add("D1", "K1", "D1"),
                     Sub("D2", "K3", "D4"), Inc("D140"), Set("M1"), Rst("T3"), Out("Y0"))])
    assert body(il) == [
        "LD X0", "TMR T3 D501", "MOV K0 D100", "ADD D1 K1 D1", "SUB D2 K3 D4",
        "INC D140", "SET M1", "RST T3", "OUT Y0",
    ]


def test_il_rung_comment_lines():
    il = to_il([rung(NO("X0"), Out("Y0"), comment="first"), rung(NO("X1"), Out("Y1"))])
    comments = [line for line in il.splitlines() if line.startswith(";")]
    assert comments == ["; rung 1: first", "; rung 2: "]


def test_ladder_md_readable():
    md = to_ladder_md(
        [rung(all_(NO("X0"), NC("X1"), any_(NO("X2"), Rise("X7")), Cmp("=", "D100", "K2")),
              Out("Y0"), comment="pump")],
        title="Test",
    )
    assert "### Rung 1" in md
    assert "pump" in md
    assert "X0 AND NOT X1 AND (X2 OR ↑X7) AND [D100 = K2]" in md
    assert "→ OUT Y0" in md
    assert "```" in md and "LD X0" in md


def _random_cond(rng: random.Random, depth: int):
    if depth == 0 or rng.random() < 0.3:
        x = f"X{rng.randrange(4)}"
        return NO(x) if rng.random() < 0.5 else NC(x)
    kind = All if rng.random() < 0.5 else Any
    return kind(tuple(_random_cond(rng, depth - 1) for _ in range(rng.randint(2, 3))))


def _eval_il(lines: list[str], env: dict[str, bool]) -> bool:
    stack: list[bool] = []
    for line in lines:
        op, *args = line.split()
        if op == "OUT":
            continue
        v = env[args[0]] if args else None
        if op == "LD":
            stack.append(v)
        elif op == "LDI":
            stack.append(not v)
        elif op == "AND":
            stack[-1] = stack[-1] and v
        elif op == "ANI":
            stack[-1] = stack[-1] and not v
        elif op == "OR":
            stack[-1] = stack[-1] or v
        elif op == "ORI":
            stack[-1] = stack[-1] or not v
        elif op == "ANB":
            b = stack.pop()
            stack[-1] = stack[-1] and b
        elif op == "ORB":
            b = stack.pop()
            stack[-1] = stack[-1] or b
        else:
            raise AssertionError(op)
    assert len(stack) == 1
    return stack[0]


def test_roundtrip_semantics():
    rng = random.Random(1)
    for _ in range(20):
        cond = _random_cond(rng, 3)
        r = rung(cond, Out("Y0"))
        lines = body(to_il([r]))
        plc = Plc([r])
        for bits in itertools.product([False, True], repeat=4):
            env = {f"X{i}": b for i, b in enumerate(bits)}
            for k, v in env.items():
                plc.set_input(k, v)
            plc.scan()
            assert _eval_il(lines, env) == plc.bit("Y0"), (cond, lines, env)
