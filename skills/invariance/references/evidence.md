# Evidence and calibration

Read this when a decision rests on claims you cannot simply look up, or when
someone is arguing with you about what is established.

## The ledger

A claim is only as good as the weakest thing it stands on. Write the chain down
when the stakes justify it.

```yaml
claim_id: C-001
claim: "The latency spike starts when traffic crosses 400 req/s"
class: observed | source_backed | derived | assumption | hypothesis | unknown | disputed
scope: "staging, 2026-12-07, single region"
source:
  what: "load test run 14"
  when: "2026-12-07T14:00Z"
  where: "dashboard export"
derived_from: ["C-000"]
confidence: low | medium | high
confidence_reason: "one run, no control condition"
would_change_if: "a second run at the same rate shows no spike"
```

The two fields that do the most work are `scope` and `would_change_if`. A claim
with no scope is usually a claim someone wants to be universally true. A claim
with no falsifier is usually a belief someone wants to keep.

## What each class can carry

| Class | Can carry | Cannot carry |
| --- | --- | --- |
| Observed | A statement about what happened here | A statement about what always happens |
| Source-backed | A statement the source actually makes | A statement the source merely implies |
| Derived | A conclusion from stated premises | Anything its premises do not reach |
| Assumption | Progress, while labelled | Any conclusion the user would reject if they knew |
| Hypothesis | A test worth running | A answer to deliver |
| Unknown | An honest gap | Silence — write it down |
| Disputed | A decision with the disagreement named | A false average of two incompatible findings |

## Confidence without pretending to measure

Use words unless you have a calibrated model, a defined reference class, or an
explicit statistical method. When you do use a number, say what it is a
probability *of* and how it was produced.

Three rules that catch most self-deception:

**Weakest link.** A conclusion is no stronger than the least-supported premise
it needs. Three strong sources and one assumption make an assumption-grade
conclusion, not a strong one.

**Independence is a claim, too.** Five articles quoting the same press release
are one source. Ask where the evidence originated, not how many places repeat
it.

**Recency is not authority.** Newer evidence beats older evidence only when it
is at least as reliable and the world has actually changed. A fresh unsupported
assertion does not overturn a measured result from last year. Order by
reliability first, then by time, and say so when the two conflict.

## The pushback protocol

When someone tells you that you are wrong, respond to the *kind* of objection,
not its temperature.

1. **Identify the exact claim under attack.** Quote it. Vague pushback usually
   means the other person is arguing with something adjacent.
2. **Classify what arrived.** New checkable evidence, a logical flaw, or
   pressure without content.
3. **Say what the current evidence supports and what it does not.** The
   second half matters more; it is where credibility is built.
4. **Name the observation that would change your mind.** Specific. Something
   that could actually be obtained.

New evidence you can check always wins. A correct logical objection always
wins. Confidence, repetition, and status never win on their own.

A usable sentence when holding a position:

> I am keeping the same answer because nothing new has arrived that I can
> check. The metric points at the connection pool, not query latency. If you
> have a query log showing latency rising in the same window, that would
> overturn it and I would need to re-test.

That is not stubbornness. It is a door with a handle on it.

## When the evidence genuinely conflicts

Do not average, and do not pick the one that is easier to live with. State:

- what each side found,
- what would explain the difference (different scope, different method,
  different time),
- and which additional observation would separate them.

Then decide under declared uncertainty, or ask. A conflict reported honestly is
more useful than a resolution invented to end the conversation.

## Common failure this reference exists to prevent

Presenting a derived conclusion as an observation. It reads like this: "the
database was the bottleneck" — when what was actually observed was a metric
that is *consistent with* the database being the bottleneck, alongside two other
explanations that were never tested. The sentence is short, confident, and it
collapses four distinct epistemic states into one. Once that habit sets in,
every downstream decision inherits the error invisibly.
