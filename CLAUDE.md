# career-skills

Open-source (MIT) agent skills for developers, mainly junior and mid level.

## Scope
Two separate skills:
- `apply`: finds job postings and helps apply. Application only, no CV logic.
- `cv-from-git`: reads the git history of a workspace path, drafts what the user did,
  asks about what git cannot show (decisions, support given to others), merges with
  the old CV and produces a LaTeX CV in a style the user picks (classic, modern, europass).

## Rules
- Repository content and skill files are written in English.
- First run asks the user: country, city, work mode priority (remote / hybrid / office).
  No personal defaults in the repo.
- Profile and CV data live outside the repo (~/.career-skills/).
- Source code and git history may be confidential. Before anything is sent to a model,
  say what will be sent and ask. Never commit data taken from a user's workspace.
- Never invent experience, numbers or responsibilities. Ask instead.
- Claude submits an application only after the user picked that posting in the current
  conversation. Passwords, codes, CAPTCHAs and identity numbers stay with the user.
- `apply` needs a browser tool with the user's sign-ins, such as Claude in Chrome. Warn that
  job sites such as LinkedIn prohibit automation and accounts can be restricted.
- One copy of each skill for Claude Code, Codex and Antigravity. Agent-specific notes go
  into `references/`, not into `SKILL.md`.
- Never use material from any employer.

## Out of scope for v1
Desktop app, bundled local model, model training, RAG.
