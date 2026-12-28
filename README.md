# ameticapital-edu

Source for **https://ameticapital.com**: free calculators and guides for break-even, contribution
margin, business loan cost, debt service coverage and working capital. Published by Ameti One LLC.
Education only: no lending, brokering, investment, tax or legal advice.

**This repository is public.** Put nothing private in it.

- Plain HTML, CSS and JavaScript with no build step. The repository root is the published folder.
- Calculators run in the browser (`tools.js`). Nothing a visitor types is sent anywhere.
- Sibling site, separate topic: https://ameti.capital covers the price, margin and markup of one
  sale. Volume, fixed costs and funding belong here. Do not write the same page on both.

## Pages

| Group | Main page | Detail pages |
|---|---|---|
| How much to sell | `/guides/contribution-margin/`, `/tools/break-even/` | other `/guides/` on costs, break-even, target profit; `/tools/contribution-margin/` |
| Funding | `/business-capital` | `/small-business-capital`, `/business-funding-vs-alternatives`, `/guides/best-sba-loan-programs/`, `/tools/loan-cost/`, `/tools/debt-service-coverage/`, `/tools/working-capital/` |
| Reading company documents | `/guides/how-to-read-an-earnings-headline/` | `/guides/backlog-explained/`, `/guides/what-is-a-power-purchase-agreement/`, `/guides/picks-and-shovels-examined/` |
| About | `/about/` | `/contact/`, `/privacy/`, `/terms/` |

## Rules for a page

- Title up to 60 characters, description 70 to 160, one H1, canonical to its own address.
- Label made-up numbers as examples. Link a source you opened for every outside fact.
- SBA limits and survey figures change: recheck `/guides/best-sba-loan-programs/` and
  `/small-business-capital` a few times a year.
- Recompute every worked number by hand and in the calculator.
- Add the page to `sitemap.xml` and to `/tools/` or `/guides/`.
- Run `python3 checks/verify.py` before every pull request.

## Deploy

Direct upload, not connected to Git: merging does not publish.

1. **Compare with the live site first.** Between November 26 and December 28, 2026 pages were
   published without being committed here.
2. `git archive main | tar -x -C /tmp/out` (files marked `export-ignore` are left out).
3. `wrangler pages deploy /tmp/out --project-name ameticapital-edu --branch main`
4. Note the new and the previous deployment ids, for rollback.
