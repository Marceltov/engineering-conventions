# Deploying with Docker Compose

**A self-hosted app is deployed from its published image, with Docker Compose and one `.env` file. The server holds only `compose.yaml` and `.env`: nothing is cloned or built there, and every setting, secrets included, is in the `.env` file. Data that must survive is a bind mount; only what can be rebuilt is a named volume.** Decided 2026-10-30, storage 2026-11-23, image tags 2026-12-06.

```mermaid
flowchart LR
  M["merge to main"] --> CI{"CI: tests"}
  CI -- green --> R[("image registry<br/>app:main")]
  R -- "docker compose pull" --> S["server:<br/>compose.yaml + .env"]
  E[".env.example<br/>in the repository"] -. "copied, filled in" .-> S
```

Only an image that passed CI reaches the server; the repository gives the server two files, and the server adds its secrets to one of them.

## Why

Building on the server needs the source, a toolchain and minutes per deploy, and what runs is then not the image CI tested. Settings listed one by one in `compose.yaml` (`APP_FOO: ${APP_FOO:-}`) have to change with every new variable, in the repository and on every server, and one forgotten line silently drops a setting. One `.env` file is the one place a server's settings live. Decided while deploying questlog for the first time (2026-10-30).

A named volume sits inside Docker's own directory, so a backup of the server's data directory does not contain it, and nothing reports the gap. On 2026-11-22, narrowing a backup to the data directory found two applications whose only database was in a named volume. With a bind mount, the path in `compose.yaml` says where the data is and whether it is backed up.

## How

- **CI publishes the image.** A push to `main` publishes `ghcr.io/<owner>/<app>:main` once the tests passed; a version tag publishes the version tags ([Releases](releases.md)). The package is public, or the server logs in to the registry.
- **The image job lives in `ci.yml`**, not in a workflow of its own: it `needs:` the test jobs, so an image that failed them can't be published, and it runs on pushes only. `packages: write` is set on that job alone; the workflow stays `contents: read`. A separate workflow triggered by `workflow_run` would hang the same guarantee on an `if:` and a checkout of the right commit, would never show on the commit or run on a pull request, and handles version tags poorly.

    ```yaml
    image:
      if: github.event_name == 'push'
      needs: check
      runs-on: ubuntu-latest
      permissions:
        contents: read
        packages: write
      steps:
        - uses: actions/checkout@v4
        - uses: docker/setup-buildx-action@v3
        - uses: docker/login-action@v3
          with:
            registry: ghcr.io
            username: ${{ github.actor }}
            password: ${{ secrets.GITHUB_TOKEN }}
        - uses: docker/build-push-action@v6
          with:
            context: .
            push: true
            tags: ghcr.io/<owner>/<app>:main
            cache-from: type=gha
            cache-to: type=gha,mode=max
    ```

- **`compose.yaml` in the repository is the one the server runs:** `image:`, not `build:`; `env_file: .env`; one bind mount for `DATA_DIR`; `restart: unless-stopped`; the port.

    ```yaml
    services:
      app:
        image: ghcr.io/<owner>/<app>:main
        restart: unless-stopped
        ports:
          - "3000:3000"
        env_file: .env
        volumes:
          - ./data:/data
    ```

- **Storage follows what a loss would cost.** A database, uploads, the app's own files and keys that would have to be issued again are a bind mount inside the backed-up data directory. A cache, broker, search index or downloaded model is a named volume, and stays out of the backup.
- **`.env.example` lists every variable** with a comment: what it does, its default, whether it is required. The server's `.env` is a copy of it, filled in, readable only by its owner (`chmod 600`), rendered from the deployment repository's encrypted vault ([Service secrets in the vault, access in the password manager](secrets.md)), never committed (`.gitignore`: `.env*` and `!.env.example`).
- **A copy of `.env.example` starts as it is.** A variable whose empty value would override the image's default (`DATA_DIR`, `PORT`), and an example block that is only valid when complete (an OIDC provider), stays commented out until it is filled in.
- **Deploy and update:** put the two files in a folder on the server, then `docker compose pull && docker compose up -d`. An image watcher (Watchtower) on the server may do the same on its schedule. A server that shouldn't follow `main` follows `:latest`, the newest [release](releases.md), instead.
- **A risky update is rehearsed on a copy of the data.** One that migrates a database or moves the sign-in: back the databases up with SQLite's `.backup`, start the new image beside the running one on a copy of them with `--network none`, compare the row counts, open the pages, and only then deploy. Keep the old image under a tag of its own: after a migration, going back needs both the backup and the old image.
- **A deploy is checked signed in.** `/health` and the sign-in page say nothing about the pages behind it. The rehearsal opens them with a session row from the copy, signed with a throwaway secret so that the cookie is worth nothing on the real instance. What wasn't opened signed in is named when the deploy is reported.
- **In front:** a reverse proxy terminates TLS; the app's public address (`PUBLIC_URL`) is the proxy's.
- **Files that change together:** the app's config module, `.env.example` and the configuration docs. `compose.yaml` doesn't list variables, so a new setting doesn't touch it.
- **Every image follows `:latest`**: our own, products included, and third-party ones. A server picks up a new image with `docker compose pull`, on deploy or through the image watcher. A pin (a version tag or a digest) is an exception, stated in a comment beside it with the reason, such as a known breaking release. Going back is the backup and the previous image, kept under a tag of its own (see the rehearsal above). Decided 2026-12-06.

## Rules out

- Cloning or building on the server; `build:` in the `compose.yaml` a server runs.
- Variables listed one by one in `compose.yaml`; settings or secrets in `compose.yaml` or baked into the image.
- A committed `.env`; a variable the app reads that `.env.example` doesn't list.
- An `.env.example` whose unchanged copy overrides the image's defaults or keeps the app from starting.
- Deploying an image that didn't pass CI.
- Calling a deploy done after checking only `/health` and signed-out pages.
- A migration whose first run on real data is the deploy.
- Data that can't be rebuilt in a named volume or in a container's writable layer.
- A publish workflow separate from the tests, or `packages: write` on more than the image job.
- A pinned image tag or digest without a comment beside it saying why.

## Reference

questlog (Marceltov/questlog#15: `compose.yaml` with `env_file`, `.env.example` as the server's template); freundebuch (the image published by CI on every push to `main`). The rehearsal and the signed-in check: a private app's two deploys on 2026-11-30; the first was checked only signed out, and its account page was broken for any session a day old. The storage rule is applied in the deployed stacks; the sample `compose.yaml` files in the application repositories still have to follow.
