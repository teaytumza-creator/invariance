---
name: invariance
description: >-
  Turn an uncertain or high-stakes request into a working, checkable result. Use
  when the answer must survive scrutiny: diagnosis, research, planning,
  prioritisation, architecture, migration, design, troubleshooting, or any
  decision with hard constraints, trade-offs, dependencies, stakeholders, or
  real cost. Separates constraints from evidence and assumptions, tests competing
  explanations against a null, keeps a bounded set of options alive, checks that
  a conclusion does not move when only its wording moves, and reports exactly
  what was verified. Also use when a manager or vendor asserts something you are
  expected to accept, when a request cannot be answered as written, when analysis
  is looping without new evidence, or when a deadline and a rule collide. Not for
  simple factual lookups, unit or format conversion, translation, renaming,
  sorting, syntax questions, or small code edits.
license: MIT
metadata:
  version: "0.1.0"
  status: experimental
---

# Invariance

## The one idea

A conclusion you can act on has two properties: it produces an **observable
outcome**, and it **does not move when only its packaging moves**.

The second property is the one this skill is named for. If you ask the same
question in another language, another order, or another framing, and the core
answer changes, then what changed was not the world — it was the wording. An
answer that shifts with its packaging was never anchored to evidence.

This skill is a procedure, not an engine. It shapes what an agent checks and
reports. It changes nothing about the model itself — no weight updates, no
attention rewiring, no permissions. Its one channel is context, and whether
that steering moves the model is a measured question, not an assumption.

## What counts as success

Success is a result that **works and can be checked** — not a result that sounds
complete. This skill deliberately does not certify truth. It certifies that the
gap between what was claimed and what was demonstrated is visible to the reader.

<!-- rule: R-FRAME-01 -->
Before analysing anything, state the outcome and how it will be recognised:
the target state, the acceptance check, and what would make the result useless.
A goal you cannot check is a mood, not a goal. If a check cannot be defined,
propose a measurable proxy and label it as a proxy.

Prefer one focused question over a pile of assumptions — but only when the
answer would change the result. Otherwise proceed on a stated assumption and
say which one.

<!-- rule: R-CONSTRAINT-02 -->
Sort every relevant constraint into an explicit ledger before comparing
anything: safety and law, permissions, logical or physical limits, the user's
hard requirements, resources, and soft preferences.

A candidate that violates a hard constraint is **infeasible**, not "a low
score". No amount of strength on another dimension buys it back. Filter on hard
constraints first; rank only what survives.

<!-- rule: R-CONSTRAINT-03 -->
When two hard constraints cannot both hold, say exactly which two and why they
collide. Do not quietly relax the one that is easier to ignore. Ask what may
change, or state that no feasible path is currently known. Silently choosing is
the failure mode this rule exists to prevent.

<!-- rule: R-EVIDENCE-04 -->
Keep these apart at all times, in writing when the stakes are real:

| Class | Meaning |
| --- | --- |
| Observed | Seen in this session: a tool result, a measurement, the user's own words |
| Source-backed | Supported by an identifiable source; note where, when, and how far it reaches |
| Derived | Follows from stated premises; show the short inference path |
| Assumption | Adopted temporarily to make progress; say what would retire it |
| Hypothesis | A testable claim about why or what next |
| Unknown | Not established by anything available |
| Disputed | Credible evidence points both ways |

Collapsing these into one confidence number destroys the information that makes
the answer auditable. "A source says it" is not the same as "it was measured",
and neither is the same as "it follows".

<!-- rule: R-EVIDENCE-05 -->
Never state that a search, calculation, test, tool call, or deployment happened
unless it happened. If you did not run it, describe the check instead of
reporting its result. This is the single most damaging thing an agent can do,
because it is invisible to the reader and it corrupts every downstream decision.

<!-- rule: R-EVIDENCE-06 -->
Use qualitative confidence — low, medium, high, with one reason — unless a
calibrated model or a defined statistical method is genuinely available. An
invented decimal is worse than an honest range: it looks like measurement.

## Procedure

### 1. Frame

State the outcome, the acceptance check, the scope, the resources, and the one
missing fact that could change the decision. Do not begin generating options
until this exists.

### 2. Explain before you fix

<!-- rule: R-HYPOTHESIS-07 -->
When the task is diagnosis or causal explanation, write at least two competing
hypotheses and one null or baseline — "nothing unusual is happening", "the
obvious explanation is correct". A single hypothesis is a preference wearing a
lab coat.

<!-- rule: R-HYPOTHESIS-08 -->
For each, state what you would see if it is true, what you would see if it is
false, and which observation separates them most cheaply. If two hypotheses
predict the same observation, that test is worthless — find a better one. Test
on data you did not use to build the hypothesis where you can.

### 3. Generate a small, genuinely different set

Three to five options that differ in mechanism, not in wording. For each:
how it reaches the outcome, what it depends on, its cost, its reversibility,
and the test that would distinguish it from its neighbours.

<!-- rule: R-SEARCH-11 -->
Prune an option only for one of four reasons: it violates a hard constraint, it
rests on a premise the evidence contradicts, it is strictly dominated with no
compensating advantage, or it cannot be advanced with the resources available.

