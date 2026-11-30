# Better Auth

**An app with a web UI and its own users signs in with [Better Auth](https://better-auth.com), set up stricter than its defaults: links, codes and tokens stored hashed, no session tokens as bearer tokens, telemetry off, and its tables in their own SQLite file.**

## Why

Better Auth is an open-source (MIT) library that runs in the app's process: accounts, sessions, magic links, email codes, passkeys, any OpenID Connect provider, and an OAuth server for MCP clients. It keeps sign-in code out of each app. Some of its defaults are weaker than these conventions, so each app sets them. The architecture is on [Sign-in](../architecture/sign-in.md).

## How

- **Database:** its own file, `DATA_DIR/auth.sqlite`, next to the app's data. The app's tables carry Better Auth's `user.id` as the user id; deleting a user deletes their data in an `after` hook.
- **Sign-in methods:** OpenID Connect providers from the app's own env vars (`<APP>_OIDC_<NAME>_ISSUER`, `_CLIENT_ID`, `_CLIENT_SECRET`, `_LABEL`), built-in providers for Google, Apple and GitHub (`<APP>_OIDC_GITHUB_CLIENT_ID` and `_CLIENT_SECRET`, no issuer), `genericOAuth` for the rest; every configured provider is a button on the sign-in page; magic link (`magic-link`), always on, and email code (`email-otp`), both sent through the app's SMTP settings (`<APP>_SMTP_URL`, `<APP>_SMTP_FROM`), only to emails on the allowlist; passkeys (`@better-auth/passkey`), added while signed in.
- **Allowlist:** a `databaseHooks` check on user and session creation refuses any email not in `<APP>_ALLOWED_EMAILS` (addresses and `@domain`), and refuses everyone when the list is empty.
- **API tokens:** the `api-key` plugin, keys hashed, with a name, permissions for the scope and an expiry; a key never becomes a session. The REST routes check it; `/mcp` refuses it.
- **Tests:** end-to-end setup creates the user and the session through Better Auth's server side (`auth.$context`'s internal adapter) and stores the signed session cookie for the browser; no provider runs in tests.
- **MCP:** `@better-auth/mcp` with `@better-auth/cimd`; tokens bound to the MCP resource. Dynamic client registration only when a client needs it (claude.ai does).
- **Backends:** the `jwt` plugin; backends check its tokens against `/api/auth/jwks`.
- **Identity:** verified email by default, with `trustedProviders`; `disableImplicitLinking` when a second sign-in must be linked by hand.
- **Settings that differ from the defaults:**
    - `storeToken: "hashed"` for magic links and `storeOTP: "hashed"` for email codes;
    - no `bearer` and no `device-authorization` plugin: Better Auth stores session tokens in plain text, and without the `bearer` plugin a copied one is useless, because the cookie must carry a signature made with the secret;
    - an email holds only a code during an MCP or script sign-in;
    - telemetry stays off (nothing sets `telemetry.enabled` or `BETTER_AUTH_TELEMETRY`);
    - the secret comes from the app's own env var and is passed in.
- **A refused sign-in says why.** A provider that refuses a sign-in sends `error` (and optionally `error_description`) back to the callback, and Better Auth passes
  it on to `errorCallbackURL` as `?error=`. The sign-in page shows that code and the server logs it with the provider's name, so a misconfigured provider
  shows in the app's own logs, not only in the provider's.
- **Pages:** Better Auth ships none. A Next.js app takes the sign-in, consent and account pages from [next-app-kit](next-app-kit.md) and dresses them; any other app builds them in its own design, against Better Auth's client.
- **Some calls need a fresh session.** `listSessions` and adding a passkey answer 403 `SESSION_NOT_FRESH` once the session is a day old (`session.freshAge`), while a session lives for weeks. A page that opens with any session never depends on such a call; an action that needs one says "sign out and in again" in words.
- **Test with an old session.** Every test that signs in has a session seconds old, so it can't see this: on 2026-11-30 an account page passed every test and failed for everyone who hadn't signed in that day. One test per signed-in page ages its session first:

    ```ts
    const { adapter } = await auth.$context;
    const where = [{ field: "userId", value: userId }];
    await adapter.updateMany({ model: "session", where, update: { createdAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000) } });
    ```

## Rules out

- Hand-written sign-in, session or OAuth code next to Better Auth.
- The `bearer` or `device-authorization` plugin.
- Plain-text magic links or codes; telemetry turned on.
- Better Auth's tables in the app's data file.
- A signed-in page tested only with a session made seconds before, or one that can't open with an old session.
- A failed provider sign-in that ends on a generic error and leaves no line in the app's log.

## Reference

next-app-kit (Marceltov/next-app-kit#22: the account page with an old session); questlog ADR 0004 (sign-in with Better Auth, in its own SQLite file); noticebox ADR 0002 (several providers, an email allowlist, API tokens).
