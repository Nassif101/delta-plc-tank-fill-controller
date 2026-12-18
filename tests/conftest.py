"""Set SIM_PLC=st-iec to run the scenario tests with the generated Structured Text as the PLC."""
import os


def pytest_report_header(config):
    if os.environ.get("SIM_PLC") == "st-iec":
        return "plc: st-iec (generated Structured Text, IEC TON timers)"


def pytest_configure(config):
    if os.environ.get("SIM_PLC") == "st-iec":
        import sim.rig
        from sim.program.names import program_st
        from tests.st_runner import StPlc
        sim.rig.Plc = lambda program, retentive: StPlc(program_st(program), iec_timers=True)
