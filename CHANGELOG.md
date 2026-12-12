# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `skills/synthesis/` — second skill: construct the answer that does not exist
  yet (constructive trigger from the constraint ledger, written
  observe-orient-decide-act turns with belief updates, kill tests). 14 numbered
  rules (`R-TRIGGER-23` … `R-BOUNDARY-36`) and three references.
- 13 behavioural cases covering every synthesis rule; `evals/cases.yaml` now
  serves both skills.
- 10 routing prompts targeting synthesis. With two skills, `tools/routing.py`
  enters its measurable mode (ADR 0003): trigger decisions are reported per
  prompt.
- `tools/run_cases.py` — drives tier-3 cases through a host runtime and
  writes one receipt per case with every ADR 0004 field. It refuses to
  start without a runtime, model version, evaluator, and skill commit,
  and computes no verdict: every receipt starts `verdict: pending`, and
  only an evaluator who records the reasoning may change it.
- `tools/receipts.py` and `evals/records/` — validates receipts (required
  fields, known case, substituted command, verdict needs notes) and
  fails the build on an incomplete one. An empty records directory passes,
  because no run has been claimed.
- 36 tests for the runner and the validator, including a refusal for each
  missing ADR field.

### Changed

- `tools/traceability.py` accepts a skills root and checks every skill against
  the shared case set; rule IDs must be unique across skills.
- CI validates tier-3 receipts on every pull request.
- The capability table and the SKILL.md "one idea" paragraph no longer say the
  skill cannot change token probabilities. That row read as a half-truth
  against the same table's "shapes what an agent checks: Yes". What is
  true: the skill updates nothing about the model itself; its one channel is
  context, and whether that steering moves the model is a measured question.
- The update policy is stated, not implied: every rule, default, and wording
  is a working prior. Better evidence that passes the checks supersedes it —
  revise the guidance and its tests in one commit (a Bayesian update); without
  it, the prior stands.
- README and AGENTS.md counts updated in the same commit (the README drift
  tests enforce this).

## [0.1.0] - 2026-12-08

First public version. Integrates two prior design drafts into one skill, keeping
the parts that are procedural and demoting the parts that require a runtime.

### Added

- `skills/invariance/SKILL.md` — 22 numbered rules, each addressable by ID
- Five references: evidence, invariance, search, mapping, promotion
- `tools/check_spec.py` — Agent Skills specification conformance
- `tools/check_repo.py` — link and YAML validation with vendored directories skipped
- `tools/traceability.py` — fails when a rule has no case
- `tools/routing.py` — tier-2 routing benchmark that reports its own limits
- `evals/cases.yaml` — 17 behavioural cases with expected and prohibited behaviour
- `evals/routing.yaml` — 30 routing prompts
- 111 tests, including regression tests for bugs in earlier designs

### Changed from the prior drafts

- **Removed** the self-invented sidecar schema (`skill.yaml`, `nodes.yaml`,
  `tests.yaml`). It was 110% of the size of the skill content and no runtime
  reads it. Workflow structure is now a coverage map in `evals/`.
- **Demoted** graph, hyperbolic, hypergraph, topological, and attractor-basin
  claims to a single boundary rule. They require an implementation; a text file
  cannot perform them, and listing them as capabilities was misleading.
- **Replaced** a numeric confidence cap table with qualitative confidence and a
  stated reason, because the numbers were never calibrated.
- **Narrowed** "invariance" from a category-theoretic claim to one test with a
  stated limit: it detects inconsistency, not incorrectness.
- **Moved** license to MIT and added it to the skill frontmatter.

### Known limits

- Tier 3 behavioural evaluation is not automated and no passing numbers are claimed
- Routing benchmark is lexical only; negation is invisible to it
- The invariance test is self-assessed; it cannot catch a stable error
