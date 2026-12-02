#!/usr/bin/env python3
"""Run structural checks on a translated Markdown chapter pair."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any


WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*", re.UNICODE)
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]]+)\](?!:)")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([^\]]+)\]:", re.MULTILINE)


def pandoc_ast(path: Path) -> dict[str, Any]:
    result = subprocess.run(
        ["pandoc", str(path), "-t", "json"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return json.loads(result.stdout)


def count_blocks(value: Any) -> Counter[str]:
    counts: Counter[str] = Counter()
    if isinstance(value, dict):
        block_type = value.get("t")
        if block_type in {"Para", "Plain", "Header", "HorizontalRule"}:
            counts[block_type] += 1
        for child in value.values():
            counts.update(count_blocks(child))
    elif isinstance(value, list):
        for child in value:
            counts.update(count_blocks(child))
    return counts


def visible_text(path: Path) -> str:
    result = subprocess.run(
        ["pandoc", str(path), "-t", "plain", "--wrap=none"],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result.stdout


def footnotes(markdown: str) -> tuple[Counter[str], Counter[str]]:
    return (
        Counter(FOOTNOTE_REF_RE.findall(markdown)),
        Counter(FOOTNOTE_DEF_RE.findall(markdown)),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("english", type=Path)
    parser.add_argument("ukrainian", type=Path)
    args = parser.parse_args()

    en_md = args.english.read_text(encoding="utf-8")
    uk_md = args.ukrainian.read_text(encoding="utf-8")
    en_counts = count_blocks(pandoc_ast(args.english))
    uk_counts = count_blocks(pandoc_ast(args.ukrainian))
    en_words = len(WORD_RE.findall(visible_text(args.english)))
    uk_words = len(WORD_RE.findall(visible_text(args.ukrainian)))
    ratio = uk_words / en_words

    checks = [
        (
            "paragraphs/plain blocks",
            en_counts["Para"] + en_counts["Plain"]
            == uk_counts["Para"] + uk_counts["Plain"],
            f"EN={en_counts['Para'] + en_counts['Plain']}, "
            f"UK={uk_counts['Para'] + uk_counts['Plain']}",
        ),
        (
            "headings",
            en_counts["Header"] == uk_counts["Header"],
            f"EN={en_counts['Header']}, UK={uk_counts['Header']}",
        ),
        (
            "horizontal rules",
            en_counts["HorizontalRule"] == uk_counts["HorizontalRule"],
            f"EN={en_counts['HorizontalRule']}, UK={uk_counts['HorizontalRule']}",
        ),
        (
            "footnotes (EN internal)",
            footnotes(en_md)[0] == footnotes(en_md)[1],
            f"refs={dict(footnotes(en_md)[0])}, defs={dict(footnotes(en_md)[1])}",
        ),
        (
            "footnotes (UK internal)",
            footnotes(uk_md)[0] == footnotes(uk_md)[1],
            f"refs={dict(footnotes(uk_md)[0])}, defs={dict(footnotes(uk_md)[1])}",
        ),
        (
            "footnote numbering",
            footnotes(en_md)[0] == footnotes(uk_md)[0],
            f"EN={dict(footnotes(en_md)[0])}, UK={dict(footnotes(uk_md)[0])}",
        ),
        (
            "word-count ratio",
            0.85 <= ratio <= 1.15,
            f"EN={en_words}, UK={uk_words}, ratio={ratio:.3f}",
        ),
    ]

    failed = False
    for label, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'} {label}: {detail}")
        failed |= not passed
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
