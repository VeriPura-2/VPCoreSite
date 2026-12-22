"""Unit tests for tests/verify_pt_br.py (fixtures) plus integration tests on the real repo."""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import verify_pt_br as v  # noqa: E402

FIX_PAIR: v.Pair = v.Pair("a.html", "pt-br/a.html", "https://www.veripura.com/a.html", "https://www.veripura.com/pt-br/a.html")
B_PAIR: v.Pair = v.Pair("b.html", "pt-br/b.html", "https://www.veripura.com/b.html", "https://www.veripura.com/pt-br/b.html")

VALID_EN = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>A page</title>
<meta name="description" content="English description.">
<link rel="canonical" href="https://www.veripura.com/a.html">
<link rel="alternate" hreflang="en" href="https://www.veripura.com/a.html">
<link rel="alternate" hreflang="pt-BR" href="https://www.veripura.com/pt-br/a.html">
<link rel="alternate" hreflang="x-default" href="https://www.veripura.com/a.html">
<meta name="vp-counterpart" data-lang="pt-BR" content="pt-br/a.html">
<script src="lang.js"></script>
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="pt_BR">
<meta property="og:url" content="https://www.veripura.com/a.html">
<meta property="og:title" content="A page">
<meta property="og:description" content="English description.">
<meta property="og:image:alt" content="English alt.">
<meta name="twitter:title" content="A page">
<meta name="twitter:description" content="English description.">
<meta name="twitter:image:alt" content="English alt.">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"WebPage","url":"https://www.veripura.com/a.html","name":"A page","inLanguage":"en"},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://www.veripura.com/a.html"}]}]}</script>
</head>
<body>
<nav class="nav" aria-label="Main"><div class="nav-right"><div class="lang-switch" role="group" aria-label="Language"><a href="a.html" data-lang-switch="en" hreflang="en" lang="en" aria-current="true">EN</a><a href="pt-br/a.html" data-lang-switch="pt-BR" hreflang="pt-BR" lang="pt-BR">PT</a></div></div></nav>
<section id="one"><h2>Title.</h2><p>Text.</p></section>
<section id="contact"><form id="form" action="https://formspree.io/f/xvkzqnzr" method="POST"><input type="hidden" name="language" value="en"><input name="name"><button type="submit">Send</button></form></section>
<footer><a href="#one">Top</a></footer>
</body>
</html>
"""

VALID_PT = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Uma página</title>
<meta name="description" content="Descrição em português.">
<link rel="canonical" href="https://www.veripura.com/pt-br/a.html">
<link rel="alternate" hreflang="en" href="https://www.veripura.com/a.html">
<link rel="alternate" hreflang="pt-BR" href="https://www.veripura.com/pt-br/a.html">
<link rel="alternate" hreflang="x-default" href="https://www.veripura.com/a.html">
<meta name="vp-counterpart" data-lang="en" content="../a.html">
<script src="../lang.js"></script>
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:url" content="https://www.veripura.com/pt-br/a.html">
<meta property="og:title" content="Uma página">
<meta property="og:description" content="Descrição em português.">
<meta property="og:image:alt" content="Texto alternativo.">
<meta name="twitter:title" content="Uma página">
<meta name="twitter:description" content="Descrição em português.">
<meta name="twitter:image:alt" content="Texto alternativo.">
<script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"WebPage","url":"https://www.veripura.com/pt-br/a.html","name":"Uma página","inLanguage":"pt-BR"},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Início","item":"https://www.veripura.com/pt-br/a.html"}]}]}</script>
</head>
<body>
<nav class="nav" aria-label="Principal"><div class="nav-right"><div class="lang-switch" role="group" aria-label="Idioma"><a href="../a.html" data-lang-switch="en" hreflang="en" lang="en">EN</a><a href="a.html" data-lang-switch="pt-BR" hreflang="pt-BR" lang="pt-BR" aria-current="true">PT</a></div></div></nav>
<section id="one"><h2>Título.</h2><p>Texto.</p></section>
<section id="contact"><form id="form" action="https://formspree.io/f/xvkzqnzr" method="POST"><input type="hidden" name="language" value="pt-BR"><input name="name"><button type="submit">Enviar</button></form></section>
<footer><a href="#one">Topo</a></footer>
</body>
</html>
"""

VALID_LANG_JS = "(function(){'use strict';var KEY='vp-lang';try{localStorage.getItem(KEY);}catch(e){}if(false){location.replace('x');}})();"

VALID_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>https://www.veripura.com/a.html</loc><lastmod>2026-12-18</lastmod><xhtml:link rel="alternate" hreflang="en" href="https://www.veripura.com/a.html"/><xhtml:link rel="alternate" hreflang="pt-BR" href="https://www.veripura.com/pt-br/a.html"/><xhtml:link rel="alternate" hreflang="x-default" href="https://www.veripura.com/a.html"/></url>
<url><loc>https://www.veripura.com/pt-br/a.html</loc><lastmod>2026-12-18</lastmod><xhtml:link rel="alternate" hreflang="en" href="https://www.veripura.com/a.html"/><xhtml:link rel="alternate" hreflang="pt-BR" href="https://www.veripura.com/pt-br/a.html"/><xhtml:link rel="alternate" hreflang="x-default" href="https://www.veripura.com/a.html"/></url>
</urlset>
"""

VALID_LLMS = """# VeriPura

## Português (Brasil)

