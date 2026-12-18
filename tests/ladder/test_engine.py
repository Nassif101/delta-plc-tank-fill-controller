import itertools

import pytest

from sim.ladder.ast import (
    ALWAYS, NC, NO, Add, Cmp, Fall, Inc, Mov, Out, Rise, Rst, Set, Sub, Tmr,
    all_, any_, rung,
)
from sim.ladder.engine import Plc


def make(*rungs, retentive=lambda a: False):
    return Plc(list(rungs), retentive=retentive)


def test_out_follows_condition():
    plc = make(rung(NO("X0"), Out("Y0")))
    plc.set_input("X0", True)
    plc.scan()
    assert plc.bit("Y0") is True
    plc.set_input("X0", False)
    plc.scan()
    assert plc.bit("Y0") is False


def test_series_parallel():
    plc = make(rung(all_(NO("X0"), any_(NO("X1"), NC("X2"))), Out("Y0")))
    for x0, x1, x2 in itertools.product([False, True], repeat=3):
        plc.set_input("X0", x0)
        plc.set_input("X1", x1)
        plc.set_input("X2", x2)
        plc.scan()
        assert plc.bit("Y0") == (x0 and (x1 or not x2)), (x0, x1, x2)


def test_set_rst_latch():
    plc = make(rung(NO("X0"), Set("M1")), rung(NO("X1"), Rst("M1")))
    plc.set_input("X0", True)
    plc.scan()
    plc.set_input("X0", False)
    plc.scan()
    assert plc.bit("M1") is True
    plc.set_input("X1", True)
    plc.scan()
    assert plc.bit("M1") is False


def test_rise_fires_one_scan_and_not_on_first_scan():
    plc = make(rung(Rise("X0"), Out("Y0")))
    plc.set_input("X0", True)
    plc.scan()
    assert plc.bit("Y0") is False  # already on at first scan: no pulse
    plc.set_input("X0", False)
    plc.scan()
    plc.set_input("X0", True)
    seen = []
    for _ in range(3):
        plc.scan()
        seen.append(plc.bit("Y0"))
    assert seen == [True, False, False]


def test_fall_fires_one_scan():
    plc = make(rung(Fall("X0"), Out("Y0")))
    plc.set_input("X0", True)
    plc.scan()
    plc.set_input("X0", False)
    seen = []
    for _ in range(3):
        plc.scan()
        seen.append(plc.bit("Y0"))
    assert seen == [True, False, False]


def test_timer():
    plc = make(rung(NO("X0"), Tmr("T0", "K30")))
    plc.set_input("X0", True)
    for _ in range(29):
        plc.scan()
    assert plc.bit("T0") is False
    plc.scan()
    assert plc.bit("T0") is True
    assert plc.word("T0") == 30
    plc.set_input("X0", False)
    plc.scan()
    assert plc.word("T0") == 0
    assert plc.bit("T0") is False


def test_timer_saturates():
    plc = make(rung(NO("X0"), Tmr("T0", "K5")))
    plc.set_input("X0", True)
    plc._words["T0"] = 32766
    plc.scan()
    plc.scan()
    assert plc.word("T0") == 32767


def test_timer_preset_from_D():
    plc = make(rung(NO("X0"), Tmr("T0", "D500")))
    plc.write_word("D500", 5)
    plc.set_input("X0", True)
    for _ in range(5):
        plc.scan()
    assert plc.bit("T0") is True
    plc.write_word("D500", 50)
    plc.scan()
    assert plc.bit("T0") is False


@pytest.mark.parametrize("op,a,b,expected", [
    ("=", 2, 2, True), ("=", 2, 3, False),
    ("<>", 2, 3, True), ("<>", 2, 2, False),
    (">", 3, 2, True), (">", 2, 2, False),
    ("<", 1, 2, True), ("<", 2, 2, False),
    (">=", 2, 2, True), (">=", 1, 2, False),
    ("<=", 2, 2, True), ("<=", 3, 2, False),
])
def test_compare_contacts(op, a, b, expected):
    plc = make(rung(Cmp(op, "D1", "D2"), Out("Y0")),
               rung(Cmp(op, "D1", f"K{b}"), Out("Y1")))
    plc.write_word("D1", a)
    plc.write_word("D2", b)
    plc.scan()
    assert plc.bit("Y0") is expected
    assert plc.bit("Y1") is expected


def test_compare_timer_value():
    plc = make(rung(ALWAYS, Tmr("T1", "K100")), rung(Cmp("<", "T1", "K3"), Out("Y0")))
    plc.scan()
    plc.scan()
    assert plc.bit("Y0") is True
    plc.scan()
    assert plc.bit("Y0") is False


def test_math():
    plc = make(
        rung(NO("X0"), Mov("K7", "D1")),
        rung(NO("X1"), Add("D1", "K3", "D2"), Sub("D1", "K10", "D3"), Inc("D4")),
    )
    plc.set_input("X0", True)
    plc.set_input("X1", True)
    plc.scan()
    plc.scan()
    assert plc.word("D1") == 7
    assert plc.word("D2") == 10
    assert plc.word("D3") == -3
    assert plc.word("D4") == 2


def test_math_wraps_16bit():
    plc = make(rung(ALWAYS, Inc("D1")))
    plc.write_word("D1", 32767)
    plc.scan()
    assert plc.word("D1") == -32768


def test_specials():
    plc = make()
    m1002, m1013, m1014 = [], [], []
    for _ in range(1200):
        plc.scan()
        assert plc.bit("M1000") is True
        m1002.append(plc.bit("M1002"))
        m1013.append(plc.bit("M1013"))
        m1014.append(plc.bit("M1014"))
    assert m1002[0] is True and not any(m1002[1:])
    assert m1013[:10] == [True] * 5 + [False] * 5
    assert m1013[10:20] == m1013[:10]
    assert m1014[:600] == [True] * 300 + [False] * 300
    rises = [i for i in range(1, 1200) if m1014[i] and not m1014[i - 1]]
    assert rises == [600]
    plc.power_cycle()
    plc.scan()
    assert plc.bit("M1002") is True


def test_power_cycle_retentive():
    plc = make(rung(ALWAYS, Out("Y0"), Set("M5"), Tmr("T0", "K100")),
               retentive=lambda a: a.startswith("D5"))
    plc.write_word("D500", 42)
    plc.write_word("D100", 7)
    plc.scan()
    plc.power_cycle()
    assert plc.word("D500") == 42
    assert plc.word("D100") == 0
    assert plc.bit("M5") is False
    assert plc.bit("Y0") is False
    assert plc.word("T0") == 0


def test_rungs_run_in_order():
    plc = make(
        rung(NO("M1"), Out("Y0")),      # earlier rung reads M1
        rung(NO("X0"), Out("M1")),      # writes M1
        rung(NO("M1"), Out("Y1")),      # later rung reads M1
    )
    plc.set_input("X0", True)
    plc.scan()
    assert plc.bit("Y1") is True
    assert plc.bit("Y0") is False
    plc.scan()
    assert plc.bit("Y0") is True


def test_scans_counter():
    plc = make()
    plc.scan()
    plc.scan()
    assert plc.scans == 2
