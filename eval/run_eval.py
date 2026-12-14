"""Run the checker against the labelled set in cases.json.

Usage:  python3 eval/run_eval.py

Prints one line per case (PASS/FAIL, expected vs got), then a summary:
overall accuracy, accuracy per expected verdict, and a confusion
breakdown (expected X, got Y). No dependencies beyond the package
itself.
"""
import json
import sys
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent))  # repo root, so `grounded` imports

from grounded.checker import check  # noqa: E402
from grounded.verdicts import VERDICTS  # noqa: E402


def main():
    data = json.loads((_HERE / "cases.json").read_text())
    cases = data["cases"]

    confusion = Counter()
    per_verdict_total = Counter()
    per_verdict_correct = Counter()
    failures = []
    correct = 0

    for case in cases:
        results = check(case["reference"], case["claim"])
        if len(results) == 1:
            got = results[0].verdict
        else:  # the claim split unexpectedly; record it, count as wrong
            got = f"<{len(results)} verdicts>"
        expected = case["expected"]
        ok = got == expected
        correct += ok
        per_verdict_total[expected] += 1
        per_verdict_correct[expected] += ok
        confusion[(expected, got)] += 1
        status = "PASS" if ok else "FAIL"
        print(f"{status} {case['id']} [{case['tag']}] "
              f"expected={expected} got={got}  {case['claim']}")
        if not ok:
            failures.append(case["id"])

    total = len(cases)
    print()
    print(f"Overall accuracy: {correct}/{total} = {correct / total:.0%}")
    print()
    print("Accuracy per expected verdict:")
    for verdict in VERDICTS:
        n = per_verdict_total[verdict]
        c = per_verdict_correct[verdict]
        print(f"  {verdict}: {c}/{n} = {c / n:.0%}" if n else
              f"  {verdict}: no cases")
    print()
    print("Confusion (expected -> got):")
    for expected in VERDICTS:
        for got in VERDICTS:
            n = confusion[(expected, got)]
            if n:
                mark = "" if expected == got else "   <-- errors"
                print(f"  {expected} -> {got}: {n}{mark}")
    other = [(k, v) for k, v in confusion.items()
             if k[1] not in VERDICTS]
    for (expected, got), n in other:
        print(f"  {expected} -> {got}: {n}   <-- errors")
    if failures:
        print()
        print("Failing cases:", ", ".join(failures))
    return 0 if correct == total else 1


if __name__ == "__main__":
    sys.exit(main())
