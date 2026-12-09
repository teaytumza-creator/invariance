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

### Changed

- `tools/traceability.py` accepts a skills root and checks every skill against
  the shared case set; rule IDs must be unique across skills.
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
