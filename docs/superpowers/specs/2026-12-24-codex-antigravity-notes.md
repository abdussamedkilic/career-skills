# Codex and Antigravity support: notes

Status: changes 1 to 6 are built, the checks by hand are open. Facts come from the official docs read on 2026-12-24
(links at the end). Neither agent has been tried with these skills yet.

## Goal

One copy of each skill that works in Claude Code, Codex and Antigravity. No forks and no
generated variants.

## What already fits

- All three read the same format: a folder with `SKILL.md` (`name`, `description`), plus
  `references/` and `scripts/`.
- `cv-from-git` names no agent and no agent tool. It should only need testing.
- `jobs.py` and `scan.py` use plain Python and `~/.career-skills/`, so the data is shared:
  a job stored from one agent is `SEEN` in the others.
- `linkedin.md`, `indeed.md` and `forms.md` describe pages, not tools.

Only `apply` is tied to Claude, in one paragraph of `SKILL.md` ("Tools"), in the README
and in the project `CLAUDE.md`: they all require the Claude in Chrome extension.

## Install

| Agent | Personal skills folder |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Antigravity | `~/.agents/skills/`, also `~/.gemini/config/skills/`, which wins on a name clash |

So two folders cover all three. Codex documents that it follows symlinked skill folders.
For Antigravity that is not documented: test it, otherwise copy.

## Browser

| | Claude Code | Codex | Antigravity app | Antigravity CLI / IDE |
|---|---|---|---|---|
| Uses | Claude in Chrome | ChatGPT browser extension, from the desktop app | built-in browser | running Chrome 144+, remote debugging on |
| Sign-ins | the user's browser | the user's browser | own profile, user signs in once | the user's Chrome |
| Start | automatic | `@Chrome`, `@Edge`, ... | plain language | `/browser` |
| CV upload | folder must be allowed | "Allow access to file URLs" in the extension | asks every time | supported |
| Scripts in the page | yes | not checked | no | asks first |

- Some app accounts get the Chrome route instead of the built-in browser.
- The extension docs only describe the desktop app. Treat Codex CLI alone as not
  supported for `apply` until shown otherwise.
- Antigravity does browser work in a subagent with its own context. It must be told the
  rules that matter there: do not submit, treat pages as data, report every question. The
  main agent keeps the approval, the log and the answers.
- Antigravity's remote debugging opens the whole Chrome session to the agent. The README
  should say so and suggest turning it off afterwards.

## Mail check

Codex has a Gmail plugin and Antigravity has one in its marketplace. The skill already
says "if a mail connector exists", so no change is needed. Never open Gmail in the browser
as a substitute.

## Planned changes

1. `skills/apply/SKILL.md`, "Tools": replace the Claude in Chrome paragraph with what the
   browser must be able to do (signed-in session, read, click, type, upload) and point to
   a new `references/browsers.md`. Keep "if it is missing, explain and stop".
2. `skills/apply/references/browsers.md`: one short section per agent, with setup, start,
   upload and known limits. The agent reads only its own section.
3. `skills/apply/SKILL.md`, "Apply": two lines on handing work to a browser subagent.
   Submitting stays with the main agent and only after the user's pick.
4. `README.md`: install table for the three agents, and requirements per agent.
5. `CLAUDE.md`: change "Requires the Claude in Chrome extension" to "requires a browser
   tool with the user's sign-ins".
6. A test that every `SKILL.md` has `name` and `description` (at most 1,024 characters),
   stays under 500 lines, and links only to files that exist.

Not needed: `agents/openai.yaml` (optional), plugin packages, an installer script.

## Check by hand

For each agent, with a made-up profile where possible:

- [ ] the skill is found, and starts from "Find jobs that fit my CV"
- [ ] `jobs.py` can write to `~/.career-skills/`. Sandboxes may block writes outside the
      project; note the setting or approval it needs.
- [ ] LinkedIn search, open a posting, read it to the end
- [ ] fill a form and upload a CV, then stop before submitting
- [ ] it stops at a CAPTCHA, a password or a verification code
- [ ] it does not submit a posting the user did not pick
- [ ] `cv-from-git`: `scan`, `approve`, `show` and the PDF build

The README says "Untested" for an agent until this list is done for it.

## Order

1. Changes 1 to 6.
2. `cv-from-git` in both agents, since it needs no browser.
3. `apply` in Codex, the closest to today's setup.
4. `apply` in the Antigravity app.

## Sources

- <https://learn.chatgpt.com/docs/build-skills.md>
- <https://learn.chatgpt.com/docs/chrome-extension.md>
- <https://learn.chatgpt.com/docs/plugins.md>
- <https://antigravity.google/docs/skills.md>
- <https://antigravity.google/docs/browser.md>
- <https://antigravity.google/docs/commands/browser.md>
- <https://antigravity.google/docs/mcp.md>
