# LinkedIn

Page details change often. If something here no longer matches, look at the page and
tell the user what you could not do. Do not guess that a filter worked: read the place
and filters shown above the results.

## Search address

`https://www.linkedin.com/jobs/search/?keywords=<terms>&location=<place>&sortBy=DD`

| Parameter | Meaning |
|---|---|
| `f_TPR=r86400` | last day; `r259200` three days, `r604800` one week |
| `f_WT` | `1` office, `2` remote, `3` hybrid; several with `%2C` |
| `geoId` | exact place. Pick the place once in the search box and copy the ID from the address. Store it in `search.yaml`. |
| `start` | skip results, in steps of 25 |

- A worldwide search is unreliable and may fall back to another region. Search a region
  such as Europe or EMEA instead.
- LinkedIn changes the address after loading. It may drop `f_WT` and add filters such as
  `f_SAL` for salary. Read the active filters on the page and correct them there. Check
  the work mode on each card, too.
- Several cities or numbers for one role are usually the same job. List it once.
- Postings placed in a single foreign country are usually open only to people there.
  Open those placed in a region first.

## Reading results

- Use the page text. The cards are custom elements, so looking for job links in the page
  often finds nothing.
- To open a card, find it with the browser's element search by title and company, and
  click it. Titles like "Backend Engineer" also match "Senior Backend Engineer", so
  compare the full title. Check the opened title before reading.
- The ID is in the address after `currentJobId=` once a card is selected. Store
  `https://www.linkedin.com/jobs/view/<id>/`.
- Pages load slowly: wait four to five seconds after opening a page or selecting a card.
- The list loads while scrolling. Read the first two pages per search. After that results
  rarely fit.
- "Applied" on a card or in My Jobs means there was an application.

## Easy Apply

- The window can sit inside a shadow root, so normal searches in the page may miss it.
  Screenshots and clicks work. With scripts, search every `shadowRoot` for `[role=dialog]`.
- It has several pages. Go through with Next and Review, and read each page.
- Earlier CV files are offered, possibly under the same name. Upload the current file and
  check that the new one is selected.
- Fields are filled in from earlier applications. Check them, too.
- Clear "Follow company" on the last page.
- Sent when a message says the application was sent, or the posting shows "Applied".
- "Apply" without "Easy" opens the company's own form. See `forms.md`.
