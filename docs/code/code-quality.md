# Code quality: Teamscale

**Teamscale is the only authority on code rules: the rules live only in its shared analysis profiles, one per language (`Conventions <Language>`, and `Conventions <Language> Tests` for test code), and its vote on the pull request (findings, test gaps, 75 % line coverage) is the gate and a required check. Locally and in CI only formatters, compiler and type checks and tests gate; autofixers may fix but never gate; no linter runs as a CI gate and no repository has a lint rule set of its own. Before a push, the change is checked by Teamscale itself, in its pre-commit analysis. A finding is never silenced in the code: a wrong one is marked in Teamscale with its reason.** Decided 2026-12-05; Teamscale made the only authority on 2026-12-06.

```mermaid
flowchart LR
  E["editor:<br/>formatter, autofixer"] --> L{"Teamscale pre-commit:<br/>the change's findings"}
  L --> P["push"]
  P --> CI{"CI: format check, compiler and types,<br/>tests with coverage"}
  P --> T{"Teamscale:<br/>findings, structure, clones, test gaps, coverage"}
  CI -- required checks --> PR["pull request"]
  T -- vote, required check --> PR
```

## Why

On 2026-12-05 both were set up to agree: the local linters and Teamscale checked rules, and every rule they both knew got one setting. It drifted at once. In Marceltov/sesamcp, golangci-lint with the options of the shared Go profile found 87 findings Teamscale never reported, and mirroring Teamscale's `cqse-*` checks in ESLint needed hand-written rules reverse-engineered from Teamscale's findings. Two copies of the rules are two sources of truth: each pull request argues with whichever one disagrees, and keeping them in step is work that never ends. So on 2026-12-06 the rules went to one place. Teamscale is the one that has history, sees across files (clones, structure, architecture) and knows which changed code no test ran; its pre-commit analysis answers before the push, which was the reason to keep linters locally.

Formatters, compilers, type checks and tests stay, because they are not a second rule set: a formatter has one right answer and rewrites the file, and a compiler or a failing test is never a matter of setting.

## How

- **Gates, locally and in CI,** and nothing else:
    - formatters, in check mode: Prettier, `ruff format --check`, `gofmt -l` (see [Formatting](formatting.md));
    - compiler and type checks: `tsc --noEmit`, `go build ./...`, `go vet ./...`;
    - tests, with coverage uploaded to Teamscale (job names as in the [working rules](../claude/session-rules.md): `Unit Tests`, `E2E Tests`).
- **Autofixers fix, they don't gate:** `ruff check --fix` and `eslint --fix` may run on save or by hand, with the shared fixer configuration and nothing a repository adds. What they report and can't fix is not acted on unless Teamscale reports it too.
- **Before a push, ask Teamscale:** its pre-commit analysis of the uncommitted change. In a Claude session that is the `teamscale:local-fix-findings` skill; people use the Teamscale plugin of their IDE. After the push, the pull request's findings and test gaps (`teamscale:pr-fix-findings`, `teamscale:pr-close-test-gaps`).
- **Teamscale project per repository,** connected to the repository on GitHub. Its vote is a required status check on `main`. _Enable Voting for Test Coverage_ is on, with a _Line coverage threshold_ of 75 %, in every repository's connector; _Included build jobs_ and _Partitions Required for Voting_ name the test jobs: the build jobs one per line, the partitions comma-separated (`Unit Tests, E2E Tests`). Teamscale doesn't split the partitions on new lines, so it waits for coverage that never comes and casts no vote.
- **One shared analysis profile per language, not per product:** `Conventions <Language>` for product code and `Conventions <Language> Tests` for test code, built on Teamscale's default for the language (`Conventions Go` on `Go (default)`). Every repository in that language uses them; a repository has no profile of its own and no thresholds of its own. A profile owns only the options it changes, and its description lists every change as a dated bullet with the reason and the evidence, so the profile explains itself:

    ```text
    # 5 Dec 2026 - <name>
    - Built on Go (default). depguard is off: without an allowed list it flags every import of the repository's own packages.
    ```

