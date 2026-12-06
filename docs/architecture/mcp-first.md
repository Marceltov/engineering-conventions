# MCP first, one domain layer

**An app is built for Claude first: every feature works over MCP before the REST API and the web pages follow. All three surfaces call the same framework-free domain layer, and every tool result tells Claude what to do next.**

This page is for apps that build their own MCP surface. A server in front of another app's API generates its tools instead: [MCP server for another app's API](mcp-for-another-apps-api.md).

## Why

The apps are AI-first: the user talks, Claude files and reads back. A feature that only the web app has can't be used the way the app is meant to be used, and three surfaces with their own logic drift apart. Guidance that lives only in tool descriptions costs context in every session, and Claude has to apply it before it knows what a call will do (freundebuch ADR 0010).

## How

- **In a Next.js app, from [next-app-kit](../stacks/next-app-kit.md):** the MCP endpoint (`defineTool`, which adds `guidance` to every result) and the REST route table that mirrors the tools come from the kit, never as a copy.

```mermaid
flowchart LR
  claude["Claude"] -- "MCP, OAuth token" --> mcp["/mcp"]
  browser["Browser"] -- "session cookie" --> pages["Pages"]
  script["Scripts"] -- "token" --> rest["/api/v1"]
  mcp --> domain["Domain layer<br/>backend/"]
  pages --> domain
  rest --> domain
  domain --> db[("SQLite")]
```

Every surface is a thin adapter over one domain layer.

- **`backend/` is framework-free** and the frontend imports it only through `backend/index.ts`. The boundary is the repository's architecture model in Teamscale ([Code quality: Teamscale](../code/code-quality.md)): no `next` or `react` inside `backend/`, no deep imports into it from `app/` or `components/`; a violation is a finding in the pull request's vote.
- **A feature lands over MCP first**: the tool, its description and what it returns. REST and the pages follow in the same or a later change.
- **Every tool result carries `guidance: string[]`**: short English instructions built from what this call did (the default day it chose, the relationship that already existed, what a merge moved). It is written only in the tool layer, so REST stays plain data. What Claude needs _before_ a call stays in the descriptions; what only matters _after_ moves into `guidance`. It is declared in each tool's `outputSchema` and tested per tool. The name is `guidance`, not `next` (a list's page cursor is usually `next`) or `instructions` (MCP's own name for the server's text, which a client may drop); renamed from `next` on 2026-11-13.
- **Tokens are bound to one surface**: an MCP token fails on REST and the other way round, and the browser cookie never works on MCP.
- **API tokens are a feature like any other**: they are created, listed and revoked over MCP too. The create result returns the token once; its `guidance` tells Claude to hand it to the person to store in the password manager, and not to repeat it.
- **Every result that names an item carries its URL in the web app**, so Claude can hand the user a link.
- **Fields are listed once** and every surface is built from that list: [One field list for every surface](one-field-list.md).
- **The REST API has a route table** from which `openapi.json` is generated and committed; CI fails when it differs.
- **After a deploy that changes tool schemas, test in a new conversation.** An open one may keep the old tool list and report "Structured content does not match the tool's output schema" although the server is fine. If a new one reports it too, it is the server.

## Rules out

- A feature only the web app or only REST has; an MCP tool that lags behind the API.
- Domain logic in route handlers, React components or the tool layer.
- `backend/` importing Next.js, React or the frontend.
- After-call guidance only in tool descriptions or server instructions, where a client may drop it.
- A tool result's guidance under any other name than `guidance`, in particular `next`, which reads as a page cursor.
- One token that works on every surface.
- Applying this page to a server in front of someone else's API: see [MCP server for another app's API](mcp-for-another-apps-api.md).

## Reference

freundebuch: `backend/`, `backend/tools.ts`, `eslint.config.mjs`, ADR 0001 (AI-first app with a built-in MCP) and ADR 0010 (tool results tell Claude what to do next). questlog follows it (ADR 0001). notefeed's `guidance` on all 13 tools (`backend/mcpguidance.ts`, notefeed/notefeed#357), where `next` was already `list_notes`' page cursor. freundebuch and questlog still name the field `next`.
