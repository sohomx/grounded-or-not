"""Grounded or not: per-claim support checker.

    from grounded import check
    verdicts = check(reference_text, answer_text)
"""
from .checker import check
from .verdicts import IN_BETWEEN, NOT_SUPPORTED, SUPPORTED, ClaimVerdict

__all__ = ["check", "ClaimVerdict", "SUPPORTED", "NOT_SUPPORTED", "IN_BETWEEN"]
