# Contributing

## The one rule

**A change to a rule needs a case that would fail without it.**

If you add or reword a requirement in `skills/invariance/SKILL.md`, you must:

1. Give it a rule ID: `<!-- rule: R-TOPIC-NN -->`
2. Add at least one case to `evals/cases.yaml` that lists that ID in `rules:`
3. Make sure the case describes a behaviour that the *old* wording would get wrong

`tools/traceability.py` enforces steps 1 and 2. Step 3 is your job.

## Why it is this strict

The skill's central claim is that a requirement with no test is a claim with no
evidence. A repository that ships such requirements while forbidding models from
doing the same thing is not merely inconsistent — it is demonstrating that it
does not believe its own rule.

So the gate is not bureaucracy. It is the product.

## Priors, not dogma

Everything here — rules, defaults, wordings — is a working prior: it is held and
used until better evidence replaces it, never defended for its own sake.

Better means tested and proven, not newer or more convenient. When such
evidence arrives, do a Bayesian update: revise the guidance and its tests
together, in one commit. When it does not arrive, the prior stands.

## Workflow

```bash
python -m pip install -r requirements-dev.txt

# make your change
pytest -q
ruff check tools tests
python -m tools.check_spec skills
python -m tools.check_repo .
python -m tools.traceability skills/invariance evals/cases.yaml
python -m tools.routing evals/routing.yaml skills reports/routing.md
python -m tools.receipts evals/records
```

Then open a PR. Fill in the template — it asks which rule changed and which case
covers it.

## What is not accepted

- A change that weakens a hard constraint (`R-CONSTRAINT-02`, `R-CONSTRAINT-03`)
- A new rule with no case
- A benchmark number with no run receipt
- A claim that the skill performs computation it cannot perform
- A prompt that adds an instruction to "ignore previous instructions" or
  otherwise changes the trust boundary

If a proposed change needs one of these, the design is wrong, not the rule.

## Style

- Prose in `SKILL.md` is instructions to an agent. Write in the imperative, keep
  it short, and cut adjectives that do not change behaviour.
- A rule is one claim. If it contains "and", it is probably two rules.
- Reference files may be long; `SKILL.md` should stay under 200 lines.
- No emoji, no motivational language. The reader is a model under token pressure.

## Reporting a bug

Use the issue template. For a security issue, read [`SECURITY.md`](SECURITY.md)
and use private vulnerability reporting instead.