- [Uma página](https://www.veripura.com/pt-br/a.html): Descrição em português.
"""

VALID_GLOSSARY = """<!-- forbidden:start -->
- aprov*
- conforme
- em conformidade
- 50+
<!-- forbidden:end -->
<!-- ptpt:start -->
- equipa
<!-- ptpt:end -->
"""

VALID_DEPLOY_YML = """jobs:
  x:
    steps:
      - with:
          exclude: |
            **/.git*
            docs/**
            .claude/**
            tests/**
"""

VALID_DEPLOY_PY = 'EXCLUDED_DIRS = {\n    ".git",\n    "docs",\n    "tests",\n}\n'

FILES: dict[str, str] = {
    "a.html": VALID_EN,
    "pt-br/a.html": VALID_PT,
    "lang.js": VALID_LANG_JS,
    "sitemap.xml": VALID_SITEMAP,
    "llms.txt": VALID_LLMS,
    "docs/pt-br-glossary.md": VALID_GLOSSARY,
    ".github/workflows/deploy.yml": VALID_DEPLOY_YML,
    "deploy.py": VALID_DEPLOY_PY,
}


def build_fixture(tmp: Path, overrides: dict[str, str] | None = None) -> Path:
    """Write a minimal valid site into tmp, with overrides (repo-relative path -> full text) applied."""
    files = dict(FILES)
    files.update(overrides or {})
    for rel, text in files.items():
        p = tmp / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8"))
    return tmp


def replace_in(tmp: Path, rel: str, old: str, new: str) -> None:
    """Replace the first occurrence of old with new in tmp/rel; raise AssertionError if old is not present."""
    p = tmp / rel
    text = p.read_bytes().decode("utf-8")
    if old not in text:
        raise AssertionError(f"{old!r} not found in {rel}")
    p.write_bytes(text.replace(old, new, 1).encode("utf-8"))


class FixtureCase(unittest.TestCase):
    """Base: a fresh fixture directory per test."""

    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.addCleanup(self._td.cleanup)
        self.tmp = build_fixture(Path(self._td.name))

    def pt(self, old: str, new: str) -> None:
        replace_in(self.tmp, "pt-br/a.html", old, new)

    def en(self, old: str, new: str) -> None:
        replace_in(self.tmp, "a.html", old, new)

    @staticmethod
    def by_target(results: list[v.CheckResult], target: str) -> v.CheckResult:
        found = [r for r in results if r.target == target]
        assert found, f"no result for {target}"
        return found[0]

    @staticmethod
    def text(r: v.CheckResult) -> str:
        return " | ".join(r.messages)


class TestFixtures(FixtureCase):
    def test_valid_fixture_passes(self) -> None:  # V1
        results = v.run_all(self.tmp, [FIX_PAIR])
        bad = [f"{r.check} {r.target}: {r.messages}" for r in results if not r.ok]
        self.assertEqual(bad, [])
        self.assertEqual(v.main(["--root", str(self.tmp)]), 0)

    def test_lang_wrong_code(self) -> None:  # V2
        self.pt('lang="pt-BR"', 'lang="pt"')
        r = self.by_target(v.check_lang(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)
        self.assertIn("pt-BR", self.text(r))

    def test_canonical_points_to_en(self) -> None:  # V3
        self.pt('<link rel="canonical" href="https://www.veripura.com/pt-br/a.html">',
                '<link rel="canonical" href="https://www.veripura.com/a.html">')
        r = self.by_target(v.check_canonical_and_og(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)

    def test_hreflang_missing_x_default(self) -> None:  # V4
        self.pt('<link rel="alternate" hreflang="x-default" href="https://www.veripura.com/a.html">\n', "")
        r = self.by_target(v.check_hreflang(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)
        self.assertIn("x-default", self.text(r))

    def test_hreflang_not_reciprocal(self) -> None:  # V5
        self.en('hreflang="pt-BR" href="https://www.veripura.com/pt-br/a.html"',
                'hreflang="pt-BR" href="https://www.veripura.com/pt-br/b.html"')
        r = self.by_target(v.check_hreflang(self.tmp, FIX_PAIR), "a.html")
        self.assertFalse(r.ok)

    def test_counterpart_meta_wrong_target(self) -> None:  # V6
        self.pt('content="../a.html"', 'content="a.html"')
        r = self.by_target(v.check_counterpart_and_switcher(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)

    def test_switcher_aria_current_wrong(self) -> None:  # V46
        self.pt('lang="en">EN</a>', 'lang="en" aria-current="true">EN</a>')
        self.pt(' aria-current="true">PT</a>', ">PT</a>")
        r = self.by_target(v.check_counterpart_and_switcher(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)

    def test_lang_js_script_missing(self) -> None:  # V47
        self.pt('<script src="../lang.js"></script>\n', "")
        r = self.by_target(v.check_counterpart_and_switcher(self.tmp, FIX_PAIR), "pt-br/a.html")
        self.assertFalse(r.ok)
        self.assertIn("lang.js", self.text(r))

    def test_em_dash_char(self) -> None:  # V7
        self.pt("<p>Texto.</p>", "<p>Título\u2014x</p>")
        r = v.check_no_em_dash(self.tmp, "pt-br/a.html")
        self.assertFalse(r.ok)
        self.assertIn("line", self.text(r))

    def test_em_dash_entity(self) -> None:  # V8
        self.pt("<p>Texto.</p>", "<p>a &mdash; b</p>")
        self.assertFalse(v.check_no_em_dash(self.tmp, "pt-br/a.html").ok)

    def forbidden(self) -> v.CheckResult:
        return v.check_forbidden_words(self.tmp, "pt-br/a.html", v.read_glossary_terms(self.tmp, "forbidden"), "forbidden")

    def test_forbidden_prefix(self) -> None:  # V9
        self.pt("<p>Texto.</p>", "<p>Embarque aprovado.</p>")
        r = self.forbidden()
        self.assertFalse(r.ok)
        self.assertIn("aprov* -> aprovado", self.text(r))

    def test_forbidden_multiword(self) -> None:  # V10
        self.pt("<p>Texto.</p>", "<p>Produto em conformidade.</p>")
        self.assertFalse(self.forbidden().ok)

    def test_forbidden_ignored_in_style_and_pre(self) -> None:  # V11
        self.pt("</head>", "<style>.aprovado{}</style>\n</head>")
        self.pt("<p>Texto.</p>", "<p>Texto.</p><pre>aprovado</pre>")
        self.assertTrue(self.forbidden().ok)

    def test_ptpt_word(self) -> None:  # V12
        self.pt("<p>Texto.</p>", "<p>A equipa.</p>")
        r = v.check_forbidden_words(self.tmp, "pt-br/a.html", v.read_glossary_terms(self.tmp, "ptpt"), "ptpt")
        self.assertFalse(r.ok)

    def test_word_boundary(self) -> None:  # V13
        self.pt("<p>Texto.</p>", "<p>conformidade regulatória</p>")
        self.assertTrue(self.forbidden().ok)

    def links(self, pairs: list[v.Pair] | None = None) -> v.CheckResult:
        return v.check_internal_links(self.tmp, v.load_page(self.tmp, "pt-br/a.html"), pairs or [FIX_PAIR])

    def test_broken_internal_link(self) -> None:  # V14
        self.pt('<a href="#one">Topo</a>', '<a href="../missing.html">Topo</a>')
        r = self.links()
        self.assertFalse(r.ok)
        self.assertIn("missing.html", self.text(r))

    def test_missing_fragment(self) -> None:  # V15
        self.pt('<a href="#one">Topo</a>', '<a href="#nope">Topo</a>')
        r = self.links()
        self.assertFalse(r.ok)
        self.assertIn("nope", self.text(r))

    def test_stale_fallback(self) -> None:  # V16
        build_fixture(self.tmp, {
            "b.html": VALID_EN.replace("a.html", "b.html"),
            "pt-br/b.html": VALID_PT.replace("a.html", "b.html"),
        })
        self.pt('<a href="#one">Topo</a>', '<a href="../b.html">Topo</a>')
        r = self.links([FIX_PAIR, B_PAIR])
        self.assertFalse(r.ok)
        self.assertIn("stale fallback", self.text(r))

    def test_inline_js_href(self) -> None:  # V17
        self.pt("</body>", '<script>var D=[{"href": "../missing.html"}];</script>\n</body>')
        self.assertFalse(self.links().ok)

    def test_link_escapes_root(self) -> None:  # V18
        self.pt('<a href="#one">Topo</a>', '<a href="../../x.html">Topo</a>')
        self.assertFalse(self.links().ok)

    def test_external_links_skipped(self) -> None:  # V19
        extra = '<a href="https://x.com/VeriPura">X</a><a href="mailto:a@b.c">m</a></footer>'
        self.pt("</footer>", extra)
        self.en("</footer>", extra)
        self.assertTrue(self.links().ok)

    def test_unclosed_div(self) -> None:  # V20
        self.pt('<section id="one">', '<section id="one"><div>')
        r = v.check_tag_balance(self.tmp, "pt-br/a.html")
        self.assertFalse(r.ok)
        self.assertIn("unclosed <div>", self.text(r))

    def test_optional_end_tags_ok(self) -> None:  # V21
        self.pt("<p>Texto.</p>", "<ul><li>a<li>b</ul>")
        self.en("<p>Text.</p>", "<ul><li>a<li>b</ul>")
        self.assertTrue(v.check_tag_balance(self.tmp, "pt-br/a.html").ok)

    def test_duplicate_body_close(self) -> None:  # V22
        p = self.tmp / "pt-br/a.html"
        p.write_bytes(p.read_bytes() + b"\n</body></html>")
        self.assertFalse(v.check_tag_balance(self.tmp, "pt-br/a.html").ok)

    def test_section_count_differs(self) -> None:  # V23
        self.pt('<section id="one"><h2>Título.</h2><p>Texto.</p></section>\n', "")
        r = v.check_parity(self.tmp, FIX_PAIR)
        self.assertFalse(r.ok)
        msg = self.text(r)
        self.assertIn("section", msg)
        self.assertIn("2", msg)
        self.assertIn("1", msg)

    def test_form_field_differs(self) -> None:  # V24
        self.pt('<input name="name">', '<input name="nome">')
        self.assertFalse(v.check_parity(self.tmp, FIX_PAIR).ok)

    def test_ids_differ(self) -> None:  # V25
        self.pt('id="contact"', 'id="contato"')
        self.assertFalse(v.check_parity(self.tmp, FIX_PAIR).ok)

    def test_lang_only_card_left_out_of_parity(self) -> None:  # V48
        self.pt('<h2>Título.</h2><p>Texto.</p>', '<h2>Título.</h2><p>Texto.</p><div data-lang-only="pt"><h3>Só PT</h3><p>Texto.</p><p>Mais.</p></div>')
        self.assertTrue(v.check_parity(self.tmp, FIX_PAIR).ok)

    def test_extra_paragraph_still_fails_parity(self) -> None:  # V49
        self.pt('<h2>Título.</h2><p>Texto.</p>', '<h2>Título.</h2><p>Texto.</p><p>Extra.</p>')
        self.assertFalse(v.check_parity(self.tmp, FIX_PAIR).ok)

    def test_meta_not_translated(self) -> None:  # V26
        self.pt('<meta property="og:description" content="Descrição em português.">',
                '<meta property="og:description" content="English description.">')
        self.assertFalse(v.check_translated_meta(self.tmp, FIX_PAIR).ok)

    def test_jsonld_invalid(self) -> None:  # V27
        self.pt("}]}]}</script>", "}]}]</script>")
        r = v.check_jsonld(self.tmp, FIX_PAIR)
        self.assertFalse(r.ok)

    def test_jsonld_en_url(self) -> None:  # V28
        self.pt('"@type":"WebPage","url":"https://www.veripura.com/pt-br/a.html"',
                '"@type":"WebPage","url":"https://www.veripura.com/a.html"')
        self.assertFalse(v.check_jsonld(self.tmp, FIX_PAIR).ok)

    def test_form_language_missing(self) -> None:  # V29
        self.pt('<input type="hidden" name="language" value="pt-BR">', "")
        self.assertFalse(v.check_form_language(self.tmp, FIX_PAIR).ok)

    def test_form_language_wrong_value(self) -> None:  # V30
        self.pt('value="pt-BR"', 'value="en"')
        self.assertFalse(v.check_form_language(self.tmp, FIX_PAIR).ok)

    def test_form_action_differs(self) -> None:  # V31
        self.pt("https://formspree.io/f/xvkzqnzr", "https://formspree.io/f/other")
        self.assertFalse(v.check_form_language(self.tmp, FIX_PAIR).ok)

    def test_no_forms_passes(self) -> None:  # V32
        form = re.compile(r"<form.*?</form>", re.DOTALL)
        for rel in ("a.html", "pt-br/a.html"):
            p = self.tmp / rel
            p.write_bytes(form.sub("", p.read_bytes().decode("utf-8")).encode("utf-8"))
        r = v.check_form_language(self.tmp, FIX_PAIR)
        self.assertTrue(r.ok)
        self.assertIn("no forms", self.text(r))

    def test_sitemap_missing_pt(self) -> None:  # V33
        lines = VALID_SITEMAP.splitlines(keepends=True)
        lines = [ln for ln in lines if not ln.startswith("<url><loc>https://www.veripura.com/pt-br/")]
        (self.tmp / "sitemap.xml").write_text("".join(lines), encoding="utf-8")
        self.assertFalse(v.check_sitemap(self.tmp, [FIX_PAIR]).ok)

    def test_sitemap_missing_alternates(self) -> None:  # V34
        lines = VALID_SITEMAP.splitlines(keepends=True)
        lines[2] = re.sub(r"<xhtml:link[^>]*/>", "", lines[2])
        (self.tmp / "sitemap.xml").write_text("".join(lines), encoding="utf-8")
        self.assertFalse(v.check_sitemap(self.tmp, [FIX_PAIR]).ok)

    def test_sitemap_malformed(self) -> None:  # V35
        (self.tmp / "sitemap.xml").write_text(VALID_SITEMAP[:50], encoding="utf-8")
        self.assertFalse(v.check_sitemap(self.tmp, [FIX_PAIR]).ok)

    def test_llms_missing_section(self) -> None:  # V36
        (self.tmp / "llms.txt").write_text("# VeriPura\n", encoding="utf-8")
        self.assertFalse(v.check_llms(self.tmp, [FIX_PAIR]).ok)

    def test_orphan_pt_page(self) -> None:  # V37
        build_fixture(self.tmp, {"pt-br/z.html": VALID_PT})
        r = v.check_registry(self.tmp, [FIX_PAIR])
        self.assertFalse(r.ok)
        self.assertIn("z.html", self.text(r))

    def test_unpaired_en_with_hreflang(self) -> None:  # V38
        build_fixture(self.tmp, {"b.html": '<html><head><link rel="alternate" hreflang="pt-BR" href="x"></head></html>'})
        self.assertFalse(v.check_registry(self.tmp, [FIX_PAIR]).ok)

    def test_glossary_markers_missing(self) -> None:  # V39
        (self.tmp / "docs/pt-br-glossary.md").write_text("<!-- ptpt:start -->\n- equipa\n<!-- ptpt:end -->\n", encoding="utf-8")
        results = v.run_all(self.tmp, [FIX_PAIR])
        forb = [r for r in results if r.check == "forbidden"]
        self.assertTrue(forb)
        self.assertTrue(all(not r.ok for r in forb))
        self.assertIn("GlossaryFormatError", self.text(forb[0]))
        self.assertTrue(all(r.ok for r in results if r.check == "lang"))

    def test_lang_js_third_party(self) -> None:  # V40
        p = self.tmp / "lang.js"
        p.write_text(VALID_LANG_JS + "//https://cdn.example.com", encoding="utf-8")
        self.assertFalse(v.check_lang_js(self.tmp).ok)

    def test_lang_js_too_big(self) -> None:  # V41
        (self.tmp / "lang.js").write_text(VALID_LANG_JS + "/*" + "x" * 5000 + "*/", encoding="utf-8")
        self.assertFalse(v.check_lang_js(self.tmp).ok)

    def test_pt_js_scanned_for_forbidden_terms(self) -> None:  # B1
        """Any *.js under pt-br/ (for example estimator.js) is scanned for forbidden terms, ptpt terms and em dashes."""
        (self.tmp / "pt-br" / "estimator.js").write_text("var a = 'Embarque aprovado';", encoding="utf-8")
        results = v.run_all(self.tmp, [FIX_PAIR])
        r = self.by_target([x for x in results if x.check == "forbidden"], "pt-br/estimator.js")
        self.assertFalse(r.ok)
        self.assertIn("aprov", self.text(r))

    def test_pt_js_scanned_for_ptpt_and_em_dash(self) -> None:  # B2
        (self.tmp / "pt-br" / "estimator.js").write_text("var a = 'A equipa \u2014 pronta';", encoding="utf-8")
        results = v.run_all(self.tmp, [FIX_PAIR])
        self.assertFalse(self.by_target([x for x in results if x.check == "ptpt"], "pt-br/estimator.js").ok)
        self.assertFalse(self.by_target([x for x in results if x.check == "em_dash"], "pt-br/estimator.js").ok)

    def test_pt_js_clean_passes(self) -> None:  # B3
        (self.tmp / "pt-br" / "estimator.js").write_text("var a = 'Embarques por ano';", encoding="utf-8")
        results = v.run_all(self.tmp, [FIX_PAIR])
        js = [x for x in results if x.target == "pt-br/estimator.js"]
        self.assertEqual(sorted(x.check for x in js), ["em_dash", "forbidden", "ptpt"])
        self.assertTrue(all(x.ok for x in js))
        self.assertTrue(all(x.ok for x in results))

    def test_no_pt_js_means_no_js_results(self) -> None:  # B4
        results = v.run_all(self.tmp, [FIX_PAIR])
        self.assertFalse([x for x in results if x.target.endswith(".js") and x.target != "lang.js"])

    def test_deploy_yml_missing_docs(self) -> None:  # V42
        replace_in(self.tmp, ".github/workflows/deploy.yml", "            docs/**\n", "")
        self.assertFalse(v.check_deploy_excludes(self.tmp).ok)

    def test_deploy_py_missing_tests(self) -> None:  # V43
        replace_in(self.tmp, "deploy.py", '    "tests",\n', "")
        self.assertFalse(v.check_deploy_excludes(self.tmp).ok)

    def test_charset_late(self) -> None:  # V44
        self.pt('<meta charset="UTF-8">\n<title>Uma página</title>',
                '<title>Uma página</title>\n<style>a{}</style>\n<meta charset="UTF-8">')
        self.assertFalse(v.check_charset_first(self.tmp, FIX_PAIR).ok)

    def test_english_aria_label_fails(self) -> None:  # C1
        for label in ("Main", "Breadcrumb", "Close", "Menu", "Navigation", "Toggle"):
            build_fixture(self.tmp)
            self.pt('aria-label="Principal"', 'aria-label="%s"' % label)
            r = v.check_aria_labels(self.tmp, "pt-br/a.html")
            self.assertFalse(r.ok, label)
            self.assertIn(label, self.text(r))

    def test_translated_aria_label_passes(self) -> None:  # C2
        self.pt('aria-label="Principal"', 'aria-label="Trilha de navegação"')
        self.assertTrue(v.check_aria_labels(self.tmp, "pt-br/a.html").ok)
        results = v.run_all(self.tmp, [FIX_PAIR])
        self.assertTrue(all(r.ok for r in results if r.check == "aria_labels"))

    def test_missing_pt_file(self) -> None:  # V45
        os.remove(self.tmp / "pt-br/a.html")
        results = v.run_all(self.tmp, [FIX_PAIR])
        pt_results = [r for r in results if r.target == "pt-br/a.html"]
        self.assertTrue(pt_results)
        self.assertTrue(all(not r.ok for r in pt_results))
        self.assertIn("No such file", self.text(pt_results[0]))

    def test_term_to_regex_forms(self) -> None:
        self.assertIsNotNone(v.term_to_regex("aprov*").search("Aprovação"))
        self.assertIsNone(v.term_to_regex("conforme").search("conformidade"))
        self.assertIsNone(v.term_to_regex("50+").search("150+"))
        self.assertIsNotNone(v.term_to_regex("50+").search("50+ agentes"))

    def test_resolve_ref_cases(self) -> None:
        self.assertEqual(v.resolve_ref("pt-br/a.html", "../food.html"), ("food.html", ""))
        self.assertEqual(v.resolve_ref("pt-br/a.html", "#x"), ("pt-br/a.html", "x"))
        self.assertEqual(v.resolve_ref("pt-br/a.html", "../guides/"), ("guides/index.html", ""))
        self.assertEqual(v.resolve_ref("pt-br/a.html", "https://x.com/"), (None, ""))
        self.assertEqual(v.resolve_ref("index.html", "guides/#top"), ("guides/index.html", "top"))

    def test_url_to_repo_path_cases(self) -> None:
        self.assertEqual(v.url_to_repo_path("https://www.veripura.com/"), "index.html")
        self.assertEqual(v.url_to_repo_path("https://www.veripura.com/pt-br/"), "pt-br/index.html")
        self.assertEqual(v.url_to_repo_path("https://www.veripura.com/core.html#a"), "core.html")
        self.assertIsNone(v.url_to_repo_path("https://food.veripura.com/"))

    def test_glossary_real_blocks_parse(self) -> None:
        """The real glossary exposes both marker blocks in the format the verifier needs."""
        forb = v.read_glossary_terms(v.ROOT, "forbidden")
        ptpt = v.read_glossary_terms(v.ROOT, "ptpt")
        self.assertEqual(len(forb), 16)
        self.assertEqual(len(ptpt), 15)
        self.assertIn("aprov*", forb)
        self.assertIn("telemóvel", ptpt)

    def test_real_deploy_and_lang_js(self) -> None:
        """Steps 1 and 3 of the plan: deploy excludes and lang.js pass on the real repo."""
        for check in (v.check_deploy_excludes, v.check_lang_js):
            r = check(v.ROOT)
            self.assertTrue(r.ok, f"{r.check}: {r.messages}")


class TestRealRepo(unittest.TestCase):
    """Integration tests (I1 to I8). They fail until the PT pages exist (plan steps 6 to 9)."""

    def test_real_repo_all_checks_pass(self) -> None:  # I1
        results = v.run_all(v.ROOT, v.PAIRS)
        bad = [f"{r.check} {r.target}: {'; '.join(r.messages)}" for r in results if not r.ok]
        self.assertEqual(bad, [], "\n".join(bad))

    def test_real_repo_pairs_registry_matches_files(self) -> None:  # I2
        files = sorted(x.relative_to(v.ROOT).as_posix() for x in (v.ROOT / "pt-br").rglob("*.html"))
        self.assertEqual(sorted(p.pt for p in v.PAIRS), files)

    @staticmethod
    def read(rel: str) -> str:
        return (v.ROOT / rel).read_bytes().decode("utf-8")

    def test_real_repo_code_block_identical(self) -> None:  # I3
        pat = re.compile(r"<pre><code>.*?</code></pre>", re.DOTALL)
        self.assertEqual(pat.search(self.read("core.html")).group(0), pat.search(self.read("pt-br/core.html")).group(0))

    def test_real_repo_option_values_english(self) -> None:  # I4
        for name in ("index.html", "core.html"):
            en = re.findall(r"<option[^>]*>([^<]*)</option>", self.read(name))
            pt = re.findall(r'<option value="([^"]*)"[^>]*>', self.read("pt-br/" + name))
            self.assertEqual([t.strip() for t in en], pt, name)

    def test_real_repo_privacy_placeholders(self) -> None:  # I5
        pat = r'<span class="ph">(\[[^\]]+\])</span>'
        self.assertEqual(re.findall(pat, self.read("privacy.html")), re.findall(pat, self.read("pt-br/privacy.html")))

    def test_real_repo_privacy_language_sentence(self) -> None:  # I6
        en, pt = self.read("privacy.html"), self.read("pt-br/privacy.html")
        self.assertIn("localStorage", en)
        self.assertIn("localStorage", pt)
        self.assertIn("language choice", en)
        self.assertIn("escolha de idioma", pt)

    def test_real_repo_patent_wording(self) -> None:  # I7
        pt = self.read("pt-br/core.html")
        self.assertIn("64/088,697", pt)
        self.assertIn("pedido provisório de patente nos EUA", pt)

    def test_real_repo_agent_count(self) -> None:  # I8
        for rel in ("pt-br/index.html", "pt-br/core.html"):
            self.assertIn("70+ agentes especializados", self.read(rel))

    # ---- batch B (food, food-estimator, pt-br/estimator.js)

    def test_real_repo_food_code_block_identical(self) -> None:  # B5
        pat = re.compile(r"<pre><code>.*?</code></pre>", re.DOTALL)
        self.assertEqual(pat.search(self.read("food.html")).group(0), pat.search(self.read("pt-br/food.html")).group(0))

    def test_real_repo_food_role_option_values_english(self) -> None:  # B6
        en = re.findall(r"<option>([^<]*)</option>", self.read("food.html"))
        pt = re.findall(r'<option value="([^"]*)"[^>]*>', self.read("pt-br/food.html"))
        self.assertEqual([t.strip() for t in en], pt)

    def test_real_repo_free_trial_links_kept(self) -> None:  # B7
        for name in ("food.html", "food-estimator.html"):
            self.assertEqual(
                self.read(name).count('href="https://food.veripura.com/"'),
                self.read("pt-br/" + name).count('href="https://food.veripura.com/"'),
                name,
            )
            self.assertIn(">Teste grátis</a>", self.read("pt-br/" + name))

    def test_real_repo_estimator_same_logic_and_ids(self) -> None:  # B8
        en, pt = self.read("estimator.js"), self.read("pt-br/estimator.js")
        ids = lambda s: sorted(set(re.findall(r"est-[A-Za-z0-9]+", s)))
        self.assertEqual(ids(en), ids(pt))
        for token in ("FEE_PCT = 0.8", "MIN_USD = 100", "['USD', ", "['BRL', ", "5.05", "avoid: 75", "PRESETS", "'est-send'"):
            self.assertEqual(en.count(token) > 0, pt.count(token) > 0, token)
        self.assertEqual(re.findall(r"\['[A-Z]{3}', '[^']*', ([0-9.]+)\]", en), re.findall(r"\['[A-Z]{3}', '[^']*', ([0-9.]+)\]", pt))
        self.assertIn("'pt-BR'", pt)
        self.assertNotIn("'en'", pt)
        self.assertNotIn("toLocaleString", pt)

    def test_real_repo_pt_pages_load_local_estimator(self) -> None:  # B9
        for name in ("food.html", "food-estimator.html"):
            pt = self.read("pt-br/" + name)
            self.assertIn('<script src="estimator.js?v=1" defer></script>', pt)
            self.assertIn('href="../estimator.css?v=1"', pt)
            self.assertNotIn("../estimator.js", pt)

    def test_real_repo_no_stale_food_fallback_links(self) -> None:  # B10
        for name in ("index.html", "core.html", "privacy.html", "food.html", "food-estimator.html"):
            pt = self.read("pt-br/" + name)
            # The EN switcher link is the only legitimate link to the EN file.
            body = re.sub(r'<a href="\.\./[a-z-]+\.html" data-lang-switch="en"[^>]*>', "", pt)
            self.assertNotIn('href="../food.html', body, name)
            self.assertNotIn('href="../food-estimator.html', body, name)

    def test_real_repo_en_estimate_carry_over_unchanged(self) -> None:  # B11
        en = self.read("food.html")
        self.assertIn(
            "(function(){try{var q=new URLSearchParams(location.search).get('est');if(!q)return;var t=document.querySelector('[name=\"problem\"]'),h=document.querySelector('input[name=\"asked_about\"]');if(t&&!t.value)t.value=q.slice(0,500);if(h)h.value='Cost estimate';}catch(e){}})();",
            en,
        )

    def test_real_repo_pt_form_hidden_language(self) -> None:  # B12
        self.assertIn('<input type="hidden" name="language" value="en">', self.read("food.html"))
        self.assertIn('<input type="hidden" name="language" value="pt-BR">', self.read("pt-br/food.html"))

    # ---- batch C (building-supplies, cosmetics, supplements, pharmaceuticals)

    C_NAMES = ("building-supplies.html", "cosmetics.html", "supplements.html", "pharmaceuticals.html")

    def test_real_repo_batch_c_registered(self) -> None:  # C3
        for name in self.C_NAMES:
            self.assertIn(name, [p.en for p in v.PAIRS], name)
            self.assertIn("https://www.veripura.com/pt-br/" + name, self.read("sitemap.xml"), name)
            self.assertIn("https://www.veripura.com/pt-br/" + name, self.read("llms.txt"), name)

    def test_real_repo_batch_c_code_block_identical(self) -> None:  # C4
        pat = re.compile(r"<pre><code>.*?</code></pre>", re.DOTALL)
        for name in self.C_NAMES:
            self.assertEqual(pat.search(self.read(name)).group(0), pat.search(self.read("pt-br/" + name)).group(0), name)

    def test_real_repo_batch_c_role_option_values_english(self) -> None:  # C5
        for name in self.C_NAMES:
            en = re.findall(r"<option>([^<]*)</option>", self.read(name))
            pt = re.findall(r'<option value="([^"]*)"[^>]*>', self.read("pt-br/" + name))
            self.assertEqual([t.strip() for t in en], pt, name)

    def test_real_repo_batch_c_form_fields(self) -> None:  # C6
        for name in self.C_NAMES:
            self.assertIn('<input type="hidden" name="language" value="en">', self.read(name), name)
            pt = self.read("pt-br/" + name)
            self.assertIn('<input type="hidden" name="language" value="pt-BR">', pt, name)
            self.assertRegex(pt, r'name="_subject" value="New enquiry from veripura\.com/pt-br \([A-Za-z ]+\)"')

    def test_real_repo_no_stale_batch_c_fallback_links(self) -> None:  # C7
        for pt_file in sorted((v.ROOT / "pt-br").glob("*.html")):
            body = re.sub(r'<a href="\.\./[a-z-]+\.html" data-lang-switch="en"[^>]*>', "", pt_file.read_text(encoding="utf-8"))
            for name in self.C_NAMES:
                self.assertNotIn('href="../' + name, body, pt_file.name)

    def test_real_repo_no_english_aria_labels_in_pt(self) -> None:  # C8
        for pt_file in sorted((v.ROOT / "pt-br").glob("*.html")):
            r = v.check_aria_labels(v.ROOT, pt_file.relative_to(v.ROOT).as_posix())
            self.assertTrue(r.ok, r.messages)

    def test_real_repo_batch_c_cta_and_example_tag(self) -> None:  # C9
        for name in self.C_NAMES:
            pt = self.read("pt-br/" + name)
            self.assertIn(">Conversar sobre um piloto</a>", pt, name)
            self.assertNotIn("Discuss a pilot", pt, name)
            self.assertNotIn("Free trial", pt, name)

    def test_real_repo_batch_c_faq_schema_matches_visible(self) -> None:  # C10
        import html as _html
        for name in self.C_NAMES:
            pt = self.read("pt-br/" + name)
            visible = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", pt, re.S)
            ld = json.loads(re.search(r'<script type="application/ld\+json" id="seo-ld">(.*?)</script>', pt, re.S).group(1))
            faq = [n for n in ld["@graph"] if n["@type"] == "FAQPage"][0]["mainEntity"]
            self.assertEqual(
                [(_html.unescape(q), _html.unescape(a)) for q, a in visible],
                [(e["name"], e["acceptedAnswer"]["text"]) for e in faq],
                name,
            )


# ---------------------------------------------------------------- batch D: guides one level deeper

GUIDE_PAIR: v.Pair = v.Pair("guides/g.html", "pt-br/guides/g.html", "https://www.veripura.com/guides/g.html", "https://www.veripura.com/pt-br/guides/g.html")
GUIDE_INDEX_PAIR: v.Pair = v.Pair("guides/index.html", "pt-br/guides/index.html", "https://www.veripura.com/guides/", "https://www.veripura.com/pt-br/guides/")


def guide_page(lang: str, name: str, *, h1: str, ext: str = "https://example.gov/rule", cards: str = "") -> str:
    """A minimal guide or guides-index page. lang 'en' or 'pt'; name 'g' or 'index'. Index pages use the directory canonical form."""
    is_pt = lang == "pt"
    en_url = "https://www.veripura.com/guides/" if name == "index" else f"https://www.veripura.com/guides/{name}.html"
    pt_url = "https://www.veripura.com/pt-br/guides/" if name == "index" else f"https://www.veripura.com/pt-br/guides/{name}.html"
    own = pt_url if is_pt else en_url
    up = "../../" if is_pt else "../"
    other_href = f"../../guides/{name}.html" if is_pt else f"../pt-br/guides/{name}.html"
    own_href = f"{name}.html"
    en_href, pt_href = (other_href, own_href) if is_pt else (own_href, other_href)
    cur_en, cur_pt = ("", ' aria-current="true"') if is_pt else (' aria-current="true"', "")
    oloc, oalt = ("pt_BR", "en_US") if is_pt else ("en_US", "pt_BR")
    word = "Texto" if is_pt else "Text"
    return f"""<!DOCTYPE html>
<html lang="{'pt-BR' if is_pt else 'en'}">
<head>
<meta charset="UTF-8">
<title>{h1} | VeriPura</title>
<meta name="description" content="{word} description {lang}.">
<link rel="canonical" href="{own}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="pt-BR" href="{pt_url}">
<link rel="alternate" hreflang="x-default" href="{en_url}">
<meta name="vp-counterpart" data-lang="{'en' if is_pt else 'pt-BR'}" content="{other_href}">
<script src="{up}lang.js"></script>
<meta property="og:locale" content="{oloc}">
<meta property="og:locale:alternate" content="{oalt}">
<meta property="og:url" content="{own}">
</head>
<body>
<nav class="nav"><a href="{en_href}" data-lang-switch="en"{cur_en}>EN</a><a href="{pt_href}" data-lang-switch="pt-BR"{cur_pt}>PT</a></nav>
<link rel="stylesheet" href="{up}fonts/x.css">
<main><h1>{h1}</h1><p><a href="{ext}">Source</a> <a href="{up}core.html">Core</a> <a href="../food.html">Food</a> <a href="index.html">Guides</a></p>{cards}</main>
</body>
</html>
"""


class TestGuides(unittest.TestCase):
    """Batch D: pages one level below the site root (pt-br/guides/x.html)."""

    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.addCleanup(self._td.cleanup)
        self.tmp = Path(self._td.name)
        files = {
            "lang.js": VALID_LANG_JS, "core.html": "<html></html>", "food.html": "<html></html>",
            "pt-br/core.html": "<html></html>", "pt-br/food.html": "<html></html>", "fonts/x.css": "",
            "guides/g.html": guide_page("en", "g", h1="Guide G"),
            "pt-br/guides/g.html": guide_page("pt", "g", h1="Guia G"),
            "guides/index.html": guide_page("en", "index", h1="Guides", cards='<a class="card" href="g.html"><b>Guide G</b><span>x</span></a>'),
            "pt-br/guides/index.html": guide_page("pt", "index", h1="Guias", cards='<a class="card" href="g.html"><b>Guia G</b><span>x</span></a>'),
        }
        for rel, text in files.items():
            f = self.tmp / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(text.encode("utf-8"))
        self.pairs = (GUIDE_INDEX_PAIR, GUIDE_PAIR)

    def edit(self, rel: str, old: str, new: str) -> None:
        replace_in(self.tmp, rel, old, new)

    def test_guide_depth_paths_resolve(self) -> None:  # D1
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "../../lang.js"), ("lang.js", ""))
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "../food.html"), ("pt-br/food.html", ""))
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "../../guides/g.html"), ("guides/g.html", ""))
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "index.html"), ("pt-br/guides/index.html", ""))
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "../../../x.html"), ("..ESCAPE", ""))
        self.assertEqual(v.resolve_ref("pt-br/guides/g.html", "./"), ("pt-br/guides/index.html", ""))
        self.assertEqual(v.url_to_repo_path("https://www.veripura.com/pt-br/guides/"), "pt-br/guides/index.html")
        self.assertEqual(v.url_to_repo_path("https://www.veripura.com/guides/"), "guides/index.html")

    def test_guide_pages_pass_structural_checks(self) -> None:  # D2
        for pair in self.pairs:
            for check in (v.check_canonical_and_og, v.check_hreflang, v.check_counterpart_and_switcher):
                bad = [r.messages for r in check(self.tmp, pair) if not r.ok]
                self.assertEqual(bad, [], f"{check.__name__} {pair.pt}")
            r = v.check_internal_links(self.tmp, v.load_page(self.tmp, pair.pt), self.pairs)
            self.assertTrue(r.ok, r.messages)

    def test_guide_index_uses_directory_canonical(self) -> None:  # D3
        self.edit("pt-br/guides/index.html", 'rel="canonical" href="https://www.veripura.com/pt-br/guides/"', 'rel="canonical" href="https://www.veripura.com/pt-br/guides/index.html"')
        res = v.check_canonical_and_og(self.tmp, GUIDE_INDEX_PAIR)
        self.assertFalse(all(r.ok for r in res))

    def test_guide_asset_depth_wrong(self) -> None:  # D4
        self.edit("pt-br/guides/g.html", 'src="../../lang.js"', 'src="../lang.js"')
        res = v.check_counterpart_and_switcher(self.tmp, GUIDE_PAIR)
        self.assertIn("lang.js", " ".join(m for r in res for m in r.messages))

    def test_guide_stale_fallback_to_en_guide(self) -> None:  # D5
        self.edit("pt-br/guides/g.html", 'href="index.html">Guides', 'href="../../guides/index.html">Guides')
        r = v.check_internal_links(self.tmp, v.load_page(self.tmp, "pt-br/guides/g.html"), self.pairs)
        self.assertFalse(r.ok)
        self.assertIn("stale fallback", " ".join(r.messages))

    def test_guide_en_sector_fallback_resolves_to_pt(self) -> None:  # D6
        """From pt-br/guides/, ../food.html is the PT food page; a pair registering food.html would reject ../../food.html only."""
        pairs = self.pairs + (v.Pair("food.html", "pt-br/food.html", "https://www.veripura.com/food.html", "https://www.veripura.com/pt-br/food.html"),)
        r = v.check_internal_links(self.tmp, v.load_page(self.tmp, "pt-br/guides/g.html"), pairs)
        self.assertTrue(r.ok, r.messages)
        self.edit("pt-br/guides/g.html", 'href="../food.html"', 'href="../../food.html"')
        r = v.check_internal_links(self.tmp, v.load_page(self.tmp, "pt-br/guides/g.html"), pairs)
        self.assertFalse(r.ok)

    def test_external_links_equal(self) -> None:  # D7
        self.assertTrue(v.check_external_links(self.tmp, GUIDE_PAIR).ok)

    def test_external_links_missing_in_pt(self) -> None:  # D8
        self.edit("pt-br/guides/g.html", 'href="https://example.gov/rule"', 'href="#x"')
        r = v.check_external_links(self.tmp, GUIDE_PAIR)
        self.assertFalse(r.ok)
        self.assertIn("missing in PT: https://example.gov/rule", self.text(r))

    def test_external_links_changed_in_pt(self) -> None:  # D9
        self.edit("pt-br/guides/g.html", "https://example.gov/rule", "https://example.gov/other")
        r = v.check_external_links(self.tmp, GUIDE_PAIR)
        self.assertFalse(r.ok)
        self.assertIn("only in PT", self.text(r))

    def test_external_links_ignore_own_site_and_non_guides(self) -> None:  # D10
        self.edit("pt-br/guides/g.html", 'href="../food.html"', 'href="https://www.veripura.com/pt-br/food.html"')
        self.assertTrue(v.check_external_links(self.tmp, GUIDE_PAIR).ok)
        build_fixture(self.tmp)   # adds a.html and pt-br/a.html (not a guide)
        res = v.check_external_links(self.tmp, FIX_PAIR)
        self.assertTrue(res.ok)
        self.assertIn("not a guide", res.messages)

    @staticmethod
    def text(r: v.CheckResult) -> str:
        return " | ".join(r.messages)

    def test_guide_titles_match(self) -> None:  # D11
        self.assertTrue(v.check_guide_titles(self.tmp, self.pairs, "pt").ok)
        self.assertTrue(v.check_guide_titles(self.tmp, self.pairs, "en").ok)

    def test_guide_title_differs(self) -> None:  # D12
        self.edit("pt-br/guides/index.html", "<b>Guia G</b>", "<b>Guia G longo</b>")
        r = v.check_guide_titles(self.tmp, self.pairs, "pt")
        self.assertFalse(r.ok)
        self.assertIn("differs from H1", self.text(r))
        self.assertTrue(v.check_guide_titles(self.tmp, self.pairs, "en").ok)

    def test_guide_card_missing_or_duplicated(self) -> None:  # D13
        self.edit("pt-br/guides/index.html", '<a class="card" href="g.html"><b>Guia G</b><span>x</span></a>', "")
        r = v.check_guide_titles(self.tmp, self.pairs, "pt")
        self.assertIn("has 0 cards", self.text(r))
        card = '<a class="card" href="g.html"><b>Guia G</b><span>x</span></a>'
        self.edit("pt-br/guides/index.html", "</main>", card + card + "</main>")
        self.assertIn("has 2 cards", self.text(v.check_guide_titles(self.tmp, self.pairs, "pt")))

    def test_guide_card_to_unregistered_page(self) -> None:  # D14
        self.edit("pt-br/guides/index.html", 'href="g.html"><b>Guia G', 'href="zzz.html"><b>Guia G')
        self.assertIn("not a registered guide", self.text(v.check_guide_titles(self.tmp, self.pairs, "pt")))

    def test_guide_titles_no_guides(self) -> None:  # D15
        r = v.check_guide_titles(self.tmp, (FIX_PAIR,), "pt")
        self.assertTrue(r.ok)
        self.assertIn("no guides", r.messages)


