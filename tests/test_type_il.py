"""tools/wplsoft/type-il.ps1 against a fake WPLSoft. Needs PowerShell (PATH, or PWSH=<path>)."""
import json
import os
import shutil
import subprocess
import sys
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


@pytest.mark.parametrize("case", ["good", "inline", "unselected"])
def test_types_the_whole_program_in_order(case):
    """Box as its own window, as a field in the main window, and with the old text not selected."""
    r = fake(case)
    assert (r["Error"], r["Done"], r["Checked"], r["Seen"]) == ("", len(EXPECTED), True, True)
    assert r["Rows"] == EXPECTED


@pytest.mark.parametrize("case, seen", [("unreadable", True), ("hidden", False)])
def test_types_without_checks_but_says_so(case, seen):
    r = fake(case)
    assert r["Rows"] == EXPECTED and r["Checked"] is False and r["Seen"] is seen


@pytest.mark.parametrize("case, words", [
    ("typo", "instead of"),
    ("refused", "did not accept"),
    ("switch", "instead of|Stopped before"),
    ("esc", "Stopped before"),
    ("nobox", "did not open"),
])
def test_stops_at_the_third_instruction(case, words):
    r = fake(case)
    assert any(w in r["Error"] for w in words.split("|")), r
    assert r["Done"] == 2 and r["Rows"] == EXPECTED[:2]
    assert r["Keys"] <= 2 * 3 + 3       # nothing is sent after the problem


@pytest.mark.parametrize("case", ["click", "click-missed"])
def test_quick_click_is_seen_although_wplsoft_comes_to_the_front_later(case):
    assert fake(case)["Found"] is True


def test_hint_when_no_click_arrives():
    r = fake("click-none")
    assert r["Found"] is False and any("administrator" in t for t in r["Said"])


@pytest.mark.skipif(sys.maxsize < 2**32, reason="64-bit only")
def test_windows_code_compiles_with_the_right_key_structure():
    code = (f"$s = Get-Content -Raw '{SCRIPT}'; $m = [regex]::Match($s, "
            "'(?s)-TypeDefinition @.\\r?\\n(.*?)\\r?\\n.@'); "
            "Add-Type -TypeDefinition $m.Groups[1].Value; [WplWin]::InputSize()")
    p = subprocess.run([PWSH, "-NoProfile", "-Command", code], capture_output=True, text=True, timeout=120)
    assert p.stdout.strip() == "40", p.stdout + p.stderr       # what SendInput expects on 64-bit
