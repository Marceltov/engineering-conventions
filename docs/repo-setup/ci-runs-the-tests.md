# CI runs the tests

**CI is where a change is tested; a local run is for finding a cause, not for proving a change. Every pull request runs the whole suite, unit and end-to-end, in CI, and a merge waits for it. Locally a developer or session runs only the unit tests the change touches, and an end-to-end spec only when CI shows it failing, that one spec.** Decided 2026-12-12.

## Why

On 2026-12-12 several Claude sessions worked in parallel on one machine that also hosts the self-hosted CI runners, and each ran its end-to-end tests locally: a web app server, a database container and headless browsers apiece. The machine ran out of memory, swapped onto storage it shares with other services, and stalled them all; the sessions lost their connection to the app they were driving. Every one of those runs repeated what the runners do anyway, one isolated stack per job, with limits, logs and a result the pull request shows.

A local run proves only that a test passed on one machine with its state; CI proves it on a clean one, for everyone to see. Running both costs twice and the local one decides nothing.

## How

- **The whole suite in CI.** Every test job (lint, unit, end-to-end, coverage) runs on every pull request; a merge waits until they are all green (a required check where the plan allows one). Runners and their limits: [A runner machine for each organization](ci-runners.md), [CI writes only what a job needs](ci-runner-writes.md).
- **Locally, only what the change touches.** The unit test files or packages that cover the changed code, never the full suite. A unit test you add or edit runs locally before the push, with coverage on when it closes a coverage gap.
- **End-to-end tests in CI only.** New and edited ones too: no local web app stack, database container or browser for them. Push early as a draft pull request and let CI run them.
- **A red CI job is read, not rerun blindly.** Read the failing job's log first (`gh run view <id> --log-failed | tail -n 40`). Only when the log doesn't show the cause, run that one spec locally (`npx playwright test e2e/<file>.spec.ts`), and stop its stack afterwards.
- **CI must be enough to debug from.** A failing end-to-end job uploads its traces, screenshots and the server's log as artifacts, and a spec can run on its own, so nobody needs the whole suite locally to see what broke.
- **A change to CI itself is checked in CI**, on its pull request.

The working rules every Claude session gets carry the same rule ([Working rules for Claude sessions](../claude/session-rules.md)).

## Rules out

- Running the full suite, or end-to-end tests, locally to check a change before pushing or after CI already ran it.
- Merging on a local test run when the CI check is missing, red or skipped.
- An end-to-end suite that runs only on a developer's machine, or a spec that can't run on its own.
- A README or CLAUDE.md that tells contributors to run the whole suite before every push.

## Reference

Spanwire/spanwire: Checks, Unit Tests and E2E Tests run on every pull request on self-hosted runners, and nothing merges before they are green; the sessions working on it follow the local rule since 2026-12-12.
