# Indeed

Page details change often. If something here no longer matches, look at the page and
tell the user what you could not do.

## Search address

Each country has its own site, such as `https://de.indeed.com`, `https://tr.indeed.com`
or `https://www.indeed.com` for the United States. Use the site of the place you search.

`https://<site>/jobs?q=<terms>&l=<place>&sort=date&fromage=<days>`

Put job titles in quotes, such as `"data engineer"`. Without quotes a search for
"data engineer" also returns mechanics and site managers. `OR` and brackets work.

Set remote and other filters on the page, then read which filters are active. For a
remote search outside the user's country, search the sites of the countries in
`search.yaml`. There is no worldwide search.

## Reading results

- The ID is `jk=` or `vjk=` in the address. Store `https://<site>/viewjob?jk=<id>`.
- The same job is often on LinkedIn, too. `jobs.py check` recognises it by company and
  title.
- The page can contain copies of a posting under IDs that do not open. Use the ID in the
  address after opening the posting.
- Sponsored postings appear out of order and can be old. Check the date.
- "Applied" and the My jobs page show earlier applications.

## Applying

- "Apply with Indeed" is a form with several pages. It may offer a CV stored on Indeed:
  use the file from `search.yaml` instead.
- Do not change the visibility of the user's Indeed profile or CV.
- "Apply on company site" opens another site. See `forms.md`.
- Indeed shows CAPTCHAs more often than LinkedIn. Leave them to the user.
- Sent when Indeed shows that the application was submitted.
