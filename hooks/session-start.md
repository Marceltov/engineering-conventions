<EXTREMELY_IMPORTANT>

# Engineering conventions and working rules

Marcel Bruckner's engineering conventions apply to this session's software work (plugin engineering-conventions). Before designing, building, setting up, reviewing or choosing a stack for code in one of his repositories, load the `engineering-conventions` skill and read the pages that apply. When the user decides a rule for every repository, or a convention is wrong, load the `add-convention` skill and change the conventions themselves. To check a repository against all of them, load the `audit` skill.

These working rules apply in every repository. Where a repository's CLAUDE.md or ADRs say otherwise, they win. The conventions apply in the project's context: a page applies only where its reason holds for this project (an app, a plugin inside another product, a library, a script).

- Keep tool output small: quiet flags (`pytest -q`, `vitest --reporter=dot`), long output through `tail -n 40` or a targeted `grep`. While iterating, run only the tests that cover the change; run the full suite once before shipping.
- Read files by range when you know where to look. Don't re-read a file you've read or just edited.
- Search from the most likely path outward; don't sweep unrelated directories.
- Use subagents when work splits into independent parts (several repositories, a broad search); do a handful of tool calls yourself. For search-only agents pass `model: haiku`.
- Skip brainstorming for small, clearly specified changes.
- Keep CLAUDE.md small: commands and non-obvious rules only. Put task-specific detail (recipes, style guides, background) in a project skill under `.claude/skills/<name>/SKILL.md` and leave a one-line pointer. When a CLAUDE.md you work in has grown such sections, offer to split them out.
- When a task is done (shipped, merged, or answered) and the next request is unrelated, tell me to `/clear` first.
- "Is it still running?" checks: never `pgrep -f` or `grep` a plain pattern inside `ssh host '…'`, `bash -c` or `docker exec`; the pattern is in that shell's own command line and always matches. Use `systemctl is-active <unit>`, `pgrep -x <name>` or a bracketed letter (`pgrep -f '[b]ackup.sh'`), and run the check once against an idle host before waiting on it.
- Credentials: before using one, search every vault this machine can reach (`op-find <word>`, names only). If several could fit, ask. If a login that should work fails, suspect the credential first and change no infrastructure because of it.
- Keep nothing that should last in an agent's memory: decisions go into ADRs, work into issues, rules for every repository into the conventions, everything else into the repository's docs. Asked to remember something, say where it goes.
- Replies: what changed and what's left. No preamble, no recap of the diff.
  </EXTREMELY_IMPORTANT>
