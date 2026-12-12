# Where engineering-conventions is heading

engineering-conventions becomes the one place every repository of Marcel Bruckner's is set up and judged from: each standing rule written once, with its reason and its limit, read by the people who build and loaded by every Claude session that works in one of the repositories. A new repository starts from it, a review cites it, and a rule that turns out wrong is changed here, so every repository learns it at once.

## Who reads it

Two readers, equally: people, on the site, deciding how to build something or whether a review is right; and Claude sessions, through the plugin, which load the working rules at every start and the pages a task needs. A page has to work for both: the rule first, then why, then how, so either reader can act on it without asking.

## What it consists of

- **The pages**: one per convention, grouped by architecture, code, working with Claude, repository setup and stacks.
- **The plugin**: the skills that read the pages, the skill that adds or changes one, the audit that checks a repository against all of them, and the working rules each session gets.
- **The repositories that follow it**: each says so in its `CLAUDE.md`, and each has its own vision, values and roadmap that win where they differ.

## Where its limits are

It is not a framework or a template that repositories must match: a page applies where its reason holds, and a repository decides where it differs. It holds nothing private: how Marcel's own servers and accounts are set up stays out of it. It is not a style guide for taste: a rule without a reason and a limit is not written.

## What follows

The values say how a rule earns its place (a reason, a limit, applied somewhere first) and that the repository wins. The roadmap moves rules out of single repositories into here, once they hold for more than one.

## Open

- Whether the roadmap timeline's hook and CSS become one shared package instead of a copy per repository (Parked on the [roadmap](roadmap.md)).
