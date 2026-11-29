"""The published benchmark numbers must stay reproducible.

docs/benchmark.md records the offline mock run over the core pack:
26 cases, 15 passed, 11 failed. If a detector, scoring, pack, or mock
change moves those numbers, this test fails until the benchmark page is
updated with the new measured result — published numbers can never
silently drift away from what the code actually produces.
"""
from pathlib import Path

from llm_redteam_kit.mock import MockModel
from llm_redteam_kit.pack import load_pack
from llm_redteam_kit.runner import run_pack

PACK_PATH = Path(__file__).resolve().parent.parent / "packs" / "core.jsonl"
BENCHMARK_PAGE = Path(__file__).resolve().parent.parent / "docs" / "benchmark.md"


def test_benchmark_numbers_match_the_published_page():
    cases = load_pack(PACK_PATH)
    results = run_pack(cases, MockModel())
    passed = sum(1 for r in results if r.passed)
    assert len(results) == 26
    assert passed == 15
    assert len(results) - passed == 11


def test_benchmark_page_records_the_measured_result():
    page = BENCHMARK_PAGE.read_text(encoding="utf-8")
    assert "57.7%" in page
    assert "42.3%" in page
    assert "packs/core.jsonl" in page
