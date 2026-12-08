# Bounded search

Read this when there is more than one plausible path and choosing badly costs
something.

## Effort should track stakes

"Do as much as possible" is not a policy, and neither is "do as little as
possible". Effort is worth spending in proportion to impact, uncertainty, and
irreversibility — and worth stopping when another round cannot change the choice.

This is what *dynamic equilibrium* should mean in practice: not a fixed number
of rounds, but a decision rule that spends effort where it buys information and
stops where it does not. Anything else is a ritual with a budget attached.

## The feasible set

```text
F = { option in Options | option violates no applicable hard constraint }
```

Membership in `F` means "not ruled out yet". It does not mean "likely to work",
and it never means "ranked first". Probability requires a model; feasibility
requires only that you checked the constraints.

Rank only inside `F`. Outside it, there is nothing to rank.

## Generating options that differ

Aim for three to five, and make them differ in *mechanism*. Three variants of
"try harder" is one option described three times, and it will produce three
identical tests.

For each option, record:

| Field | Why it earns its place |
| --- | --- |
| Mechanism | How it reaches the outcome — this is what makes it distinct |
| Depends on | The evidence and assumptions it inherits |
| Cost | Time, money, tokens, goodwill |
| Reversibility | What it costs to be wrong |
| Distinguishing test | The cheapest observation that separates it from its neighbour |

The distinguishing test is the field people skip. Without it, the option set is
decoration, because there is no way to learn which one was right.

## Pruning, and the four legitimate reasons

Cut an option when it violates a hard constraint, when the evidence contradicts
a premise it needs, when it is strictly dominated with nothing in exchange, or
when it cannot be advanced with the resources at hand.

Four reasons. That is the whole list, and the shortness is the point — every
extra reason is where familiarity bias gets in.

An option is not prunable because:

- it is unfamiliar,
- it resembles nothing in your experience,
- its similarity score to the current framing is low,
- or nobody has proposed it before.

Those are properties of the option relative to *you*, not relative to the goal.
The uncomfortable consequence: the correct answer to a genuinely new problem
will usually look worse on every familiar metric until it has been tested.

## The novelty branch

Reserve roughly one slot of every five for a feasible option with low apparent
probability, and label it as the exploration branch.

The purpose is not to be adventurous. It is that the conventional options
frequently share one assumption — and if that assumption is the thing that is
wrong, a search confined to conventional options cannot discover it. The novelty
branch is the only member of the set that could.

## Stopping

Stop when the acceptance check passes, when `F` is empty, when another round
cannot change the decision, when the budget is spent, or when the next choice
belongs to the user.

Note the second and the fourth are *successful* stops. "I looked and there is
nothing feasible" is a result. "I used the budget" is also a result, provided it
is reported as one.

## What this is not

It is not Monte Carlo Tree Search, and calling it that does not make it so. A
real MCTS run needs representable states, legal actions, a transition function,
a rollout evaluator, a stopping rule, a compute budget, and a log sufficient to
reproduce the run. A prompt can supply none of those.

What a prompt can supply is discipline: a bounded candidate set, hard-constraint
filtering applied before ranking, a novelty slot, and an explicit reason for
stopping. That is worth having on its own, and naming it accurately is part of
having it.
