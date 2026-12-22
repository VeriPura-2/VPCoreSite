#!/usr/bin/env python3
"""Build the VeriPura news lists from data/news.json.

Home pages (index.html, pt-br/index.html): newest 3 items about VeriPura, then newest 3 industry items.
News pages (news.html, pt-br/news.html): topic filter buttons and every item.
An item with the optional "langs" list (for example ["pt"]) shows only on the pages of those languages.
Such a card carries data-lang-only, and the home pages still show 3 items per group that both languages share.

Usage:
    python3 scripts/build_news.py            validate, then rewrite the lists
    python3 scripts/build_news.py --check    validate and compare, never write (exit 1 on any difference)
    python3 scripts/build_news.py --links    also HEAD/GET every URL and report non-2xx (network, never with --check)

The generated part sits between <!--news:start--> and <!--news:end--> inside section id="media".
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import urlsplit

ROOT: Path = Path(__file__).resolve().parent.parent
DATA_REL: str = "data/news.json"
GLOSSARY_REL: str = "docs/pt-br-glossary.md"
PAGES: tuple[tuple[str, str, str], ...] = (  # (language, view, file)
    ("en", "home", "index.html"), ("pt", "home", "pt-br/index.html"),
    ("en", "all", "news.html"), ("pt", "all", "pt-br/news.html"),
)
START: str = "<!--news:start-->"
END: str = "<!--news:end-->"
HOME_ITEMS: int = 3  # per group on the home page
ABOUT: str = "about"
# Order here is the order of the chips and of the filter buttons.
TOPICS: dict[str, dict[str, str]] = {
    ABOUT: {"en": "About VeriPura", "pt": "Sobre a VeriPura"},
    "regulations": {"en": "Import regulations", "pt": "Regras de importação"},
    "traceability": {"en": "Traceability", "pt": "Rastreabilidade"},
    "rejections": {"en": "Port rejections and delays", "pt": "Rejeições e atrasos no porto"},
    "fraud": {"en": "Fraud", "pt": "Fraude"},
    "global-trade": {"en": "Global trade", "pt": "Comércio global"},
}
INDUSTRIES: dict[str, dict[str, str]] = {
    "food": {"en": "Food", "pt": "Alimentos"},
    "live-animals": {"en": "Live animals", "pt": "Animais vivos"},
    "building-supplies": {"en": "Building supplies", "pt": "Materiais de construção"},
    "cosmetics": {"en": "Cosmetics", "pt": "Cosméticos"},
    "supplements": {"en": "Vitamins and supplements", "pt": "Vitaminas e suplementos"},
    "pharmaceuticals": {"en": "Pharmaceuticals", "pt": "Produtos farmacêuticos"},
}
TEXT: dict[str, dict[str, str]] = {
    "en": {"industry": "Industry", "group": "Industry news", "all": "All", "see": "See all news", "filter": "Filter news by topic"},
    "pt": {"industry": "Setor", "group": "Notícias do setor", "all": "Todas", "see": "Ver todas as notícias", "filter": "Filtrar notícias por tema"},
}
MONTHS: dict[str, tuple[str, ...]] = {
    "en": ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"),
    "pt": ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"),
}
KINDS: tuple[str, ...] = ("media", "press", "post")
FIELDS: tuple[str, ...] = (
    "id", "date", "kind", "url", "source_en", "source_pt",
    "title_en", "title_pt", "summary_en", "summary_pt",
)
LISTS: tuple[str, ...] = ("topics", "industries")
OPTIONAL: tuple[str, ...] = ("langs",)
LANGS: tuple[str, ...] = ("en", "pt")
LIMITS: dict[str, int] = {
    "id": 80, "url": 500, "source_en": 80, "source_pt": 80,
    "title_en": 100, "title_pt": 100, "summary_en": 220, "summary_pt": 220,
}
EN_FORBIDDEN: tuple[str, ...] = (
    "Hold", "Cleared", "Pass", "Fail", "Approved", "Compliant", "Guaranteed", "Assurance",
)
SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class NewsError(Exception):
    """Raised for fatal problems (missing files, missing markers, bad glossary)."""


def term_to_regex(term: str) -> re.Pattern[str]:
    """Same matching rules as tests/verify_pt_br.py: trailing * is any ending, N+ is a number."""
    term = term.strip()
    if term.endswith("*"):
        pat = r"\b" + re.escape(term[:-1]) + r"\w*"
    elif re.fullmatch(r"\d+\+", term):
        pat = r"(?<!\d)" + re.escape(term)
    else:
        pat = r"\b" + r"\s+".join(re.escape(p) for p in term.split()) + r"\b"
    return re.compile(pat, re.IGNORECASE)


def read_glossary_terms(root: Path, block: str) -> list[str]:
    """Return the '- term' lines of a machine-readable block of the glossary."""
    path = root / GLOSSARY_REL
    if not path.is_file():
        raise NewsError(f"glossary not found: {GLOSSARY_REL}")
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines()]
    start, end = f"<!-- {block}:start -->", f"<!-- {block}:end -->"
    if start not in lines or end not in lines:
        raise NewsError(f"glossary is missing the '{start}' / '{end}' markers")
    i, j = lines.index(start), lines.index(end)
    terms = [ln[2:].strip() for ln in lines[i + 1:j] if ln.startswith("- ") and ln[2:].strip()] if j > i else []
    if not terms:
        raise NewsError(f"glossary block '{block}' is empty or misordered")
    return terms


def load_items(root: Path) -> Any:
    """Read data/news.json."""
    path = root / DATA_REL
    if not path.is_file():
        raise NewsError(f"missing {DATA_REL}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise NewsError(f"{DATA_REL} is not valid JSON: {exc}") from exc


def check_labels(it: dict[str, Any]) -> list[str]:
    """Errors in the topics and industries lists of one item."""
    errs: list[str] = []
    for key, known in (("topics", TOPICS), ("industries", INDUSTRIES)):
        val = it.get(key)
        if not isinstance(val, list) or not all(isinstance(v, str) for v in val):
            errs.append(f"'{key}' must be a list of labels")
            continue
        errs.extend(f"'{key}' has unknown label '{v}' (use {', '.join(known)})" for v in val if v not in known)
        if len(set(val)) != len(val):
            errs.append(f"'{key}' has a repeated label")
    if errs:
        return errs
    if not it["topics"]:
        errs.append("'topics' needs at least one label")
    elif ABOUT not in it["topics"] and not it["industries"]:
        errs.append("industry news needs at least one label in 'industries'")
    return errs


def validate(items: Any, pt_terms: Sequence[str]) -> list[str]:
    """Return a list of error strings (empty when the data is valid)."""
    errs: list[str] = []
    if not isinstance(items, list):
        return [f"{DATA_REL} must be a JSON array"]
    en_res = [(w, re.compile(r"\b" + re.escape(w) + r"\b", re.IGNORECASE)) for w in EN_FORBIDDEN]
    pt_res = [(t, term_to_regex(t)) for t in pt_terms]
    ids: dict[str, int] = {}
    urls: dict[str, int] = {}
    prev_date = ""
    for n, it in enumerate(items):
        tag = f"item {n}"
        if not isinstance(it, dict):
            errs.append(f"{tag}: must be an object")
            continue
        if isinstance(it.get("id"), str):
            tag = f"item {n} ({it['id']})"
        for k in sorted(set(it) - set(FIELDS) - set(LISTS) - set(OPTIONAL)):
            errs.append(f"{tag}: unknown field '{k}'")
        ok = True
        for k in FIELDS:
            v = it.get(k)
            if not isinstance(v, str) or not v.strip():
                errs.append(f"{tag}: field '{k}' is missing or empty")
                ok = False
        if not ok:
            continue
        errs.extend(f"{tag}: {e}" for e in check_labels(it))
        if "langs" in it:
            lv = it["langs"]
            if (not isinstance(lv, list) or not lv or len(set(lv)) != len(lv)
                    or not all(isinstance(x, str) and x in LANGS for x in lv)):
                errs.append(f"{tag}: 'langs' must be a non-empty list of distinct values from {', '.join(LANGS)}")
        for k, mx in LIMITS.items():
            if len(it[k]) > mx:
                errs.append(f"{tag}: '{k}' is {len(it[k])} chars, max {mx}")
        if not SLUG_RE.fullmatch(it["id"]):
            errs.append(f"{tag}: id must be a lowercase slug")
        if it["kind"] not in KINDS:
            errs.append(f"{tag}: kind must be one of {', '.join(KINDS)}")
        try:
            d = datetime.date.fromisoformat(it["date"])
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", it["date"]):
                raise ValueError
            if prev_date and it["date"] > prev_date:
                errs.append(f"{tag}: not newest first ({it['date']} after {prev_date})")
            prev_date = it["date"]
            del d
        except ValueError:
            errs.append(f"{tag}: date '{it['date']}' is not a valid YYYY-MM-DD")
        parts = urlsplit(it["url"])
        if parts.scheme != "https" or not parts.netloc or re.search(r"\s", it["url"]):
            errs.append(f"{tag}: url must be an https URL")
        if it["id"] in ids:
            errs.append(f"{tag}: duplicate id (also item {ids[it['id']]})")
        ids.setdefault(it["id"], n)
        if it["url"] in urls:
            errs.append(f"{tag}: duplicate url (also item {urls[it['url']]})")
        urls.setdefault(it["url"], n)
        for k in FIELDS:
            if "\u2014" in it[k] or "\u2013" in it[k]:
                errs.append(f"{tag}: '{k}' contains an em or en dash")
        for k in ("title_en", "summary_en"):
            for w, rx in en_res:
                if rx.search(it[k]):
                    errs.append(f"{tag}: '{k}' contains forbidden word '{w}'")
        for k in ("title_pt", "summary_pt", "source_pt"):
            for t, rx in pt_res:
                if rx.search(it[k]):
                    errs.append(f"{tag}: '{k}' contains forbidden term '{t}'")
    return errs


def shown_in(it: dict[str, Any], lang: str) -> bool:
    """True when the item appears on the pages of this language (all languages when 'langs' is absent)."""
    return lang in it.get("langs", LANGS)


def lang_only(it: dict[str, Any]) -> bool:
    """True when the item does not appear in every language."""
    return not all(shown_in(it, x) for x in LANGS)


def home_slice(group: Sequence[dict[str, Any]], lang: str) -> list[dict[str, Any]]:
    """Items for one home group: up to HOME_ITEMS items shared by all languages, plus newer items only for this language."""
    out: list[dict[str, Any]] = []
    shared = 0
    for it in group:
        if shared >= HOME_ITEMS:
            break
        if not shown_in(it, lang):
            continue
        out.append(it)
        if not lang_only(it):
            shared += 1
    return out


def is_about(it: dict[str, Any]) -> bool:
    """True when the item is about VeriPura itself, False for industry news."""
    return ABOUT in it["topics"]


def long_date(iso: str, lang: str) -> str:
    """'2026-12-18' as '18 December 2026' or '18 de dezembro de 2026'."""
    d = datetime.date.fromisoformat(iso)
    month = MONTHS[lang][d.month - 1]
    return f"{d.day} de {month} de {d.year}" if lang == "pt" else f"{d.day} {month} {d.year}"


def render_item(it: dict[str, Any], lang: str) -> str:
    """One card. Industry news also shows its date and industry."""
    def esc(v: str) -> str:
        return html.escape(v, quote=False)

    topics = [t for t in TOPICS if t in it["topics"]]
    chips = "".join(
        f'<a class="chip{" chip-vp" if t == ABOUT else ""}" href="news.html#{t}">{esc(TOPICS[t][lang])}</a>' for t in topics
    )
    src, foot = it[f"source_{lang}"], ""
    if not is_about(it):
        src += ", " + long_date(it["date"], lang)
        names = ", ".join(INDUSTRIES[i][lang] for i in INDUSTRIES if i in it["industries"])
        foot = f'<p class="ind">{TEXT[lang]["industry"]}: {esc(names)}</p>'
    only = f' data-lang-only="{lang}"' if lang_only(it) else ""
    return (
        f'      <li data-topics="{" ".join(topics)}"{only}><div class="chips">{chips}</div><p class="src">{esc(src)}</p>'
        f'<h3><a href="{html.escape(it["url"], quote=True)}" target="_blank" rel="noopener noreferrer">'
        f'{esc(it[f"title_{lang}"])}</a></h3><p>{esc(it[f"summary_{lang}"])}</p>{foot}</li>'
    )


def render_ul(items: Sequence[dict[str, Any]], lang: str) -> list[str]:
    """The card list as lines."""
    return ['    <ul class="media">', *(render_item(it, lang) for it in items), "    </ul>"]


def render(items: Sequence[dict[str, Any]], lang: str, view: str) -> str:
    """The generated block. A group or a filter button without items is left out."""
    rows: list[str] = []
    if view == "home":
        groups = ((TOPICS[ABOUT][lang], [i for i in items if is_about(i)]),
                  (TEXT[lang]["group"], [i for i in items if not is_about(i)]))
        for title, group in groups:
            if group:
                rows.append(f'    <h3 class="newsgroup">{title}</h3>')
                rows.extend(render_ul(home_slice(group, lang), lang))
        rows.append(f'    <p class="allnews"><a href="news.html">{TEXT[lang]["see"]}</a></p>')
        return "\n".join(rows)
    used = [t for t in TOPICS if any(t in it["topics"] for it in items)]
    rows.append(f'    <div class="filters" id="newsfilters" role="group" aria-label="{TEXT[lang]["filter"]}" hidden>')
    rows.append(f'      <button type="button" data-topic="" aria-pressed="true">{TEXT[lang]["all"]}</button>')
    rows.extend(f'      <button type="button" id="{t}" data-topic="{t}" aria-pressed="false">{TOPICS[t][lang]}</button>' for t in used)
    rows.append("    </div>")
    rows.extend(render_ul([i for i in items if shown_in(i, lang)], lang))
    return "\n".join(rows)


def splice(text: str, items: Sequence[dict[str, Any]], lang: str, view: str, rel: str) -> str:
    """Replace the content between the news markers; raise NewsError if markers are not usable."""
    if text.count(START) != 1 or text.count(END) != 1:
        raise NewsError(f"{rel}: expected exactly one {START} and one {END}")
    a, b = text.index(START), text.index(END)
    if b < a:
        raise NewsError(f"{rel}: {END} comes before {START}")
    return text[:a + len(START)] + "\n" + render(items, lang, view) + "\n    " + text[b:]


def build(root: Path, write: bool) -> tuple[list[str], list[str]]:
    """Return (errors, changed page paths). Writes only when write is True and there are no errors."""
    items = load_items(root)
    errs = validate(items, read_glossary_terms(root, "forbidden") + read_glossary_terms(root, "ptpt"))
    if errs:
        return errs, []
    changed: list[str] = []
    for lang, view, rel in PAGES:
        path = root / rel
        if not path.is_file():
            raise NewsError(f"missing page {rel}")
        old = path.read_bytes().decode("utf-8")
        new = splice(old, items, lang, view, rel)
        if new != old:
            changed.append(rel)
            if write:
                path.write_bytes(new.encode("utf-8"))
    return [], changed


def check_links(root: Path) -> list[str]:
    """Network: request every URL, return problems for non-2xx answers."""
    problems: list[str] = []
    for it in load_items(root):
        url = it["url"]
        status: str = ""
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 (VeriPura news link check)"})
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    status = str(r.status)
                    if 200 <= r.status < 300:
                        break
            except urllib.error.HTTPError as exc:
                status = str(exc.code)
            except (urllib.error.URLError, OSError) as exc:
                status = f"error {exc}"
        if not status.startswith("2"):
            problems.append(f"{it['id']}: {url} -> {status}")
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate and compare only, no writes")
    ap.add_argument("--links", action="store_true", help="also request every URL (not allowed with --check)")
    ap.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.check and args.links:
        print("--links cannot be combined with --check", file=sys.stderr)
        return 2
    try:
        errs, changed = build(args.root, write=not args.check)
        if errs:
            for e in errs:
                print(f"ERROR {e}", file=sys.stderr)
            return 1
        if args.check:
            if changed:
                print("OUT OF DATE (run python3 scripts/build_news.py): " + ", ".join(changed), file=sys.stderr)
                return 1
            print("news OK")
            return 0
        print("updated: " + ", ".join(changed) if changed else "no changes")
        if args.links:
            bad = check_links(args.root)
            for b in bad:
                print(f"LINK {b}", file=sys.stderr)
            return 1 if bad else 0
        return 0
    except NewsError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
