# career-skills

Agent skills that help developers turn their git history into a CV and apply for jobs.

| Skill | Does | Status |
|---|---|---|
| `skills/cv-from-git` | Finds the work you forgot in local git history and updates your CV | In testing |
| `skills/apply` | Job search and application helper | Not designed yet |

## cv-from-git

It scans the git repositories in a folder, lists what you did, compares that with
your current CV, asks about the gaps and produces an updated CV as LaTeX and PDF.

### Styles

The skill suggests the style closest to your current CV. Switching later means
changing one word in the `.tex` file. The person in the samples is made up.

| Classic | Modern | Europass |
|---|---|---|
| ![Classic style](skills/cv-from-git/assets/previews/classic.png) | ![Modern style](skills/cv-from-git/assets/previews/modern.png) | ![Europass style](skills/cv-from-git/assets/previews/europass.png) |

### Install

Needs git, Python 3.10 or newer and an agent that supports skills, such as Claude Code.
For the PDF it uses an installed LaTeX or offers to install
[Tectonic](https://github.com/tectonic-typesetting/tectonic).

Copy `skills/cv-from-git` to `~/.claude/skills/`, then ask:
"Update my CV from the repositories in ~/code".

### Privacy

- The scan runs on your computer. Commit messages reach the AI model only for
  repositories you approve, and code only for single commits you agree to.
- The first summary does show repository folder names, your own git names and
  emails, commit counts and dates.
- Common secret formats are masked. This is best effort, not a guarantee.
- Your data stays in `~/.career-skills/`. Back it up.
- Check your confidentiality obligations before approving an employer's repository.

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
