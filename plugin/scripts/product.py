#!/usr/bin/env python3
"""The scripted half of the product grill: every product concept file write and the research check.

    python3 product.py new <slug>
    python3 product.py check <concept file>

The store is $KAIRYN_PRODUCTS_DIR, else ~/Documents/kairyn/products/. new copies
templates/PRODUCT.md to <store>/<slug>.md and prints its path. It never overwrites a file: it
prints one FAIL: line and exits 1.

check exits 1 until each research topic of the concept's kind has a line in Research findings
with a link and a YYYY-MM-DD date: "- <topic>: <finding>. <link>, <date>". The grill runs it
before it restates the concept or writes a Verdict.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import atomic_write

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "PRODUCT.md"
TOPICS = {
    "commercial": ("Who has it", "What exists", "Demand"),
    "internal": ("What exists", "Who else needs it"),
    "personal": ("What exists", "Who else needs it"),
}


def store() -> Path:
    custom = os.environ.get("KAIRYN_PRODUCTS_DIR")
    return Path(custom) if custom else Path.home() / "Documents" / "kairyn" / "products"


def slug_arg(value: str) -> str:
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value):
        raise argparse.ArgumentTypeError(f"{value!r} is not lower-case words joined by hyphens")
    return value


def fail(why: str) -> int:
    print(f"FAIL: {why}")
    return 1


def front_matter(text: str, key: str) -> str:
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    lines = match[1].split("\n") if match else []
    return next((line[len(key) + 1:].strip() for line in lines if line.startswith(f"{key}:")), "")


def section(text: str, name: str) -> str:
    match = re.search(rf"^## {re.escape(name)}\n(.*?)(?=^## |^Approval:|\Z)", text, re.M | re.S)
    return match[1] if match else ""


def new(slug: str) -> int:
    path = store() / f"{slug}.md"
    if path.exists():
        return fail(f"{path} exists; choose another slug. Nothing changed")
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write.write_text(path, TEMPLATE.read_text().replace("product: <slug>", f"product: {slug}", 1))
    print(f"CREATED: {path}")
    return 0


def missing_topics(text: str) -> list[str] | None:
    """The research topics of the kind with no linked, dated finding. None: the kind is not set."""
    topics = TOPICS.get(front_matter(text, "kind"))
    if topics is None:
        return None
    lines = section(text, "Research findings").split("\n")
    def found(topic: str) -> bool:
        return any(line.startswith(f"- {topic}:") and re.search(r"https?://\S+", line)
                   and re.search(r"\b\d{4}-\d{2}-\d{2}\b", line) for line in lines)
    return [topic for topic in topics if not found(topic)]


def check(path: Path) -> int:
    if not path.is_file():
        return fail(f"no file {path}")
    missing = missing_topics(path.read_text())
    if missing is None:
        return fail(f"set kind to one of {', '.join(TOPICS)} in {path.name}")
    if missing:
        for topic in missing:
            print(f"MISSING: {topic}: a finding with a link and a YYYY-MM-DD date")
        return fail("research is not done; no restatement and no Verdict yet")
    print("OK: research done")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("new").add_argument("slug", type=slug_arg)
    sub.add_parser("check").add_argument("file", type=Path)
    a = parser.parse_args(argv)
    return new(a.slug) if a.cmd == "new" else check(a.file)


if __name__ == "__main__":
    sys.exit(main())
