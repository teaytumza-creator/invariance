# Invariance testing

The idea from Category Theory that survives translation into practice is this:
a property is *invariant* under a transformation when it stays true after the
transformation is applied. Everything else about that theoretical machinery — the
objects, the functors, the terminal objects — is a way of talking about it that
does not fit in a text file and does not need to.

What fits is a test.

## The test

Take a claim you are about to deliver. Change one thing that should not matter.
Check whether the claim survived.

```text
claim:      "The spike is caused by connection-pool exhaustion."
transform:  translate to another language
claim':     "การกระโดดของ latency เกิดจาก connection pool หมด"
core:       same — pool exhaustion, not query latency
verdict:    invariant under language

transform:  reframe as a yes/no question
claim':     "Is it true that the pool is exhausted during the spike?"
core:       same
verdict:    invariant under framing
```

Two transforms are cheap and catch most failures: **language** and
**direction** (ask instead of assert, assert instead of ask).

## When it fails

A failed invariance check is not automatically a bug. Some of the most valuable
findings look exactly like instability:

- The two versions really do ask different questions. Then the answer *should*
  differ — and the difference is worth stating explicitly.
- One version contains an ambiguity the other resolves. That is a real finding
  about the question, and it usually changes the answer.
- The answers differ because nothing was anchoring them. That is the failure
  the test is designed to catch.

So the output of a failed check is never "discard the answer". It is "here is
what moved, and here is the best explanation for why".

## The confidence cap

When the claim moves and the difference is unexplained, cap confidence at low
and report the movement. This is the *only* rule in this reference that is
mandatory rather than advisory, because an unexplained instability is evidence
that the surrounding reasoning is inconsistent with itself.

Do not resolve the cap by choosing whichever version you prefer. The cap is a
statement about the state of the evidence, not a punishment to be argued away.

## What this test cannot do

The comparison of two paraphrases is a judgement made by the same agent that
produced them. It catches *inconsistency*, which is the common failure. It
cannot establish that a consistent answer is *correct* — a stable error passes
this test without difficulty.

That asymmetry is worth holding onto. Stability is necessary, not sufficient.
It tells you the answer was not an artefact of phrasing. It tells you nothing
about whether the world agrees.

## Relation to the rest of the skill

The invariance check is what makes the word "verified" mean something. Without
it, "I checked my reasoning" is a claim about effort. With it, there is a
specific observation — the claim did not move under a transform that should have
been irrelevant — that a reader can ask about and reproduce.

That is the whole contribution. It is small, it is checkable, and it is the
reason the skill has this name rather than a more ambitious one.
