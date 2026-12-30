# VeriPura Core site

Static site for VeriPura Core and its industry solutions, served with GitHub Pages.

- index.html: landing page (industry solutions built on Core)
- core.html: VeriPura Core, the engine
- food.html, building-supplies.html, cosmetics.html, supplements.html, pharmaceuticals.html: industry solutions
- privacy.html: privacy notice
- pt-br/: Brazilian Portuguese mirror (index, core, privacy, food, food-estimator, building-supplies, cosmetics, supplements, pharmaceuticals, and guides/ with its index and 12 guides under pt-br/guides/; pt-br/estimator.js is the translated copy of estimator.js). lang.js handles the EN | PT switcher, banner and stored choice
- docs/pt-br-glossary.md: pt-BR copy rules (not deployed)
- data/news.json: VeriPura news and posts feed, newest first (not deployed)
- scripts/build_news.py: validates data/news.json and renders the newest 3 items per group into section id="media" of index.html and pt-br/index.html, and every item into news.html and pt-br/news.html (`--check` verifies only, `--links` tests URLs; not deployed)
- docs/news-agent.md: weekly runbook for the AI agent that proposes news items (not deployed)

Contact forms post to Formspree (endpoint set in each page). Analytics and the cookie banner live in analytics.js; every page includes it.

Update the news list: edit data/news.json, then `python3 scripts/build_news.py`.

Verify the pt-BR pages: `python3 tests/verify_pt_br.py` and `python3 -m unittest discover -s tests`.
