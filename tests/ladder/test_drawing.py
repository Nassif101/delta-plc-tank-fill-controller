import re

from sim.ladder.ast import NC, NO, Cmp, Mov, Out, Rise, Set, Tmr, all_, any_, rung
from sim.ladder.export_ladder import draw_rung
from sim.program.build import build_program
from sim.program.names import short_name
from sim.ladder.ast import All, Any

CONTACT = re.compile(r"-\|[ /PF]\|-|-\[(?:<>|>=|<=|=|<|>) ")
OUTPUT = re.compile(r"-\([ SR]\)-|-\[(?:TMR|MOV|ADD|SUB|INC) ")


def leaves(c):
    if isinstance(c, (All, Any)):
        return sum(leaves(x) for x in c.items)
    return 1


def check_shape(lines):
    assert len({len(line) for line in lines}) == 1
    for line in lines:
        assert line[0] == "|" and line[-1] == "|", line
        assert line.isascii()


def test_draw_series():
    lines = draw_rung(rung(all_(NO("X0"), NC("X1")), Out("Y0")), lambda a: "")
    check_shape(lines)
    text = "\n".join(lines)
    assert "-| |-" in text and "-|/|-" in text and "-( )-" in text
    assert "X0" in lines[0] and "X1" in lines[0] and "Y0" in lines[0]


def test_draw_parallel_branch():
    lines = draw_rung(rung(all_(NO("X0"), any_(NO("X1"), Rise("X7"))), Out("Y0")), lambda a: "")
    check_shape(lines)
    wire_rows = [i for i, line in enumerate(lines) if "-| |-" in line or "-|P|-" in line]
    assert len(wire_rows) == 2
    top, bottom = wire_rows[0], [i for i, l in enumerate(lines) if "-|P|-" in l][0]
    assert lines[top].count("+") == 2 and lines[bottom].count("+") == 2
    for row in range(top + 1, bottom):
        assert lines[row].count("|") >= 4  # two rails + two branch connectors


def test_draw_multi_output():
    lines = draw_rung(rung(NO("X0"), Tmr("T0", "D507"), Set("M1"), Mov("K0", "D100")), lambda a: "")
    check_shape(lines)
    text = "\n".join(lines)
    assert "[TMR T0 D507]" in text and "-(S)-" in text and "[MOV K0 D100]" in text
    assert sum(1 for line in lines if "+" in line) == 3


def test_draw_names_under_elements():
    lines = draw_rung(rung(NO("X0"), Out("Y0")), short_name)
    assert "ESTOP" in lines[2] and "CONTACTOR" in lines[2]


def test_every_program_rung_well_formed():
    for n, r in enumerate(build_program(), start=1):
        lines = draw_rung(r, short_name)
        check_shape(lines)
        text = "\n".join(lines)
        assert len(CONTACT.findall(text)) == leaves(r.cond), n
        assert len(OUTPUT.findall(text)) == len(r.outputs), n


def test_stacked_outputs_reach_right_rail():
    lines = draw_rung(rung(NO("X0"), Tmr("T0", "D507"), Set("M1"), Mov("K0", "D100")), lambda a: "")
    out_rows = [line for line in lines if OUTPUT.search(line)]
    assert len(out_rows) == 3
    for line in out_rows:
        assert line.endswith("-|"), line
