# career-skills

Agent skills that help developers turn their git history into a CV and apply for jobs.

| Skill | Does | Status |
|---|---|---|
| `skills/cv-from-git` | Finds the work you forgot in local git history and updates your CV | Beta |
| `skills/apply` | Finds fitting jobs on LinkedIn and Indeed and applies to the ones you pick | Beta |

## Install

Both skills need Python 3.10 or newer. Copy the folder of the skill you want, for example
`skills/apply`, to the skills folder of your agent:

| Agent | Folder | `cv-from-git` | `apply` |
|---|---|---|---|
| Claude Code | `~/.claude/skills/` | Beta | Beta |
| Codex | `~/.agents/skills/` | Untested | Untested |
| Antigravity | `~/.agents/skills/` | Untested | Untested |

The agents share the data in `~/.career-skills/`, so you can switch between them.

```sh
git clone https://github.com/abdussamedkilic/career-skills.git
mkdir -p ~/.agents/skills
cp -r career-skills/skills/* ~/.agents/skills/
```

For Claude Code, use `~/.claude/skills` instead. Then restart the agent. Copies do not
update themselves: after `git pull`, copy the folder again.

`apply` does not work in the chat of claude.ai. It needs your browser and the files on your
computer, so use Claude Code, for example in the Code tab of the desktop app.

### Google Cloud Shell

`cv-from-git` should work there with Antigravity CLI (`agy`), but is untested. Install it
with the commands above and clone the repositories you want to scan into your home
folder, with their full history (no `--depth`).

A new Cloud Shell has no git identity, and without one the scan finds none of your commits.
Set the name and email you used in those repositories first:

```sh
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

- `apply` does not work in Cloud Shell: the agent cannot reach the browser on your
  computer, where you are signed in. Run it on your own computer.
- The repositories, your CV and `~/.career-skills/` are then stored on a Google Cloud
  machine. Check that you may put an employer's code there.
- The home folder has 5 GB and is deleted after 120 days without use. In ephemeral mode
  nothing is kept. Download your CV and a copy of `~/.career-skills/`.
- Software installed outside the home folder is gone in the next session. If you need
  Tectonic, put it in the home folder.

## cv-from-git

It scans the git repositories in a folder, lists what you did, compares that with
your current CV, asks about the gaps and produces an updated CV as LaTeX and PDF.

### Styles

The skill suggests the style closest to your current CV. Switching later means
changing one word in the `.tex` file. The person in the samples is made up.

| Classic | Modern | Europass |
|---|---|---|
| ![Classic style](skills/cv-from-git/assets/previews/classic.png) | ![Modern style](skills/cv-from-git/assets/previews/modern.png) | ![Europass style](skills/cv-from-git/assets/previews/europass.png) |

### Use

Needs git. For the PDF it uses an installed LaTeX or offers to install
[Tectonic](https://github.com/tectonic-typesetting/tectonic).

Ask: "Update my CV from the repositories in ~/code".

### Privacy

- The scan runs on your computer. Commit messages reach the AI model only for
  repositories you approve, and code only for single commits you agree to.
- The first summary does show repository folder names, your own git names and
  emails, commit counts and dates.
- Common secret formats are masked. This is best effort, not a guarantee.
- Your data stays in `~/.career-skills/`. Back it up.
- Check your confidentiality obligations before approving an employer's repository.

## apply

It suggests job fields from your CV, searches LinkedIn and Indeed for them in the order
of places you prefer, and shows a short list. You pick the postings. It fills in the
forms, asks when it does not know an answer, remembers that answer, and submits.

> **Warning:** LinkedIn and other job sites prohibit automation and may restrict or close
> your account. Use it at your own risk.

Needs a browser tool that can use your sign-ins:

- Claude Code: the [Claude in Chrome](https://claude.com/chrome) extension
- Codex: the desktop app with the
  [ChatGPT browser extension](https://learn.chatgpt.com/docs/chrome-extension)
- Antigravity: the [built-in browser](https://antigravity.google/docs/browser) of the app,
  or your own Chrome with remote debugging. That gives the agent access to everything open
  in that browser, so turn it off afterwards.

Ask: "Find jobs that fit my CV".

- Nothing is submitted unless you picked that posting in the same conversation.
- A local log keeps it from showing or applying to the same job twice.
- It never enters passwords, verification codes, identity numbers or bank details.
- The AI model sees your CV, your saved answers and the pages it opens. Your answers and
  the log stay in `~/.career-skills/apply/`.

## Development

```sh
uv sync
uv run pytest -n auto
uv run ruff check .
```

## License

MIT. `skills/cv-from-git/assets/europasscv` is an unmodified copy of the
[europasscv](https://ctan.org/pkg/europasscv) package by Giacomo Mazzamuto, under
the LaTeX Project Public License 1.3.
