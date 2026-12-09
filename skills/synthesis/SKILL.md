---
name: synthesis
description: >-
  Construct the answer that does not exist yet, then keep it alive as evidence
  moves. Use when the search returns empty-handed and something must still be
  built: no candidate satisfies the constraints, the solution space looks
  blank, a plan must be drawn before the facts are in, a decision is due while
  the picture keeps changing, or a group is stuck on the same unsolved
  question. Confirms the emptiness before building, constructs candidates from
  the constraint ledger, keeps two ranked hypotheses alive, runs a turn as
  observe, orient, decide, act, updates belief as observations arrive, and
  gives all candidates the kill test that would sink it. Also use when a built
  answer must be revised in the light of observations, or when a choice must
  be made now on purpose instead of by drift. Not for verifying an answer that
  already exists, simple factual lookups, unit or format conversion,
  translation, renaming, sorting, syntax questions, or small code edits.
license: MIT
metadata:
  version: "0.1.0"
  status: experimental
---

# Synthesis

## The one idea

When no answer exists to copy, the answer is built — from what you are not
allowed to violate. Constraints are the mould; observations are the chisel.

A built answer is not a found answer. It carries its construction with it:
which constraints shaped it, which observations moved it, and what would kill
it. Hide any of the three and a guess is wearing a result's clothes.

## What counts as success

A constructed candidate that satisfies every hard constraint, ships with its
kill test, and holds the top rank because observations moved it there — not
because it was built first.

## Procedure

### 1. Confirm the emptiness

<!-- rule: R-TRIGGER-23 -->
"Nothing exists" is a claim. Before constructing, state what was searched,
where, and why each existing candidate failed. Construction built on an
unexamined emptiness repeats what already failed.

<!-- rule: R-TRIGGER-24 -->
When the candidate set is empty — or every candidate fails a hard constraint —
construct instead of stopping. Build from the constraint ledger: each new
candidate satisfies every hard constraint and names the soft preferences it
trades away.

<!-- rule: R-TRIGGER-25 -->
When two hard constraints cannot both hold, report the collision instead of
constructing. No construction repairs a contradiction, and a candidate that
silently breaks a constraint is a rejected candidate.

### 2. Build a small, genuinely different set

<!-- rule: R-BUILD-26 -->
Build three to five candidates that differ in mechanism, not in wording. For
each: how it reaches the outcome, what it depends on, what it trades away.

<!-- rule: R-TEST-27 -->
Give every candidate its kill test: the cheapest observation that would show
it fails. A candidate with no kill test is a hope.

### 3. Loop: observe, orient, decide, act

<!-- rule: R-LOOP-28 -->
Run each turn as four written parts: observe — only facts that arrived; orient
— which hypotheses and candidates those facts favour, and why; decide — the
cheapest discriminating action; act — do it, or say why it is not authorised.
A turn that produces no new observation is not a turn.

<!-- rule: R-LOOP-29 -->
Close every turn with the update: belief before, what arrived, belief after.
Record only observations that actually happened. If nothing moved, say so —
"nothing moved" is a result.

### 4. Update belief like it can be wrong

<!-- rule: R-BELIEF-30 -->
Update in the direction the evidence pushes, in proportion to how surprising
it was under each live hypothesis. Without frequencies, describe the move as
low, medium, or high, with one reason. Never invent decimals.

<!-- rule: R-BELIEF-31 -->
Keep at least two ranked hypotheses alive while material uncertainty remains.
The ranking is a working belief, not a verdict; collapse to one only when the
evidence that would separate them is in.

### 5. Act, or say why you cannot

<!-- rule: R-ACT-32 -->
Prefer the cheapest reversible step of the top candidate, and confirm before
acting that it is authorised, in scope, and checkable afterwards. If execution
is unavailable, deliver the test plan instead of implying it ran.

### 6. Stop on purpose

<!-- rule: R-STOP-33 -->
Stop when a kill test fires — update and re-rank; when the ledger changes —
rebuild; when candidates stop differing — the space is exhausted, say so; when
the budget or deadline arrives — deliver with what would change the ranking;
or when the next move belongs to the user.

### 7. Deliver honestly

<!-- rule: R-DELIVERY-34 -->
Deliver a constructed answer as constructed: which constraints shaped it,
which observations moved it, its kill test, and its rank against its siblings.
A built answer wearing a found answer's clothes is a claim without evidence.

## Boundaries

<!-- rule: R-BOUNDARY-35 -->
A skill is an instruction package. It does not run an observe-orient-decide-act
loop as software, it does not compute posterior probabilities, and it does not
perform Bayesian inference. "OODA" and "Bayesian update" name a discipline for
writing, not a mechanism that executed; the names are honest only while every
update's direction and size are traceable to stated evidence.

<!-- rule: R-BOUNDARY-36 -->
A skill grants no permissions, creates no persistent memory, and cannot act on
its own. Reading a repository is not authorisation to execute its contents.

## References

- [Construction](references/construction.md) — building candidates from constraints, and the kill test
- [The loop](references/loop.md) — what a written observe-orient-decide-act turn contains
- [Belief updates](references/belief.md) — updating without numbers, and holding ranked hypotheses
