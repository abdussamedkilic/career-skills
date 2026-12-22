# cv-from-git Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** A skill that finds forgotten work in local git history and turns it into an updated Europass-style CV.

**Architecture:** `scan.py` collects commits locally and releases them only for approved repositories. `SKILL.md` leads Claude through interpretation, questions and comparison. A `europasscv` template produces the PDF.

**Tech Stack:** Python 3.10+ standard library, git, pytest, LaTeX (`europasscv`, Tectonic or an installed TeX).

**Spec:** `docs/superpowers/specs/2026-12-22-cv-from-git-design.md`

## Global Constraints

- `scan.py` uses the standard library only, never writes to a scanned repository, never uses the network.
- User data lives in `~/.career-skills/` (`CAREER_SKILLS_HOME` overrides it for tests).
- Repository content is English. No personal data, no employer names, no personal defaults.
- `apply` is not touched.

## Review Focus

- Turkish letters in names: `Kılıç` and `Kilic` are suggested as the same person.
- One repository fails (broken, wrong owner): the others are still scanned and the failure is listed.
- Repository configured with an external diff program: it is never run.
- Partial clone: no download is triggered; line counts are reported as unavailable.
- Commit messages containing colleagues' emails or tokens: they are removed or masked.

## Task 1: PDF feasibility

- [ ] Compile a small `europasscv` document with Tectonic, including `ğüşıöç İ` and `ąęłß`.
- [ ] Look at the rendered page. If it fails, record the fallback in the spec.

## Task 2: `skills/cv-from-git/scripts/scan.py`

Files: the script, `tests/test_scan.py`, `pyproject.toml`, `uv.lock`.

Interface, used by `SKILL.md`:

```text
scan.py scan <path>
scan.py approve [--identity NAME_OR_EMAIL ...] [--repo ID ... | --all-repos] [--revoke ID ...]
scan.py show <repo> [--from YYYY-MM] [--to YYYY-MM] [--new]
scan.py diff <repo> <commit>
scan.py recorded <repo>      marks shown commits as already in the career record
```

Refusals exit with code 2 and a message on stderr.

- [ ] Write failing tests, one per line:
  - nested repositories, worktrees and bare repositories are found; a worktree is not counted twice
  - the summary has no commit messages and no colleague identities, only their number
  - similar identities are suggested, including Turkish letters
  - `show` and `diff` refuse unapproved repositories, and refuse when no identity is confirmed
  - unmerged branches are included; merges and stashes are not
  - a cherry-picked commit and a commit in two clones count once
  - co-authored commits are marked
  - shallow and broken repositories are listed as warnings
  - lock files and vendored code are not in the line totals
  - `diff` refuses a colleague's commit, skips `.env`, masks tokens, does not run external diff tools
  - `--new` hides commits marked with `recorded`
  - approvals survive a second scan
  - scanning leaves the repository unchanged
- [ ] Run them and see them fail, implement, run them and see them pass, run `ruff`.
- [ ] Commit.

## Task 3: Skill text and template

Files: `SKILL.md`, `references/writing.md`, `assets/cv-template.tex`, `README.md`.

- [ ] Write the template and compile it with made-up data.
- [ ] Write `SKILL.md` following the eleven steps of the spec, and `writing.md`.
- [ ] Commit.

## Task 4: End-to-end check

- [ ] Run the whole flow on a made-up repository, up to a PDF checked by eye.
- [ ] Run it on the repository the user picks.
