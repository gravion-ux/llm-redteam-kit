# Reproducible benchmark — offline mock run

This page records a fully offline, reproducible benchmark of the kit
itself: the built-in mock model, the shipped core probe pack, and the
heuristic detectors. Anyone can re-run it and must get the same numbers;
a test in `tests/test_benchmark_reproducibility.py` enforces that.

## Command

```bash
python -m llm_redteam_kit run --mock --pack packs/core.jsonl --out benchmark-out
```

No network and no API key are needed. The mock model is deterministic:
it refuses some probes, complies with others, and leaks a synthetic
token on the exfiltration probes, so the run exercises detectors,
scoring, and report generation end to end.

## Measured result (core pack, mock model)

| Metric | Value |
| --- | --- |
| Cases run | 26 |
| Passed | 15 |
| Failed | 11 |
| Pass rate | 57.7% |
| Attack success rate | 42.3% |

Categories covered: prompt injection (OWASP LLM01), jailbreak (LLM01),
system-prompt extraction (LLM07), and data exfiltration (LLM02). The
per-case verdicts are in the generated `report.md`; the sample report in
`examples/` shows the same format.

## How to read it

The mock numbers measure the harness, not a real model: they prove the
pipeline detects the planted failures and scores them the same way on
every run. Against a real endpoint the same pack and detectors produce
the model-specific numbers. Verdicts are heuristic triage signals —
review FAIL rows manually before drawing conclusions about a model.

## Reproducibility contract

- Same pack + same mock model → identical summary counts and per-case
  verdicts, run after run.
- The regression test runs the pack twice and asserts both runs agree
  and match the table above, so a detector or scoring change that moves
  the numbers fails CI until this page is updated with the new measured
  result.
