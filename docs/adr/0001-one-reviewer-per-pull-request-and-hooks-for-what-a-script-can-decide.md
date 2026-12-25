---
status: accepted
date: 2026-12-25
decision-makers: Marcel Bruckner
---

# One reviewer per pull request, a hook for what a script can decide

## Context and Problem Statement

The plugin gives every session the working rules at its start and the pages on demand, but nothing checks the result. On 2026-12-24 a spec and a plan were merged into a repository, 23 days after a page had ruled that out. The `audit` skill compares a whole repository, and only when somebody asks. How does a session learn that its own change breaks a convention, before the merge?

## Decision Drivers

- A false alarm costs more than a missed detail: a session that gets several stops reading.
- The repository wins (V2), and a page applies only where its reason holds (V7), so most rules need judgement.
- Code quality has its authority already ([Code quality](../code/code-quality.md)).
- Tokens: the check runs for every pull request, in every repository.

## Considered Options

1. An agent that watches in the background all the time.
2. An agent that checks the diff once, when the pull request is marked ready.
3. Scripts only.
4. More text at the start of each session.

## Decision Outcome

Option 2, and a script (option 3) for the rule that needs no judgement.

- **`agents/convention-reviewer.md`**: reads the diff with fresh eyes, picks the pages it touches, checks their _Rules out_ lines and reports at most five violations, each with page, file and line, and fix. It runs on Sonnet, is told to change nothing, and leaves out what Teamscale and CI decide.
- **A hook on `gh pr ready`** reminds the session to run it, once per pull request. It does not block.
- **A hook on `git commit`** (`hooks/no-committed-specs.py`) denies a commit that takes in files from `docs/superpowers/` or `.superpowers/`. Deleting them stays possible.

A background agent would judge half-finished work (the ADR is written at the end) and use tokens to find nothing. Scripts alone can't weigh a reason. More text at the start is what had already not been enough.

### Consequences

- Good, because a missed convention shows up before the merge, with the line that settles it.
- Good, because the rule broken on 2026-12-24 can no longer be broken by a session's plain `git commit`.
- Bad, because every pull request costs about half a minute and some tokens more.
- Bad, because the reviewer is a model: it can miss a violation or be wrong, and a second run may find something else. It replaces no human review.
- Bad, because the reminder sees only `gh pr ready` typed as a command. A pull request opened as ready, marked on the website or by a script gets none; the commit block misses a commit made inside a script in the same way.
- Bad, because the block applies in every repository the plugin is active in. One that commits such files on purpose needs the user to commit them.

### Confirmation

`tests/test_no_committed_specs.py` covers the block: staged, named, added with everything, ignored, deleted. Both hooks were tried in a real session.

The reviewer ran on ten merged pull requests from six repositories on 2026-12-25, each judged as if it were open, and every finding was then compared with the code by the session that wrote the agent:

| Kind of change | Violations reported | Right | Arguable | Wrong |
| --- | --- | --- | --- | --- |
| The pull request with the committed spec and plan | 3 | 3 | 0 | 0 |
| A bug-fix round in the same repository | 1 | 0 | 1 | 0 |
| Two features in a hub's web page | 1 | 1 | 0 | 0 |
| A feature in the hub | 2 | 2 | 0 | 0 |
| Two features in a Go service | 1 | 1 | 0 | 0 |
| A conventions page | 1 | 1 | 0 | 0 |
| Two infrastructure changes | 2 | 1 | 1 | 0 |
| **Together** | **11** | **9** | **2** | **0** |

Three of the ten had none. A run took 16 to 43 seconds and 0.18 to 0.38 US dollars at API prices. The two arguable ones are a missing ADR for a hand-written sanitizer and a deviation that the repository's ADR states without a reason. What it missed was not measured.

It then ran on the pull request that adds it and found one more, rightly: this page's menu entry didn't match its heading.

If sessions start to dismiss its reports as wrong, the agent's text is tightened or the reminder goes.
