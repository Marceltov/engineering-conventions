# CI writes only what a job needs

**On a self-hosted runner, a job writes nothing the runner already has and nothing it throws away: dependencies stay installed between jobs and are installed again only when the lockfile changed, caches the runner keeps are not restored, images build on the runner's own Docker daemon, test databases live on tmpfs, and coverage is recorded only by the processes it is collected from.** Decided 2026-12-11.

```mermaid
flowchart LR
  C["checkout, clean: false"] --> W["clean all but node_modules"]
  W --> K{"lockfile and Node<br/>as installed?"}
  K -- yes --> T[tests, build]
  K -- no --> I[npm ci] --> T
```

The checkout keeps `node_modules`; everything else a previous job left is cleaned, and `npm ci` runs only when what it would install changed.

## Why

A self-hosted runner's disk is a machine's own disk, and SSDs wear out by what is written to them. On 2026-12-11 Spanwire's CI wrote about 96 GB in eight hours on its runner machine, enough to use up its SSD (a QLC drive) in about three years. Measured per job from each container's cgroup, most of it was written for nothing: about 5 GB per e2e run of V8 coverage from some 220 short-lived worker processes of `next dev` that nobody read, about 1 GB per job of `node_modules` that `actions/checkout` deleted and `npm ci` wrote again from the same lockfile, 1 to 1.5 GB of `~/.npm` and browser caches that `setup-node` and `actions/cache` extracted again though the runner kept them, about 2.5 GB per image build from a fresh buildx container pulling the whole cache, and the test databases' files. After the change an e2e job wrote 3.2 GB instead of 10.6 GB, with the same tests and the same coverage. GitHub-hosted runners start empty, so the usual workflow writes everything every job; on a machine that keeps its state, it should not.

## How

1. **Keep the checkout's dependencies.** Check out with `clean: false` and clean everything else in a local action, so a report or a build a previous job left never reaches this one; install only when the lockfile or the runtime changed:

    ```yaml
    # .github/actions/workspace/action.yml
    runs:
      using: composite
      steps:
        - shell: bash
          run: |
            git clean -ffdx -e /node_modules
            git submodule foreach --recursive git clean -ffdx
        - shell: bash
          run: |
            key="$(node --version) $(sha256sum package-lock.json | cut -d' ' -f1)"
            if [ "$(cat node_modules/.workspace-key 2>/dev/null)" != "$key" ]; then
              rm -f node_modules/.workspace-key
              npm ci
              echo "$key" > node_modules/.workspace-key
            fi
    ```

    Every job of the repository checks out with `clean: false` and runs this action, jobs without an install too: one plain checkout deletes `node_modules` for the next job on that runner.

2. **Restore no cache the runner keeps.** `~/.npm`, `~/.cache/ms-playwright`, the Go build cache and the toolchains stay in the runner's container between jobs. Restore them (`setup-node`'s `cache:`, `actions/cache`) only on GitHub's runners: `if: runner.environment == 'github-hosted'`. Install steps that check what is there (`npx playwright install --with-deps chromium webkit`) run every time and download only what is missing.

3. **Build images on the runner's own daemon.** `docker/setup-buildx-action` with `driver: docker`, without `cache-from`/`cache-to: type=gha`: the layers stay in the runner's daemon for the next build there, until the runner's prune removes old build cache.

4. **Test databases on tmpfs.** A database service whose data is thrown away with the job keeps it in memory: `options: --tmpfs /var/lib/postgresql` for Postgres. Mind the runner's memory: the database's size counts against it.

5. **Coverage only from the processes it is collected from.** `NODE_V8_COVERAGE` is inherited by every Node process below the one it is set for, and each writes its own file with a copy of every source map it loaded. When only one process matters (the server, not its workers), remove the variable inside that process before it forks: a module loaded through `NODE_OPTIONS --import` that runs `delete process.env.NODE_V8_COVERAGE` in that process keeps its own coverage (Node read the variable at start) and gives its children none. Check the report covers the same lines before and after.

6. **Measure before cutting.** Per job and step, from each container's cgroup (`io.stat`, the physical disk's line only: inside a guest every device-mapper layer counts the same write again) against GitHub's step times. A step that writes gigabytes it then deletes is the target.

## Rules out

- `actions/checkout` with the default `clean: true` in a repository whose jobs keep dependencies on a self-hosted runner, and `clean: false` without cleaning the rest.
- `npm ci` (or another full install) on every job when the lockfile and the runtime are unchanged on that runner.
- A cache restore of something the self-hosted runner already keeps.
- A fresh buildx container with a remote cache for every image build on a self-hosted runner.
- Test databases on the runner's disk when they are thrown away with the job.
- Coverage written by processes the report filters out.

## Reference

Spanwire/spanwire: [#280](https://github.com/Spanwire/spanwire/pull/280) and its ADR 0063, on the runners of [A runner machine for each organization](ci-runners.md), since 2026-12-11.
