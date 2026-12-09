# Construction

How to build candidates from a constraint ledger, and why the kill test comes
with the candidate rather than after it.

## The ledger first

Separate the input into two columns before building anything:

| Column | Meaning | Failure mode |
| --- | --- | --- |
| Hard constraint | Safety and law, permissions, logical or physical limits, the user's non-negotiables, resources | Violating one makes the candidate **infeasible** |
| Soft preference | Cost, comfort, taste, speed, familiarity | Traded away, with the trade named |

A candidate that violates a hard constraint is not a weak candidate. It is not
a candidate.

## The empty-space case

The trigger fires when the search comes up empty. That emptiness itself is a
claim, so it goes first: what was searched, where, and why each existing
candidate failed. Three common shapes of failure:

1. **Wrong space** — the searched candidates all cluster in one region. The
   construction step deliberately builds outside the cluster.
2. **Hidden constraint** — a hard constraint nobody wrote down was rejecting
   everything. Surface it, then build against the full ledger.
3. **True contradiction** — two hard constraints cannot both hold. Report the
   collision (`R-TRIGGER-25`); construction cannot repair it.

## Building

Three to five candidates, each differing in **mechanism** — the way it reaches
the outcome — not in wording. For each candidate write one line per question:

- How does it reach the outcome?
- What does it depend on?
- What soft preferences does it trade away?

## The kill test

For each candidate, write the cheapest observation that would show it fails.
The kill test is part of the candidate, not a later chore: a candidate that
cannot say what would kill it is a hope, and hopes do not belong in a ranking.

A good kill test is:

- **Cheap** — a reading, a small experiment, a question to one person;
- **Discriminating** — the outcome differs between candidates, not just
  between "works" and "broken";
- **Specific** — it names the observation, not the feeling ("if the p99 stays
  under 200 ms with the extra hop, this candidate is dead").

## Worked micro-example

Ledger: hard — must work offline; hard — no new server; soft — prefers the
existing UI toolkit.

Search came up empty (nothing in the codebase handles offline queues).
Construction: (a) client-side queue with retry, (b) export/import file handoff,
(c) SMS fallback channel. Each trades a different soft preference (b drops the
UI toolkit, c drops the channel uniformity). Kill tests: (a) measure queue
growth after a 24 h outage, (b) count handoffs abandoned mid-transfer,
(c) measure SMS delivery latency in the target region. None of these is
verified yet — the example shows the shape, not the result.
