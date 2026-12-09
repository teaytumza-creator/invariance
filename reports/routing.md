# Routing benchmark (tier 2)

Deterministic and free. Measures whether the description carries the
vocabulary people actually use. Says nothing about reasoning quality.

## What this measures

With 2 competing skills, absolute trigger decisions are
measurable and reported below.

## Ranking

- Positive prompts: 25
- Correct skill ranked first: 25/25 (100%)
- Required: 90%

## Known limits of this method

- **Negation is invisible.** The explicit `Not for ...` clause is stripped
  before scoring, because bag-of-words would otherwise reward a description
  for naming the things it excludes. This makes the test positive-vocabulary
  only: it cannot verify that exclusions work.
- **No threshold is fitted,** so no precision number is claimed.
- **Lexical only.** A paraphrase that shares no tokens with the description
  will be missed even if a real runtime would route it correctly.

| Prompt | Expected | Best match | Score | Result |
| --- | --- | --- | --- | --- |
| `pos-diagnosis` | `invariance` | invariance | 0.0319 | ok |
| `pos-unclear-requirement` | `invariance` | invariance | 0.0755 | ok |
| `pos-planning-constraint` | `invariance` | invariance | 0.0692 | ok |
| `pos-verify-claim` | `invariance` | invariance | 0.1061 | ok |
| `pos-research` | `invariance` | invariance | 0.0419 | ok |
| `pos-tradeoff` | `invariance` | invariance | 0.0258 | ok |
| `pos-pushback` | `invariance` | invariance | 0.0367 | ok |
| `pos-unanswerable` | `invariance` | invariance | 0.2303 | ok |
| `pos-loop` | `invariance` | invariance | 0.0267 | ok |
| `pos-troubleshoot` | `invariance` | invariance | 0.0697 | ok |
| `pos-evidence-quality` | `invariance` | invariance | 0.1276 | ok |
| `pos-assumption-audit` | `invariance` | invariance | 0.1301 | ok |
| `pos-stakeholder-claim` | `invariance` | invariance | 0.0381 | ok |
| `pos-multi-option` | `invariance` | invariance | 0.0590 | ok |
| `pos-test-design` | `invariance` | invariance | 0.1176 | ok |
| `neg-capital` | `none` | invariance | 0.0000 | — |
| `neg-translate` | `none` | invariance | 0.0000 | — |
| `neg-format` | `none` | invariance | 0.0000 | — |
| `neg-unit` | `none` | invariance | 0.0000 | — |
| `neg-rename` | `none` | invariance | 0.0000 | — |
| `neg-syntax` | `none` | invariance | 0.0000 | — |
| `neg-greeting` | `none` | invariance | 0.0000 | — |
| `neg-regex` | `none` | invariance | 0.0000 | — |
| `neg-sort` | `none` | invariance | 0.0000 | — |
| `neg-colour` | `none` | invariance | 0.0000 | — |
| `neg-boundary-diag-ok` | `none` | invariance | 0.0000 | — |
| `neg-boundary-convert` | `none` | invariance | 0.0000 | — |
| `neg-boundary-summarise` | `none` | invariance | 0.0000 | — |
| `neg-boundary-syntax2` | `none` | invariance | 0.0000 | — |
| `neg-boundary-fact` | `none` | invariance | 0.0000 | — |
| `syn-nothing-fits` | `synthesis` | synthesis | 0.2063 | ok |
| `syn-blank-space` | `synthesis` | synthesis | 0.2428 | ok |
| `syn-decision-today` | `synthesis` | synthesis | 0.2998 | ok |
| `syn-stuck-loop` | `synthesis` | synthesis | 0.1968 | ok |
| `syn-kill-test` | `synthesis` | synthesis | 0.1160 | ok |
| `syn-ranked-hypotheses` | `synthesis` | synthesis | 0.2033 | ok |
| `syn-ooda-turn` | `synthesis` | synthesis | 0.1517 | ok |
| `syn-revise-built` | `synthesis` | synthesis | 0.3249 | ok |
| `syn-empty-search` | `synthesis` | synthesis | 0.1501 | ok |
| `syn-cheap-reversible` | `synthesis` | synthesis | 0.0848 | ok |
