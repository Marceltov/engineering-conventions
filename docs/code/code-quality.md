# Code quality: local linters and Teamscale

**Every repository has both: the local linters and formatters (Prettier, ESLint, Ruff, `gofmt` and `go vet`) catch problems in the editor and in CI before a push lands, and Teamscale is the one central analysis: findings in new code, structure limits, clones and test gaps, with a vote on every pull request. The two are set up to agree: a rule both know has the same setting in both, and what one of them owns is off in the other.** Decided 2026-12-05.

```mermaid
flowchart LR
  E["editor and local run:<br/>formatter, linter"] --> P["push"]
  P --> CI{"CI: format and lint checks,<br/>tests with coverage"}
  CI --> T{"Teamscale:<br/>findings, structure, clones, test gaps"}
  T -- votes --> PR["pull request"]
  CI -- required checks --> PR
```

## Why

A linter only sees the file in front of it and only while someone runs it; it has no history, no view across files (clones, architecture) and no idea which changed code no test ran. Teamscale has all of that, but it answers minutes after a push, which is too late to learn that a line is too long. So each does what it is good at. When their settings differ, the same line passes one and fails the other, and every pull request turns into an argument with a tool: on 2026-12-05 Teamscale's Go profile flagged every import of the station's own packages through a rule the local setup doesn't have, and test code met limits meant for product code.

## How

- **Local, as in [Formatting and linting](formatting.md):** the shared configuration files, the formatter on save, the checks in CI as required checks. They are the first gate and fix things mechanically.
- **Teamscale project per repository,** connected to the repository on GitHub, with the coverage partitions and voting jobs named as in the [working rules](../claude/session-rules.md) (`Unit Tests`, `E2E Tests`).
- **Its own analysis profile per product,** built on Teamscale's default for the language and named after the product. It owns only the options it changes. Its description lists every change as a dated bullet with the reason, so the profile explains itself:

    ```text
    # 5 Dec 2026 - <name>
    - Built on Go (default). depguard is off: without an allowed list it flags every import of the project's own packages.
    ```

- **One rule, one setting:**
    - Formatting belongs to the formatter: Teamscale's formatting and layout rules stay off.
    - A rule both have keeps the local value in Teamscale: line length 160, the naming patterns of the linter (a parameter may start with `_` where the linter allows unused ones that way).
    - A rule Teamscale reports that the local linter has too, but has off, is turned on locally, so it is caught before the push.
    - A rule that is wrong for the project goes off in the profile, with its reason in the description; not tolerated finding by finding.
    - A change to one side changes the other in the same pull request or the same day.
- **Structure limits,** the same for every product:

    | | Product code | Test code |
    |---|---|---|
    | Method length (yellow / red) | 50 / 100 lines | 100 / 200 lines |
    | File length | 500 / 1,000 lines | 1,000 / 2,000 lines |
    | Nesting depth | 3 / 5 | 4 / 6 |
    | Cognitive complexity (Go) | from 30 | from 60 |

- **Test code in its own code scope** with a profile `<Product> Tests` built on the product's profile, owning only the doubled limits. The scope's paths are the same as the connector's _Test-code path pattern_, and the product scope excludes them. Test helpers that run only under test (a fake agent, a test runner) count as test code.

## Rules out

- A rule set differently locally and in Teamscale, or on in one and missing on purpose in the other without a reason in the profile's description.
- Formatting or layout findings from Teamscale; that is the formatter's job.
- Editing Teamscale's default profiles, or a profile change without a dated line in its description.
- Structure rules switched off for test code: they are relaxed, not off.
- Teamscale instead of local linting, or local linting instead of Teamscale.

## Reference

Spanwire/spanwire (profiles `Spanwire` and `Spanwire Tests`, TypeScript) and Spanwire/station (profiles `Station` and `Station Tests`, Go), set up 2026-12-05, with code scopes for test code and the connectors voting on `Unit Tests` and `E2E Tests`. Comparing their local linter settings with these profiles is the next step.
