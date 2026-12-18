# VeriPura Core site

Static site for VeriPura Core and its industry solutions, served with GitHub Pages.

- index.html: landing page (industry solutions built on Core)
- core.html: VeriPura Core, the engine
- food.html, building-supplies.html, cosmetics.html, supplements.html, pharmaceuticals.html: industry solutions
- privacy.html: privacy notice
- pt-br/: Brazilian Portuguese mirror (index, core, privacy, food, food-estimator, building-supplies, cosmetics, supplements, pharmaceuticals, and guides/ with its index and 12 guides under pt-br/guides/; pt-br/estimator.js is the translated copy of estimator.js). lang.js handles the EN | PT switcher, banner and stored choice
- docs/pt-br-glossary.md: pt-BR copy rules (not deployed)

Contact forms post to Formspree (endpoint set in each page). Complete the placeholders in privacy.html before launch.

Verify the pt-BR pages: `python3 tests/verify_pt_br.py` and `python3 -m unittest discover -s tests`.
