"""Stop hook: remind (never block) when chatbot-v2 behaviour code changed but
docs/ did not.

Prints a JSON `systemMessage` shown to the user. The same set of changed files
is only reported once per session.
"""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

V2_ROOT = Path(__file__).resolve().parents[2] / "chatbot-v2"
BEHAVIOUR = re.compile(r"^src/app/(graph|nodes|conditions|rag)/")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        payload = {}
    if payload.get("stop_hook_active"):
        return 0

    try:
        out = subprocess.run(
            ["git", "status", "--porcelain"], cwd=str(V2_ROOT), capture_output=True, text=True, timeout=10
        )
    except Exception:
        return 0
    if out.returncode != 0:
        return 0

    paths = [line[3:].strip().strip('"').split(" -> ")[-1] for line in out.stdout.splitlines() if len(line) > 3]
    code = sorted(p for p in paths if BEHAVIOUR.match(p))
    if not code or any(p.startswith("docs/") for p in paths):
        return 0

    session = re.sub(r"[^\w-]", "", str(payload.get("session_id", "nosession")))
    marker = Path(tempfile.gettempdir()) / f"omi-ai-docs-reminder-{session}.txt"
    digest = hashlib.sha1("\n".join(code).encode()).hexdigest()
    try:
        if marker.exists() and marker.read_text() == digest:
            return 0
        marker.write_text(digest)
    except Exception:
        pass

    shown = ", ".join(code[:4]) + (" ..." if len(code) > 4 else "")
    message = (
        f"chatbot-v2: {len(code)} file hành vi đã đổi ({shown}) nhưng docs/ chưa đổi. "
        "Nếu hành vi đã ghi trong docs thay đổi, cập nhật docs/direction-shift.md và thêm ADR (/v2-adr)."
    )
    print(json.dumps({"systemMessage": message}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
