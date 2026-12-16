"""Command line entry point."""
from __future__ import annotations

import argparse
import json
import sys

from .core import InvalidNumber, find_all, parse


def _describe(raw: str) -> dict:
    try:
        n = parse(raw)
    except InvalidNumber as err:
        return {"input": raw, "valid": False, "reason": str(err)}
    return {"input": raw, "valid": True, "e164": n.e164, "local": n.local, "network": n.network}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ng-phone", description="Check Nigerian phone numbers.")
    ap.add_argument("numbers", nargs="*", help="numbers to check; omit to read one per line from stdin")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    ap.add_argument("--extract", action="store_true", help="pull numbers out of free text on stdin")
    args = ap.parse_args(argv)

    if args.extract:
        rows = [_describe(n.local) for n in find_all(sys.stdin.read())]
    else:
        lines = args.numbers or [line.strip() for line in sys.stdin if line.strip()]
        rows = [_describe(line) for line in lines]

    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            detail = f"{r['e164']}  {r['network'] or 'unallocated prefix'}" if r["valid"] else r["reason"]
            print(f"{'ok ' if r['valid'] else 'bad'}  {r['input']:<24}  {detail}")
    return 0 if all(r["valid"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
