# The loop

What a written observe-orient-decide-act turn contains, and what does not
count as a turn.

## The four parts, written

| Part | Writes | Common failure |
| --- | --- | --- |
| Observe | Only facts that arrived since the last turn | Restating old facts as if new |
| Orient | Which hypotheses and candidates the facts favour, and why | Conclusions with no pointer to the facts |
| Decide | The cheapest discriminating action | Choosing the most impressive action |
| Act | The action done, or why it is not authorised | Implies execution that did not happen |

## What is not a turn

- A restatement of the previous turn with better wording.
- A decision with no observation behind it. (Deciding under uncertainty is
  allowed — recording the uncertainty is part of the turn.)
- An act step that reports a result never observed. If the action did not
  run, write the plan instead of the outcome.

## The update record

Every turn closes with three lines:

```text
belief before: <ranked hypotheses, in order, with qualitative confidence>
what arrived:  <the observations, and their sources>
belief after:  <the new ranking, and the move: low / medium / high, with one reason>
```

"Nothing moved" is a legal entry for `belief after` — and a result in its own
right: it says the observation was expected under both leading hypotheses, so
the next turn needs a more discriminating action, not more volume.

## When the loop is stuck

If three turns produce no new observation, the loop is not slow — it is
blocked. Name the missing observation and what blocks it. Buying a cheaper
observation beats another written turn.

## Relation to verification

The loop constructs and revises; it does not certify. When a built answer
reaches a state where a verifier can check it against the world, hand the
claim classes and confidence discipline of the `invariance` skill to the
check: an answer can be built here and audited there.