- **The profiles are mostly right; they change rarely.** A single site where a rule is wrong is marked in Teamscale as _tolerated_ or _false positive_, with the reason. A rule goes off in the shared profile only when it is objectively wrong: it flags correct code by design, shown by the findings it produced. That change gets a dated line with the evidence in the description and holds for every repository.
- **Formatting rules are off in Teamscale:** layout is the formatter's job.
- **Test functions with speaking names need no doc comment** (decided 2026-12-06), in the `Tests` profiles: Python's doc-comment rule applies to `type | (method & !nameRegex(test_.*))`, TypeScript's adds `!(method & nameRegex(test.*))`; the Go profiles have no doc-comment rule.
- **Layer boundaries are an architecture model in Teamscale, kept in the repository** (decided 2026-12-06). Which layer may import which (only the data layer touches the database, the domain layer imports no framework, pages reach the domain only through its entry module) is a file-based `.architecture` file, committed with the code; Teamscale analyses it from the repository, and a change to it shows as that commit in Teamscale's _Activity_ perspective.
    - **Named by what it shows:** the overall one is `teamscale/<repository>.architecture`; a repository may have more, one for a layer or a concern, each `teamscale/<what-it-shows>.architecture`. The name is chosen once: Teamscale can't easily rename an architecture later.
    - **Built in Teamscale, committed to the repository:** a Claude session builds or changes it through the Teamscale MCP (`uploadArchitectureAsJson` or `updateArchitecture`; `downloadArchitectureAsXml` only turns the JSON it is given into the file, so read the stored model back with `getArchitectureAssessment`), a person in the architecture editor; then it is downloaded and committed. Every export carries its time (_Exported at_), so a re-export always shows a diff: commit one only when the model changed. The committed file is the source of truth, never one left only on the server, where _Save Architecture_ would keep it under an artificial "Changed architecture" commit.
    - **Kept current as part of the work:** whoever changes the structure (adds a package or module, moves code between layers) updates the model the same way and commits it in the same pull request.
    - **Every architecture creates findings:** finding creation mode _Violation & unmatched types_. A forbidden dependency is a red finding, a file no component maps is a yellow one, so new code has to be mapped; both count in the pull request's vote.
    - **Setup, once per repository:** the connector's _Included file patterns_ cover the files: add `**.architecture` next to the code patterns. Teamscale applies a change of the included files only together with a re-analysis of the history (`reanalyze-if-required`); without it the call answers `true` and changes nothing.
    - **Where it works:** _Architecture Conformance_ is on in the shared JavaScript/TypeScript and Python profiles, with _Include 3rd-party dependencies_ on (2026-12-06), so a model can forbid a library in a layer. **Go has no architecture analysis:** Teamscale's Go profiles have no Architecture Conformance group (`Go (default)` lacks it), so a Go repository's boundaries are checked in review.

    The model:

    - **components** with include and exclude path patterns (regular expressions) that map files to them, nested where a layer has parts, and components for the libraries a layer must not use;
    - **policies** between components: an _allow_ arrow for each dependency the layering permits; anything without an arrow is forbidden, and a _deny_ arrow forbids it inside an allowed pair;
    - **the scope** the whole project's product code, test code excluded, so every product file belongs to a component.

    For the [Next.js layering](../stacks/nextjs.md): components `Pages` (`app/.*`), `Components` (`components/.*`), `Domain entry` (`backend/index\.ts`), `Domain` (`backend/(?!db/|index\.ts$).*`), `Data layer` (`backend/db/.*`), and the libraries `Next.js and React` (`next`, `react`) and `Database client`; allow `Pages → Components`, `Pages → Domain entry`, `Components → Domain entry`, `Domain entry → Domain`, `Domain → Data layer`, `Pages → Next.js and React`, `Components → Next.js and React`, `Data layer → Database client`. With no arrow from `Domain` or `Data layer` to `Next.js and React`, the domain stays framework-free; only `Data layer` reaches the database client.

- **Structure limits,** the same for every product:

    | | Product code | Test code |
    |---|---|---|
    | Method length (yellow / red) | 50 / 100 lines | 100 / 200 lines |
    | File length | 500 / 1,000 lines | 1,000 / 2,000 lines |
    | Nesting depth | 3 / 5 | 4 / 6 |
    | Cognitive complexity (Go) | from 30 | from 60 |

- **Test code always in its own code scope,** in every repository, with the language's `Conventions <Language> Tests` profile, built on `Conventions <Language>` and owning only the doubled limits and the test exceptions above. The scope's paths are the same as the connector's _Test-code path pattern_, and the product scope excludes them. Test helpers that run only under test (a fake agent, a test runner) count as test code.

## Rules out

- ESLint, golangci-lint, staticcheck, `ruff check` (without `--fix`) or any other linter as a CI job or a required check.
- A lint configuration of a repository's own: an ESLint rule set, a `.golangci.yml`, a `[lint]` selection beyond the shared `ruff.toml`, a hand-written rule that copies a Teamscale check.
- A layer boundary enforced by a linter (`no-restricted-imports`, `depguard`), or an architecture kept only on the Teamscale server instead of in the repository.
- A change to the structure (a new package or module, code moved between layers) without the matching change to the committed architecture model in the same pull request.
- An architecture that creates no findings, or none for unmatched files.
- `noqa`, `nolint`, `eslint-disable`, `//lint:ignore` or any other comment that silences a finding in the code.
- A rule switched off in a profile because one site is awkward, or without a dated line and evidence in the description.
- Pushing without the pre-commit analysis, and using pull request rounds to find out what Teamscale reports.
- A merge while Teamscale's vote is negative or missing.
- Formatting or layout findings from Teamscale; that is the formatter's job.
- A profile of its own for one repository, or thresholds that differ between repositories of the same language.
- Editing Teamscale's default profiles.
- Test code analysed under the product-code profile, without a code scope of its own.
- Structure rules switched off for test code: they are relaxed, not off.

## Reference

Spanwire/spanwire (`Conventions JavaScript/TypeScript` and its `Tests` profile) and Spanwire/station (`Conventions Go` and `Conventions Go Tests`), set up 2026-12-05, with code scopes for test code and the connectors voting on their test jobs (`Unit Tests`, and `E2E Tests` where there is one). Marceltov/sesamcp, where the second rule set drifted (87 golangci-lint findings Teamscale never reported, hand-written ESLint copies of `cqse-*` checks).