class TestRealGuides(unittest.TestCase):
    """Batch D reconciliation rules on the real repo."""

    GUIDE_PTS = sorted(p.pt for p in v.PAIRS if p.pt.startswith("pt-br/guides/"))

    def test_real_repo_guides_registered(self) -> None:  # D16
        self.assertEqual(len(self.GUIDE_PTS), 13)
        self.assertIn("pt-br/guides/index.html", self.GUIDE_PTS)

    def test_real_repo_guides_index_pair_uses_directory_urls(self) -> None:  # D17
        p = next(x for x in v.PAIRS if x.pt == "pt-br/guides/index.html")
        self.assertEqual((p.en_url, p.pt_url), ("https://www.veripura.com/guides/", "https://www.veripura.com/pt-br/guides/"))

    def test_real_repo_no_stale_guide_fallback_links(self) -> None:  # D18
        for p in v.PAIRS:
            if p.pt.startswith("pt-br/guides/"):
                continue
            text = (v.ROOT / p.pt).read_bytes().decode("utf-8")
            self.assertNotIn('href="../guides/', text, p.pt)

    def test_real_repo_guide_wording_unified(self) -> None:  # D19
        for rel in self.GUIDE_PTS:
            text = (v.ROOT / rel).read_bytes().decode("utf-8")
            for bad in ("n.º", "Perguntas comuns", "prova de origem", "posto de controle de fronteira", "registros de cadastro", "artes de rótulo"):
                self.assertNotIn(bad, text, f"{rel}: {bad}")
            self.assertEqual(text.count("<h2>Fontes.</h2>"), 0 if rel.endswith("/index.html") else 1, rel)

    def test_real_repo_guide_breadcrumbs_match_sector_pages(self) -> None:  # D20
        expect = {"cosmetics.html": "Cosméticos", "building-supplies.html": "Materiais de construção", "supplements.html": "Vitaminas e suplementos", "pharmaceuticals.html": "Produtos farmacêuticos", "food.html": "Alimentos"}
        seen: set[str] = set()
        for rel in self.GUIDE_PTS:
            if rel.endswith("/index.html"):
                continue
            text = (v.ROOT / rel).read_bytes().decode("utf-8")
            m = re.search(r'<ol><li><a href="../index.html">Início</a></li><li><a href="../([a-z-]+\.html)">([^<]+)</a></li>', text)
            self.assertIsNotNone(m, rel)
            self.assertEqual(m.group(2), expect[m.group(1)], rel)
            seen.add(m.group(1))
        self.assertEqual(seen, set(expect))


if __name__ == "__main__":
    unittest.main()
