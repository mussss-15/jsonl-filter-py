#!/usr/bin/env python3
"""Filter JSONL streams by field equality, existence, or substring."""

import argparse
import json
import sys
from pathlib import Path


def lookup(obj: dict, path: str):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None, False
    return cur, True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Filter JSONL records by field equality, existence, or substring."
    )
    parser.add_argument("file", nargs="?", default="-", help="JSONL file path (default: stdin).")
    parser.add_argument("--eq", action="append", default=[], metavar="KEY=VAL", help="Require field == value.")
    parser.add_argument("--contains", action="append", default=[], metavar="KEY=SUB", help="Require substring match.")
    parser.add_argument("--exists", action="append", default=[], metavar="KEY", help="Require field exists.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    stream = sys.stdin if args.file == "-" else Path(args.file).open(encoding="utf-8")
    try:
        for line in stream:
            stripped = line.strip()
            if not stripped:
                continue
            try:
                obj = json.loads(stripped)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            ok = True
            for key in args.exists:
                if not lookup(obj, key)[1]:
                    ok = False
                    break
            for expr in args.eq:
                if not ok or "=" not in expr:
                    break
                k, v = expr.split("=", 1)
                val, found = lookup(obj, k)
                if not found or str(val) != v:
                    ok = False
            for expr in args.contains:
                if not ok or "=" not in expr:
                    break
                k, sub = expr.split("=", 1)
                val, found = lookup(obj, k)
                if not found or sub not in str(val):
                    ok = False
            if ok:
                print(stripped)
    finally:
        if stream is not sys.stdin:
            stream.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
