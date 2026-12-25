"""PreToolUse hook: block access to secret files and customer data.

Reads the hook payload on stdin. Exit code 2 blocks the tool call and sends
stderr back to Claude. Any parsing problem exits 0 so the hook never breaks a
session.
"""
import json
import re
import sys

# .env, .env.dev, .env.prod ... but not .env.example, .environ, .venv
ENV_FILE = re.compile(r"(?<![\w-])\.env(?!\.example)(?![\w-])")

BLOCKED = [
    (ENV_FILE, ".env file (holds live keys and connection strings)"),
    (re.compile(r"config/(dev|product)\.ya?ml"), "ai-chatbot config YAML (contains a MongoDB URI with a password)"),
    (re.compile(r"resource/user-"), "customer files under ai-chatbot/resource/"),
    (re.compile(r"(?<![\w-])nohup\.out(?![\w-])"), "nohup.out (runtime log with customer data)"),
    (re.compile(r"ai-chatbot/outputs\.json|(?<![\w/-])outputs\.json(?![\w-])"), "outputs.json (customer data)"),
]

FIELDS = ("file_path", "notebook_path", "path", "pattern", "glob", "command")


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0

    tool_input = payload.get("tool_input") or {}
    if not isinstance(tool_input, dict):
        return 0

    for field in FIELDS:
        value = tool_input.get(field)
        if not isinstance(value, str) or not value:
            continue
        text = value.replace("\\", "/")
        for pattern, label in BLOCKED:
            if pattern.search(text):
                sys.stderr.write(
                    f"Blocked by .claude/hooks/block_secrets.py: {label}.\n"
                    "Do not read, print, edit or search these files. Use .env.example for variable names, "
                    "or ask the user to run the command themselves if it is really needed.\n"
                )
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
