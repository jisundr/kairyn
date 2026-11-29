"""product.py: the scripted half of the product grill (T1 new and check, T2 approve, list and ideas)."""
import re
import subprocess
import sys

import pytest

from helpers import PLUGIN

PRODUCT = PLUGIN / "scripts" / "product.py"
TEMPLATE = PLUGIN / "templates" / "PRODUCT.md"
SECTIONS = ["Concept", "Who it is for", "Problem", "What they use today", "Why now", "Worth it",
            "Core features and main flow", "Platform", "Constraints", "Business model", "Research findings",
            "Case against", "First version", "Decisions", "Verdict"]


def run(store, *args):
    env = {"KAIRYN_PRODUCTS_DIR": str(store), "PATH": "/usr/bin:/bin", "HOME": str(store.parent)}
    return subprocess.run([sys.executable, str(PRODUCT), *args], capture_output=True, text=True, env=env)


@pytest.fixture
def store(tmp_path):
    return tmp_path / "products"


def concept(store, kind, findings):
    path = store / "tool.md"
    assert run(store, "new", "tool").returncode == 0
    text = path.read_text().replace("<commercial | internal | personal>", kind)
    text = re.sub(r"(## Research findings\n).*?(\n## )", lambda m: m[1] + findings + "\n" + m[2], text, flags=re.S)
    path.write_text(text)
    return path


# T1: new
def test_template_has_the_sections_in_order():
    text = TEMPLATE.read_text()
    assert re.findall(r"^## (.+)$", text, re.M) == SECTIONS
    assert text.rstrip().endswith("Approval: pending")
    assert "kind: <commercial | internal | personal>" in text


def test_new_makes_the_folder_and_prints_the_path(store):
    result = run(store, "new", "tool")
    path = store / "tool.md"
    assert result.returncode == 0, result.stdout + result.stderr
    assert str(path) in result.stdout
    assert "product: tool" in path.read_text()
    assert "## Research findings" in path.read_text()


def test_new_never_overwrites(store):
    run(store, "new", "tool")
    (store / "tool.md").write_text("mine")
    result = run(store, "new", "tool")
    assert result.returncode == 1
    assert result.stdout.startswith("FAIL:")
    assert (store / "tool.md").read_text() == "mine"


def test_new_refuses_a_bad_slug(store):
    assert run(store, "new", "My Tool").returncode != 0
    assert not store.exists() or not list(store.iterdir())


def test_default_store_is_documents(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}
    result = subprocess.run([sys.executable, str(PRODUCT), "new", "tool"], capture_output=True, text=True, env=env)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (tmp_path / "Documents" / "kairyn" / "products" / "tool.md").exists()


# T1: check
COMMERCIAL = """- Who has it: small shops lose orders. https://example.com/a, 2026-10-01
- What exists: two paid apps. https://example.com/b, 2026-09-12
- Demand: 40 forum threads this year. https://example.com/c, 2026-11-02"""


def test_check_passes_when_each_topic_has_a_linked_dated_finding(store):
    result = run(store, "check", str(concept(store, "commercial", COMMERCIAL)))
    assert result.returncode == 0, result.stdout


def test_check_names_a_topic_with_no_finding(store):
    findings = "\n".join(COMMERCIAL.split("\n")[:2])
    result = run(store, "check", str(concept(store, "commercial", findings)))
    assert result.returncode == 1
    assert "Demand" in result.stdout


def test_check_wants_a_link_and_a_date(store):
    no_date = COMMERCIAL.replace(", 2026-11-02", "")
    no_link = COMMERCIAL.replace("https://example.com/a, ", "")
    for findings, topic in ((no_date, "Demand"), (no_link, "Who has it")):
        if (store / "tool.md").exists():
            (store / "tool.md").unlink()
        result = run(store, "check", str(concept(store, "commercial", findings)))
        assert result.returncode == 1
        assert topic in result.stdout


def test_check_uses_the_topics_of_the_kind(store):
    internal = """- What exists: a shared sheet. https://example.com/d, 2026-08-01
- Who else needs it: the support team asked twice. https://example.com/e, 2026-11-20"""
    assert run(store, "check", str(concept(store, "internal", internal))).returncode == 0
    (store / "tool.md").unlink()
    assert run(store, "check", str(concept(store, "personal", internal))).returncode == 0
    (store / "tool.md").unlink()
    assert run(store, "check", str(concept(store, "commercial", internal))).returncode == 1


def test_check_refuses_a_concept_with_no_kind(store):
    run(store, "new", "tool")
    result = run(store, "check", str(store / "tool.md"))
    assert result.returncode == 1
    assert "kind" in result.stdout
