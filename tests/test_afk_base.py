"""afk.py takes its bases from origin's default branch, not from the home checkout
(task 2026-11-30-afk-pr-base-from-checkout).

The pull request base, the diff base and the start of a new task branch all come from
`origin/<default>`, looked up and fetched fresh. With no origin remote, the home checkout HEAD stays.
"""
import re
import subprocess
import sys

import test_afk as base
from test_afk import AFK, TASK, front, git, reviewer_calls, run, run_gh, task_file, with_remote, worktree

repo = base.repo   # the home repo fixture of test_afk.py


def pr_creates(repo):
    return [c for c in base.gh_calls(repo) if c.startswith("pr create")]


def clone_and_push(remote, tmp_path, name):
    """Push one commit that adds `name` to the remote's main, from another clone."""
    other = tmp_path / f"other-{name}"
    subprocess.run(["git", "clone", "-q", str(remote), str(other)], check=True)
    for k, v in (("user.name", "Other"), ("user.email", "other@example.com")):
        git(other, "config", k, v)
    (other / name).write_text("merged work\n")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", f"merged {name}")
    git(other, "push", "-q", "origin", "HEAD:main")
    return git(other, "rev-parse", "HEAD").strip()


def is_ancestor(repo, a, b):
    return subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", a, b]).returncode == 0


def side_branch(repo):
    """Put the home checkout on `side`, one commit ahead of main."""
    git(repo, "checkout", "-q", "-b", "side")
    (repo / "side.py").write_text("SIDE = 1\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "side work")
    return git(repo, "rev-parse", "HEAD").strip()


# --- T1: the pull request base --------------------------------------------------------------


def test_pr_base_is_the_default_branch_not_the_checkout_branch(repo):
    with_remote(repo)
    git(repo, "checkout", "-q", "-b", "side")
    result = run_gh(repo, "run", TASK)
    assert result.returncode == 0, result.stdout + result.stderr
    creates = pr_creates(repo)
    assert len(creates) == 1 and creates[0].startswith(f"pr create --base main --head kairyn/{TASK}"), creates


def test_default_branch_name_is_looked_up(repo):
    remote = with_remote(repo)
    git(repo, "push", "-q", "origin", "main:trunk")
    git(remote, "symbolic-ref", "HEAD", "refs/heads/trunk")
    assert run_gh(repo, "run", TASK).returncode == 0
    creates = pr_creates(repo)
    assert len(creates) == 1 and creates[0].startswith(f"pr create --base trunk --head kairyn/{TASK}"), creates


def test_no_base_override():
    help_text = subprocess.run([sys.executable, str(AFK), "--help"], capture_output=True, text=True).stdout
    assert "base" not in help_text.lower()
    template = (AFK.parent.parent / "templates" / "afk.yml").read_text()
    assert not re.search(r"^\s*base\w*:", template, re.M)
