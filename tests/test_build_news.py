"""Unit tests for scripts/build_news.py (fixtures in a tempdir) plus a real-repo check."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import build_news as bn  # noqa: E402

GLOSSARY = """# g
<!-- forbidden:start -->
- aprov*
- garant*
- conforme
<!-- forbidden:end -->
<!-- ptpt:start -->
- equipa
- ficheiro
<!-- ptpt:end -->
"""
PAGE = """<section id="media">
    <ul class="media">
      <!--news:start-->
      <li>old</li>
      <!--news:end-->
    </ul>
</section>
"""


def item(n: int = 1, **kw: str) -> dict[str, str]:
    d = {
        "id": f"item-{n}", "date": f"2026-0{n}-01" if n < 10 else "2026-10-01", "kind": "press",
        "url": f"https://example.com/{n}", "source_en": "Src", "source_pt": "Fonte",
        "title_en": f"Title {n}", "title_pt": f"Titulo {n}",
        "summary_en": "Summary.", "summary_pt": "Resumo.",
    }
    d.update(kw)
    return d


def make_root(items: list[dict[str, str]], page: str = PAGE) -> Path:
    tmp = Path(tempfile.mkdtemp())
    (tmp / "data").mkdir()
    (tmp / "docs").mkdir()
    (tmp / "pt-br").mkdir()
    (tmp / "data/news.json").write_text(json.dumps(items), encoding="utf-8")
    (tmp / "docs/pt-br-glossary.md").write_text(GLOSSARY, encoding="utf-8")
    (tmp / "index.html").write_text(page, encoding="utf-8")
    (tmp / "pt-br/index.html").write_text(page, encoding="utf-8")
    return tmp


def run(root: Path, *args: str) -> tuple[int, str]:
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        rc = bn.main(["--root", str(root), *args])
    return rc, err.getvalue()


PT = ["aprov*", "garant*", "conforme", "equipa", "ficheiro"]


class ValidationTests(unittest.TestCase):
    def errs(self, items: list[dict[str, str]]) -> list[str]:
        return bn.validate(items, PT)

    def test_valid(self) -> None:
        self.assertEqual(self.errs([item(2), item(1)]), [])

    def test_bad_url(self) -> None:
        self.assertTrue(any("https" in e for e in self.errs([item(url="http://x.com/a")])))

    def test_bad_date(self) -> None:
        self.assertTrue(any("date" in e for e in self.errs([item(date="2026-13-40")])))

    def test_dup_id(self) -> None:
        self.assertTrue(any("duplicate id" in e for e in self.errs([item(2), item(1, id="item-2")])))

    def test_dup_url(self) -> None:
        self.assertTrue(any("duplicate url" in e for e in self.errs([item(2), item(1, url="https://example.com/2")])))

    def test_em_dash(self) -> None:
        self.assertTrue(any("dash" in e for e in self.errs([item(title_en="A \u2014 B")])))

    def test_en_dash(self) -> None:
        self.assertTrue(any("dash" in e for e in self.errs([item(summary_pt="A \u2013 B")])))

    def test_forbidden_en(self) -> None:
        self.assertTrue(any("'Approved'" in e for e in self.errs([item(summary_en="Shipment approved today.")])))

    def test_forbidden_en_whole_word_only(self) -> None:
        self.assertEqual(self.errs([item(summary_en="Passport and holdings.")]), [])

    def test_forbidden_pt(self) -> None:
        self.assertTrue(any("aprov*" in e for e in self.errs([item(summary_pt="Remessa aprovada.")])))

    def test_ptpt(self) -> None:
        self.assertTrue(any("equipa" in e for e in self.errs([item(title_pt="Nossa equipa")])))

    def test_too_long(self) -> None:
        self.assertTrue(any("max 220" in e for e in self.errs([item(summary_en="x" * 221)])))

    def test_missing_language(self) -> None:
        self.assertTrue(any("title_pt" in e for e in self.errs([item(title_pt="")])))

    def test_bad_kind(self) -> None:
        self.assertTrue(any("kind" in e for e in self.errs([item(kind="blog")])))

    def test_order(self) -> None:
        self.assertTrue(any("newest first" in e for e in self.errs([item(1), item(2)])))


class BuildTests(unittest.TestCase):
    def test_idempotent(self) -> None:
        root = make_root([item(2), item(1)])
        self.assertEqual(run(root)[0], 0)
        first = (root / "index.html").read_bytes()
        self.assertEqual(run(root)[0], 0)
        self.assertEqual((root / "index.html").read_bytes(), first)
        self.assertEqual(run(root, "--check")[0], 0)

    def test_markers_missing(self) -> None:
        root = make_root([item(1)], page="<ul class=\"media\"></ul>")
        rc, err = run(root)
        self.assertEqual(rc, 1)
        self.assertIn("news:start", err)

    def test_escaping_and_language(self) -> None:
        root = make_root([item(1, title_en="A & <b>", url="https://example.com/a?x=1&y=2", title_pt="Em PT")])
        self.assertEqual(run(root)[0], 0)
        en = (root / "index.html").read_text(encoding="utf-8")
        pt = (root / "pt-br/index.html").read_text(encoding="utf-8")
        self.assertIn("A &amp; &lt;b&gt;", en)
        self.assertIn("x=1&amp;y=2", en)
        self.assertNotIn("<b>", en)
        self.assertIn("Em PT", pt)
        self.assertIn('<li><p class="src">Fonte</p><h3><a href="https://example.com/a?x=1&amp;y=2" target="_blank" rel="noopener noreferrer">Em PT</a></h3><p>Resumo.</p></li>', pt)

    def test_max_six_newest(self) -> None:
        root = make_root([item(n) for n in range(9, 0, -1)])
        self.assertEqual(run(root)[0], 0)
        en = (root / "index.html").read_text(encoding="utf-8")
        self.assertEqual(en.count("<li>"), 6)
        self.assertIn("Title 9", en)
        self.assertNotIn("Title 3<", en)
        self.assertLess(en.index("Title 9"), en.index("Title 8"))

    def test_check_does_not_write_and_fails_when_stale(self) -> None:
        root = make_root([item(1)])
        before = (root / "index.html").read_bytes()
        rc, err = run(root, "--check")
        self.assertEqual(rc, 1)
        self.assertIn("OUT OF DATE", err)
        self.assertEqual((root / "index.html").read_bytes(), before)

    def test_check_fails_on_invalid(self) -> None:
        root = make_root([item(1, url="http://x.com")])
        self.assertEqual(run(root, "--check")[0], 1)

    def test_invalid_data_writes_nothing(self) -> None:
        root = make_root([item(1, url="http://x.com")])
        before = (root / "index.html").read_bytes()
        self.assertEqual(run(root)[0], 1)
        self.assertEqual((root / "index.html").read_bytes(), before)

    def test_check_and_links_exclusive(self) -> None:
        self.assertEqual(run(make_root([item(1)]), "--check", "--links")[0], 2)


class RealRepoTests(unittest.TestCase):
    def test_check_passes(self) -> None:
        rc, err = run(REPO, "--check")
        self.assertEqual(rc, 0, err)

    def test_deploy_excludes(self) -> None:
        deploy_py = (REPO / "deploy.py").read_text(encoding="utf-8")
        yml = (REPO / ".github/workflows/deploy.yml").read_text(encoding="utf-8")
        for needle in ('"scripts"', '"data"'):
            self.assertIn(needle, deploy_py)
        for needle in ("scripts/**", "data/**", ".claude/**"):
            self.assertIn(needle, yml)


if __name__ == "__main__":
    unittest.main()
