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


# --- T2: the diff base and the fetch --------------------------------------------------------


def test_diff_base_is_origin_default_not_a_stale_checkout(repo, tmp_path):
    """The task branch has merged work that the home checkout lacks: the review does not read it as the task's."""
    remote = with_remote(repo)
    merged = clone_and_push(remote, tmp_path, "merged.py")
    git(repo, "fetch", "-q", "origin")
    git(repo, "branch", f"kairyn/{TASK}", merged)   # the home checkout stays one commit behind origin/main
    assert run(repo, "run", TASK).returncode == 0
    diff = reviewer_calls(repo)[0].split("Diff:", 1)[1]
    assert "check_t1.py" in diff and "merged.py" not in diff


def test_base_fetches_the_default_branch(repo, tmp_path):
    """origin/main in the home repo is stale: the run fetches it before it takes the diff base."""
    remote = with_remote(repo)
    old = git(repo, "rev-parse", "HEAD").strip()
    late = clone_and_push(remote, tmp_path, "late.py")
    git(repo, "fetch", "-q", "origin", f"main:kairyn/{TASK}")
    git(repo, "update-ref", "refs/remotes/origin/main", old)   # the last fetch the home repo saw
    assert run(repo, "run", TASK).returncode == 0
    assert git(repo, "rev-parse", "origin/main").strip() == late
    diff = reviewer_calls(repo)[0].split("Diff:", 1)[1]
    assert "check_t1.py" in diff and "late.py" not in diff


def test_failed_lookup_blocks_and_names_the_repo(repo, tmp_path):
    with_remote(repo)
    git(repo, "branch", f"kairyn/{TASK}")   # the task branch exists, so the lookup first runs for the diff base
    git(repo, "remote", "set-url", "origin", str(tmp_path / "gone.git"))
    result = run(repo, "run", TASK)
    state = task_file(repo, "STATE.md")
    assert front(state, "status") == "blocked"
    lines = re.findall(r"^- .*Blocked: repo repo: cannot read the default branch of origin.*$", state, re.M)
    assert len(lines) == 1, state
    assert "BLOCKED" in result.stdout


# --- T3: a new task branch ------------------------------------------------------------------


def test_new_task_branch_starts_at_origin_default(repo):
    with_remote(repo)
    side = side_branch(repo)
    assert run_gh(repo, "run", TASK).returncode == 0
    branch = f"kairyn/{TASK}"
    assert not is_ancestor(repo, side, branch), "the side commit is not in the task branch"
    assert is_ancestor(repo, "origin/main", branch)
    assert not (worktree(repo) / "side.py").exists()


def test_new_task_branch_without_origin_starts_at_head(repo):
    side = side_branch(repo)
    assert run(repo, "run", TASK).returncode == 0
    assert is_ancestor(repo, side, f"kairyn/{TASK}")


def test_new_task_branch_takes_the_checkout_task_folder(repo):
    """origin's task folder can lack an approval that the home checkout has: the new branch takes the checkout's."""
    with_remote(repo)
    state = repo / "docs" / "tasks" / TASK / "STATE.md"
    state.write_text(state.read_text().replace("title: Feature", "title: Feature approved locally"))
    git(repo, "commit", "-qam", "approve locally, not pushed")
    assert run_gh(repo, "run", TASK).returncode == 0
    assert "title: Feature approved locally" in task_file(repo, "STATE.md")


def test_fetch_updates_origin_default_with_a_narrow_refspec(repo, tmp_path):
    """Review: a repo that fetches only other branches still gets a fresh origin/main."""
    remote = with_remote(repo)
    git(repo, "config", "remote.origin.fetch", "+refs/heads/nothing:refs/remotes/origin/nothing")
    git(repo, "update-ref", "-d", "refs/remotes/origin/main")
    late = clone_and_push(remote, tmp_path, "late.py")
    assert run_gh(repo, "run", TASK).returncode == 0
    assert git(repo, "rev-parse", "refs/remotes/origin/main").strip() == late
