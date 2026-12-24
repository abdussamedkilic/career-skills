# Mail

Only read. Never send, move, label or delete a mail, and do not open links in it. Use the
mail connector, not the mail site in the browser.

## What to search

- Since the last check: words such as application, applying, interview, assessment,
  unfortunately, and the same in the languages of the places in `search.yaml`. Read every
  page of the results, or say where you stopped.
- For each company that remains after `check`: its name. If nothing is found, also try the
  name of the application system, because the sender is often that system.

## What a mail proves

| Mail | Status |
|---|---|
| The company or its system confirms the application | `applied` |
| LinkedIn: "your application was sent to ..." | `applied` |
| LinkedIn: "Your application to <role> at <company>" | `rejected`; open it to be sure |
| Indeed: confirmation with the role in the subject | `applied`, the company is in the text |
| Invitation to an interview or a test | `interview`, tell the user the deadline |
| Reminder to complete an application | not sent yet: tell the user |
| Security code, sign-in, registration | proves nothing alone, see "maybe applied" |
| Job alert, newsletter, recommended jobs | nothing |

- The LinkedIn confirmation contains the role and the address of the posting. Store both.
  Below them it lists similar jobs, which are not applications.
- A rejection can arrive under a neutral subject. Read the text before storing `applied`.
- Do not guess a role that no mail names. Store `Unknown role` and correct it with `fix`.
- If a company is in the log as `Unknown role`, use `fix` with that number instead of adding
  a second record, unless it is clearly another application.
