from sim.ladder.ast import NC, NO, Cmp, Inc, Mov, Out, Rise, Set, Tmr, all_, any_, rung
from sim.ladder.export_st import to_st
from sim.program.build import build_program
from sim.program.names import st_name


def body(program):
    text = to_st(program, st_name)
    start = text.index("(* rung 1")
    return [line.strip() for line in text[start:].splitlines() if line.strip() and not line.strip().startswith("(*")]


def test_st_single_out_is_assignment():
    lines = body([rung(all_(NO("M10"), NC("M4")), Out("Y0"))])
    assert lines[0] == "Contactor := CmdPump AND NOT HardStop;"


def test_st_parallel_in_series_gets_parens():
    lines = body([rung(all_(NO("X1"), any_(NO("X2"), NC("X3"))), Out("Y0"))])
    assert lines[0] == "Contactor := SelAuto AND (SelManual OR NOT Mains);"


def test_st_conditional_group():
    lines = body([rung(NO("X7"), Set("M21"), Mov("K0", "D110"), Inc("D111"))])
    assert lines[:5] == ["IF Reset THEN", "Unack := TRUE;", "FaultCode := 0;",
                         "DryRetries := DryRetries + 1;", "END_IF;"]


def test_st_mixed_outputs_keep_order():
    lines = body([rung(NO("X3"), Out("M5"), Set("M21"), Tmr("T0", "D507"))])
    assert lines[:6] == [
        "Pwr := Mains;",
        "MainsStable := Pwr;",
        "IF Pwr THEN", "Unack := TRUE;", "END_IF;",
        "tmMains(IN := Pwr, PT := DINT_TO_TIME(INT_TO_DINT(ParMainsStable) * 100));",
    ]


def test_st_timer_call_and_contact():
    lines = body([rung(NO("X3"), Tmr("T0", "D507")), rung(NO("T0"), Out("M5")),
                  rung(NC("T1"), Tmr("T1", "K40"))])
    assert lines[0] == "tmMains(IN := Mains, PT := DINT_TO_TIME(INT_TO_DINT(ParMainsStable) * 100));"
    assert lines[1] == "MainsStable := tmMains.Q;"
    assert lines[2] == "tmBlink(IN := NOT tmBlink.Q, PT := T#4000ms);"


def test_st_edge_primed_on_first_scan():
    lines = body([rung(all_(Rise("X7"), NO("X1")), Out("M20"))])
    assert lines[:5] == ["IF FirstScan THEN", "rt1_0(CLK := Reset);", "END_IF;",
                         "rt1_0(CLK := Reset);", "ResetPulse := rt1_0.Q AND SelAuto;"]


def test_st_compare_timer_value_and_constants():
    lines = body([rung(Cmp("<", "T1", "K20"), Out("M25")), rung(Cmp(">=", "D120", "D513"), Out("M100"))])
    assert lines[0] == "Light := (TIME_TO_DINT(tmBlink.ET) / 100 < 20);"
    assert lines[1] == "ReqIrr := (RefillMinIrr >= ParRefillDelayIrr);"


def test_st_whole_program():
    from sim.program.names import program_st
    text = program_st(build_program())
    assert text.isascii()
    assert text.count("(* rung ") == len(build_program())
    assert "PROGRAM TankFillController" in text and text.rstrip().endswith("END_PROGRAM")
    assert "VAR RETAIN" in text and "ParFloatDebounce : INT; (* D500" in text
    assert "FirstScan : BOOL := TRUE;" in text
    assert text.rstrip().splitlines()[-2].strip() == "FirstScan := FALSE;"
