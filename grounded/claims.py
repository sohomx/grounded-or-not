"""Claim splitting: answer text -> list of checkable claims.

Rule: one claim per sentence, and one per list item. That is a deliberate
simplification, not a claim that sentences and claims are the same thing:
a sentence carrying two assertions ("X costs 10 and ships in June") is
judged as one claim, so if half of it is invented the verdict lands on
in_between rather than splitting the difference. The README says this
out loud instead of hiding it.

Connective tissue ("In summary,", "Overall,") is stripped from the front
of a sentence rather than treated as a claim of its own.
"""
import re

_CONNECTIVES = (
    "in summary", "in short", "overall", "in conclusion", "to summarise",
    "to summarize", "in other words", "that said", "as a result",
)
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'\u201c])")
_LIST_ITEM = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+")


def split_claims(answer: str) -> list[str]:
    claims = []
    for line in answer.splitlines():
        line = line.strip()
        if not line:
            continue
        line = _LIST_ITEM.sub("", line)
        for sentence in _SENTENCE.split(line):
            claim = _clean(sentence)
            if claim:
                claims.append(claim)
    return claims


def _clean(sentence: str) -> str:
    text = sentence.strip().strip("\"'\u201c\u201d")
    lowered = text.lower()
    for connective in _CONNECTIVES:
        if lowered.startswith(connective):
            rest = text[len(connective):].lstrip(" ,:")
            if rest:
                text = rest[0].upper() + rest[1:]
            break
    if not re.search(r"[A-Za-z0-9]", text):
        return ""
    return text
