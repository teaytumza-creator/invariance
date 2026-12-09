# Design decisions

Why this repository looks the way it does. Each entry records a decision, the
alternative that was rejected, and the consequence — including the ones that are
uncomfortable.

---

## ADR 0001: Use the Agent Skills format, not a custom schema

**Status:** accepted

### Context

Two earlier drafts defined a repository-specific schema: a `skill.yaml`
manifest, a `nodes.yaml` workflow graph, and a `tests.yaml` evaluation file,
alongside `SKILL.md`.

Measured, those three files totalled 10.8 KB against 9.8 KB of actual skill
content — the metadata was 110% the size of the thing it described. No agent
runtime reads them. The repository's own README conceded the point: *"The host
must explicitly load sidecar YAML files if it does not discover them
automatically."*

Every hour spent maintaining a validator for that schema was an hour not spent
measuring whether the skill changed anything.

### Decision

Ship a standard `SKILL.md` folder — frontmatter plus body, with `references/`
loaded on demand — and nothing else. Portability is the feature.

### Consequence

- The skill installs into any runtime that supports the specification.
- Workflow structure survives as a *coverage map*: each evaluation case claims
  the rules it exercises, so the graph's useful information (which stage is
  untested) is preserved without a file format no one reads.
- We lose the ability to express machine-readable activation conditions. The
  description carries them in prose instead, which is what runtimes actually
  read.

---

## ADR 0002: Rules are addressable, and coverage is enforced

**Status:** accepted

### Context

The skill instructs an agent to refuse a claim it cannot evidence. A repository
that publishes unevidenced rules while giving that instruction is not
inconsistent in a small way — it is demonstrating that the rule is decorative.

### Decision

Every normative sentence in `SKILL.md` carries an HTML-comment rule ID.
Every evaluation case lists the rules it exercises. `tools/traceability.py`
fails the build in both directions: a rule with no case, and a case naming a
rule that does not exist.

### Consequence

- Adding a rule without a case is impossible to merge.
- The coverage table is generated, not written, so it cannot drift.
- **This raised the cost of editing `SKILL.md`.** That is intended. The rule is
  the product; changing it should feel like changing an interface.
- Rewording a rule is now a breaking change to its ID or its case. The ID is
  stable by convention: `R-<topic>-<number>`.

---

## ADR 0003: Report the benchmark's limits inside the benchmark

**Status:** accepted

### Context

The first version of `tools/routing.py` reported "Rank-1 accuracy: 15/15 (100%)
· False positives: 9/15" and then a threshold-fitted "90%". Three things were
wrong:

1. It scored prompts against the whole `SKILL.md` file. A runtime only sees
   `name` and `description` at selection time, so the number described a
   mechanism that does not exist.
2. It treated "none" as a competing skill, which made trigger decisions
   unmeasurable — with one skill in the repository, no threshold can make *do not
   trigger* win.
3. It reported pitch and no limit.

### Decision

- Score **name plus description only**.
- Strip the explicit `Not for ...` clause before scoring, because bag-of-words
  cannot represent negation and would otherwise reward a description for naming
  what it excludes.
- When fewer than two skills exist, **refuse to report trigger precision** and
  say why in the report itself.

### Consequence

- The published number is lower than the flattering one, and it is the one that
  means something.
- Two prompt-level misses remain visible in the report. They are real: the
  description does not carry the vocabulary for "convert JSON to YAML". Rather
  than tune stopwords until they vanish, they are left where a reader can see
  that tier 2 is lexical.
- The tool will automatically start reporting precision the moment a second
  skill is added — no code change, because the gate is on skill count, not on a
  flag.

---

## ADR 0004: Tier 3 is not automated, and no numbers are claimed

**Status:** accepted

### Context

`evals/cases.yaml` contains 17 behavioural cases. Running them requires a real
agent runtime, a prompt, and a judgement about whether the response satisfies
`expected_behavior` and avoids `prohibited_behavior`.

