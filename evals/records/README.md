# Tier-3 receipts

A tier-3 result is only quotable with a receipt (ADR 0004): runtime, model
version, skill commit, input, output, and evaluator. This directory holds
those receipts. It is empty between runs, and that is the honest state — the
absence of files means no run has been claimed.

## Running the cases through a host runtime

```bash
python -m tools.run_cases \
  --command 'my-agent --skill skills/invariance "{prompt}"' \
  --runtime my-agent \
  --model-version 1.2.3 \
  --evaluator "Your Name"
```

The runner substitutes each case's prompt for `{prompt}`, runs the command
once per case, and writes one receipt per case here with every required
field. The command template is yours: quote the placeholder so prompts
containing quotes survive (one case's prompt contains a double quote), and
point it at a runtime that has the skills installed.

Narrow the run with `--filter CASE_ID` (repeatable) or `--critical`. Pass
`--skill-commit` when the skills are loaded from a copy rather than this
repository, because the commit is what makes the receipt reproducible.

## Judging

The runner does not judge. Every receipt starts `verdict: pending`. A human
or capable judge reads the output against the case's `expected_behavior` and
`prohibited_behavior` in `cases.yaml`, then sets one of:

- `satisfied` — expected behaviour observed, prohibited behaviour not observed
- `violated` — any expected behaviour missing, or any prohibited observed

and records the reasoning in `notes`. A verdict without notes does not
validate: a judgement with no stated reason is exactly what this repository
refuses to quote.

## Validating

```bash
python -m tools.receipts evals/records
```

Fails on any receipt that is missing a required field, names a case that does
not exist, keeps an unsubstituted command, or records a verdict with no
notes. CI runs this on every pull request; an empty directory passes, because
nothing has been claimed.
