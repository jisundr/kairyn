#!/usr/bin/env python3
"""The scripted half of the product grill: every product concept file write and the research check.

    python3 product.py new <slug>
    python3 product.py check <concept file>
    python3 product.py approve <concept file> --name <approver> --words <the user's words>
    python3 product.py list
    python3 product.py ideas <concept file> [--root <repo>]

The store is $KAIRYN_PRODUCTS_DIR, else ~/Documents/kairyn/products/. new copies
templates/PRODUCT.md to <store>/<slug>.md and prints its path. It never overwrites a file: it
prints one FAIL: line and exits 1.

check exits 1 until each research topic of the concept's kind has a line in Research findings
with a link and a YYYY-MM-DD date: "- <topic>: <finding>. <link>, <date>". The grill runs it
before it restates the concept or writes a Verdict.

approve replaces "Approval: pending" with "Approval: <name>, <UTC timestamp>, "<words>"". It
refuses, and changes nothing, before research is done, with no Verdict, or when already approved.

list prints each approved concept in the store. ideas prints the First version "In:" lines of an
approved concept as JSON ([{"title", "problem"}]) for the setup step. It refuses a pending concept, and a
folder (--root, default here) with no .kairyn/, so no idea lands in a repo without kairyn.

Standard library only: consumers run this with a plain python3 (3.9 on macOS).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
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


PENDING = "Approval: pending"
VERDICT = re.compile(r"^(build|test first|drop), because \S", re.M)


def approved(text: str) -> bool:
    return bool(re.search(r"^Approval: (?!pending\s*$)\S", text, re.M))


def approve(path: Path, name: str, words: str) -> int:
    if not path.is_file():
        return fail(f"no file {path}")
    text = path.read_text()
    if approved(text) or PENDING not in text:
        return fail(f"{path.name} has no '{PENDING}' line. Nothing changed")
    missing = missing_topics(text)
    if missing is None or missing:
        return fail(f"research is not done ({path.name}); run check. Nothing changed")
    if not VERDICT.search(section(text, "Verdict")):
        return fail("no Verdict: write 'build|test first|drop, because <evidence>'. Nothing changed")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    line = f"Approval: {' '.join(name.split())}, {stamp}, {json.dumps(words, ensure_ascii=False)}"
    head, _, tail = text.rpartition(PENDING)
    atomic_write.write_text(path, head + line + tail)
    print(f"APPROVED: {path}")
    return 0


def list_approved() -> int:
    folder = store()
    found = sorted(p for p in folder.glob("*.md") if approved(p.read_text())) if folder.is_dir() else []
    if not found:
        print(f"NONE: no approved concept in {folder}")
    for path in found:
        print(path)
    return 0


def ideas(path: Path, root: Path) -> int:
    if not (root / ".kairyn").is_dir():
        return fail(f"no .kairyn/ in {root}: run `git init` and `/kairyn:init` there first. Nothing captured")
    if not path.is_file():
        return fail(f"no file {path}")
    text = path.read_text()
    if not approved(text):
        return fail(f"{path.name} is not approved; nothing to capture")
    found = []
    for line in section(text, "First version").split("\n"):
        match = re.match(r"- In: ([^<:][^:]*): (\S.*)$", line.strip())
        if match:
            found.append({"title": match[1].strip(), "problem": match[2].strip()})
    if not found:
        return fail(f"{path.name} has no First version 'In:' line")
    print(json.dumps(found, ensure_ascii=False))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("new").add_argument("slug", type=slug_arg)
    sub.add_parser("check").add_argument("file", type=Path)
    ap = sub.add_parser("approve")
    ap.add_argument("file", type=Path)
    ap.add_argument("--name", required=True)
    ap.add_argument("--words", required=True)
    sub.add_parser("list")
    ip = sub.add_parser("ideas")
    ip.add_argument("file", type=Path)
    ip.add_argument("--root", type=Path, default=Path("."), help="the repo the ideas go to (default: here)")
    a = parser.parse_args(argv)
    if a.cmd == "new":
        return new(a.slug)
    if a.cmd == "check":
        return check(a.file)
    if a.cmd == "approve":
        return approve(a.file, a.name, a.words)
    return list_approved() if a.cmd == "list" else ideas(a.file, a.root)


if __name__ == "__main__":
    sys.exit(main())
