import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).parent.parent / "hooks" / "no-committed-specs.py"
spec = importlib.util.spec_from_file_location("no_committed_specs", HOOK)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)

PLAN = "docs/superpowers/plans/x.md"


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / PLAN).parent.mkdir(parents=True)
    (tmp_path / PLAN).write_text("plan")
    (tmp_path / "a.txt").write_text("a")
    return tmp_path


@pytest.mark.parametrize(
    "command",
    [
        f'git add -- "{PLAN}" && git commit -m "Add plan" -- "{PLAN}"',
        f"git add -f {PLAN} && git commit -m x",
        "git add -A && git commit -m x",
        "git add . && git commit -m x",
        "git add docs/superpowers && git commit -m x",
    ],
)
def test_adding_and_committing_a_plan_is_refused(repo, command):
    assert any(PLAN.startswith(name) for name in hook.refused(command, str(repo)))


def test_a_staged_plan_is_refused_from_anywhere(repo, tmp_path_factory):
    git(repo, "add", PLAN)
    elsewhere = str(tmp_path_factory.mktemp("elsewhere"))
    assert hook.refused("git commit -m x", str(repo)) == [PLAN]
    assert hook.refused("git commit -m x", str(repo / "docs")) == [PLAN]
    assert hook.refused(f"cd {repo} && git commit -m x", elsewhere) == [PLAN]
    assert hook.refused(f"git -C {repo} commit -m x", elsewhere) == [PLAN]


@pytest.mark.parametrize(
    "command",
    ["git add a.txt && git commit -m 'Ignore docs/superpowers/'", "git status", "git add -A", "echo docs/superpowers/", "git commit --amend --no-edit"],
)
def test_other_commands_run(repo, command):
    assert hook.refused(command, str(repo)) == []


def test_ignored_plans_do_not_stop_a_commit(repo):
    (repo / ".gitignore").write_text("docs/superpowers/\n")
    assert hook.refused("git add -A && git commit -m x", str(repo)) == []


def test_removing_a_committed_plan_runs(repo):
    git(repo, "add", PLAN)
    git(repo, "commit", "-qm", "x")
    assert hook.refused(f"git rm -q {PLAN} && git commit -m x", str(repo)) == []
    git(repo, "rm", "-q", PLAN)
    assert hook.refused("git commit -m x", str(repo)) == []


def test_a_changed_plan_is_refused_with_commit_all(repo):
    git(repo, "add", PLAN)
    git(repo, "commit", "-qm", "x")
    (repo / PLAN).write_text("changed")
    assert hook.refused("git commit -am x", str(repo)) == [PLAN]
    assert hook.refused("git commit -m x", str(repo)) == []


def test_the_hook_denies_on_stdout_and_lets_the_unexpected_through(repo):
    git(repo, "add", PLAN)

    def run(text):
        return subprocess.run([sys.executable, str(HOOK)], input=text, capture_output=True, text=True, check=True).stdout

    denied = json.loads(run(json.dumps({"cwd": str(repo), "tool_input": {"command": "git commit -m x"}})))
    assert denied["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert PLAN in denied["hookSpecificOutput"]["permissionDecisionReason"]
    assert run("not json") == run("{}") == ""
