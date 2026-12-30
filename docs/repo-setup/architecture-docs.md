# Architecture documentation

**Every project documents its architecture in the [arc42](https://arc42.org) structure, as Markdown in git: how it is built and who is responsible for what.** Decided 2026-12-30.

## Why

An ADR says why one thing was decided. Nothing said how the whole fits together, or who is responsible for something like keeping a session away from the rest of its machine, until Spanwire had to decide exactly that. A wiki would hold it, but an agent reads and changes what is in git, in a pull request.

## How

- **One repository:** the pages are in `docs/architecture/`.
- **A product of several repositories:** a repository `architecture` in its org, private when it describes closed code or open weaknesses. Each code repository's `CLAUDE.md` points to it.
- **All twelve chapters, lean.** Short chapters share a page. A chapter that doesn't apply says so in one line.
- **Built or planned.** What is built is written from the code and the ADRs; everything else is marked "(planned)".
- **Decisions stay ADRs** ([Architecture decisions](adrs.md)). Chapter 9 links to them and retells none.
- **Kept current:** a change to a building block, an interface, a responsibility or a risk changes its page in the same pull request, or links the one that does when the pages are in another repository.

## Rules out

- Architecture documented only in a wiki, a chat or a diagram tool.
- A chapter that repeats an ADR.
- A planned part written as if it were built.
- A change to a responsibility that leaves its page wrong.

## Reference

Spanwire's `architecture` repository (Spanwire/spanwire#704).
