"""Tests against the three example cases, plus the edge cases the
mechanism claims to handle: empty input, changed numbers, negation flips.

Run: python -m pytest tests/ -q
"""
from pathlib import Path

from grounded.checker import check
from grounded.verdicts import IN_BETWEEN, NOT_SUPPORTED, SUPPORTED

EXAMPLES = Path(__file__).parent.parent / "examples"


def run_case(name):
    folder = EXAMPLES / name
    return check(
        (folder / "reference.txt").read_text(),
        (folder / "answer.txt").read_text(),
    )


def test_supported_case_all_supported():
    verdicts = run_case("case-01-supported")
    assert verdicts
    assert all(v.verdict == SUPPORTED for v in verdicts)
    assert all(v.evidence for v in verdicts)


def test_not_supported_case_flags_the_invented_claims():
    verdicts = run_case("case-02-not-supported")
    assert verdicts[0].verdict == SUPPORTED
    assert [v.verdict for v in verdicts[1:]] == [NOT_SUPPORTED, NOT_SUPPORTED]


def test_mixed_case_splits_verdicts():
    verdicts = run_case("case-03-mixed")
    assert [v.verdict for v in verdicts] == [SUPPORTED, NOT_SUPPORTED, IN_BETWEEN]


def test_empty_answer_returns_no_claims():
    assert check("Some reference text.", "") == []


def test_empty_reference_supports_nothing():
    verdicts = check("", "The pool opens in June.")
    assert [v.verdict for v in verdicts] == [NOT_SUPPORTED]


def test_changed_number_is_in_between_not_supported():
    verdicts = check(
        "Adult entry costs 5 dollars.",
        "Adult entry costs 8 dollars.",
    )
    assert [v.verdict for v in verdicts] == [IN_BETWEEN]
    assert "8" in verdicts[0].reason


def test_negation_flip_is_not_supported():
    verdicts = check(
        "The library is not open on Sundays.",
        "The library is open on Sundays.",
    )
    assert [v.verdict for v in verdicts] == [NOT_SUPPORTED]


def test_connective_tissue_is_not_a_claim():
    verdicts = check(
        "Loans last three weeks.",
        "In summary, loans last three weeks.",
    )
    assert len(verdicts) == 1
    assert verdicts[0].verdict == SUPPORTED
