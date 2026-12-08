# Moving `invariance` to a new repository

## Option 0 — clone it from GitHub (easiest, no download)

The branch is already pushed to the old repository, so there is nothing to
download. If you read the rest of this file, it is for context only.

```bash
git clone -b arena/aecef31c-newforme https://github.com/teaytumza-creator/newforme.git invariance
cd invariance
git branch -M main
git remote set-url origin https://github.com/teaytumza-creator/invariance.git
git push -u origin main
```

That is the whole move — `set-url` already replaces the old remote. Verified end to end: clone from GitHub, push into an
empty bare remote, 40 files and the full history arrive on `main`.

---

## Options 1 and 2 — from the artefacts

Three artefacts, rebuilt from the branch tip and verified by test:

| File | Use when |
| --- | --- |
| `invariance.bundle` | You want the full history. Recommended. |
| `invariance-source.tar.gz` | You only want the files, fresh history. |
| `README-MOVE.md` | This file: the commands, and what breaks. |

---

## Option A — full history (recommended)

The bundle is a single-file clone. It carries every commit.

```bash
# 1. Create the empty repo on GitHub (choose "no README, no license")
#    https://github.com/new  ->  name: invariance  ->  Private or Public

# 2. Clone from the bundle into a new folder
git clone invariance.bundle invariance
cd invariance

# 3. Point it at the new repo and push
git remote set-url origin https://github.com/teaytumza-creator/invariance.git
git push -u origin main
```

If the branch is not called `main` after cloning:

```bash
git branch -M main
```

### Verify before pushing

```bash
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -q                                         # expect: 111 passed
python -m tools.check_spec skills                 # expect: OK 1 skill(s)
python -m tools.traceability skills/invariance evals/cases.yaml
python -m tools.routing evals/routing.yaml skills
```

If those five pass, what you are pushing is what was tested.

---

## Option B — files only, fresh history

```bash
tar -xzf invariance-source.tar.gz
cd invariance
git init -b main
git add -A
git commit -m "feat: add invariance - a portable agent skill with enforced rule coverage"
git remote add origin https://github.com/teaytumza-creator/invariance.git
git push -u origin main
```

You lose the commit message and the diff, which are the part that explains
*why* the design looks this way. `docs/decisions.md` still carries the reasoning,
so nothing important is lost — only the record of how it arrived.

---

## After the first push

1. **Add a description** — Settings → Description:
   `A portable agent skill for evidence-grounded reasoning, with rule coverage enforced in CI.`
2. **Add topics** — `agent-skills`, `llm`, `prompt-engineering`, `ai-agents`,
   `reasoning`, `epistemics`
3. **Protect `main`** — Settings → Rules → New ruleset:
   - Require a pull request before merging
   - Require the `validate` status check
   - Block force pushes
4. **Enable private vulnerability reporting** — Settings → Security
5. **Update the badge** in `README.md` line 5 if you chose a different
   repository name. The current URL is:
   `https://github.com/teaytumza-creator/invariance/actions/workflows/ci.yml/badge.svg`
6. **Update `.github/CODEOWNERS`** if a second reviewer should exist.

---

## What will break, and where

| Thing | Where | Fix |
| --- | --- | --- |
| README badge 404s | `README.md:5` | Change owner/repo in both badge URLs |
| CODEOWNERS points at the wrong handle | `.github/CODEOWNERS` | Edit the two lines |
| `pyproject.toml` project name | `pyproject.toml:6` | Rename `invariance-skill` if the repo name differs |
| Security contact link | `.github/ISSUE_TEMPLATE/config.yml` | Update the URL |
| Routing report path (cosmetic) | `reports/routing.md` | Regenerated on the next run |

Nothing here affects correctness. The first CI run after the push will tell you
whether the workflow is healthy — that is the real check.

---

## What I could not do, and why

This session is bound to one branch, `arena/aecef31c-newforme`, inside the
`newforme` repository. Creating or pushing to a different repository is outside
that boundary, so the two files above are the handover.

The contents were verified by cloning the bundle into a clean directory and
running the full suite: 111 tests passed, the skill conformed to the
specification, and all 22 rules were covered by the 17 cases.
