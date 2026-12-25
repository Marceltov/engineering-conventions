# Code quality: local linters and Teamscale

**Every repository has both: the local linters and formatters (Prettier, ESLint, Ruff, `gofmt` and `go vet`) catch problems in the editor and in CI before a push lands, and Teamscale is the one central analysis: findings in new code, structure limits, clones and test gaps, with a vote on every pull request. The two are set up to agree: a rule both know has the same setting in both, and what one of them owns is off in the other. Teamscale uses one shared analysis profile per language for every repository, so the same guidelines and limits hold everywhere, and every repository has a code scope for its test code with the language's test profile, whose structure limits are relaxed, not off.** Decided 2026-12-05.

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
- **The project is named after its repository, owner first:** the name is `<owner>/<repository>` exactly as on GitHub (`Marceltov/karakeep-trilium-sync`, `Spanwire/station`), the public ID the same in lowercase with `-` for the slash (`marceltov-karakeep-trilium-sync`, `spanwire-station`). One name says which repository a project is, across owners; the ID follows from the repository, so its Teamscale configuration, the CI upload and the Teamscale plugin find the project without a lookup; and two owners' repositories of the same name (two `docs`) don't collide. A project that analyses something other than one repository is out of scope. The rule holds for new projects; an existing project that is renamed keeps its old ID as an extra public ID, so links and uploads that use it keep working.
- **Teamscale's checks are mandatory; the colour says what must be fixed** (decided 2026-12-25). Whoever opens the pull request reads what _Findings_, _Test Gaps_ and _Test Coverage_ report, not only whether they passed.
    - **Red findings are fixed before the merge.** Red is for what is wrong wherever it stands: a hard-coded password, an insecure setting, a condition that can't be true. The shared profiles keep it that small.
    - **Yellow findings are the author's decision:** fix it, or leave it with a reason. Yellow doesn't count in the vote (_Ignore Yellow Findings For Votes_), and it still shows as a comment.
    - **New code is tested.** A test gap is closed with a test that checks the behaviour, not one that only runs the line. Untested new methods count in the vote, changed old ones don't (_Ignore yellow Test Gaps for voting_).
    - **At least 60 % of the changed lines are covered** (_Line coverage threshold_).
    - A red finding that is wrong at this place is marked as a false positive in Teamscale with its reason, by the repository's owner, not by the session that caused it. Only the owner merges past a red check.
    - A rule whose colour is wrong is wrong everywhere: it changes in the shared profile.
- **The vote waits for every job that uploads coverage.** Both lists name all of them, and they are written differently: _Included build jobs_ has one job per line (each line must finish; names separated by commas mean any one of them), _Partitions Required for Voting_ is one line separated by commas. A job missing in either lets the vote come before its coverage, and it reports gaps that aren't there.
- **One shared analysis profile per language, not per product:** `Conventions <Language>` for product code and `Conventions <Language> Tests` for test code, built on Teamscale's default for the language (`Conventions Go` on `Go (default)`). Every repository in that language uses them; a repository has no profile of its own and no thresholds of its own. A setting that is wrong for one repository is wrong for all of them, so it changes in the shared profile, for everyone. A profile owns only the options it changes, and its description lists every change as a dated bullet with the reason, so the profile explains itself:

    ```text
    # 5 Dec 2026 - <name>
    - Built on Go (default). depguard is off: without an allowed list it flags every import of the repository's own packages.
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

- **The pull request vote covers findings, test gaps and coverage:** _Enable Voting for Test Coverage_ is on, with a _Line coverage threshold_ of 60 %, in every repository's connector.
- **Test code always in its own code scope,** in every repository, with the language's `Conventions <Language> Tests` profile, built on `Conventions <Language>` and owning only the doubled limits. The scope's paths are the same as the connector's _Test-code path pattern_, and the product scope excludes them. Test helpers that run only under test (a fake agent, a test runner) count as test code.

## Rules out

- A rule set differently locally and in Teamscale, or on in one and missing on purpose in the other without a reason in the profile's description.
- Formatting or layout findings from Teamscale; that is the formatter's job.
- A profile of its own for one repository, or thresholds that differ between repositories of the same language.
- Editing Teamscale's default profiles, or a profile change without a dated line in its description.
- Test code analysed under the product-code profile, without a code scope of its own.
- Structure rules switched off for test code: they are relaxed, not off.
- A new Teamscale project for one repository named or with a public ID other than `<owner>/<repository>` and `<owner>-<repository>` in lowercase, or a renamed one that drops its old ID.
- A merge with a red finding, or past a red Teamscale check without the owner's word; a test without an assertion written to close a gap.
- A session that marks its own red finding as tolerated or false positive to get the check green.
- Teamscale instead of local linting, or local linting instead of Teamscale.

## Reference

Spanwire/spanwire (`Conventions JavaScript/TypeScript` and its `Tests` profile) and Spanwire/station (`Conventions Go` and `Conventions Go Tests`), set up 2026-12-05, with code scopes for test code and the connectors voting on their test jobs (`Unit Tests`, and `E2E Tests` where there is one). Comparing their local linter settings with these profiles is the next step.

The project names were decided 2026-12-24: Marceltov/karakeep-trilium-sync was the first project set up this way, and the same day the ten projects before it were renamed, each keeping its old ID (`station` is now `spanwire-station`, and `station` still works).
