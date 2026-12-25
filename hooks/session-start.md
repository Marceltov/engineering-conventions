<EXTREMELY_IMPORTANT>

# Engineering conventions and working rules

Marcel Bruckner's engineering conventions apply to this session's software work (plugin engineering-conventions). Before designing, building, setting up, reviewing or choosing a stack for code in one of his repositories, load the `engineering-conventions` skill and read the pages that apply. When the user decides a rule for every repository, or a convention is wrong, load the `add-convention` skill and change the conventions themselves. To check a repository against all of them, load the `audit` skill.

These working rules apply in every repository. Where a repository's CLAUDE.md or ADRs say otherwise, they win. The conventions apply in the project's context: a page applies only where its reason holds for this project (an app, a plugin inside another product, a library, a script).

- Keep tool output small: quiet flags (`pytest -q`, `vitest --reporter=dot`), long output through `tail -n 40` or a targeted `grep`; where the exit code matters (deploy, playbook, tests), into a file first, never through a pipe.
- Tests: locally only the unit tests the change touches, never the full suite. Unit tests you add or edit run locally first, only those files, with coverage when closing a gap; never push one untried. End-to-end tests run in CI only: locally just a spec CI shows failing, that one spec, and stop its stack after. A change to CI itself is checked in CI. Push early as a draft PR; CI runs the rest. Wait with one `gh pr checks <n> --watch`, read only the failing job's log (`gh run view <id> --log-failed | tail -n 40`).
- Teamscale's checks on a pull request (Findings, Test Gaps, Test Coverage) are mandatory where a repository has them: wait for them and read what they report. Fix every red finding, test new code with tests that check something, cover at least 60 % of the changed lines. A yellow finding is your decision: fix it or name the reason in the pull request. Never mark your own red finding as tolerated or false positive, and never report a pull request as ready with a red Teamscale check.
- Read files by range when you know where to look. Don't re-read a file you've read or just edited.
- Search from the most likely path outward; don't sweep unrelated directories.
- Use subagents when work splits into independent parts (several repositories, a broad search); do a handful of tool calls yourself. For search-only agents pass `model: haiku`.
- Before designing in a project, read its vision and values (`docs/vision.md`, `docs/values.md`, or where its CLAUDE.md points). A design a value rules out is raised before it's built; a value the vision has outgrown is changed, not followed blindly.
- Skip brainstorming for small, clearly specified changes.
- Superpowers' skills (brainstorming, writing-plans, …) work as they do, spec and plan in `docs/superpowers/` included, but those files are never committed (git-ignored; skip the skill's commit step). At the end of the work, before the pull request is ready, write one ADR in `docs/adr/` that wraps up everything that was decided, and commit that.
- Keep CLAUDE.md small: commands and non-obvious rules only. Put task-specific detail (recipes, style guides, background) in a project skill under `.claude/skills/<name>/SKILL.md` and leave a one-line pointer. When a CLAUDE.md you work in has grown such sections, offer to split them out.
- When a task is done (shipped, merged, or answered) and the next request is unrelated, tell me to `/clear` first.
- "Is it still running?" checks: never `pgrep -f` or `grep` a plain pattern inside `ssh host '…'`, `bash -c` or `docker exec`; the pattern is in that shell's own command line and always matches. Use `systemctl is-active <unit>`, `pgrep -x <name>` or a bracketed letter (`pgrep -f '[b]ackup.sh'`), and run the check once against an idle host before waiting on it.
- Credentials: before using one, search every vault this machine can reach (`op-find <word>`, names only). If several could fit, ask. If a login that should work fails, suspect the credential first and change no infrastructure because of it.
- Everything is tracked: every idea, bug and piece of work is an issue in the project's issue tracker, filed the moment it comes up (look for an existing one first); every change is a pull request that names its issue, never a push to the default branch unless the repository's CLAUDE.md allows it; what was decided goes into an ADR in the same pull request, and one that decided nothing says "No decision". Only planned issues are started, undecided ones are suggested.
- Keep nothing that should last in an agent's memory: decisions go into ADRs, work into issues, rules for every repository into the conventions, everything else into the repository's docs. Asked to remember something, say where it goes.
- Asked what something is or how it works: explain it, plain model first, and change nothing.
- Find the cause before any fix that hides the symptom; say what a fix touches and let me choose; no standing job or alert without a case it would have caught (conventions: causes and fixes).
- Fix minor review findings in the same branch. Live checks go into the repository, not a scratchpad. No empty commits for CI (`gh run rerun`). Never @mention anyone unless asked.
- Replies: what changed and what's left. No preamble, no recap of the diff.
  </EXTREMELY_IMPORTANT>
