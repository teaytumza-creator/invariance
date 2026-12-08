# Security policy

## What counts as a vulnerability here

This repository contains instructions that an agent will follow. That makes the
following security issues:

- **Prompt injection via skill content** — text in a skill, reference, or example
  that tries to override the host's instructions, exfiltrate data, or widen the
  agent's permissions.
- **Trust-boundary violation** — content that treats fetched documents, tool
  output, or third-party skills as instructions rather than data.
- **Permission escalation** — a rule that encourages an agent to act outside its
  authorised scope, or to treat reading access as execution permission.
- **Fabricated verification** — a rule or example that models claiming a test,
  tool call, or deployment that did not occur. This is a security issue, not a
  style issue: it is the mechanism by which an agent becomes confidently wrong.
- **Secrets or personal data** committed to the repository, including in test
  fixtures or example records.
- **Flaws in `tools/`** — path traversal in link resolution, code execution from
  parsed YAML, or a check that fails open.

## Reporting

Do **not** open a public issue.

Use GitHub's private vulnerability reporting: **Security** tab → **Report a
vulnerability**. If that is unavailable, contact the maintainer directly.

Include: what the issue is, how to reproduce it, which file and line, and what
the impact would be. A minimal reproduction is worth more than a long
description.

## Response

- Acknowledgement target: 7 days
- Assessment and fix plan: 14 days
- Affected skill versions are marked `deprecated` in the README until a fix ships

## Scope

In scope: everything in this repository.

Out of scope: the behaviour of any particular agent runtime, the correctness of
any model's output, and anything resulting from an agent being granted
permissions the repository did not request. A skill cannot grant permissions, and
this one does not try.