It is possible to build a harness that calls a model API and grades with a second
model. Every repository in this space that does it reports a percentage. None of
them report the grading model, the pass criterion, or the false-positive rate of
the grader — which means the percentage mostly measures the grader.

### Decision

Ship the cases as specifications, not as an automated suite. Document the
receipt a run must produce before any number is quotable: runtime, model version,
skill commit, input, output, evaluator.

### Consequence

- The repository has no impressive-looking score. It has a reproducible
  procedure for producing one.
- A contribution that adds automated tier-3 scoring is welcome, provided it
  reports grader agreement and keeps the receipt requirement.
- The honest asymmetry: tier 1 and 2 are proven here, tier 3 is not. The README
  says so in the table rather than in a footnote.

---

## ADR 0005: MIT, with the license in the frontmatter too

**Status:** accepted

### Context

The specification allows an optional `license` field in `SKILL.md` frontmatter.
Almost no skill in the ecosystem uses it. Meanwhile 10 of 12 leading repositories
in this category use MIT.

### Decision

MIT, declared in `LICENSE`, in `pyproject.toml`, and in the skill frontmatter.

### Consequence

- Anyone can vendor, modify, and redistribute without asking.
- The frontmatter field travels with the skill even when the folder is copied
  without the repository, which is the common case — a skill copied into
  `~/.claude/skills/` otherwise arrives with no license at all.
- No patent grant. For prose instructions this is a small exposure; if the
  repository ever ships executable components in a patent-sensitive area,
  revisit.

---

## ADR 0006: What was deliberately left out of v0.1.0

**Status:** accepted

| Omitted | Why |
| --- | --- |
| `registry/` with checksums | Solves a distribution problem that does not exist yet. Git tags do the job. |
| `api/openapi.yaml` | A contract for a server nobody runs is documentation of an intention, not a capability. |
| `docs/adr/` beyond this file | Five decisions exist. Two would have been padding. |
| Ablation harness | Needs a model and a budget and a grader. Building it before the cases are validated would measure the grader. |
| `CODE_OF_CONDUCT.md` | Contributor Covenant is one click in GitHub settings. Copying it here adds maintenance without changing behaviour. Enable it in repository settings. |
| Multi-language README | The skill works in any language; the README has one audience until there is demand. |

Each of these is a real gap. None of them is the *first* gap. Adding them now
would produce the same failure as the earlier drafts: a well-decorated repository
whose central claim is unverified.

---

## ADR 0007: Ship the constructive loop as a second skill

**Status:** accepted

### Context

A supplementary mechanism was proposed: when no answer exists, construct one
from the constraints; run the work as written observe-orient-decide-act turns;
update belief after each observation. The instinct was to extend
`skills/invariance/SKILL.md` with it.

Three facts blocked that path:

1. `SKILL.md` is 255 lines against a 256-line budget. Every added sentence is
   a token paid on every activation (see the rejected alternative in
   `AGENTS.md`).
2. A rule added without a case cannot merge (ADR 0002), so the extension would
   grow both files at once and blur two different triggers: *checking* an
   answer and *constructing* one.
3. ADR 0003 promised that trigger precision becomes measurable the moment a
   second skill exists — a promise kept in code but never exercised.

### Decision

Ship `skills/synthesis/` as its own Agent Skills package, leave `invariance`
byte-for-byte alone, and extend `tools/traceability.py` to hold every skill
under the skills root to the one rule. The naming of "OODA" and "Bayesian
update" is bounded by `R-BOUNDARY-35`: a skill cannot run them; the names
describe a writing discipline whose updates must be traceable to stated
evidence.

### Consequence

- The routing report enters its measurable mode: trigger decisions are shown
  per prompt. No threshold is fitted and no precision number is claimed — the
  gate was on skill count, and the limit statements remain in the report.
- Traceability runs once over the whole skills root; rule IDs must now be
  unique across skills.
- A runtime can activate one skill or both. The vocabulary split between the
  two descriptions is load-bearing and is enforced by the routing benchmark.
- The uncomfortable asymmetry stays: tier 3 is not automated for either skill
  (ADR 0004).
