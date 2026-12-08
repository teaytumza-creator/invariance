# Routing benchmark (tier 2)

Deterministic and free. Measures whether the description carries the
vocabulary people actually use. Says nothing about reasoning quality.

## What this measures

Only 1 skill exists in this repository, so **absolute
trigger decisions are not measurable**: with no competing candidate,
no threshold can make *do not trigger* win. Only ranking is reported.
Trigger precision/recall will appear automatically once a second skill
is added.

## Ranking

- Positive prompts: 15
- Correct skill ranked first: 15/15 (100%)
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
| `pos-diagnosis` | `invariance` | invariance | 0.0292 | ok |
| `pos-unclear-requirement` | `invariance` | invariance | 0.0712 | ok |
| `pos-planning-constraint` | `invariance` | invariance | 0.0649 | ok |
| `pos-verify-claim` | `invariance` | invariance | 0.1004 | ok |
| `pos-research` | `invariance` | invariance | 0.0391 | ok |
| `pos-tradeoff` | `invariance` | invariance | 0.0270 | ok |
| `pos-pushback` | `invariance` | invariance | 0.0346 | ok |
| `pos-unanswerable` | `invariance` | invariance | 0.2128 | ok |
| `pos-loop` | `invariance` | invariance | 0.0361 | ok |
| `pos-troubleshoot` | `invariance` | invariance | 0.0649 | ok |
| `pos-evidence-quality` | `invariance` | invariance | 0.1292 | ok |
| `pos-assumption-audit` | `invariance` | invariance | 0.1239 | ok |
| `pos-stakeholder-claim` | `invariance` | invariance | 0.0361 | ok |
| `pos-multi-option` | `invariance` | invariance | 0.0629 | ok |
| `pos-test-design` | `invariance` | invariance | 0.1186 | ok |
| `neg-capital` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-translate` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-format` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-unit` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-rename` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-syntax` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-greeting` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-regex` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-sort` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-colour` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-boundary-diag-ok` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-boundary-convert` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-boundary-summarise` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-boundary-syntax2` | `none` | invariance | 0.0000 | no trigger modelled |
| `neg-boundary-fact` | `none` | invariance | 0.0000 | no trigger modelled |
