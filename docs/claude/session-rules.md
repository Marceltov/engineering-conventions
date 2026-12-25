# Working rules for Claude sessions

**Every Claude session, in every repository, keeps its context small: quiet tool output, narrow reads and searches, subagents only where work splits, short replies; tests that cover the change locally and the full suite in CI; and a check whether a process still runs never matches itself. The plugin puts these rules into every session at its start, and again after `/clear`, compaction and resume.** Decided 2026-10-04, in Marceltov/claude-marketplace's ADR 0008; part of these conventions since 2026-10-30. The process check added 2026-11-17; subagents no longer need to be asked for since 2026-12-01; the full suite and end-to-end tests run only in CI, in jobs named after their coverage partition, and tests a change adds run locally before the push, since 2026-12-05; end-to-end tests run only in CI, locally only a spec CI shows failing, since 2026-12-12.

## Why

Context is what a session thinks with, and it fills up with whatever the session reads: a 2,000-line test log, a whole file read to find one function, a sweep over directories that have nothing to do with the task. A full context forgets the start of the task, gets compacted and costs more. These rules belong to no single task, so a skill, which loads only when its description matches, would skip exactly the turns where they matter; they go in at session start instead.

A session often waits for a job on another machine with a loop like `until ssh host '! pgrep -f "backup.sh"'; do sleep 60; done`. `pgrep -f` matches full command lines, and the shell `ssh` starts on the remote side has the pattern in its own command line, so the check always finds a process and the loop never ends. On 2026-11-17 two such loops waited 11 hours on a backup host that had been idle since morning; it had happened before. The same holds for `bash -c`, `docker exec` and `ps | grep`.

Sessions ran the full test suite and the end-to-end tests locally, often more than once per change, while CI runs them anyway on every push. It made development slow and filled the context with test output that cost tokens. Decided 2026-12-05: locally only what covers the change, the rest in CI. The same day a session closing coverage gaps went the other way: it pushed each new end-to-end test untried and waited about 7 minutes per CI round to learn whether it passed and covered anything. So the tests a change adds or edits ran locally first, end-to-end tests included.

On 2026-12-12 several sessions worked in parallel on one machine, which also hosts the self-hosted CI runners, and each ran its end-to-end tests locally: a web app server, a database container and headless browsers apiece. The machine ran out of memory, swapped onto storage it shares with other services, and stalled them all. End-to-end tests need a whole stack, and the runners already provide one per job. So since then, end-to-end tests run in CI only. Locally a session runs the unit tests its change touches; an end-to-end spec only when CI shows it failing, and then only that spec, to find the cause.

Specs and plans were never to be committed since 2026-12-01, but only the page on ADRs said so. The superpowers skills tell a session to commit them to `docs/superpowers/`, unless the user prefers otherwise, and a session that hadn't read the page did: on 2026-12-24 a spec and a plan were merged into a repository again. So since 2026-12-25 the rule is given to every session.

## How

