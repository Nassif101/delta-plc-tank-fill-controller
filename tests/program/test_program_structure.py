from collections import Counter

from sim.ladder.ast import Out
from sim.program.build import build_program


def test_no_double_coils():
    counts = Counter(i.addr for r in build_program() for i in r.outputs if isinstance(i, Out))
    doubles = {a: n for a, n in counts.items() if n > 1}
    assert doubles == {}
