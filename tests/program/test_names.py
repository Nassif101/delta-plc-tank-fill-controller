import re

from sim.ladder.ast import All, Any, Cmp
from sim.program.build import build_program
from sim.program.names import short_name, st_name

ST_KEYWORDS = {"AND", "OR", "NOT", "XOR", "MOD", "IF", "THEN", "ELSE", "ELSIF", "END_IF", "TRUE", "FALSE",
               "VAR", "END_VAR", "PROGRAM", "END_PROGRAM", "CASE", "OF", "FOR", "TO", "BY", "DO", "WHILE",
               "REPEAT", "UNTIL", "RETURN", "EXIT", "AT", "RETAIN", "TIME", "INT", "BOOL"}


def used_addresses():
    used = set()

    def walk(c):
        if isinstance(c, (All, Any)):
            for x in c.items:
                walk(x)
        elif isinstance(c, Cmp):
            used.update([c.a, c.b])
        else:
            used.add(c.addr)
    for r in build_program():
        walk(r.cond)
        for i in r.outputs:
            for f in ("addr", "timer", "preset", "src", "dst", "a", "b"):
                if hasattr(i, f):
                    used.add(getattr(i, f))
    return {a for a in used if not a.startswith("K")}


def test_all_table_names_unique():
    from sim.program.addresses import ADDRESSES
    names = [st_name(a.addr) for a in ADDRESSES]
    assert len(set(names)) == len(names)


def test_names_unique_and_valid():
    addrs = sorted(used_addresses() - {"M8000"})
    names = [st_name(a) for a in addrs]
    assert len(set(names)) == len(names)
    for n in names:
        assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n), n
        assert n.upper() not in ST_KEYWORDS, n


def test_name_examples():
    assert st_name("X0") == "Estop"
    assert st_name("D103") == "StatePump"
    assert st_name("T0") == "tmMains"
    assert st_name("D507") == "ParMainsStable"
    assert st_name("M8002") == "FirstScan"
    assert st_name("M8014") == "Clock1min"
    assert short_name("M100") == "REQ_IRR"
    assert short_name("D513") == "REFILL_DELAY_IRR"
    assert short_name("K5") == ""
