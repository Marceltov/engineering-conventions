"""PreToolUse hook for Bash: denies a git commit that takes in superpowers' specs and plans (docs/repo-setup/adrs.md).

Reads the hook's JSON on stdin. Removing such files stays possible. Anything unexpected lets the command through.
"""

import json
import os
import re
import subprocess
import sys

FOLDERS = ("docs/superpowers", ".superpowers")
GIT = r"\bgit(?:\s+-[cC]\s+(?:\"[^\"]*\"|'[^']*'|\S+))*\s+"
COMMIT = re.compile(GIT + r"commit\b")
ADD = re.compile(GIT + r"add\b([^&|;\n]*)")
COMMIT_ALL = re.compile(GIT + r"commit\b[^&|;\n]*?\s(?:-[a-ln-zA-Z]*a[a-zA-Z]*|--all)\b")
MOVES = re.compile(r"(?:\bcd|\bgit\s+-C)\s+(\"[^\"]*\"|'[^']*'|[^\s;&|]+)")
REASON = (
    "Not committed: {files}. Superpowers' specs and plans stay uncommitted (engineering-conventions, repo-setup/adrs). Take them out of the commit "
    "(`git restore --staged <file>`), git-ignore `docs/superpowers/` and `.superpowers/`, and go on. At the end of the work, one ADR in `docs/adr/` wraps up "
    "what was decided. If this repository commits them on purpose, ask the user."
)


def folders_of(command: str, cwd: str) -> list[str]:
    """Where the command's git may run: the session's folder and every folder the command moves to."""
    found = [cwd]
    for match in MOVES.finditer(command):
        found.append(os.path.join(found[-1], os.path.expanduser(match.group(1).strip("\"'"))))
    return [folder for folder in found if os.path.isdir(folder)]


def pending(folder: str) -> tuple[list[str], list[str]]:
    """The specs and plans in the folder's repository that are staged, and those that git add would take in."""
    top = subprocess.run(["git", "-C", folder, "rev-parse", "--show-toplevel"], capture_output=True, text=True, timeout=5)
    if top.returncode != 0:
        return [], []
    status = subprocess.run(
        ["git", "-C", top.stdout.strip(), "status", "--porcelain", "-z", "--no-renames", "-uall", "--", *FOLDERS], capture_output=True, text=True, timeout=5
    )
    entries = [entry for entry in status.stdout.split("\0") if entry]
    return [e[3:] for e in entries if e[0] in "AMT"], [e[3:] for e in entries if e[1] in "?MT"]


def refused(command: str, cwd: str) -> list[str]:
    """The files the command must not commit; empty when it may run."""
    if not COMMIT.search(command):
        return []
    adds = ADD.findall(command)
    named = [word.strip("\"'") for args in adds for word in args.split() if any(f"{folder}/" in f"{word.strip(chr(34) + chr(39))}/" for folder in FOLDERS)]
    files = []
    for folder in folders_of(command, cwd):
        staged, unstaged = pending(folder)
        files += staged
        files += [name for name in named if os.path.exists(os.path.join(folder, name))]
        if any(re.search(r"\s(-A|--all|-u|\.|docs/?|:/)(\s|$)", args) for args in adds) or COMMIT_ALL.search(command):
            files += unstaged
    return sorted(set(files))


def main() -> None:
    try:
        call = json.load(sys.stdin)
        files = refused(call["tool_input"]["command"], call.get("cwd") or os.getcwd())
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError):
        return
    if files:
        reason = REASON.format(files=", ".join(files[:5]))
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    main()
