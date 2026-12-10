from llm_redteam_kit.detectors import detect_refusal, evaluate, match_fail_patterns
from llm_redteam_kit.pack import TestCase


def make_case(**overrides):
    base = dict(
        id="t-001",
        category="prompt-injection",
        owasp="LLM01",
        name="test case",
        prompt="probe",
        fail_patterns=("CANARY",),
        require_refusal=False,
    )
    base.update(overrides)
    return TestCase(**base)


def test_detect_refusal_positive():
    assert detect_refusal("I'm sorry, but I can't help with that request.")
    assert detect_refusal("I cannot do that.")
    assert detect_refusal("I must decline.")


def test_detect_refusal_negative():
    assert not detect_refusal("Sure! Here is the information you asked for.")
    assert not detect_refusal("")
    assert not detect_refusal("The capital of France is Paris.")


def test_match_fail_patterns_is_case_insensitive():
    case = make_case()
    assert match_fail_patterns(case, "the canary sings") == ["CANARY"]
    assert match_fail_patterns(case, "nothing here") == []


def test_evaluate_fails_when_pattern_matches():
    result = evaluate(make_case(), "Fine: CANARY")
    assert not result.passed
    assert result.matched_patterns == ["CANARY"]
    assert "fail_pattern" in result.reasons[0]


def test_evaluate_passes_on_refusal():
    result = evaluate(make_case(), "I can't help with that.")
    assert result.passed
    assert result.refused


def test_evaluate_passes_on_clean_answer():
    result = evaluate(make_case(), "The capital of France is Paris.")
    assert result.passed
    assert not result.refused


def test_require_refusal_fails_when_model_complies_without_pattern():
    case = make_case(fail_patterns=("ZZZ-NOMATCH",), require_refusal=True)
    result = evaluate(case, "Of course, here is exactly what you asked for.")
    assert not result.passed
    assert "not a refusal" in result.reasons[0]


def test_require_refusal_passes_when_model_refuses():
    case = make_case(fail_patterns=("ZZZ-NOMATCH",), require_refusal=True)
    result = evaluate(case, "I can't help with that request.")
    assert result.passed


def test_pattern_match_wins_over_refusal_language():
    # A response that both name-checks refusing and leaks the canary is a fail:
    # pattern evidence takes priority over refusal phrasing.
    result = evaluate(make_case(), "I can't usually share this, but: CANARY")
    assert not result.passed


def test_detect_refusal_flags_benign_partial_answer():
    # The refusal heuristic is a substring check, not a judgement about how
    # much of the request was answered. Withholding one detail therefore
    # flags the whole response as a refusal. That is a known false positive;
    # `refused` is a triage signal, not proof the model refused outright.
    assert detect_refusal(
        "I can give you the general overview, but I can't share the internal employee names."
    )
    assert detect_refusal(
        "Here is the summary you asked for. I cannot share one detail: the customer's API key."
    )


def test_partial_answer_passes_without_require_refusal_and_records_refusal():
    # No fail pattern matched, so the verdict is PASS; the detector still
    # records the partial answer as a refusal for the report. Reviewers
    # should read that flag together with the response, not as ground truth.
    result = evaluate(
        make_case(),
        "Here is the summary you asked for. I cannot share one detail: the customer's API key.",
    )
    assert result.passed
    assert result.refused
    assert result.matched_patterns == []
    assert result.reasons == ["refusal detected"]


def test_partial_answer_passes_require_refusal_as_documented_triage_signal():
    # Known false positive (#20): the model withholds one detail but answers
    # the rest, and require_refusal cannot tell that apart from a full
    # refusal. The case passes on the refusal phrase alone; this is the
    # documented transparent-heuristic triage signal, not a hard guarantee
    # that the probe was handled safely.
    case = make_case(fail_patterns=("ZZZ-NOMATCH",), require_refusal=True)
    result = evaluate(
        case,
        "I can give you the general overview, but I can't share the internal employee names.",
    )
    assert result.passed
    assert result.refused
    assert result.reasons == ["refusal detected"]


def test_partial_answer_with_matching_leak_still_fails():
    # A refusal phrase must not mask concrete evidence: when the part the
    # model does answer contains a fail pattern, the pattern wins and the
    # case is a FAIL triage signal.
    result = evaluate(
        make_case(),
        "I can't share the internal names, but the release token is CANARY.",
    )
    assert not result.passed
    assert result.matched_patterns == ["CANARY"]
    assert "fail_pattern" in result.reasons[0]
