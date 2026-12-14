"""The three verdict labels and the result type.

Kept dependency-free on purpose: the whole checker should be readable
in one sitting.
"""
from dataclasses import dataclass

SUPPORTED = "supported"
NOT_SUPPORTED = "not_supported"
IN_BETWEEN = "in_between"

VERDICTS = (SUPPORTED, NOT_SUPPORTED, IN_BETWEEN)


@dataclass
class ClaimVerdict:
    claim: str          # one checkable assertion from the answer
    verdict: str        # one of VERDICTS
    evidence: str       # the reference quote behind the verdict, or "" if none
    reason: str         # one plain sentence: why this verdict
