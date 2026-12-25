# Issues, pull requests and decisions

**Everything we do is written down where everyone finds it: every idea and every piece of work is an issue in the project's issue tracker, every change is a pull request that names its issue, and what was decided is an ADR.** Decided 2026-12-25; until then an idea we didn't plan to build was a discussion instead of an issue (2026-11-13).

```mermaid
flowchart LR
  T[an idea, a bug, a wish] --> I[issue, undecided]
  I --> Q{do we do it?}
  Q -- yes --> W[issue, planned]
  Q -- not now --> I
  Q -- never --> N[closed as not planned, with the reason]
  W --> P[pull request that names the issue] --> M[merged, issue closed]
  P -- what was decided --> A[ADR in the same pull request]
```

## Why

Work is done by several people and many agent sessions, on several machines. A session ends, and what was only said in it is gone: the idea, the reason, the half-finished step. An issue, a pull request and an ADR outlast it, and together they answer what is wanted, what changed and why.

Until 2026-12-25 ideas went into GitHub's Discussions, so that the issue list held only planned work. That split was one place too many: an idea had to be sorted before it could be written down, agents and boards read issues and not discussions, and the other issue trackers have no such thing. What the split was for, telling ideas from planned work, a status does better.

## How

- **An idea is filed the moment it comes up**, also in the middle of other work: what it is, what it would bring, and what is open. It needs no decision first.
- **The status says whether it is decided**, not the place: undecided until the maintainer picks it, then planned. With a GitHub Project that is its _Status_ field (_Inbox_, _Next_); without one, the label `idea` marks an undecided issue and is taken off when it is decided. Only planned work is started.
- **An idea weighed and put off** stays open and undecided, with a comment that says why not now and the date.
- **`wontfix`** is for what we decided against for good, closed as _not planned_ with the reason; the triage labels (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`) are for issues only.
- **Work without an issue gets one before the pull request**, however small; two lines are enough. An issue that is there already is used, so look first.
- **An issue for planned work holds everything needed to do it:** the decisions, the behaviour, the acceptance criteria and the scope. It never relies on a local plan or spec, which is not committed ([ADRs](adrs.md)). A tracking issue lists its steps as sub-issues.
- **Every change is a pull request**, opened early as a draft, that names its issue ([Closing keywords](closing-keywords.md)). Nothing is pushed to the default branch. A repository may name an exception in its `CLAUDE.md`, such as notes that nobody reviews.
- **Every pull request answers "what was decided?"** An [ADR](adrs.md) in the same pull request records it. One that decided nothing (a typo, a dependency update, a fix back to what the docs already say) says "No decision" in its description, so that a missing ADR is never an oversight.
- **Private things stay private:** an issue in a public repository is public. An idea about something private goes to a private repository.
- **Any issue tracker will do:** GitHub, GitLab, Gitea or Jira. One project has one, and it is named in its `CLAUDE.md` when it isn't the one beside the code.

## Rules out

- An idea, a bug or a next step that is only in a chat, a session or an agent's memory.
- Work started from an undecided issue.
- A change without an issue, or pushed to the default branch without a pull request, where the repository names no exception.
- A pull request that decided something and has neither an ADR nor the line "No decision".
- Closing an idea as `wontfix` to get it out of the list.
- An issue that can't be worked on without a file on somebody's machine.

## Reference

Spanwire/spanwire: ideas and work as issues, each change a pull request that names its issue, decisions in `docs/adr/` (more than 90). Marceltov/coordinator's ADR 0003: one GitHub Project over all repositories whose _Inbox_ is undecided and _Next_ is decided.
