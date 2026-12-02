#!/usr/bin/env python3
"""One-line entry for the make.fun bounty "The Microwave's Best Excuse".

Prints a single excuse, spoken by a microwave whose magnetron called in sick.
"""

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

LINE = "My magnetron called in sick, so I'm spinning your dinner like a carousel until HR sorts it out."


def main(argv=None):
    parser = argparse.ArgumentParser(description="Print the microwave's best excuse.")
    parser.add_argument("--self-test", action="store_true",
                        help="Verify the entry and exit.")
    args = parser.parse_args(argv)
    if args.self_test:
        return self_test()
    print(LINE)
    return 0


def self_test():
    failures = []

    # One sentence: exactly one sentence-terminating mark, sitting at the end.
    terminators = [c for c in LINE if c in ".!?"]
    if len(terminators) != 1 or not LINE.endswith("."):
        failures.append("line must be exactly one sentence")

    # Length must sit inside the 1-280 character window.
    if not 1 <= len(LINE) <= 280:
        failures.append(f"line is {len(LINE)} chars, expected 1-280")

    # Deterministic output: two separate runs must be byte-identical.
    script = Path(__file__).resolve()
    first = subprocess.run([sys.executable, str(script)], capture_output=True)
    second = subprocess.run([sys.executable, str(script)], capture_output=True)
    if first.returncode != 0 or second.returncode != 0:
        failures.append("a plain run exited non-zero")
    if first.stdout != second.stdout:
        failures.append("output differs between runs")
    if first.stdout != (LINE + "\n").encode():
        failures.append("stdout does not match the excuse line exactly")

    # Round-trip check: write the line to a file and read it back unchanged.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "excuse.txt"
        path.write_text(LINE + "\n", encoding="utf-8")
        if path.read_text(encoding="utf-8") != LINE + "\n":
            failures.append("round-trip write/read mismatch")

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}", file=sys.stderr)
        return 1
    print(f"self-test passed: one sentence, {len(LINE)} chars, "
          "deterministic, round-trip OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
