"""Run the checker on a reference/answer pair.

    python -m grounded examples/case-03-mixed
    python -m grounded reference.txt answer.txt
    python -m grounded examples/case-03-mixed --json
"""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .checker import check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="grounded")
    parser.add_argument("paths", nargs="+",
                        help="a case folder, or reference.txt answer.txt")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)

    if len(args.paths) == 1:
        folder = Path(args.paths[0])
        reference = (folder / "reference.txt").read_text()
        answer = (folder / "answer.txt").read_text()
    elif len(args.paths) == 2:
        reference = Path(args.paths[0]).read_text()
        answer = Path(args.paths[1]).read_text()
    else:
        parser.error("give a case folder, or reference.txt and answer.txt")

    verdicts = check(reference, answer)
    if args.json:
        print(json.dumps([asdict(v) for v in verdicts], indent=2))
        return 0
    for v in verdicts:
        print(f"[{v.verdict}] {v.claim}")
        if v.evidence:
            print(f"    evidence: {v.evidence}")
        print(f"    why: {v.reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
