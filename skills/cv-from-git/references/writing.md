# Writing work items

## From commits to items

Group by purpose, not by commit or by day. Commits belong together when they touch
the same area in the same period and serve one goal. File paths often say more than
messages: `billing/export/` across two months is one export feature.

Leave out formatting, version bumps, merges and typo fixes, unless they add up to
real work such as a framework upgrade.

| Commits | Work item |
|---|---|
| `add csv export`, `fix export encoding`, `export: pdf`, `wip export` | Built invoice export as PDF and CSV |
| `bump deps` (x14) | nothing |
| `oauth login`, `remove session table`, `migrate users` | Moved login from sessions to OAuth |

Check the scope before choosing a verb. "Built" needs commits that create the thing.
If the first commit already changes existing files, the user extended or maintained
it. If you cannot tell, ask.

## Phrasing a CV line

One line, starting with a verb: what was done, for what purpose, with which
technology if it matters.

- Weak: "Responsible for various backend improvements."
- Good: "Replaced nightly batch imports with a queue, so orders appear within minutes."

The second half of that line is a result. Git rarely shows results, so it must come
from the user. Without it, the line ends after "queue".

Keep the user's level honest. Do not write "led", "designed" or "owned" unless the
user said so.

## Asking what git cannot show

Ask only where the answer would change the CV, about the strongest items first.
Usually three to six questions are enough. Make each one concrete:

- Decision: "You moved the imports to a queue in May 2024. Was that your idea, and
  what else did you consider?"
- Result: "Did the export service change anything measurable, such as time saved or
  fewer support requests? If you don't know, we leave it out."
- Support: "Did you review code, help new colleagues or answer support questions
  at that time?"
- Context: "Who used this tool: customers, or only your team?"

"I don't remember" is a complete answer. Accept it and leave the detail out.
