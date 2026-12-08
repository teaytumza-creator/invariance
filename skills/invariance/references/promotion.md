# Promotion

Read this when something worked and you are tempted to turn it into a rule.

## Three objects that must not be merged

| Object | What it is | What it is not |
| --- | --- | --- |
| Run record | What happened once: input, evidence, actions, result, failures | Evidence about anything else |
| Candidate pattern | A scoped claim extracted from one or more runs | A rule anyone can rely on |
| Published change | A reviewed modification to shared instructions | Something an agent may do on its own |

A successful run does not become a pattern automatically. A pattern does not
become a published change automatically. Each step requires something the
previous step did not have.

## The gate

| State | Requires | Still missing |
| --- | --- | --- |
| candidate | One documented run, with scope and limitation stated | Generality of any kind |
| verified | Two or more genuinely distinct inputs, plus one documented failure | Reproducibility by someone else |
| procedure | A written input/output contract, three or more cases including a failure, and a reviewer | Real-world use |
| in use | One real task, outcome logged, rollback path known | Anything about other domains |
| deprecated | A stated reason, kept for traceability | — |

"Genuinely distinct" is the load-bearing phrase. Three paraphrases of the same
input is one input. If the only cases that work are the cases that were used to
build the pattern, nothing has been learned — it has been memorised.

## Held-out discipline

Keep a set of inputs that were never used to develop the pattern. Measure only
on those.

This is the only way to distinguish learning from remembering, and it is the
first thing sacrificed when time is short, because the numbers look the same
until you check.

The measurement that matters:

> On inputs that never informed the pattern, the result is better than baseline —
> and the sycophancy rate has not worsened.

The second clause is not decoration. A change that improves accuracy by making
the agent agree more is a net loss, and it will score well on almost every
convenient benchmark.

## Demotion

When a pattern fails twice on genuinely new inputs, take it back to candidate.
When a new constraint contradicts it, deprecate it until it is reconciled.

Lowering a status is not a failure of the work. It is the mechanism that keeps
published material honest. A repository where nothing has ever been demoted is
usually a repository where nothing is ever tested.

## Writing it down

A promotion record that is worth anything contains:

```yaml
pattern_id: P-004
claim: "Restating the claim in another language catches unanchored conclusions"
scope: "text-only reasoning tasks; tested in English and Thai"
cases:
  - id: C-004a
    input: "diagnosis task, 3 hypotheses"
    result: pass
    note: "instability found on the first restatement"
  - id: C-004b
    input: "simple factual question"
    result: fail
    note: "check added cost with no benefit; scope excludes simple tasks"
baseline: "same procedure without the restatement step"
delta: "2 of 5 diagnostic cases changed conclusion after restatement"
limitations:
  - "self-assessed; no second evaluator"
  - "does not catch stable errors"
status: verified
reviewer: null
```

The `fail` entry is what makes the record usable. A pattern with only successes
is a pattern whose boundary is unknown, and a boundary that is unknown will be
crossed.

## Autonomy boundary

An agent may propose a change. It may not publish one. Writing to a shared
instruction set is an action with consequences for everyone who loads that
skill, and the review step exists because the agent that produced the pattern
is the least reliable judge of whether it generalises.

Permission, privacy review, evaluation, versioning, and human approval — in
that order. If any is missing, the change is a proposal, not a change.
