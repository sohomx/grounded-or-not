"""The checker: reference + answer -> per-claim verdicts.

Mechanism, in order, per claim:

1. Evidence first. The reference is split into sentences; each claim is
   matched against the single reference sentence that covers the most of
   the claim's content words. That sentence is the evidence quote, so a
   human reviewer can check the verdict without trusting the score.
2. Deterministic judging on that pair. No model call: the verdict comes
   from content-word coverage, a number check, and a negation check.
   That makes every verdict reproducible and every failure inspectable,
   at the cost of paraphrase sensitivity (see README, "Limits").
3. Three verdicts:
   - supported:     high coverage, every number in the claim appears in
                    the reference, negation agrees.
   - in_between:    the evidence covers part of the claim, or covers it
                    with a detail changed (a number that is not in the
                    reference). Part stated, part added.
   - not_supported: no reference sentence covers enough of the claim, or
                    the best evidence says the opposite (negation flip).

Coverage is computed on stemmed content words (stopwords removed), so
"ships"/"shipping" and word order do not matter, but a synonym the
reference never uses ("cost" vs "price") counts as uncovered. That bias
is intentional: when unsure, this checker downgrades rather than
certifies.
"""
import re

from .claims import split_claims
from .verdicts import IN_BETWEEN, NOT_SUPPORTED, SUPPORTED, ClaimVerdict

_STOPWORDS = frozenset("""
a an the and or but if then else when while of at by for with about into
through after over between out against during without before under around
among is are was were be been being have has had do does did will would
shall should can could may might must to from in on as it its this that
these those i you he she we they them his her their our your my me him us
than so such no not nor only own same too very just also per
""".split())

_NEGATIONS = frozenset(
    "no not never none neither nor cannot can't couldn't doesn't don't "
    "isn't aren't wasn't weren't won't wouldn't without".split()
)

_WORD = re.compile(r"[a-z0-9]+(?:[.'-][a-z0-9]+)*")
_NUMBER = re.compile(r"\d+(?:[.,]\d+)?%?")

# Coverage thresholds, stated here rather than buried so a reviewer can
# argue with the actual numbers.
_SUPPORTED_COVERAGE = 0.75
_PARTIAL_COVERAGE = 0.40


def check(reference: str, answer: str) -> list[ClaimVerdict]:
    evidence_sentences = split_claims(reference)
    reference_numbers = set()
    for sentence in evidence_sentences:
        reference_numbers.update(_NUMBER.findall(sentence))
    return [
        _judge(claim, evidence_sentences, reference_numbers)
        for claim in split_claims(answer)
    ]


def _judge(claim, evidence_sentences, reference_numbers):
    claim_words = _content_words(claim)
    if not claim_words:
        return ClaimVerdict(claim, NOT_SUPPORTED, "",
                            "The claim carries no checkable content words.")
    if not evidence_sentences:
        return ClaimVerdict(claim, NOT_SUPPORTED, "",
                            "The reference is empty, so nothing supports this claim.")

    best_sentence, best_covered = "", set()
    for sentence in evidence_sentences:
        covered = claim_words & _content_words(sentence)
        if len(covered) > len(best_covered):
            best_sentence, best_covered = sentence, covered

    coverage = len(best_covered) / len(claim_words)
    changed_numbers = set(_NUMBER.findall(claim)) - reference_numbers

    if coverage < _PARTIAL_COVERAGE:
        return ClaimVerdict(
            claim, NOT_SUPPORTED, "",
            "No passage in the reference covers this claim "
            f"(best match covers {coverage:.0%} of its content words).",
        )
    if _negated(claim) != _negated(best_sentence) and coverage >= _SUPPORTED_COVERAGE:
        return ClaimVerdict(
            claim, NOT_SUPPORTED, best_sentence,
            "The closest passage in the reference says the opposite.",
        )
    if changed_numbers:
        return ClaimVerdict(
            claim, IN_BETWEEN, best_sentence,
            "The reference covers the claim but not its number(s) "
            f"{', '.join(sorted(changed_numbers))}, which appear nowhere in it.",
        )
    if coverage >= _SUPPORTED_COVERAGE:
        return ClaimVerdict(
            claim, SUPPORTED, best_sentence,
            f"The reference states this ({coverage:.0%} of the claim's "
            "content words appear in the quoted passage).",
        )
    return ClaimVerdict(
        claim, IN_BETWEEN, best_sentence,
        f"The reference covers part of this claim ({coverage:.0%} of its "
        "content words); the rest is added.",
    )


def _content_words(text):
    return {_stem(w) for w in _WORD.findall(text.lower()) if w not in _STOPWORDS}


def _stem(word):
    """Crude suffix stripping: enough for ships/shipping, not a stemmer."""
    for suffix in ("ing", "edly", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def _negated(text):
    return any(w in _NEGATIONS for w in _WORD.findall(text.lower()))
