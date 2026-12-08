## What changed

## Which rule or case

<!-- e.g. R-INVARIANCE-09, or "new tool: tools/foo.py" -->

## Would any existing case have caught this problem?

<!-- If no, say so — that is useful information, not a failure. -->

## Checklist

- [ ] If a rule changed, a case in `evals/cases.yaml` covers it
- [ ] `pytest -q` passes
- [ ] `ruff check tools tests` passes
- [ ] `python -m tools.check_spec skills` passes
- [ ] `python -m tools.check_repo .` passes
- [ ] `python -m tools.traceability skills/invariance evals/cases.yaml` passes
- [ ] No rule was weakened to make a case pass
- [ ] No fabricated test result, number, or citation
- [ ] No secret, credential, or personal data
