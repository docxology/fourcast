"""Compare the two-hour ReviewStream edition with a local public works.json."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from fourcast import year


def compare(data, book):
    """Report reclassifications, additions, removals, changed credits and versions."""
    rows = [r for r in data["works"] if r["year"] == 2026]
    expected = {r["citation_key"]: r for r in year.bibliography(book)["entries"]}
    actual = {r["citation_key"]: r for r in rows}
    changes = {}
    for key in sorted(expected.keys() & actual.keys()):
        source = actual[key]
        values = {k: source[k] for k in ("type", "authors", "title", "url", "doi")}
        values.update(number=source["num"], page="https://danielarifriedman.com/" + source["docs_path"])
        diff = [k for k in values if expected[key][k] != values[k]]
        if diff:
            changes[key] = diff

    def duplicates(field):
        return sorted(k for k, n in Counter(r[field] for r in rows).items() if n > 1)

    return dict(added=sorted(actual.keys() - expected.keys()), missing=sorted(expected.keys() - actual.keys()),
                changed=changes, duplicate_keys=duplicates("citation_key"), duplicate_numbers=duplicates("num"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    args = parser.parse_args()
    book = year.edition()
    try:
        raw = args.catalog.read_bytes()
        result = compare(json.loads(raw), book)
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        parser.error("Expected a public works.json file with complete 2026 records.")
    digest = sha256(raw).hexdigest()
    print(json.dumps(dict(source_sha256=digest, exact_snapshot=digest == book["source_sha256"],
                          **result), indent=2))
    return int(any(result.values()))


if __name__ == "__main__":
    raise SystemExit(main())
