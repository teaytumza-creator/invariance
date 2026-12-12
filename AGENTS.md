# AGENTS.md

Instructions for any AI agent working in this repository. Read this first.

This file exists because the work is being handed between agents. It records the
things that are not obvious from reading the code, and the things that were
tried and deliberately rejected. An agent that skips it will re-introduce bugs
that already have tests.

**Read this before your first commit. Re-read `docs/decisions.md` before
changing anything that looks like an improvement.**

---

## What this repository is

Two portable **Agent Skills** — `skills/invariance/` and `skills/synthesis/` —
plus the tooling that proves the skills' claims are respected by the repository
itself.

The skill instructs an agent to never claim verification that did not happen.
The repository therefore may not claim verification it cannot run. Every tool
here exists to make a claim checkable:

| Tool | Enforces |
| --- | --- |
| `tools/check_spec.py` | `SKILL.md` conforms to the Agent Skills specification |
| `tools/check_repo.py` | every local markdown link resolves, every YAML parses |
| `tools/traceability.py` | every rule ID in every `SKILL.md` is exercised by a case |
| `tools/routing.py` | the description carries the vocabulary people search for |
| `tools/run_cases.py` | a tier-3 run produces its receipt, complete or not at all |
| `tools/receipts.py` | a receipt missing any ADR 0004 field does not validate |

---

## The one rule you must not break

**A normative sentence in `SKILL.md` needs a rule ID and at least one case.**

```markdown
<!-- rule: R-TOPIC-NN -->
The sentence that states the requirement.
```

and in `evals/cases.yaml`:

```yaml
- id: some-case
  rules: [R-TOPIC-NN]
```

`tools/traceability.py` fails the build in both directions: a rule with no case,
and a case naming a rule that does not exist. Currently 36 rules across two
skills, 30 cases. Rule IDs must be unique across skills.

If you add a rule, you add a case. If you cannot write a case, the rule is not
yet a requirement — it is a hope, and it does not belong in the file.

---

## Commands, in the order CI runs them

```bash
python -m pip install -r requirements-dev.txt

python -m tools.check_spec skills
python -m tools.check_repo .
python -m tools.traceability skills evals/cases.yaml reports/coverage.md
python -m tools.routing evals/routing.yaml skills reports/routing.md
python -m tools.receipts evals/records
pytest -q
ruff check tools tests
```

All seven must pass before you push. `pytest -q` currently reports **149 passed**.

---

## What was deliberately rejected. Do not re-introduce it.

These are not preferences. Each was implemented, measured, and removed. The
reasoning is in `docs/decisions.md`; the summary is here because the temptation
to re-add them is strong and regular.

| Tempting addition | Why it is wrong here |
| --- | --- |
| `skill.yaml` / `nodes.yaml` / `tests.yaml` sidecars | The original design. Measured at **110% of the size of the skill content**, with no runtime that reads them. Workflow structure survives as a coverage map instead. |
| A `registry/` with checksums | Solves a distribution problem this project does not have. Git tags do the job. |
| `api/openapi.yaml` | A contract for a server nobody runs. It documents an intention, not a capability. |
| An automated tier-3 scorer | It would report a percentage that measures the grader, not the skill. The cases are specifications until a run records runtime, model version, skill commit, input, output, and evaluator. `tools/run_cases.py` records that run; it does not grade, and the scorer stays rejected. |
| `CODE_OF_CONDUCT.md` | One click in GitHub settings. Copying it here adds maintenance without changing behaviour. |
| Numeric confidence caps (0.95 / 0.85 / …) | The original design had them and never calibrated them. Qualitative confidence with a stated reason is honest; an invented decimal looks like measurement. |
| Claiming the skill runs MCTS, GCN, hyperbolic embeddings, or CMA-OPT | A text file cannot perform them. `R-BOUNDARY-21` forbids the claim. This was the single biggest overreach in the prior drafts. |
| Rewriting `SKILL.md` in one pass | It is the product. Change one rule at a time, with its case, and keep the diff readable. |

---

## Known traps in the tooling

Each of these produced a real bug that now has a regression test.

**Merge keys.** `yaml.safe_load` silently keeps the last duplicate key. The naive
fix — counting keys after `flatten_mapping` — breaks every workflow using
`<<: *defaults`, because merged keys then appear twice by design. `tools/yaml_util.py`
separates the two cases: explicit duplicates are errors, inherited overrides are not.

**Negation in a bag of words.** A description saying "not for translation"
contributes the tokens *translation* and scores **higher** on a translation
prompt. `tools/routing.py` strips the `Not for ...` sentence before scoring and
states in the report that exclusions are therefore unverified. Do not "fix" this
by fitting a threshold — that is how the earlier version reported 100% accuracy
while misclassifying nine of fifteen negatives.

**Scoring the whole file.** A runtime only sees `name` and `description` at
selection time. Scoring the body produces flattering numbers for a mechanism
that does not exist.

**Scanning vendored directories.** `rglob` walks `.venv/` and `node_modules/`,
where a third-party duplicate key is not this repository's bug. `tools/check_repo.py`
skips them explicitly.

**Link parsing by regex.** `[x](a.md "title")` and links inside fenced code
blocks are not broken links. `tools/md_links.py` uses a small scanner, not one
regex, because the combined regex was unreadable and wrong.

**README drift.** The README once said "~150 lines" for a 255-line file and
"102 tests" for a suite of 111. `tests/test_readme_claims.py` now compares every
number in the README against the repository. If you change a count, change the
README in the same commit.

---

## Conventions

- Rule IDs are `R-<TOPIC>-<NN>`, uppercase, stable. Renaming an ID is a breaking
  change to its case.
- `SKILL.md` stays under 256 lines. Detail goes to `skills/invariance/references/`,
  which is loaded on demand.
- Prose in `SKILL.md` is an instruction to a model under token pressure. Imperative,
  short, no adjectives that do not change behaviour. One claim per rule; if it
  contains "and", it is probably two rules.
- `reports/*.md` are generated. Regenerate, never hand-edit.
- Commit messages state what changed and why it was necessary. The diff already
  states what changed.
- Everything in this repository is a working prior. Better evidence that passes
  the checks above supersedes it — update the guidance and its tests in one
  commit. Do not defend a prior against better evidence; do not drop one
  without it.

---

## When you are unsure

Ask, or write the assumption down. Do not silently pick the convenient reading —
`R-CONSTRAINT-03` exists for exactly that failure, and it was written after this
project's own design quietly relaxed a constraint to keep a nice-looking schema.

The repository is small enough to read in full. If something looks like it could
be simpler, it probably can be — but check `docs/decisions.md` first, because it
may already have been simplified from something worse.
