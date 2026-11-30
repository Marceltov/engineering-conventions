# next-app-kit

**Every Next.js app takes what is not its own from [next-app-kit](https://github.com/Marceltov/next-app-kit): sign-in, API tokens, MCP, REST, migrations, and the sign-in, consent and account pages. It never copies them. The app keeps its domain, its data, its look and its own words.** Decided 2026-11-19, the pages 2026-11-30.

```mermaid
flowchart TB
  app["The app: domain, tools, pages, class names, frame"] --> ui["next-app-kit-ui<br/>sign-in, consent and account pages"]
  app --> kit["next-app-kit<br/>the parts behind them, one entry point each"]
  ui -. "types only" .-> kit
  kit --> sesamcp["Sesamcp<br/>sign-in, tokens, MCP"]
```

## Why

Several apps each carried their own copy of the same infrastructure: Better Auth with the allowlist and an emailed code, API tokens, the MCP endpoint and its OAuth server, the REST route table, the migrations runner. The copies drifted: a fix to an origin check or a refused token reached the other apps only if someone carried it over ([Shared code lives once](../code/shared-code-lives-once.md), across repositories).

The pages drifted the same way, and hold more traps than they look: a passkey can only be added within a day of signing in, a closed passkey dialog is no error, a sign-in during an MCP authorization has to go on with it, a token is shown once. Only the look differs from app to app, so the kit brings the pages without a style and the app dresses them.

## How

What the kit holds, and how each part is called, is in [its README](https://github.com/Marceltov/next-app-kit#readme), which changes with every release. Look there before writing infrastructure of any kind; this page is the rules.

**A new app** starts from the kit's `examples/minimal`. **An app with code of its own** moves over in the order of the README's "Moving an app onto the kit".

- **Install from a release,** not from npm: the app depends on the URLs of the two packages attached to one GitHub release, and the lockfile pins their hashes.
- **Two packages, one version.** `next-app-kit` is the server part and `next-app-kit-ui` the components. They are released together and move together.
- **`next-app-kit-ui` is always bundled; the kit may be external.** An app that opens its runtime from more than one bundle (an `instrumentation.ts` beside the routes) lists `SERVER_EXTERNAL` (`next-app-kit/image`) in `serverExternalPackages`. The components never go there: an external package gets another React than Next.js renders with, and the server's rendering fails.
- **Peers are exact and move with the kit:** Better Auth and its plugins, the MCP SDK, Next.js, React, better-sqlite3, kysely, zod, nodemailer. They are upgraded in the kit first. No `legacy-peer-deps`; one unit test calls `checkPeers()`.
- **The app passes what is its own:** its settings prefix, API token prefix, tools and the REST operations that mirror them, migrations, log function and name.
- **Pages:** the app writes the frame (logo, ground, layout) and one file of class names, its _look_. The kit's cards bring no class of their own. An app's own cards stand beside them in the same layout.
- **Words:** the kit has German and English and the mail in both. An app replaces single words where its own fit better ([Language and internationalization](../code/language.md)).
- **What is missing goes into the kit,** as a pull request there and a release, then a version bump in the apps: a card, a word, a class name to hang a style on, a fix. What can't be done yet is an issue on the kit.
- **The licence is AGPL-3.0,** because Sesamcp's is. Decide an app's own licence, and what it is sold under, with that in mind ([Releases](../repo-setup/releases.md), [CLA](../repo-setup/cla.md)).
- **An app not moved yet** has an issue that names the modules to move. Until then a fix made in the kit is carried over by hand.

## Rules out

- A copy of the kit's code or pages in an app, or a new app that starts from another app's copy.
- A sign-in, consent, token or account page written again because it should look different: the look is class names.
- Patching the kit inside an app (a fork in `node_modules`, a vendored file, a wrapper that changes its behaviour).
- `next-app-kit-ui` in `serverExternalPackages`, or at another version than the kit.
- An app upgrading one of the kit's peers on its own, or `legacy-peer-deps`.
- An app's domain, colours or class names in the kit.

## Reference

next-app-kit: `examples/minimal` (the smallest app, every page included), ADR 0002 (Sesamcp underneath), ADR 0004 (why the pages are in the kit, and in a second package; Marceltov/next-app-kit#17), ADR 0005 (components without styling). A private app moved all its pages over on 2026-11-30.