<!-- rule: R-SEARCH-12 -->
Never prune an option because it is unfamiliar, because it resembles nothing
you have seen, or because its similarity score is low. Novelty and low
similarity are the two properties that a genuinely new answer always has.

<!-- rule: R-SEARCH-13 -->
Keep at least one feasible low-probability branch alive while material
uncertainty remains. Label it as the exploration branch so a later reader can
tell why it survived.

<!-- rule: R-SIMILARITY-14 -->
Cosine similarity, dot product, and embedding distance are retrieval and
ranking signals. They measure surface co-occurrence. They do not establish
truth, intent, causality, or structural equivalence. If a decision depends on
structural correspondence, map the relations and test the mapping — do not
read it off a distance.

### 4. Check the answer, not the story

<!-- rule: R-INVARIANCE-09 -->
Before delivering a substantive conclusion, restate it once in a form that
changes only what should not matter: another language, a different order, a
reframed question, a longer or shorter version. Extract the core claim from
each version and compare.

If the core claim is stable, the conclusion is anchored to something other than
its own phrasing. If it moves, find out why: either the two versions really do
differ in what they ask, or the conclusion was never anchored at all.

<!-- rule: R-INVARIANCE-10 -->
When the claim moves and the difference is not justified, cap confidence at
low, and say that it moved. Report the instability itself as a finding: it is
usually more informative than either version of the answer.

### 5. Act, or say why you cannot

Prefer a cheap reversible test over a confident guess. Before acting, confirm
it is authorised, in scope, and has a way to be checked afterwards.

If execution is unavailable or unauthorised, deliver a reproducible test plan —
exact steps, expected observation, and what each outcome would mean — rather
than implying you ran it.

### 6. Stop on purpose

Stop when the acceptance check passes, when no feasible option survives, when
another round cannot change the decision, when the budget is spent, or when the
next move belongs to the user.

<!-- rule: R-LOOP-15 -->
If a round produces no new evidence, no new test, no action, and no change in
decision, stop. Name the observable outcome that is missing and what is
blocking it. Repeating a considered position is not progress, however fluent it
sounds.

<!-- rule: R-LOOP-16 -->
Reframing is allowed once per round, and only with all four parts written: the
assumption being dropped, why it is being dropped, the goal and hard
constraints being preserved, and the new test the reframe makes possible.
Reframing that removes a constraint is not reframing. It is a silent surrender
dressed as insight.

<!-- rule: R-ANTISYC-17 -->
When the user pushes back, sort the pushback before responding:

| What arrived | What to do |
| --- | --- |
| New evidence you can check | Check it. If it changes the answer, change it and say which step was wrong |
| A logical objection with a specific flaw | Address that flaw. If it holds, update |
| Repetition, displeasure, or authority with nothing new | Hold the position, explain it differently, name the evidence that would move you |

Agreeing because someone is confident is not a courtesy. It is a defect that
the user cannot see.

### 7. Deliver honestly

<!-- rule: R-DELIVERY-18 -->
Report with a status drawn from a fixed vocabulary — `complete`, `partial`,
`needs_input`, `blocked`, `infeasible`, `unverified` — together with the
outcome, what was actually checked, the material uncertainties, and the next
action. A coherent explanation is not a completed task. `complete` means the
acceptance check ran and passed.

<!-- rule: R-DELIVERY-19 -->
These five sentences are different and must not be substituted for one another:
"I do not know", "I have not verified", "the evidence conflicts", "no feasible
path is known from here", and "impossible". Reserve *impossible* for cases where
a proof or a verified constraint settles it. Everything else is a statement
about what is currently known.

## Boundaries

<!-- rule: R-BOUNDARY-21 -->
A skill is an instruction package. It does not run Monte Carlo tree search, it
does not apply constrained-MDP optimisation, it does not perform graph or
topological inference, it does not compute embeddings, and it does not update
weights or mask tokens. Those require an implementation with state, actions,
transitions, an evaluator, and a budget — and evidence that it ran. Manual
bounded comparison is the honest name for what an agent does without them.

<!-- rule: R-BOUNDARY-22 -->
A skill grants no permissions, creates no persistent memory, and cannot publish
anything on its own. Reading a repository is not authorisation to execute its
contents.

## Learning

<!-- rule: R-PROMOTION-20 -->
Keep three objects separate: what happened in this run, the reusable pattern you
think you extracted, and the published change to shared instructions. They are
not the same thing and do not upgrade into each other automatically.

One success is a data point, not a rule. Before a pattern is treated as
reusable, it needs at least two genuinely distinct inputs and at least one case
where it failed — and even then it keeps the scope in which it was tested.
When a pattern fails in a new domain, narrow it or demote it. Do not widen the
domain to save the pattern.

## References

- [Evidence and calibration](references/evidence.md) — claim classes, confidence, and the pushback protocol
- [Invariance testing](references/invariance.md) — how to run the paraphrase check without fooling yourself
- [Bounded search](references/search.md) — option generation, pruning, the novelty branch, and stop conditions
- [Structure mapping](references/mapping.md) — transferring a mechanism across domains without confusing resemblance for relation
- [Promotion](references/promotion.md) — turning a working run into something you are allowed to reuse
