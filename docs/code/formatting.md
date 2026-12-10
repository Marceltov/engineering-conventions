# Formatting

**Lines are 160 columns, everywhere: every language, every configuration file, every tool and every editor.** Decided 2026-10-30.

**Prettier formats everything it can read (TypeScript, JavaScript, CSS, JSON, YAML, Markdown outside a docs site); Ruff formats Python, and `gofmt` formats Go. Prettier, Ruff and `.editorconfig` for every editor are set to 160. The configuration files are copied from this repository, and CI fails on any file a formatter would change. Linting is not a gate here: the rules live in Teamscale ([Code quality: Teamscale](code-quality.md)); `ruff check --fix` and `eslint --fix` may run as fixers, never as a check.** Linting moved to Teamscale on 2026-12-06.

```mermaid
flowchart LR
  E["editor:<br/>format on save"] --> C["commit"]
  C --> CI{"CI: prettier --check,<br/>ruff format --check, gofmt -l"}
  CI -- clean --> M["mergeable"]
  CI -- would change a file --> F["fix: prettier --write,<br/>ruff format, gofmt -w"]
  F --> C
```

The editor formats as you type; CI is the gate, so a file nobody formatted still can't reach `main`.

## Why

A formatter ends the review comments about layout, and one configuration for every repository means a diff shows what changed, not whose editor touched it. Ruff replaces Black, isort and pyupgrade with one fast tool and one file. A linter's findings are not layout: they are rules, and rules have one home, Teamscale; a second rule set next to it drifted within a day (2026-12-06, see [Code quality](code-quality.md)). 160 columns, not 80: today's screens and side-by-side diffs hold that easily, and at 80 the formatters break calls, signatures and f-strings into towers that are harder to read than the line was.

## How

- **The files**, copied unchanged from the root of [Marceltov/engineering-conventions](https://github.com/Marceltov/engineering-conventions):

    | File | For |
    |---|---|
    | [`.editorconfig`](https://github.com/Marceltov/engineering-conventions/blob/main/.editorconfig) | Every editor and Prettier: `max_line_length = 160`, UTF-8, LF, a final newline, spaces (2; 4 for Python and MkDocs Markdown) |
    | [`.prettierrc.json`](https://github.com/Marceltov/engineering-conventions/blob/main/.prettierrc.json) | Prettier: `printWidth: 160`, everything else Prettier's default |
    | [`.prettierignore`](https://github.com/Marceltov/engineering-conventions/blob/main/.prettierignore) | Leaves out the MkDocs Markdown in `docs/` (below) and the built `site/`; add the project's generated files |
    | [`ruff.toml`](https://github.com/Marceltov/engineering-conventions/blob/main/ruff.toml) | Ruff: `line-length = 160`; the formatter's defaults; the `[lint]` selection (`E`, `F`, `W`, `I`, `UP`, `B`, `SIM`, `RUF`) only as what `ruff check --fix` may fix (import order, pyupgrade, simple rewrites), not a gate |

    A project adds only what is its own (an extra ignore, a per-file exception with its reason) and keeps the shared lines as they are.

- **160 for anything else that has a line length:** Teamscale's line-length rule, a shell formatter, an editor's ruler. Nothing is set to 80 or 120.
- **What a tool can't break stays one line:** a Markdown paragraph (one line per paragraph, so the editor wraps it), a URL, a string in JSON, a license text.
- **Installed with the project**, so the lock file holds the version and Dependabot bumps it: `npm install --save-dev prettier` in a Node project, `uv add --dev ruff` in a Python one. A repository with neither runs `npx prettier@3` and `uvx ruff`.
- **Scripts:** in `package.json`, `"format": "prettier --write ."` and `"format:check": "prettier --check ."`; in Python, `uv run ruff format` and, as a fixer, `uv run ruff check --fix`. `CLAUDE.md` names them under _Commands_.
- **CI** runs `prettier --check .`, `ruff format --check` and `test -z "$(gofmt -l .)"` as required checks, next to the compiler, type checks and tests. Not `ruff check`, ESLint or another linter: Teamscale's vote is the rule gate.
- **ESLint, where a project has it, is a fixer:** `eslint --fix` with [`eslint-config-prettier`](https://github.com/prettier/eslint-config-prettier) last, so it never argues with Prettier's layout. It is not a CI job and carries no rule set of the project's own.
- **The first run is its own pull request:** format the whole repository in one commit that changes nothing else, and add that commit's hash to `.git-blame-ignore-revs`, so `git blame` skips it.
- **Not the Markdown of an MkDocs site.** Python-Markdown needs nested lists and admonition bodies indented by four spaces; Prettier re-indents lists to the marker's width and un-indents the body of `!!! note`, which breaks the page. `.prettierignore` leaves out `docs/**/*.md`; READMEs and `CLAUDE.md` are still formatted.

## Rules out

- Any line length but 160, in any tool or file type, or a project that changes the shared lines of the configuration instead of adding to them.
- Black, isort or Flake8 next to Ruff; ESLint style rules that fight Prettier.
- `ruff check`, ESLint or another linter as a CI gate, or a project's own lint selection on top of the shared `ruff.toml`.
- Formatting changes mixed into a feature's diff.
- A formatter that runs only in editors, without the CI check.
- Prettier on the Markdown of an MkDocs site.

## Reference

This repository: the four files at its root, applied to its hook (`docs_hooks/roadmap.py`), its stylesheet, script and YAML.
