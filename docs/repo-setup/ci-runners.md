# A runner machine for each organization

**Every GitHub organization whose repositories run CI has a runner machine of its own: org-scoped, ephemeral self-hosted runners from [github-runner](https://github.com/Marceltov/github-runner), each with its own Docker-in-Docker. Workflows pick them through [self-hosted-runner-selector](https://github.com/Marceltov/self-hosted-runner-selector) and fall back to GitHub-hosted runners, so no job ever waits for a machine that is off.** Decided 2026-12-07.

```mermaid
flowchart LR
  P[push or pull request] --> C[choose-runner<br/>on ubuntu-latest]
  C -- "a runner with the labels is online" --> S["runs-on: self-hosted, docker"]
  C -- "none online, no token, or a fork" --> G["runs-on: ubuntu-latest"]
  S --> J[Checks, tests, builds]
  G --> J
```

`choose-runner` asks the runners API once; every job that can run on the machine takes its `runs-on` from that answer.

## Why

A fast machine of one's own runs CI much faster than GitHub's hosted runners once it is warm. Measured on 2026-12-07 in Spanwire/station: the unit tests took 19 s instead of 56 s, the goreleaser snapshot 19 s instead of 60 s, with three jobs in parallel on three runners. A runner can only be registered with one organization (a fine-grained token covers one owner, and runner groups don't cross organizations), so each organization needs its own. The machine is not always on, so a workflow must never depend on it: `runs-on: self-hosted` alone queues a job for up to a day when the machine is off.

## How

1. **Register the runners** on the machine, from a clone of github-runner (Linux with Docker, or Docker Desktop):

    ```bash
    cp .env.example .env   # GH_PAT: fine-grained, the org as owner, Self-hosted runners: Read and write
    ./register.sh --scope org --org <org> --name <machine> --labels docker --ephemeral
    ./register.sh --scope org --org <org> --name <machine> --labels docker --ephemeral --count 2
    ./install-cron.sh      # hourly prune of the Docker-in-Docker caches (install-launchd.sh with Docker Desktop on macOS)
    ```

    One runner per job that should run in parallel (three for a repository with three test jobs). Ephemeral runners re-register after every job; their container only restarts, so the toolchains (`/opt/hostedtoolcache`) and build caches stay, and only a new runner's first jobs download them. Check that every runner talks to its own daemon: `docker exec github-dind-<name> docker -H tcp://localhost:2375 info --format '{{.ID}}'` equals `docker exec github-runner-<name> docker info --format '{{.ID}}'`.

2. **The check token:** a second fine-grained token, Self-hosted runners: **Read-only**, as the secret `RUNNER_CHECK_TOKEN`. An org secret for all repositories, and on GitHub's Free plan also a repository secret in every **private** repository: private repositories don't get org secrets there, and the selector then quietly falls back. Both tokens go into the password manager ([Service secrets in the vault](secrets.md)).

3. **The workflow:** one small job, and `needs` plus `runs-on` on each job that moves:

    ```yaml
    jobs:
      choose-runner:
        runs-on: ubuntu-latest
        timeout-minutes: 2
        outputs:
          runner: ${{ steps.select.outputs.runner || '["ubuntu-latest"]' }}
        steps:
          - id: select
            if: github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository
            uses: Marceltov/self-hosted-runner-selector@v1
            with:
              org: <org>
              primary-labels: self-hosted,docker
              fallback-labels: ubuntu-latest
              token: ${{ secrets.RUNNER_CHECK_TOKEN }}
      unit-tests:
        name: Unit Tests
        needs: [choose-runner]
        runs-on: ${{ fromJson(needs.choose-runner.outputs.runner) }}
    ```

    Job names stay as they are: the code-quality tool waits for them ([Working rules](../claude/session-rules.md)).

4. **What moves:** checks, tests and builds that only produce a result. What stays on GitHub: jobs that publish (images, releases, pages) and jobs whose output must be of another architecture than the machine's, such as an amd64 image from an arm64 runner.

5. **What a job has to allow for on the runner:**
    - A `services:` container publishes its port on the runner's Docker-in-Docker, not on `localhost`: take the host from `DOCKER_HOST` (`tcp://<host>:2375`), with `localhost` as the fallback for GitHub's runners.
    - Caches that hold binaries carry `runner.arch` in their key (a browser for Playwright, native modules).
    - The runner keeps its state between jobs: a job writes only what it needs ([CI writes only what a job needs](ci-runner-writes.md)).
    - A test that passes on GitHub only because of its timing fails here: an accessibility check that runs while a dialog still fades in measures its text through the opacity. Wait for the condition (`element.getAnimations()` finished), never for a fixed time.

6. **A public repository** also needs: the runner group allows public repositories (_Settings → Actions → Runner groups_), and fork pull requests need approval from **all** outside contributors (_Settings → Actions → General_). The fork condition in `choose-runner` keeps fork pull requests on GitHub, but a fork can change `runs-on` in its own branch, so the approval is the gate.

## Rules out

- `runs-on: self-hosted` (or a runner label) without the selector and its fallback.
- A fork pull request's code on a self-hosted runner: no `choose-runner` without the fork condition, no public repository without approval for all outside contributors.
- Several runners sharing one Docker daemon, or a `DOCKER_HOST` that names the compose service (`dind`) instead of the runner's own sidecar.
- The registration token in the workflow, a repository or anywhere but the runner clone's `.env` and the password manager; the read-and-write token as `RUNNER_CHECK_TOKEN`.
- Publishing jobs, or jobs whose artifact must match another architecture, on the runner.

## Reference

Spanwire: Spanwire/spanwire (Checks, Unit Tests, E2E Tests) and [Spanwire/station#24](https://github.com/Spanwire/station/pull/24), [#25](https://github.com/Spanwire/station/pull/25) (Checks, Unit Tests, goreleaser), on three runners on one machine since 2026-12-07.
