# Sign-in

**An app with a web UI and its own users signs in with [Better Auth](../stacks/better-auth.md). An MCP server in front of another app makes every call in that app as the person who signed in, in this order of preference: single sign-on that yields a per-person credential for the app, renewed so nobody reconnects; where the app has no such way, the person's own key or password entered at the server's form; one access token shared by everyone only as an exception written down in an ADR. Generated servers sign in with [Sesamcp](https://sesamcp.marceltov.de/)'s built-in login; a hand-written FastMCP server whose login is a form checked by the service behind it signs in with [mcp-login-oauth](../stacks/mcp-login-oauth.md). A backend never signs anyone in: it checks the token it is given.**

## Why

Sign-in is security code, and less of our own is better. Better Auth already does accounts, sessions, magic links, email codes, passkeys, any OpenID Connect provider and an OAuth server for MCP clients. mcp-login-oauth exists for the case Better Auth can't cover: an MCP server in front of another service (Trilium, Paperless, InvoiceNinja), where the login is that service's own and the grant carries its credentials. Decided 2026-10-30 (questlog ADR 0004). On 2026-11-10 (noticebox ADR 0002) API tokens moved from "when the first script needs one" to "from the start", magic links became the default sign-in, and an allowlist became the rule for who may sign in, because a provider like GitHub or Google lets anyone on the internet finish a sign-in.

An MCP server, or any service that calls another app on someone's behalf, is only honest about who did what when the app sees that person. With one shared token the app shows one user for everyone: its history, its rights and its audit trail say nothing, and whoever reaches the server acts with the token's rights. Decided 2026-12-04, for every repository, after Sesamcp made a per-person credential possible even for an app that takes no token of the identity provider (Mealie, Sesamcp ADR 0009, v0.5.0).

## How

- **In a Next.js app, from [next-app-kit](../stacks/next-app-kit.md):** everything described here comes from the kit, never as a copy: the Better Auth setup, the allowlist, API tokens, the OAuth server for MCP clients, and the sign-in, consent and account pages.

```mermaid
flowchart LR
  browser["Browser"] -- "HttpOnly cookie" --> next["Next.js + Better Auth"]
  claude["MCP client"] -- "OAuth" --> next
  script["Script"] -- "OAuth or API token" --> next
  next -- "Bearer JWT, 5–10 min" --> py["Python backend<br/>(optional)"]
  py -. "public keys /jwks" .-> next
```

The sign-in lives in the Next.js app; anything behind it only checks tokens.

- **Web UI: backend-for-frontend.** The browser holds only Better Auth's `HttpOnly` session cookie and talks only to Next.js. When a separate backend exists, a Next.js route forwards the request with a short-lived JWT for the signed-in user. No token reaches the browser and there is no CORS.
- **MCP clients** sign in through OAuth at the app (`@better-auth/mcp`), with tokens bound to the MCP resource (RFC 8707).
- **Magic link by default:** every app with a web UI signs people in by magic link, sent through the app's own SMTP ([Mail](../repo-setup/mail.md)), so it needs no outside provider to be usable. Providers are added on top.
- **Several providers, configured by env vars:** each OpenID Connect or built-in provider the app's env names becomes a button on the sign-in page (names on [Better Auth](../stacks/better-auth.md)).
- **Who may sign in is an allowlist:** `<APP>_ALLOWED_EMAILS`, addresses and `@domain` entries. Only a verified email on the list gets in; an empty list lets nobody in. The provider doesn't decide this.
- **Scripts** sign in like MCP clients, once through OAuth in a browser, with tokens bound to the API, or use an **API token**, from the start:
    - it belongs to a person and acts as that person; it has a name, a scope (`read` or `read+write`) and an expiry (90 days by default, at most a year, or none when chosen explicitly);
    - it is stored hashed and shown once; the list shows its last use, and it can be revoked;
    - it works on the REST API only, never on MCP or as a browser session;
    - it is created, listed and revoked in the app's settings and over MCP ([MCP first](mcp-first.md)).
- **Tests and local development need no provider.** End-to-end tests create a user and a session through Better Auth before they run and hand the cookie to the browser; unit tests call the domain layer with a user id. A dev-user env var may sign a developer in without a provider, and the app refuses to start with it in production.
- **A backend** (Python or anything else) checks each JWT against the app's public keys: signature, issuer, audience, expiry. It takes the user id from the token and refuses any request without one, also from inside the network. Each kind of client gets its own audience. Access tokens live 5 to 10 minutes because a JWT can't be revoked before it expires.
- **During an MCP or script sign-in, an email holds only a code**, never a link: a link would let someone who started a sign-in with your address finish it when you click the genuine mail.
- **A person is their verified email by default**: a second sign-in joins an account only when the provider says `email_verified: true` and is trusted for it.
- **Sign-in data lives in its own SQLite file** next to the app's database, so backups and exports of the user's data hold no sessions or tokens.

### MCP servers in front of another app

```mermaid
flowchart LR
  claude["MCP client"] -- "OAuth, the server's own token" --> server["MCP server<br/>(Sesamcp)"]
  server -- "1. single sign-on" --> idp["Identity provider"]
  server -- "1. per-person token from the sign-in, or 2. the person's own key from the form" --> app["The app"]
```

The person signs in at the server; every call reaches the app with that person's credential, never a shared one. This holds for any service that calls another app on someone's behalf, not only MCP servers: each person has their own login in the app, and the app sees who did what, with that person's rights and history. The server takes the first of these the app allows:

1. **Single sign-on that yields a per-person credential for the app.** Either the server mints one for the person from the sign-in, or the app is the sign-in itself (its own OAuth, "connected apps"). The credential is made again before it expires and when the app answers 401, so nobody has to reconnect. Mealie, for example, makes a session token for a user name and a shared secret (its reverse-proxy login); Sesamcp asks for one after the sign-in with `login.oidc.credential` and renews it with `renew: true`. The shared secret stays with the server and the app, and the app's port is not reachable from where the server is published ([the example](https://github.com/Marceltov/sesamcp/blob/main/docs/examples/mealie-oidc.yaml)). An app that is its own OAuth server signs in with `login.app`.
2. **Only where the app offers no such way: the person's own credential at the server's sign-in form,** an API key or a password, checked against the app (`login.verify`, `login.exchange`). No single sign-on in front: the app's own key decides what the person may do anyway, so a sign-on step adds a second login and nothing else.
3. **A single shared access token only as the written exception:** when the app offers really no per-person way. Then the repository's ADR says so and why, and the config and its docs say it is shared.

Generated servers sign in with Sesamcp's built-in login: what it guarantees is [What Sesamcp stands for](https://sesamcp.marceltov.de/values/), V1. A hand-written FastMCP server whose login is a form checked by the app uses [mcp-login-oauth](../stacks/mcp-login-oauth.md); the grant it carries is that person's credential.

Settings for Better Auth are on [Better Auth](../stacks/better-auth.md); the library for form-login servers on [mcp-login-oauth](../stacks/mcp-login-oauth.md).

## Rules out

- Hand-written OAuth, session or magic-link code in an app.
- A backend that runs its own sign-in or trusts a forwarded user id without a token.
- Tokens in the browser's JavaScript, in `localStorage` or in a URL.
- A magic link during an MCP or script sign-in.
- An app with a web UI whose only way in is an outside provider.
- Joining two sign-ins on an unverified email.
- A sign-in open to every account a provider has, or an allowlist that lets everyone in when it is empty.
- An API token that works on MCP or as a browser session; an API token stored in plain text.
- A test-only or dev-only way in that the production image accepts.
- A long-lived access token for a backend.
- An MCP server, or any service calling another app on someone's behalf, that makes its calls with one token shared by everyone while the app has a per-person way; a shared token without an ADR that says why.
- A sign-in in which the app only learns who signed in and a service key makes the calls.
- A single sign-on in front that only collects the app's own key afterwards, where the key alone at the server's form would do.
- The person's own key or password at a form where the app allows a per-person credential from single sign-on.
- Falling back to a shared token when a person's credential is refused or can't be renewed.
- A per-person credential that ends without being made again where the app allows it, so people have to reconnect.

## Reference

questlog ADR 0004 (sign-in with Better Auth, in its own SQLite file); noticebox ADR 0002 (several providers, an email allowlist, API tokens from the start, also created over MCP); mcp-login-oauth, the OAuth server for form-login FastMCP servers. Per-person credentials: Sesamcp's [values](https://sesamcp.marceltov.de/values/) (V1), [ADR 0009](https://github.com/Marceltov/sesamcp/blob/main/docs/adr/0009-a-credential-without-the-access-token-is-made-again.md) (a minted credential is made again before it ends and on a 401, since v0.5.0) and [`docs/examples/mealie-oidc.yaml`](https://github.com/Marceltov/sesamcp/blob/main/docs/examples/mealie-oidc.yaml).
