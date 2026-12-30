---
hide:
  - toc
---

<div class="ec-hero" markdown>
<img class="ec-hero__mark" src="assets/icon.svg" alt="">

# How Marcel Bruckner builds software

<p class="ec-hero__lead">The standing rules for every repository: how an app is shaped, how code is written, how a repository is set up and which stacks it uses. Each says why it exists and what it rules out, and names a repository where it is done.</p>

[Read the conventions](#the-conventions){ .md-button .md-button--primary }
[Use them in Claude Code](plugin.md){ .md-button }

</div>

They are written for people and for Claude alike: the same pages ship as a [Claude Code plugin](plugin.md), so a session loads the ones that apply before it designs, builds, sets up or reviews code.

!!! note "The repository wins"
    A repository's own `CLAUDE.md`, values page and ADRs override these conventions where they differ. A repository that follows them says so in its `CLAUDE.md`: "Follows Marceltov/engineering-conventions; the rules here win where they differ."

!!! note "Applied in the project's context"
    Before applying a convention, look at the project: what it is (an app, a plugin for another product, a library, a script), where it runs and what it is built with. A page applies where its reason holds for that project; a stack page applies to that stack only; what a host product prescribes (a plugin's layout, its manifest, its dependency file) wins over a page. A convention left out is named once, with its reason, in the project's `CLAUDE.md` or an ADR ([V7](values.md#v7-applied-in-the-projects-context)).

## The conventions

**Architecture**

- [MCP first, one domain layer](architecture/mcp-first.md): MCP, REST and the web pages call the same framework-free domain layer; every tool result carries `guidance`.
- [MCP server for another app's API](architecture/mcp-for-another-apps-api.md): tools generated from the app's OpenAPI spec with `FastMCP.from_openapi`, toolsets and a never-exposed list, guidance in the server instructions; hand-written only without a spec.
- [One gate for every read](architecture/one-gate-for-every-read.md): privacy, scoping or spoilers are one function every read goes through.
- [One field list for every surface](architecture/one-field-list.md): a domain object's fields are listed once; MCP, REST, `openapi.json` and the checks are built from that list.
- [One data layer, the tenant in one place](architecture/data-layer.md): only the data layer talks to the database; a scope from the session applies the tenant, never each query.
- [Sign-in](architecture/sign-in.md): [Better Auth](stacks/better-auth.md) for apps with a web UI, an MCP server calls the app as the person who signed in: single sign-on with a per-person credential first, else the person's own key at the form, a shared token only with an ADR (SesaMCP for generated servers, [mcp-login-oauth](stacks/mcp-login-oauth.md) for form-login ones); backends check tokens; an email allowlist decides who signs in; API tokens from the start, REST only.
- [Selling a hosted instance](architecture/payments.md): payments only with a configured provider, behind one interface with a fake beside it; a public pricing page; webhooks become own events; access checked locally against `validUntil`; prices in the provider.

**Code**

- [Language and internationalization](code/language.md): code, logs and docs in English; every UI built for several languages, one copy module per language, in Next.js through `app/[lang]` and a proxy rewrite; a one-language content site keeps its prose in its pages.
- [Accessibility](code/accessibility.md): WCAG 2.2 AA, never colour alone, colour-blind safe palettes, keyboard and screen readers, reduced motion.
- [Icons](code/icons.md): lucide through one icons module, always next to a word, centred on its text's capitals on one baseline, arrows too (no `↗` characters); Material's icons on docs sites; the project's mark drawn for it.
- [HTTPS clients trust the OS certificate store](code/https-clients.md): `truststore`, not certifi's bundle; `node --use-system-ca`, not Node's own list.
- [Formatting and linting](code/formatting.md): 160 columns everywhere; Prettier, and Ruff for Python, from shared config files; CI checks.
- [Code quality: local linters and Teamscale](code/code-quality.md): local linters as the first gate, Teamscale as the central analysis and pull-request vote; one shared profile per language for every repository; the same setting for every rule both know; doubled structure limits for test code; projects named `<owner>/<repository>`, with the ID `<owner>-<repository>`.
- [Shared code lives once](code/shared-code-lives-once.md): code needed in a second package moves into the shared package and both use it; never copied, never an underscore name imported across packages; inside a package, a check written twice becomes one named guard or wrapper.
- [Tests keep their data in temporary directories](code/tests-temp-dirs.md): the test setup points the data directory at a temporary one for every test; nothing writes the app's real data directory.

**Repository setup**

- [CLAUDE.md](repo-setup/claude-md.md): commands, architecture and rules for every session.
- [Vision, values and roadmap pages](repo-setup/vision-values-and-roadmap.md): where a project is heading, what it stands for, and the steps.
- [Where a repository lives](repo-setup/where-a-repo-lives.md): a named product has its own org and image namespace; new projects start under the personal account.
- [Code worth keeping is on GitHub](repo-setup/code-worth-keeping.md): pushed to a repository, that is its backup; scratch work stays local.
- [Architecture decisions](repo-setup/adrs.md): MADR files in `docs/adr/`.
- [Architecture documentation](repo-setup/architecture-docs.md): arc42 as Markdown in git; a product of several repositories keeps it in an `architecture` repository.
- [Issues, pull requests and decisions](repo-setup/issues-and-ideas.md): every idea and all work is an issue, every change a pull request that names it, what was decided an ADR.
- [Working files of design and browser tools](repo-setup/tool-working-files.md): git-ignored everywhere; what lasts of a design is written into the docs.
- [Closing keywords stay in their repository](repo-setup/closing-keywords.md): `Closes #n` only for the same repository; work elsewhere is listed under "Sent upstream:", never after `fixes`.
- [Documentation site](repo-setup/docs-site.md): Material for MkDocs on GitHub Pages, each site with its own design; short READMEs.
- [Docs live with the code](repo-setup/docs-live-with-the-code.md): setup, deployment and pitfalls in the repository, changed in the same pull request; a wiki keeps concepts and pointers.
- [A service does not know where it runs](repo-setup/a-service-does-not-know-where-it-runs.md): a service's repository says what it needs and offers; server, address, proxy and sign-in live in the deploy repository.
- [Diagrams](repo-setup/diagrams.md): sequences, flows and structures as small Mermaid diagrams, in the site's palette, with a sentence of reading.
- [Charts](repo-setup/charts.md): numbers drawn as charts from the data the page holds, with the table kept as the table view.
- [Dependabot with auto-merge](repo-setup/dependabot.md): small bumps merge once CI is green.
- [A runner machine for each organization](repo-setup/ci-runners.md): ephemeral self-hosted runners with their own Docker-in-Docker per org, picked by a selector that falls back to GitHub-hosted runners; never a fork's code on them.
- [CI writes only what a job needs](repo-setup/ci-runner-writes.md): on a self-hosted runner, dependencies stay installed and are installed again only on a changed lockfile, no restore of caches the runner keeps, images on the runner's daemon, test databases on tmpfs, coverage only from the processes it is collected from.
- [CI runs the tests](repo-setup/ci-runs-the-tests.md): the whole suite, unit and end-to-end, runs in CI on every pull request; locally only the unit tests a change touches, an end-to-end spec only when CI shows it failing.
- [Releases](repo-setup/releases.md): a version tag builds the image and the release; its notes live only on GitHub.
- [Security setup](repo-setup/security.md): private reports, secret and code scanning, a daily audit, and an SBOM and provenance on every release; `SECURITY.md` says it.
- [Contributor licence agreement](repo-setup/cla.md): every non-permissive product repository takes the Apache ICLA by pull request comment, enforced by a workflow that an Actions policy allows `pull_request_target`; permissive libraries need none.
- [Deploying with Docker Compose](repo-setup/deployment.md): the server runs the published image from `compose.yaml` and one `.env` file; nothing is built there, every image follows `:latest`, and data that must survive is a bind mount.
- [Mail on a product's domain](repo-setup/mail.md): one catch-all mailbox people read, role addresses as aliases; the app logs in as that mailbox and sends from its own alias; SPF, DKIM, DMARC.
- [Operator pages](repo-setup/operator-pages.md): imprint, privacy, terms and pricing words as the operator's Markdown files named by settings; public texts in `stacks`, contracts in `legal`, the operator guide on the internal docs site.
- [Going live with a payment provider](repo-setup/going-live-with-payments.md): the test store first, the live store by settings alone; prices, terms, privacy, imprint and support public and the product texts seen on a test checkout before the provider's review; one real purchase and refund before announcing.
- [Service secrets in the vault, access in the password manager](repo-setup/secrets.md): every secret a service uses in the repository's encrypted vault, in git; 1Password only for what gets a person or Ansible in, no mirror of the vault; losing one machine loses no access; search every vault before using a credential.
- [Resource usage and capacity dashboards](repo-setup/resource-monitoring.md): host and per-container usage with stall, a credential per writer, dashboards that pick hosts and products, every panel checked per value.
- [Alerts that reach a person](repo-setup/alerting.md): every rule fired once on its real path, thresholds from a measured baseline, messages that fit the channel.
- [Every job watched on its own](repo-setup/job-monitoring.md): each job and chain step writes its own result and gets a _failed_ and a _stale_ alert; stale reads a value that exists even when the job never ran.

**Working with Claude**

- [Working rules for Claude sessions](claude/session-rules.md): small tool output, narrow reads and searches, subagents only where work splits, nothing that lasts in an agent's memory, tests that cover the change locally and the full suite in CI, CI jobs named after their coverage partition, short replies, process checks that can't match themselves; in every session from its start.
- [Causes, fixes and how much of them](claude/causes-and-fixes.md): the cause before a fix that hides it, what a fix touches is said first, no standing control without a case.
- [Long-running data jobs](claude/long-running-data-jobs.md): large moves, copies and reindexes run in the service that owns the data, from a detached wrapper on the nearest layer that survives a redeploy, resumable, with a log and a status command.
- [Publishing a plugin to the marketplace](claude/marketplace.md): pinned by commit, shipped by bumping `version`, and the plugin starts the marketplace's pin itself.

**Stacks**

- [Next.js app](stacks/nextjs.md), [SQLite](stacks/sqlite.md), [Better Auth](stacks/better-auth.md), [next-app-kit](stacks/next-app-kit.md) (sign-in, tokens, MCP, REST, migrations and their pages from one library, never copied), [mcp-login-oauth](stacks/mcp-login-oauth.md), [Python and FastMCP](stacks/python.md).

## How a page reads

Every convention has the same shape, so it can be used in a review:

1. **The rule**, in bold, in one or two sentences.
2. **Why**: the problem it solves, often an incident or a decision with its date.
3. **How**: what to do, concretely enough to follow without asking.
4. **Rules out:** what a change must not do. This is the line a review cites.
5. **Reference**: a repository where it is done right.

What these conventions stand for, and how they change, is on [What engineering-conventions stands for](values.md).
