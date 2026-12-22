# News agent runbook

Weekly task for a scheduled AI agent. Goal: keep the News section (index.html, news.html and the pt-br versions) current. It has two groups: news about VeriPura, and industry news. The agent proposes, a human decides. Publish only what Thomas has chosen.

## 1. Sources to scan

1. Press releases the user forwards, and press release files that appear in docs/ or the repo.
2. Web search for "VeriPura" mentions (use the Firecrawl search tools when available; otherwise any web search). Look for articles, programme pages, podcasts and profiles that feature VeriPura.
3. Links to LinkedIn or X posts by VeriPura or its founders (Onno Stienen, Thomas Oberlin, John Wotherspoon) about VeriPura, when Thomas sends them.

## 2. What qualifies

- It is about VeriPura (or published by VeriPura or a founder about VeriPura), or it is industry news on one of the four topics in section 3.
- Industry news: a news outlet, trade publication or official body, about a real event or rule. No adverts, general advice or competitor promotion.
- The URL is https, loads (2xx) and is not already in data/news.json.
- It is public. No paywalled, private or login-only pages.
- Skip duplicates, reposts of an item already listed and scraped or low quality mirror sites.

If nothing qualifies, stop. Do not create a branch, a commit or a PR.

## 3. Writing each item

Fields: id, date, kind, url, source_en, source_pt, title_en, title_pt, summary_en, summary_pt, topics, industries.

- id: lowercase slug, unique (for example `space-f-batch-7-cohort`).
- date: publication date, YYYY-MM-DD. If unknown, use the date you found it and say so in the PR.
- kind: `press` (VeriPura press release), `media` (third party article, programme or profile), `post` (LinkedIn or X post).
- source: where it appeared, for example "Press release, PR Newswire" or "Post by Onno Stienen, LinkedIn".
- topics: a list with one or more of `about` (about VeriPura), `regulations`, `traceability`, `rejections` (port rejections and delays), `fraud`, `global-trade` (trade figures, tariffs and trade disputes, new routes). An item can carry several. `about` puts the item in the VeriPura group, every other item goes to industry news. Never use `about` for an article that does not name VeriPura.
- langs (optional): `["pt"]` or `["en"]` to show an item on the pages of one language only, when Thomas asks for that. Leave it out to show the item in both. Title, summary and source are still needed in both languages. The home page then shows the item on top of the 3 items both languages share.
- industries: a list from `food`, `live-animals`, `building-supplies`, `cosmetics`, `supplements`, `pharmaceuticals`. Industry news needs at least one. All topics apply to all industries. Use `[]` for news about VeriPura.
- Industry news: the date is shown on the card, so it must be the real publication date. Name a cause, an error or fraud only if the source does, and keep an allegation an allegation. Never suggest VeriPura was involved.
- title: max 100 characters. summary: max 220 characters. Source labels max 80.
- Write title and summary in your own words. Never copy article text, headlines or quotes.
- Write English first, then Brazilian Portuguese following docs/pt-br-glossary.md (brand names, "70+ agentes", fixed terms, no European Portuguese forms).

Rules:
- Information, not decisions. Never say VeriPura approves, clears, passes or guarantees anything. The validator blocks Hold, Cleared, Pass, Fail, Approved, Compliant, Guaranteed, Assurance in English and the forbidden and ptpt lists of the glossary in Portuguese.
- No new claims. Say only what the source says about VeriPura. No figures, outcomes or customer names unless the source states them and they already appear on the site.
- No timelines or durations.
- If the source mentions the agents, say "70+ specialist agents" (PT: "mais de 70 agentes especializados"). Never "50+".
- No em dashes or en dashes anywhere. Use commas, periods or parentheses.
- Describe VeriPura as a supply chain compliance start-up, not FoodTech.

## 4. Edit and build

1. Add the new items at the top of the array in data/news.json (newest first, ties keep file order). Keep valid JSON, UTF-8, 2 space indent.
2. Run `python3 scripts/build_news.py`. Fix every ERROR it prints. It rewrites the home pages (newest 3 of each group) and news.html and pt-br/news.html (every item, with topic filters).
3. Run the checks (the script does not allow `--check` and `--links` together, so run two commands): `python3 scripts/build_news.py --check` and `python3 scripts/build_news.py --links`. Any non-2xx link: remove or replace that item (some sites, such as LinkedIn, block bots and answer 999 or 403; mention these in the PR instead of dropping them if you opened the page in a browser or search tool and it loads).
4. Run `python3 -m unittest discover -s tests` and `python3 tests/verify_pt_br.py`. Both must pass.

## 5. Branch, commit, PR

1. `git checkout main && git pull`, then `git checkout -b news-YYYY-MM-DD` (today's date).
2. Commit only data/news.json, index.html, news.html, pt-br/index.html and pt-br/news.html. Message: `News: add N item(s) (YYYY-MM-DD)`.
3. Push the branch.
4. Open a PR with the GitHub REST API (GraphQL is blocked):

```
gh api repos/VeriPura-2/VPCoreSite/pulls -f title="News: add N item(s) (YYYY-MM-DD)" -f head="news-YYYY-MM-DD" -f base="main" -f body="<body>"
```

PR body: one line per added item with its title and link, its kind and date, any date you had to guess, any link the checker could not open, and the result of both test commands.

5. Never merge, approve or push to main. A human reviews, merges and the deploy runs from main.