The rules, as the hook gives them to each session ([`hooks/session-start.md`](https://github.com/Marceltov/engineering-conventions/blob/main/hooks/session-start.md)):

- **Small tool output:** quiet flags (`pytest -q`, `vitest --reporter=dot`), long output through `tail -n 40` or a targeted `grep`.
- **Unit tests the change touches, end-to-end tests in CI:** locally, run only the unit tests that cover the change (the changed test files or packages), never the full suite. Unit tests you add or edit run locally before the push, only those files, with coverage on when the point is to close a coverage gap, until they pass and cover what they target. End-to-end tests run in CI, new and edited ones included: no local web app stack, database container or browser for them. Only when CI shows an end-to-end spec failing, run that one spec locally (`npx playwright test e2e/<file>.spec.ts`) to find the cause, and stop its stack afterwards. The convention behind it: [CI runs the tests](../repo-setup/ci-runs-the-tests.md). A change to CI itself (jobs, a matrix, artifacts, uploads) is checked in CI, not by running the suite locally, which also says nothing about a runner's environment. Push early as a draft pull request; CI runs the full suite and the end-to-end tests. Wait for it with one `gh pr checks <n> --watch` (or `gh run watch`) instead of running them again locally, and read only the failing job's log (`gh run view <id> --log-failed | tail -n 40`).
- **Teamscale's checks are mandatory** (decided 2026-12-25), where a repository has them: they are part of CI, so a session waits for them and reads what they report. Red findings are fixed, new code is tested, at least 60 % of the changed lines are covered. A yellow finding is the author's decision, and one that stays is named with its reason in the pull request. See [Code quality](../code/code-quality.md).
- **Narrow reads:** read a file by range when you know where to look; don't re-read a file you've read or just edited.
- **Narrow searches:** from the most likely path outward; don't sweep unrelated directories.
- **Subagents where work splits** into independent parts: several repositories, or a broad search whose files shouldn't fill the main context. A handful of tool calls needs none. Each gets a full brief, and its report is checked before it is passed on. A search-only agent runs on the smallest model (`model: haiku`).
- **Vision and values before design** (decided 2026-12-12): before designing in a project, read its vision and values (`docs/vision.md`, `docs/values.md`, or where its `CLAUDE.md` points). A design a values point rules out is raised before it is built: the design changes, or the point is outdated and changes first, with the maintainer. Values are checked against the vision, not followed blindly. See [Vision, values and roadmap pages](../repo-setup/vision-values-and-roadmap.md).
- **No brainstorming** for small, clearly specified changes.
- **Plan with superpowers, wrap up in an ADR** (in every session since 2026-12-25): the skills work as they do, with their spec and plan in `docs/superpowers/`, but those files stay uncommitted (git-ignored). At the end of the work, before the pull request is ready, one ADR in `docs/adr/` wraps up everything that was decided, and it is what gets committed. See [Architecture decisions](../repo-setup/adrs.md).
- **A small `CLAUDE.md`**: commands and rules only, task-specific detail in a project skill (see [CLAUDE.md](../repo-setup/claude-md.md)).
- **`/clear` between tasks:** when a task is done (shipped, merged or answered) and the next request is unrelated, say so.
- **A process check that can't match itself:** "is it still running?" asks `systemctl is-active <unit>` or `pgrep -x <name>` (the process name, not the command line). When only the command line will do, bracket one letter (`pgrep -f '[b]ackup.sh'`): the regex still matches `backup.sh`, but not the literal `[b]ackup.sh` in the checking shell, and no other plain copy of the pattern may be in that same shell. Run the check once by hand against a host known to be idle before a loop waits on it.
- **Credentials:** before using one, search every vault this machine can reach (`op-find <word>`, names only). If several could fit, ask. If a login that should work fails, suspect the credential first and change no infrastructure because of it.
- **Everything is tracked** (decided 2026-12-25): every idea, bug and piece of work is an issue, every change a pull request that names it, and what was decided an ADR in that pull request; one that decided nothing says "No decision". See [Issues, pull requests and decisions](../repo-setup/issues-and-ideas.md).
- **Nothing that lasts in an agent's memory** (decided 2026-12-01): a decision goes into an ADR of its repository, work into an issue, how a thing runs into its docs, a rule for every repository into these conventions. A memory is on one machine, is seen by one agent and ages unnoticed. Asked to remember something, say where it goes instead.
- **An exit code that matters is never behind a pipe:** a deploy, a playbook, a test run whose result decides what comes next goes into a file (`cmd > log 2>&1`), then `grep` or `tail` the file. `cmd | tail` reports tail's exit code, and a failed run reads as a good one.
- **Explain means explain:** "what is this?" gets an answer and no change. Ideas that come up are a question at the end. "How does this work?" gets the plain model first, in three to six lines, before options. For people outside, the explanation lives where they work, and they can help themselves.
- **Minor review findings are fixed in the same branch,** with a test where it is logic. One left out is named with its reason, and an issue if it is work.
- **A live check belongs in the repository it concerns,** from the start, with a line on how to run it; look for an existing one first. Not in a scratchpad, where it is written again the next time.
- **No empty commits to start CI:** `gh run rerun <id>` (`--failed` for the failed jobs only).
- **Nobody is mentioned with `@`** in issues, pull requests or commits unless the user asked for it.
- **"From scratch" for a repository includes its history:** commits, tags, releases, images, and the version starts at 0.1.0. Say first what is lost and how, and get the OK: it needs a force-push or a new repository.
- **Short replies:** what changed and what's left. No preamble, no recap of the diff.

CI makes frequent pushes cheap: a new push to a pull request cancels the run it supersedes. Every workflow that runs on pull requests has, at the top level:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

Runs on `main` are not cancelled: each merge keeps its result.

Every CI job has a descriptive `name:` that says what it checks, so a check list reads without opening the workflow. A job that records test coverage is named exactly like the coverage partition it uploads (`Unit Tests`, `E2E Tests`). The code-quality tool's connector (Teamscale: _Included build jobs_ and _Partitions Required for Voting_) lists those same names, so its test-gap vote on a pull request waits for exactly those jobs. In _Included build jobs_ each job goes on a line of its own: names on one line separated by commas match any of them, so the vote starts after the first job finishes; one per line, it waits for all of them. Each line is a regular expression: a job split over several runners (`E2E Tests (1/3)`, `E2E Tests (2/3)` …) is one line `E2E Tests.*`, and its runners upload one merged report to the one partition, since a second upload to a partition replaces the first:

```yaml
jobs:
  unit:
    name: Unit Tests # also the coverage partition this job uploads
```

The hook runs on `startup|clear|compact|resume`, so the rules come back after `/clear` and after compaction. The hook file is sent with every session: keep it short, and change it together with this page.

## Rules out

- Dumping full logs, test runs or whole files into the context when a range, a quiet flag or a `grep` would do.
- A subagent for what a handful of tool calls would do.
- `pgrep -f`, `pkill -f` or `grep` on a plain pattern inside `ssh '…'`, `bash -c` or `docker exec`, and a wait loop whose check was never seen to report idle.
- A decision, rule or fact that should last and is written only in an agent's memory.
- A pull request reported as ready with a red Teamscale check.
- A failed command reported as done because its output went through a pipe.
- Running the full suite locally before pushing, or again locally to check what CI already runs.
- Running end-to-end tests locally (a web app stack, a database container, browsers) except the one spec CI shows failing, and leaving its stack running afterwards.
- Running every shard of a split suite locally, one after another: that is the whole suite.
- Pushing a new or changed unit test without running it locally first, and using CI rounds to find out whether it passes or covers its target.
- A workflow that runs on pull requests without `cancel-in-progress` for them.
- Generic job names such as `check`, and a coverage partition named differently from the job that uploads it.
- A change made because somebody asked what a thing is.
- A spec, design doc or plan committed because a skill says so.
- Replies that recap the diff or open with preamble.
- Rules for every session kept in a skill, which only loads when its description matches, or in a user-level `~/.claude/CLAUDE.md`, which isn't versioned or shared.

## Reference

Marceltov/claude-marketplace's `rules` plugin (ADR 0008), which this page and the hook replace. The process check is applied in MarcelBruckner-Homelab/homelab's `CLAUDE.md` (2026-11-17). The coordinator repository that starts sessions across all projects has memory switched off (`autoMemoryEnabled: false`, 2026-12-01). Tests in CI with superseded runs cancelled: Spanwire/spanwire and Spanwire/station (pull requests pending), and this repository's `checks.yml`.
