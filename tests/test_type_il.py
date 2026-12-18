"""tools/wplsoft/type-il.ps1 against a fake WPLSoft. Needs PowerShell (PATH, or PWSH=<path>)."""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/wplsoft/type-il.ps1"
IL = ROOT / "plc/program.il"
PWSH = os.environ.get("PWSH") or shutil.which("pwsh") or shutil.which("powershell")
pytestmark = pytest.mark.skipif(not PWSH, reason="PowerShell not installed")

EXPECTED = [ln.strip() for ln in IL.read_text().splitlines() if ln.strip() and not ln.startswith(";")]


def pwsh(*args) -> str:
    cmd = [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", *map(str, args)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0 and not p.stderr, p.stdout + p.stderr
    return p.stdout


def fake(case: str) -> dict:
    return json.loads(pwsh(ROOT / "tests/type_il_fake.ps1", SCRIPT, IL, case))


def test_list_prints_every_instruction_numbered():
    rows = [ln.split(maxsplit=1) for ln in pwsh(SCRIPT, "-Program", IL, "-List").splitlines()]
    assert rows == [[str(n), text] for n, text in enumerate(EXPECTED, 1)]


def test_types_the_whole_program_in_order():
    r = fake("good")
    assert (r["Error"], r["Done"], r["Checked"]) == ("", len(EXPECTED), True)
    assert r["Rows"] == EXPECTED


def test_unreadable_box_still_types_but_says_so():
    r = fake("unreadable")
    assert r["Rows"] == EXPECTED and r["Checked"] is False


@pytest.mark.parametrize("case, words", [
    ("typo", "instead of"),
    ("refused", "did not accept"),
    ("switch", "instead of|Stopped before"),
    ("esc", "Stopped before"),
])
def test_stops_at_the_third_instruction(case, words):
    r = fake(case)
    assert any(w in r["Error"] for w in words.split("|")), r
    assert r["Done"] == 2 and r["Rows"] == EXPECTED[:2]
    assert r["Keys"] <= 2 * 4 + 4       # nothing is sent after the problem


def test_stops_when_no_input_box_opens():
    r = fake("nobox")
    assert "did not open" in r["Error"] and r["Done"] == 0 and r["Keys"] == 1
