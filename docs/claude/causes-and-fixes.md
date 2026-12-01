# Causes, fixes and how much of them

**Find the cause before changing anything that only hides the symptom; say what a fix touches and let the owner choose; and put up a standing control only where it has something to catch.** Decided over several cases in September and October 2026, written down 2026-12-01.

## Why

- A wedge at shutdown was to be cut short with a timeout for the whole fleet. That hides the defect everywhere and ends the signal that it is there.
- A disk filled because of a meta package. The cause was found correctly, but removing the package would have left the documented setup and orphaned a signing key; more disk was the cheaper answer.
- A plan of 875 lines and 14 credential rotations was written against a risk with no evidence. A weekly sweep was proposed for a failure seen once, which it would not have caught the time before.

## How

- **Cause first.** No shorter timeout, forced kill, retry or raised limit that makes an intermittent failure disappear. A bound on something that is really stuck is different: say why it is. Keep "observed" and "inferred" apart, and look for the decisive test.
- **The cause found is not a permission to remove it.** Say what the fix touches: packages, files, what is orphaned, what a dry run prints. "Buy headroom" is a real option when a problem grows slowly. Record the mechanism even when the fix is declined.
- **A risk without evidence** usually gets an ADR with the accepted state and a named trigger to look again. Check a finding's severity before ranking it: a credential's reach is its permissions, not its name.
- **Before a recurring job, alert, sweep or probe, ask:** how often has this happened, would it have caught the last case, is the consequence damage or delay, and does the evidence last until somebody looks? Once, no, delay or yes: write it down and stop.
- **Rejected options and dead ends** are in the ADR too. A number measured once is dated.

## Rules out

- A change that makes a failure invisible before its cause is known.
- An invasive fix applied because the diagnosis was right.
- A standing control whose last case it would have missed.

## Reference

The homelab's deployment repository (private): its ADR-0055 and ADR-0064, and risk 8 of its architecture document.
