"""Report duplicate JSONL identifiers with their original line."""
import argparse
import json
import sys

def occurrences(stream, field, ignore_case):
    first = {}
    findings = []
    def no_duplicate_keys(pairs):
        item = {}
        for name, value in pairs:
            if name in item:
                raise ValueError("duplicate JSON object key")
            item[name] = value
        return item
    for n, line in enumerate(stream, 1):
        if not line.strip(" \t\r\n"):
            continue
        try:
            row = json.loads(line, object_pairs_hook=no_duplicate_keys)
        except (ValueError, RecursionError) as exc:
            raise ValueError(f"line {n}: {exc}") from exc
        value = row.get(field) if isinstance(row, dict) else None
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"line {n}: expected a nonblank string in {field!r}")
        key = value.lower() if ignore_case else value
        original = first.setdefault(key, n)
        if original != n:
            findings.append({"id": value, "first_line": original, "duplicate_line": n})
    return findings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--field", default="id")
    parser.add_argument("--ignore-case", action="store_true", help="compare IDs using str.lower()")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="\n") as stream:
            findings = occurrences(stream, args.field, args.ignore_case)
    except (OSError, ValueError) as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(findings, indent=2))
    return int(bool(findings))

if __name__ == "__main__":
    raise SystemExit(main())
