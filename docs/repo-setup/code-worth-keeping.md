# Code worth keeping is on GitHub

**Code we want to keep lives in a git repository pushed to GitHub, and that push is its backup. One-offs and scratch work don't need to: they stay where they were made and may be lost.** Decided 2026-12-12.

## Why

A workstation for experiments was set up on 2026-12-12: notebooks, scripts and models on a machine that is often switched off. A nightly backup of its disk would have needed a job that only runs while the machine is on, and a rule for the "backup is stale" alert on all the nights it is off. Most of what is on such a machine can be had again anyway: the system comes back from configuration, packages and models download again. Only what we wrote ourselves can't, and git already keeps that, with its history, on another machine.

The line between keeping and throwing away is ours to draw: a backup of everything keeps the scratch too, and the work worth keeping is hard to find in it.

## How

- **Worth keeping** is code or a notebook we will open again, rely on, or build on: an experiment whose result matters, a script that runs more than once, an analysis we may need to repeat. Push it to a repository as soon as it is worth keeping, not when the work is done.
- **Not worth keeping:** a one-off command, a scratch notebook, a quick test. It stays local and nobody backs it up.
- **Where the repository goes:** as any new project, under the personal account until it has a name ([Where a repository lives](where-a-repo-lives.md)). A private repository is fine.
- **The working copy is a clone.** A machine where such code is written holds a clone of the repository, and its data directory is not backed up for the code's sake. The machine's own configuration comes from its configuration repository, its downloads come from their source.
- **What git doesn't hold:** large data and model files don't go into git. They come from where they were downloaded, or from a script in the repository that makes them again.

## Rules out

- A backup job for a machine only to keep code that could be in a repository.
- Code we rely on that exists only on one machine.
- Committing scratch work to a repository just because it exists.
- Large data or model files in git.

## Reference

A GPU workstation configured from a private infrastructure repository (December 2026): no backup of its disk; notebooks and experiments live in repositories on GitHub, cloned there.
