"""PostToolUse hook: run `ruff check` on a Python file just edited in chatbot-v2.

Uses ruff from PATH or from chatbot-v2/.venv. If neither exists the hook does
nothing. Exit code 2 sends the lint output back to Claude.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2] / "chatbot-v2"


def find_ruff() -> str | None:
    for candidate in (V2_ROOT / ".venv" / "Scripts" / "ruff.exe", V2_ROOT / ".venv" / "bin" / "ruff"):
        if candidate.exists():
            return str(candidate)
    return shutil.which("ruff")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    file_path = (payload.get("tool_input") or {}).get("file_path")
    if not isinstance(file_path, str) or not file_path.endswith(".py"):
        return 0

    try:
        target = Path(file_path).resolve()
        target.relative_to(V2_ROOT)
    except Exception:
        return 0
    if not target.exists():
        return 0

    ruff = find_ruff()
    if ruff is None:
        return 0

    try:
        result = subprocess.run(
            [ruff, "check", "--quiet", str(target)], cwd=str(V2_ROOT), capture_output=True, text=True, timeout=45
        )
    except Exception:
        return 0

    if result.returncode == 1:
        sys.stderr.write("ruff check found problems in the file you just edited:\n" + (result.stdout or result.stderr))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
