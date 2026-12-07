"""One place builds every eval `claude` call: clean PATH, no user settings or MCP, pinned model and effort."""
from __future__ import annotations
import os
import shutil
import tempfile
import threading
from pathlib import Path

SYSTEM_DIRS = ("/usr/bin", "/bin", "/usr/sbin", "/sbin")
CLEAN_FLAGS = ("--setting-sources", "project,local", "--strict-mcp-config")
DEFAULT_MODEL, DEFAULT_EFFORT = "opus", "medium"
_temp_work: list = []


def clean_env(work: Path | None = None, extra_bins=()) -> dict:
    """The session's environment: PATH of a bin with only claude, extra_bins and the system folders,
    and no CLAUDE_CODE_EFFORT_LEVEL (it would override --effort). work=None: one temp folder per process."""
    if work is None:
        if not _temp_work:
            _temp_work.append(Path(tempfile.mkdtemp(prefix="kairyn-eval-")))
        work = _temp_work[0]
    bin_dir = Path(work) / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    link, claude_path = bin_dir / "claude", shutil.which("claude")
    if claude_path and (not link.is_symlink() or os.readlink(link) != claude_path):
        # Parallel runs share this folder: make the link under a private name, then rename it into place
        # (atomic), so a link another run made in between cannot raise FileExistsError.
        tmp = bin_dir / f".claude-{os.getpid()}-{threading.get_ident()}"
        tmp.unlink(missing_ok=True)
        tmp.symlink_to(claude_path)
        os.replace(tmp, link)
    # no claude (CI): an empty bin, the session fails to start
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_EFFORT_LEVEL"}
    env["PATH"] = os.pathsep.join([str(bin_dir), *map(str, extra_bins), *SYSTEM_DIRS])
    return env


def claude_cmd(*args: str) -> list:
    """`claude` with args, the clean flags, and --model / --effort from KAIRYN_MODEL / KAIRYN_EFFORT
    unless the caller passed its own."""
    cmd = ["claude", *args, *CLEAN_FLAGS]
    if "--model" not in args:
        cmd += ["--model", os.environ.get("KAIRYN_MODEL") or DEFAULT_MODEL]
    if "--effort" not in args:
        cmd += ["--effort", os.environ.get("KAIRYN_EFFORT") or DEFAULT_EFFORT]
    return cmd


def effort_of(cmd) -> str:
    """The effort a claude_cmd list runs at: its --effort value."""
    cmd = list(cmd)
    return cmd[cmd.index("--effort") + 1] if "--effort" in cmd else ""


def claude_bin() -> str:
    """The claude binary for a caller that builds its own arguments (the AFK wrapper)."""
    return shutil.which("claude") or "claude"


def claude_calls(path: Path) -> list:
    """`file:line` of each claude call that skipped claude_cmd, in every .py file under path except clean.py:
    a list or tuple whose first element is "claude", or a which("claude") lookup."""
    import ast

    def is_claude(node) -> bool:
        return isinstance(node, ast.Constant) and node.value == "claude"

    found = set()
    for f in sorted(Path(path).rglob("*.py")):
        if f.name == "clean.py":
            continue
        for node in ast.walk(ast.parse(f.read_text())):
            seq = isinstance(node, (ast.List, ast.Tuple)) and node.elts and is_claude(node.elts[0])
            func = getattr(node, "func", None) if isinstance(node, ast.Call) else None
            name = getattr(func, "attr", None) or getattr(func, "id", None)
            which = name == "which" and node.args and is_claude(node.args[0])
            if seq or which:
                found.add((str(f), node.lineno))
    return [f"{f}:{n}" for f, n in sorted(found)]
