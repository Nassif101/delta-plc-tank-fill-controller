from pathlib import Path

from sim.export import render_all

ROOT = Path(__file__).resolve().parent.parent


def test_generated_files_match():
    stale = []
    for rel, text in render_all().items():
        path = ROOT / rel
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(rel)
    assert stale == [], f"generated files out of date: {stale} — run python -m sim.export"


def test_generated_set():
    assert set(render_all()) == {"plc/program.il", "plc/ladder.md", "docs/io-map.md", "docs/register-map.md"}


def test_il_has_one_comment_per_rung():
    from sim.program.build import build_program
    il = render_all()["plc/program.il"]
    assert sum(1 for line in il.splitlines() if line.startswith("; rung ")) == len(build_program())


def test_il_is_plain_ascii():
    il = render_all()["plc/program.il"]
    bad = sorted({c for c in il if ord(c) > 127})
    assert bad == []
