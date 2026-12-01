# Working files of design and browser tools

**The working folders of design and browser tools are git-ignored in every repository. What lasts of a design, its description and its tokens, is written into the docs.** Decided 2026-12-01.

## Why

Three repositories had committed such a folder: mock-ups, explorations, check screenshots and the tool's metadata. Formatters and class scanners needed an exception for it, and other repositories had their own, different ignore lines. Only the description of the design and its tokens were ever read again.

## How

`.gitignore`:

```gitignore
# Design and browser tools' working files; a design that lasts is written in docs/.
.open-design/
Open Design/
.playwright-mcp/
```

The description of a design and its tokens go to `docs/design/` (`DESIGN.md`, `tokens.css`), or, where a docs site is built from `docs/`, to its internals pages. A machine's global ignore file may list the same folders as well; it doesn't replace the repository's own lines, which hold for everyone.

## Rules out

- A committed `.open-design/`, `Open Design/` or `.playwright-mcp/`.
- A design whose only description is in a tool's working folder.

## Reference

Applied in [3D-Bruckner/portfolio#44](https://github.com/3D-Bruckner/portfolio/pull/44) and [Gamepanion/gamepanion#163](https://github.com/Gamepanion/gamepanion/pull/163) (2026-12-01).
