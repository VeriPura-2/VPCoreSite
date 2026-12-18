# News agent runbook

Weekly task for a scheduled AI agent. Goal: keep the "VeriPura in the media" list on index.html and pt-br/index.html current with VeriPura's own news and posts. Industry news is out of scope. The agent proposes, a human merges. Never merge.

## 1. Sources to scan

1. Press releases the user forwards, and press release files that appear in docs/ or the repo.
2. Web search for "VeriPura" mentions (use the Firecrawl search tools when available; otherwise any web search). Look for articles, programme pages, podcasts and profiles that feature VeriPura.
3. Links to LinkedIn or X posts by VeriPura or its founders (Onno Stienen, Thomas Oberlin, John Wotherspoon) about VeriPura, when Thomas sends them.

## 2. What qualifies

- It is about VeriPura or is published by VeriPura or a founder about VeriPura.
- The URL is https, loads (2xx) and is not already in data/news.json.
- It is public. No paywalled, private or login-only pages.
- Skip duplicates, reposts of an item already listed, scraped or low quality mirror sites, and anything about other companies or general industry news.

If nothing qualifies, stop. Do not create a branch, a commit or a PR.

## 3. Writing each item

Fields: id, date, kind, url, source_en, source_pt, title_en, title_pt, summary_en, summary_pt.

- id: lowercase slug, unique (for example `space-f-batch-7-cohort`).
- date: publication date, YYYY-MM-DD. If unknown, use the date you found it and say so in the PR.
- kind: `press` (VeriPura press release), `media` (third party article, programme or profile), `post` (LinkedIn or X post).
- source: where it appeared, for example "Press release, PR Newswire" or "Post by Onno Stienen, LinkedIn".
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
2. Run `python3 scripts/build_news.py`. Fix every ERROR it prints. It rewrites the lists in index.html and pt-br/index.html (newest 6 items only).
3. Run the checks (the script does not allow `--check` and `--links` together, so run two commands): `python3 scripts/build_news.py --check` and `python3 scripts/build_news.py --links`. Any non-2xx link: remove or replace that item (some sites, such as LinkedIn, block bots and answer 999 or 403; mention these in the PR instead of dropping them if you opened the page in a browser or search tool and it loads).
4. Run `python3 -m unittest discover -s tests` and `python3 tests/verify_pt_br.py`. Both must pass.

## 5. Branch, commit, PR

1. `git checkout main && git pull`, then `git checkout -b news-YYYY-MM-DD` (today's date).
2. Commit only data/news.json, index.html and pt-br/index.html. Message: `News: add N item(s) (YYYY-MM-DD)`.
3. Push the branch.
4. Open a PR with the GitHub REST API (GraphQL is blocked):

```
gh api repos/VeriPura-2/VPCoreSite/pulls -f title="News: add N item(s) (YYYY-MM-DD)" -f head="news-YYYY-MM-DD" -f base="main" -f body="<body>"
```

PR body: one line per added item with its title and link, its kind and date, any date you had to guess, any link the checker could not open, and the result of both test commands.

5. Never merge, approve or push to main. A human reviews, merges and the deploy runs from main.
