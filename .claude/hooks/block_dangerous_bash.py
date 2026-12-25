"""PreToolUse hook for shell commands: block prod deploys, force pushes and
data-destroying scripts.

Exit code 2 blocks the command and sends stderr back to Claude.
"""
import json
import re
import subprocess
import sys

RULES = [
    (re.compile(r"\bgit\b[^|;&]*\bpush\b[^|;&]*(--force\b|--force-with-lease\b|\s-f\b|\s\+\S+)"), "force push"),
    (re.compile(r"\bgit\b[^|;&]*\bpush\b[^|;&]*\bprod\b"), "push to the prod branch (prod is the V1 release branch)"),
    (re.compile(r"build_prod\.sh"), "scripts/build_prod.sh (deploys the V1 prod API)"),
    (re.compile(r"\bdocker[ -]compose\b[^|;&]*\bup\b[^|;&]*prod"), "docker compose up of a prod service"),
    (re.compile(r"recreate_collection_with_bm25"), "recreate_collection_with_bm25.py (deletes and recreates the Qdrant collection)"),
    (re.compile(r"clean_files\.py"), "clean_files.py (deletes upload folders)"),
]

BARE_PUSH = re.compile(r"\bgit\b[^|;&]*\bpush\b")


def current_branch(cwd: str | None) -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd or None, capture_output=True, text=True, timeout=5
        )
        return out.stdout.strip()
    except Exception:
        return ""


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    command = (payload.get("tool_input") or {}).get("command")
    if not isinstance(command, str) or not command:
        return 0

    reason = None
    for pattern, label in RULES:
        if pattern.search(command):
            reason = label
            break

    if reason is None and BARE_PUSH.search(command) and current_branch(payload.get("cwd")) == "prod":
        reason = "git push while on the prod branch"

    if reason is None:
        return 0

    sys.stderr.write(
        f"Blocked by .claude/hooks/block_dangerous_bash.py: {reason}.\n"
        "Do not retry or work around this. Show the exact command to the user so they can run it themselves.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
