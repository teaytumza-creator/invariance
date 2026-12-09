# Belief updates

Updating a ranked belief without numbers, and why the ranking is never a
verdict.

## Direction and size

An update answers two questions:

1. **Direction** — which hypothesis did the observation favour?
2. **Size** — how much should the ranking move?

Size tracks surprise: an observation that was expected under every live
hypothesis moves nothing; an observation that only one hypothesis predicted
moves a lot. Write the move as low, medium, or high, with one reason. That is
the whole vocabulary.

## Without frequencies

"Bayesian" here names a discipline, not a computation. A posterior that
arrives without a prior, a likelihood, or measured frequencies is invented
precision — a decimal that looks like measurement. If you have frequencies,
use them and show them. If you do not, the qualitative move above is the
honest form.

The one rule that makes the name honest: **every update's direction and size
must be traceable to a stated observation**. An update traceable to nothing is
a mood change wearing mathematics.

## Two hypotheses, ranked

While material uncertainty remains, keep at least two hypotheses alive, in
order:

```text
1. H1 (leading) — because <last observation that favoured it>
2. H2            — because <what keeps it alive>
3. null          — nothing unusual is happening
```

The null belongs in the list. "Nothing unusual is happening" wins often enough
that dropping it makes every answer dramatic.

Collapsing to one hypothesis is allowed only when the evidence that would
separate them is in. Absence of evidence for H2 is not evidence against H2 —
unless H2 predicted an observation that did not arrive, which is itself an
observation, and a strong one.

## Revising a built answer

A built answer earns revision, not defence. When an observation contradicts
the top candidate: run its kill test result first, then re-rank. Protecting a
construction because it was expensive to build is the sunk-cost failure the
kill test exists to prevent.
