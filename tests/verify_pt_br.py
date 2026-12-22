#!/usr/bin/env python3
"""Stdlib verifier for the pt-BR mirror of www.veripura.com.

Run from anywhere: python3 tests/verify_pt_br.py [--root PATH]
Prints one line per check result and exits 0 only when no check failed.
The PAIRS registry below is the canonical list of pages that exist in both languages.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from html import unescape
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable, Sequence
from urllib.parse import urlsplit

ROOT: Path = Path(__file__).resolve().parent.parent
SITE: str = "https://www.veripura.com/"
GLOSSARY_REL: str = "docs/pt-br-glossary.md"
FORMSPREE_PREFIX: str = "https://formspree.io/"
EM_DASH_PATTERNS: tuple[str, ...] = ("\u2014", "&mdash;", "&#8212;", "&#x2014;", "&#X2014;")
VOID_TAGS: frozenset[str] = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"})
OPTIONAL_END_TAGS: frozenset[str] = frozenset({"p", "li", "option", "dt", "dd", "tr", "td", "th", "thead", "tbody", "tfoot"})
PARITY_TAGS: tuple[str, ...] = ("section", "header", "footer", "nav", "main", "form", "input", "select", "option", "textarea", "button", "h1", "h2", "h3", "h4", "ul", "ol", "li", "table", "tr", "details", "article", "figure", "script", "p")
SITEMAP_NS: str = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS: str = "http://www.w3.org/1999/xhtml"


@dataclass(frozen=True)
class Pair:
    en: str        # repo-relative EN file, e.g. "core.html"
    pt: str        # repo-relative PT file, e.g. "pt-br/core.html"
    en_url: str    # canonical EN URL
    pt_url: str    # canonical PT URL


PAIRS: tuple[Pair, ...] = (
    Pair("index.html", "pt-br/index.html", "https://www.veripura.com/", "https://www.veripura.com/pt-br/"),
    Pair("core.html", "pt-br/core.html", "https://www.veripura.com/core.html", "https://www.veripura.com/pt-br/core.html"),
    Pair("privacy.html", "pt-br/privacy.html", "https://www.veripura.com/privacy.html", "https://www.veripura.com/pt-br/privacy.html"),
    Pair("news.html", "pt-br/news.html", "https://www.veripura.com/news.html", "https://www.veripura.com/pt-br/news.html"),
    Pair("food.html", "pt-br/food.html", "https://www.veripura.com/food.html", "https://www.veripura.com/pt-br/food.html"),
    Pair("food-estimator.html", "pt-br/food-estimator.html", "https://www.veripura.com/food-estimator.html", "https://www.veripura.com/pt-br/food-estimator.html"),
    Pair("building-supplies.html", "pt-br/building-supplies.html", "https://www.veripura.com/building-supplies.html", "https://www.veripura.com/pt-br/building-supplies.html"),
    Pair("cosmetics.html", "pt-br/cosmetics.html", "https://www.veripura.com/cosmetics.html", "https://www.veripura.com/pt-br/cosmetics.html"),
    Pair("supplements.html", "pt-br/supplements.html", "https://www.veripura.com/supplements.html", "https://www.veripura.com/pt-br/supplements.html"),
    Pair("pharmaceuticals.html", "pt-br/pharmaceuticals.html", "https://www.veripura.com/pharmaceuticals.html", "https://www.veripura.com/pt-br/pharmaceuticals.html"),
    Pair("guides/index.html", "pt-br/guides/index.html", "https://www.veripura.com/guides/", "https://www.veripura.com/pt-br/guides/"),
    Pair("guides/halal-label-requirements-indonesia.html", "pt-br/guides/halal-label-requirements-indonesia.html", "https://www.veripura.com/guides/halal-label-requirements-indonesia.html", "https://www.veripura.com/pt-br/guides/halal-label-requirements-indonesia.html"),
    Pair("guides/fda-prior-notice-checklist.html", "pt-br/guides/fda-prior-notice-checklist.html", "https://www.veripura.com/guides/fda-prior-notice-checklist.html", "https://www.veripura.com/pt-br/guides/fda-prior-notice-checklist.html"),
    Pair("guides/eu-food-import-documents.html", "pt-br/guides/eu-food-import-documents.html", "https://www.veripura.com/guides/eu-food-import-documents.html", "https://www.veripura.com/pt-br/guides/eu-food-import-documents.html"),
    Pair("guides/uk-food-import-documents.html", "pt-br/guides/uk-food-import-documents.html", "https://www.veripura.com/guides/uk-food-import-documents.html", "https://www.veripura.com/pt-br/guides/uk-food-import-documents.html"),
    Pair("guides/us-food-label-requirements.html", "pt-br/guides/us-food-label-requirements.html", "https://www.veripura.com/guides/us-food-label-requirements.html", "https://www.veripura.com/pt-br/guides/us-food-label-requirements.html"),
    Pair("guides/eu-food-label-requirements.html", "pt-br/guides/eu-food-label-requirements.html", "https://www.veripura.com/guides/eu-food-label-requirements.html", "https://www.veripura.com/pt-br/guides/eu-food-label-requirements.html"),
    Pair("guides/bill-of-lading-errors.html", "pt-br/guides/bill-of-lading-errors.html", "https://www.veripura.com/guides/bill-of-lading-errors.html", "https://www.veripura.com/pt-br/guides/bill-of-lading-errors.html"),
    Pair("guides/origin-and-hs-code-mistakes.html", "pt-br/guides/origin-and-hs-code-mistakes.html", "https://www.veripura.com/guides/origin-and-hs-code-mistakes.html", "https://www.veripura.com/pt-br/guides/origin-and-hs-code-mistakes.html"),
    Pair("guides/cosmetics-label-and-file-checks.html", "pt-br/guides/cosmetics-label-and-file-checks.html", "https://www.veripura.com/guides/cosmetics-label-and-file-checks.html", "https://www.veripura.com/pt-br/guides/cosmetics-label-and-file-checks.html"),
    Pair("guides/lacey-act-lumber-import-checks.html", "pt-br/guides/lacey-act-lumber-import-checks.html", "https://www.veripura.com/guides/lacey-act-lumber-import-checks.html", "https://www.veripura.com/pt-br/guides/lacey-act-lumber-import-checks.html"),
    Pair("guides/supplement-label-and-claim-checks.html", "pt-br/guides/supplement-label-and-claim-checks.html", "https://www.veripura.com/guides/supplement-label-and-claim-checks.html", "https://www.veripura.com/pt-br/guides/supplement-label-and-claim-checks.html"),
    Pair("guides/medicine-import-checks-eu-us.html", "pt-br/guides/medicine-import-checks-eu-us.html", "https://www.veripura.com/guides/medicine-import-checks-eu-us.html", "https://www.veripura.com/pt-br/guides/medicine-import-checks-eu-us.html"),
)

# aria-label values that are English UI words. They must not survive in a PT page.
ENGLISH_ARIA_LABELS: frozenset[str] = frozenset({"main", "breadcrumb", "close", "menu", "navigation", "toggle"})


@dataclass
class CheckResult:
    check: str               # check name, e.g. "hreflang"
    target: str              # repo-relative file checked, or "sitemap.xml" etc.
    ok: bool
    messages: list[str] = field(default_factory=list)


@dataclass
class FormInfo:
    action: str
    fields: list[tuple[str, str, str]]   # (tag, name, type) for input/select/textarea, in document order
    hidden: dict[str, str]               # name -> value for input[type=hidden]


@dataclass
class Page:
    rel: str                              # repo-relative path
    text: str                             # raw file text (utf-8)
    html_lang: str | None
    links: list[dict[str, str]]           # attrs of every <link>
    metas: list[dict[str, str]]           # attrs of every <meta>
    scripts: list[tuple[dict[str, str], str]]  # (attrs, inline text)
    refs: list[tuple[str, str, str]]      # (tag, attr, value) for every href/src attribute
    ids: list[str]                        # every id attribute, document order
    tag_counts: dict[str, int]            # start-tag counts for PARITY_TAGS
    forms: list[FormInfo]
    title: str
    switch_links: list[dict[str, str]]    # attrs of a[data-lang-switch]
    section_ids: list[str] = field(default_factory=list)  # ids of <section> elements, document order


class GlossaryFormatError(Exception):
    """Raised when docs/pt-br-glossary.md lacks a '<!-- {block}:start -->' / '<!-- {block}:end -->' pair or the block is empty."""


class _Collector(HTMLParser):
    """Fills a Page. Uses convert_charrefs=True. Tracks <title> text, <form> scope for fields, <script> inline text via handle_data while inside script."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.links: list[dict[str, str]] = []
        self.metas: list[dict[str, str]] = []
        self.scripts: list[tuple[dict[str, str], str]] = []
        self.refs: list[tuple[str, str, str]] = []
        self.ids: list[str] = []
        self.tag_counts: dict[str, int] = {t: 0 for t in PARITY_TAGS}
        self.forms: list[FormInfo] = []
        self.title_parts: list[str] = []
        self.switch_links: list[dict[str, str]] = []
        self.section_ids: list[str] = []
        self._in_title = False
        self._script_idx: int | None = None
        self._form: FormInfo | None = None
        self._skip_tag: str | None = None
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k: (v if v is not None else "") for k, v in attrs}
        if self._skip_tag is None and "data-lang-only" in d:
            self._skip_tag, self._skip_depth = tag, 0
        if self._skip_tag is not None:
            # A news card shown in one language only (data-lang-only) is left out of the EN/PT parity counts and ids.
            if tag == self._skip_tag:
                self._skip_depth += 1
        else:
            if tag in self.tag_counts:
                self.tag_counts[tag] += 1
        if "id" in d and self._skip_tag is None:
            self.ids.append(d["id"])
            if tag == "section":
                self.section_ids.append(d["id"])
        for attr in ("href", "src"):
            if attr in d:
                self.refs.append((tag, attr, d[attr]))
        if tag == "html" and self.html_lang is None:
            self.html_lang = d.get("lang")
        elif tag == "link":
            self.links.append(d)
        elif tag == "meta":
            self.metas.append(d)
        elif tag == "title":
            self._in_title = True
        elif tag == "script":
            self.scripts.append((d, ""))
            self._script_idx = len(self.scripts) - 1
        elif tag == "a" and "data-lang-switch" in d:
            self.switch_links.append(d)
        elif tag == "form":
            self._form = FormInfo(d.get("action", ""), [], {})
            self.forms.append(self._form)
        elif tag in ("input", "select", "textarea") and self._form is not None:
            typ = d.get("type", "")
            self._form.fields.append((tag, d.get("name", ""), typ))
            if tag == "input" and typ.lower() == "hidden":
                self._form.hidden[d.get("name", "")] = d.get("value", "")

    def handle_endtag(self, tag: str) -> None:
        if self._skip_tag is not None and tag == self._skip_tag:
            self._skip_depth -= 1
            if self._skip_depth <= 0:
                self._skip_tag = None
        if tag == "title":
            self._in_title = False
        elif tag == "script":
            self._script_idx = None
        elif tag == "form":
            self._form = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._script_idx is not None:
            attrs, text = self.scripts[self._script_idx]
            self.scripts[self._script_idx] = (attrs, text + data)


class _BalanceChecker(HTMLParser):
    """Stack-based tag balance. Void tags and handle_startendtag are ignored. On an end tag: if it matches the top, pop; if it matches a deeper entry and every entry above it is in OPTIONAL_END_TAGS, pop through silently; otherwise record 'line N: unexpected </x>, open <y>'. At close(): any non-optional tag left open -> 'unclosed <x>'. Also counts <html>, <head>, <body> start and end tags; each must be exactly 1."""

    errors: list[str]

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.errors = []
        self.stack: list[str] = []
        self.starts: dict[str, int] = {"html": 0, "head": 0, "body": 0}
        self.ends: dict[str, int] = {"html": 0, "head": 0, "body": 0}

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        return

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.starts:
            self.starts[tag] += 1
        if tag in VOID_TAGS:
            return
        self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.ends:
            self.ends[tag] += 1
        if tag in VOID_TAGS:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
            return
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i] == tag:
                if all(t in OPTIONAL_END_TAGS for t in self.stack[i + 1:]):
                    del self.stack[i:]
                    return
                break
        top = self.stack[-1] if self.stack else "none"
        self.errors.append(f"line {self.getpos()[0]}: unexpected </{tag}>, open <{top}>")

    def close(self) -> None:
        super().close()
        for t in self.stack:
            if t not in OPTIONAL_END_TAGS:
                self.errors.append(f"unclosed <{t}>")
        for t in ("html", "head", "body"):
            if self.starts[t] != 1:
                self.errors.append(f"<{t}> start tag count is {self.starts[t]}, expected 1")
            if self.ends[t] != 1:
                self.errors.append(f"</{t}> end tag count is {self.ends[t]}, expected 1")


def load_page(root: Path, rel: str) -> Page:
    """Read root/rel as UTF-8 and parse it with _Collector. Raises FileNotFoundError if missing, UnicodeDecodeError if not UTF-8."""
    text = (root / rel).read_bytes().decode("utf-8")
    c = _Collector()
    c.feed(text)
    c.close()
    return Page(
        rel=rel, text=text, html_lang=c.html_lang, links=c.links, metas=c.metas,
        scripts=c.scripts, refs=c.refs, ids=c.ids, tag_counts=c.tag_counts,
        forms=c.forms, title="".join(c.title_parts).strip(), switch_links=c.switch_links,
        section_ids=c.section_ids,
    )


def read_glossary_terms(root: Path, block: str) -> list[str]:
    """Return the '- term' lines between '<!-- {block}:start -->' and '<!-- {block}:end -->' in docs/pt-br-glossary.md, stripped, lowercased, with the '- ' removed. Raises GlossaryFormatError if markers are missing or the list is empty; FileNotFoundError if the glossary is missing."""
    lines = (root / GLOSSARY_REL).read_bytes().decode("utf-8").splitlines()
    start, end = f"<!-- {block}:start -->", f"<!-- {block}:end -->"
    stripped = [ln.strip() for ln in lines]
    if start not in stripped or end not in stripped:
        raise GlossaryFormatError(f"glossary is missing the '{start}' / '{end}' markers")
    i, j = stripped.index(start), stripped.index(end)
    if j < i:
        raise GlossaryFormatError(f"glossary markers for '{block}' are in the wrong order")
    terms = [ln[2:].strip().lower() for ln in stripped[i + 1:j] if ln.startswith("- ") and ln[2:].strip()]
    if not terms:
        raise GlossaryFormatError(f"glossary block '{block}' is empty")
    return terms


def term_to_regex(term: str) -> re.Pattern[str]:
    """'aprov*' -> r'\\baprov\\w*' ; 'em conformidade' -> r'\\bem\\s+conformidade\\b' ; '50+' -> r'(?<!\\d)50\\+' ; other -> r'\\b' + re.escape(term) + r'\\b'. Always re.IGNORECASE (str patterns are Unicode-aware, so accented letters count as \\w)."""
    term = term.strip()
    if term.endswith("*"):
        pat = r"\b" + re.escape(term[:-1]) + r"\w*"
    elif re.fullmatch(r"\d+\+", term):
        pat = r"(?<!\d)" + re.escape(term)
    else:
        pat = r"\b" + r"\s+".join(re.escape(p) for p in term.split()) + r"\b"
    return re.compile(pat, re.IGNORECASE)


def strip_non_copy(html: str) -> str:
    """Remove <style>...</style>, <pre>...</pre> and data: URIs so CSS, code and base64 are not scanned. Newlines are kept so line numbers stay valid."""
    def blank(m: re.Match[str]) -> str:
        return "\n" * m.group(0).count("\n")
    flags = re.IGNORECASE | re.DOTALL
    html = re.sub(r"<style\b.*?</style\s*>", blank, html, flags=flags)
    html = re.sub(r"<pre\b.*?</pre\s*>", blank, html, flags=flags)
    return re.sub(r"data:[^\"')\s]+", "", html, flags=flags)


def url_to_repo_path(url: str) -> str | None:
    """Map an absolute https://www.veripura.com/... URL to a repo-relative file: path ending '/' -> + 'index.html'; strip query and fragment. Returns None for any other host."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or parts.netloc.lower() != "www.veripura.com":
        return None
    path = parts.path.lstrip("/")
    if path == "" or path.endswith("/"):
        path += "index.html"
    return path


def resolve_ref(page_rel: str, value: str) -> tuple[str | None, str]:
    """Resolve an href/src from page_rel. Returns (repo_relative_file_or_None, fragment).
    None for: other hosts, mailto:, tel:, javascript:, data:, '' and protocol-relative URLs.
    Pure '#frag' -> (page_rel, 'frag'). Relative paths are resolved with posixpath.normpath against dirname(page_rel); a trailing '/' maps to 'index.html'; query is dropped.
    A path escaping the repo root returns ('..ESCAPE', '')."""
    value = value.strip()
    if not value or value.startswith("//"):
        return (None, "")
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", value):
        if value.lower().startswith(("http://", "https://")):
            path = url_to_repo_path(value)
            return (path, urlsplit(value).fragment) if path is not None else (None, "")
        return (None, "")
    parts = urlsplit(value)
    if not parts.path:
        return (page_rel, parts.fragment)
    joined = posixpath.normpath(posixpath.join(posixpath.dirname(page_rel), parts.path))
    if joined == ".." or joined.startswith("../") or joined.startswith("/"):
        return ("..ESCAPE", "")
    if parts.path.endswith("/"):
        joined = "index.html" if joined == "." else joined + "/index.html"
    return (joined, parts.fragment)


# ---------------------------------------------------------------- helpers

def _meta(page: Page, key: str) -> list[str]:
    """content of every meta whose property or name equals key."""
    return [m.get("content", "") for m in page.metas if m.get("property") == key or m.get("name") == key]


def _result(check: str, target: str, errors: list[str], ok_msg: str | None = None) -> CheckResult:
    if errors:
        return CheckResult(check, target, False, errors)
    return CheckResult(check, target, True, [ok_msg] if ok_msg else [])


def _line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


# ---------------------------------------------------------------- checks

def check_lang(root: Path, pair: Pair) -> list[CheckResult]:
    """EN <html lang> == 'en' and PT == 'pt-BR' (exact case)."""
    out: list[CheckResult] = []
    for rel, want in ((pair.en, "en"), (pair.pt, "pt-BR")):
        page = load_page(root, rel)
        errs = [] if page.html_lang == want else [f"<html lang> is {page.html_lang!r}, expected {want!r}"]
        out.append(_result("lang", rel, errs))
    return out


def check_charset_first(root: Path, pair: Pair) -> CheckResult:
    """PT file: the first occurrence of '<meta charset="UTF-8">' is within the first 1024 bytes and before any <script> or <style>."""
    text = load_page(root, pair.pt).text
    m = re.search(r"<meta\s+charset=[\"']?utf-8[\"']?\s*/?>", text, re.IGNORECASE)
    if not m:
        return _result("charset", pair.pt, ['no <meta charset="UTF-8"> found'])
    errs: list[str] = []
    offset = len(text[:m.start()].encode("utf-8"))
    if offset >= 1024:
        errs.append(f"charset starts at byte {offset}, must be within the first 1024 bytes")
    first_other = re.search(r"<(script|style)\b", text, re.IGNORECASE)
    if first_other and first_other.start() < m.start():
        errs.append(f"charset comes after the first <{first_other.group(1).lower()}>")
    return _result("charset", pair.pt, errs)


def check_canonical_and_og(root: Path, pair: Pair) -> list[CheckResult]:
    """For EN and PT: exactly one link[rel=canonical]; href == en_url / pt_url; meta og:url == same URL; og:locale == 'en_US' / 'pt_BR'; og:locale:alternate == 'pt_BR' / 'en_US'."""
    out: list[CheckResult] = []
    for rel, url, loc, alt in ((pair.en, pair.en_url, "en_US", "pt_BR"), (pair.pt, pair.pt_url, "pt_BR", "en_US")):
        page = load_page(root, rel)
        errs: list[str] = []
        canon = [lk.get("href", "") for lk in page.links if lk.get("rel", "").lower() == "canonical"]
        if len(canon) != 1:
            errs.append(f"expected exactly one canonical link, found {len(canon)}")
        elif canon[0] != url:
            errs.append(f"canonical is {canon[0]}, expected {url}")
        for key, want in (("og:url", url), ("og:locale", loc), ("og:locale:alternate", alt)):
            vals = _meta(page, key)
            if vals != [want]:
                errs.append(f"{key} is {vals}, expected [{want!r}]")
        out.append(_result("canonical_og", rel, errs))
    return out


def check_hreflang(root: Path, pair: Pair) -> list[CheckResult]:
    """For EN and PT: link[rel=alternate][hreflang] set is exactly {('en', en_url), ('pt-BR', pt_url), ('x-default', en_url)}, no duplicates. Identical sets on both sides = reciprocal."""
    want = {("en", pair.en_url), ("pt-BR", pair.pt_url), ("x-default", pair.en_url)}
    out: list[CheckResult] = []
    for rel in (pair.en, pair.pt):
        page = load_page(root, rel)
        got = [(lk.get("hreflang", ""), lk.get("href", "")) for lk in page.links
               if lk.get("rel", "").lower() == "alternate" and "hreflang" in lk]
        errs: list[str] = []
        if len(got) != len(set(got)):
            errs.append("duplicate hreflang entries")
        for h, u in sorted(want - set(got)):
            errs.append(f"missing hreflang {h} -> {u}")
        for h, u in sorted(set(got) - want):
            errs.append(f"unexpected hreflang {h} -> {u}")
        out.append(_result("hreflang", rel, errs))
    return out


def check_counterpart_and_switcher(root: Path, pair: Pair) -> list[CheckResult]:
    """EN: exactly one meta[name=vp-counterpart] with data-lang='pt-BR' whose content resolves (resolve_ref) to pair.pt.
    PT: data-lang='en', resolves to pair.en.
    Each page has exactly two a[data-lang-switch]: 'en' resolving to pair.en and 'pt-BR' resolving to pair.pt; the one for the page's own language has aria-current='true', the other has no aria-current.
    Exactly one script whose src resolves to 'lang.js', and it appears before the first <body> content (checked by text index < index of '<body')."""
    out: list[CheckResult] = []
    for rel, own, dlang, target in ((pair.en, "en", "pt-BR", pair.pt), (pair.pt, "pt-BR", "en", pair.en)):
        page = load_page(root, rel)
        errs: list[str] = []
        metas = [m for m in page.metas if m.get("name") == "vp-counterpart"]
        if len(metas) != 1:
            errs.append(f"expected exactly one vp-counterpart meta, found {len(metas)}")
        else:
            m = metas[0]
            if m.get("data-lang") != dlang:
                errs.append(f"vp-counterpart data-lang is {m.get('data-lang')!r}, expected {dlang!r}")
            got = resolve_ref(rel, m.get("content", ""))[0]
            if got != target:
                errs.append(f"vp-counterpart content {m.get('content')!r} resolves to {got}, expected {target}")
        if len(page.switch_links) != 2:
            errs.append(f"expected exactly two a[data-lang-switch], found {len(page.switch_links)}")
        else:
            by_val = {a.get("data-lang-switch"): a for a in page.switch_links}
            for val, tgt in (("en", pair.en), ("pt-BR", pair.pt)):
                a = by_val.get(val)
                if a is None:
                    errs.append(f"switcher link data-lang-switch={val!r} is missing")
                    continue
                got = resolve_ref(rel, a.get("href", ""))[0]
                if got != tgt:
                    errs.append(f"switcher {val} href {a.get('href')!r} resolves to {got}, expected {tgt}")
                current = a.get("aria-current")
                if val == own and current != "true":
                    errs.append(f"switcher {val} (own language) must have aria-current='true'")
                if val != own and current is not None:
                    errs.append(f"switcher {val} (other language) must not have aria-current")
        langjs = [s for s, _ in page.scripts if s.get("src") and resolve_ref(rel, s["src"])[0] == "lang.js"]
        if len(langjs) != 1:
            errs.append(f"expected exactly one script resolving to lang.js, found {len(langjs)}")
        else:
            m2 = re.search(r"<script\b[^>]*\bsrc=[\"'][^\"']*lang\.js[\"']", page.text)
            body = page.text.find("<body")
            if not m2 or (body != -1 and m2.start() > body):
                errs.append("the lang.js script must appear before <body>")
        out.append(_result("counterpart_switcher", rel, errs))
    return out


def check_no_em_dash(root: Path, rel: str) -> CheckResult:
    """Fail if any EM_DASH_PATTERNS occurs anywhere in the file; message includes line numbers."""
    text = (root / rel).read_bytes().decode("utf-8")
    errs: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for pat in EM_DASH_PATTERNS:
            if pat.lower() in low:
                errs.append(f"em dash ({pat}) on line {n}")
    return _result("em_dash", rel, errs)


def check_forbidden_words(root: Path, rel: str, terms: Sequence[str], label: str) -> CheckResult:
    """Run term_to_regex for each term over strip_non_copy(text). Fail listing 'term -> matched text (line N)'. label is 'forbidden' or 'ptpt'."""
    text = strip_non_copy((root / rel).read_bytes().decode("utf-8"))
    errs: list[str] = []
    for term in terms:
        for m in term_to_regex(term).finditer(text):
            errs.append(f"{term} -> {m.group(0)} (line {_line_of(text, m.start())})")
    return _result(label, rel, errs)


def check_internal_links(root: Path, page: Page, pairs: Sequence[Pair]) -> CheckResult:
    """For every (tag, attr, value) in page.refs and every '"href": "..."' inside inline scripts (regex r'"href"\\s*:\\s*"([^"]+)"'):
    - resolve with resolve_ref (which handles absolute https://www.veripura.com/ URLs); skip None;
    - fail if the target file does not exist ('..ESCAPE' always fails);
    - if fragment and target is .html, fail if that id is not in the target page's ids;
    - PT pages only: fail if the target is the EN file of any pair in pairs (stale fallback, must link to the PT counterpart), except the a[data-lang-switch='en'] link and the canonical/alternate link tags."""
    errs: list[str] = []
    is_pt = page.rel.startswith("pt-br/")
    en_files = {p.en for p in pairs}
    skip_link_hrefs = {lk.get("href", "") for lk in page.links if lk.get("rel", "").lower() in ("canonical", "alternate")}
    switch_en = {a.get("href", "") for a in page.switch_links if a.get("data-lang-switch") == "en"}
    items: list[tuple[str, str, bool]] = []   # (description, value, exempt_from_stale)
    for tag, attr, value in page.refs:
        if tag == "link" and value in skip_link_hrefs:
            items.append((f"<{tag} {attr}>", value, True))
        elif tag == "a" and value in switch_en:
            items.append((f"<{tag} {attr}>", value, True))
        else:
            items.append((f"<{tag} {attr}>", value, False))
    for attrs, inline in page.scripts:
        for m in re.finditer(r'"href"\s*:\s*"([^"]+)"', inline):
            items.append(("inline script href", m.group(1), False))
    cache: dict[str, Page] = {}
    for desc, value, exempt in items:
        path, frag = resolve_ref(page.rel, value)
        if path is None:
            continue
        if path == "..ESCAPE":
            errs.append(f"{desc} {value!r} escapes the repository root")
            continue
        if not (root / path).is_file():
            errs.append(f"{desc} {value!r} -> {path} does not exist")
            continue
        if frag and path.endswith(".html"):
            if path not in cache:
                cache[path] = load_page(root, path)
            if frag not in cache[path].ids:
                errs.append(f"{desc} {value!r} -> #{frag} not found in {path}")
        if is_pt and not exempt and path in en_files:
            errs.append(f"stale fallback: {desc} {value!r} -> {path}, link to the PT counterpart instead")
    return _result("internal_links", page.rel, errs)


def check_aria_labels(root: Path, rel: str) -> CheckResult:
    """Fail if any aria-label value in a PT page is one of ENGLISH_ARIA_LABELS (case-insensitive, whole value)."""
    text = (root / rel).read_text(encoding="utf-8")
    errors = [
        f"line {_line_of(text, m.start())}: aria-label=\"{m.group(1)}\" is English"
        for m in re.finditer(r'aria-label="([^"]*)"', text)
        if m.group(1).strip().lower() in ENGLISH_ARIA_LABELS
    ]
    return _result("aria_labels", rel, errors, "aria-labels translated")


def check_tag_balance(root: Path, rel: str) -> CheckResult:
    """Feed the file to _BalanceChecker; fail with its errors."""
    c = _BalanceChecker()
    c.feed((root / rel).read_bytes().decode("utf-8"))
    c.close()
    return _result("tag_balance", rel, list(c.errors))


def check_parity(root: Path, pair: Pair) -> CheckResult:
    """Compare EN vs PT: tag_counts for PARITY_TAGS equal (report each differing tag with both counts); sorted(ids) equal; for each form index i: action equal, fields lists equal, hidden key sets equal; the order of <section> ids equal."""
    en, pt = load_page(root, pair.en), load_page(root, pair.pt)
    errs: list[str] = []
    for t in PARITY_TAGS:
        if en.tag_counts[t] != pt.tag_counts[t]:
            errs.append(f"<{t}> count differs: en={en.tag_counts[t]} pt={pt.tag_counts[t]}")
    if sorted(en.ids) != sorted(pt.ids):
        only_en = sorted(set(en.ids) - set(pt.ids))
        only_pt = sorted(set(pt.ids) - set(en.ids))
        errs.append(f"ids differ: only in en {only_en}, only in pt {only_pt}")
    if len(en.forms) != len(pt.forms):
        errs.append(f"form count differs: en={len(en.forms)} pt={len(pt.forms)}")
    for i, (fe, fp) in enumerate(zip(en.forms, pt.forms)):
        if fe.action != fp.action:
            errs.append(f"form {i} action differs: en={fe.action} pt={fp.action}")
        if fe.fields != fp.fields:
            errs.append(f"form {i} fields differ: en={fe.fields} pt={fp.fields}")
        if set(fe.hidden) != set(fp.hidden):
            errs.append(f"form {i} hidden field names differ: en={sorted(fe.hidden)} pt={sorted(fp.hidden)}")
    if en.section_ids != pt.section_ids:
        errs.append(f"section id order differs: en={en.section_ids} pt={pt.section_ids}")
    return _result("parity", pair.pt, errs)


def check_translated_meta(root: Path, pair: Pair) -> CheckResult:
    """PT <title> and meta description, og:title, og:description, og:image:alt, twitter:title, twitter:description, twitter:image:alt all exist and each differs from the EN value."""
    en, pt = load_page(root, pair.en), load_page(root, pair.pt)
    errs: list[str] = []
    if not pt.title:
        errs.append("PT <title> is missing")
    elif pt.title == en.title:
        errs.append(f"<title> is not translated: {pt.title!r}")
    for key in ("description", "og:title", "og:description", "og:image:alt", "twitter:title", "twitter:description", "twitter:image:alt"):
        pv, ev = _meta(pt, key), _meta(en, key)
        if not pv or not pv[0]:
            errs.append(f"PT meta {key} is missing")
        elif ev and pv[0] == ev[0]:
            errs.append(f"meta {key} is not translated: {pv[0]!r}")
    return _result("translated_meta", pair.pt, errs)


def _walk(node: object, parent: dict | None = None, key: str = ""):
    """Yield (key, value, parent_dict) for every value in a JSON tree."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield (k, v, node)
            yield from _walk(v, node, k)
    elif isinstance(node, list):
        for v in node:
            yield (key, v, parent)
            yield from _walk(v, parent, key)


def _types(node: dict) -> list[str]:
    t = node.get("@type", [])
    return [t] if isinstance(t, str) else [x for x in t if isinstance(x, str)]


def _jsonld_docs(page: Page, errs: list[str]) -> list[object]:
    docs: list[object] = []
    for attrs, inline in page.scripts:
        if attrs.get("type", "").lower() == "application/ld+json":
            try:
                docs.append(json.loads(inline))
            except json.JSONDecodeError as exc:
                errs.append(f"{page.rel}: JSON-LD does not parse: {exc}")
    return docs


def check_jsonld(root: Path, pair: Pair) -> CheckResult:
    """Every <script type='application/ld+json'> in the PT page parses with json.loads.
    In the PT page: every node with '@type' == 'WebPage' has url == pt_url and inLanguage == 'pt-BR'.
    Every BreadcrumbList's last ListItem.item == pt_url.
    No string value anywhere equals pair.en_url except Organization/WebSite 'url' and '@id' values that start with SITE + '#'.
    In the EN page: JSON-LD still parses and WebPage.url == en_url."""
    errs: list[str] = []
    pt, en = load_page(root, pair.pt), load_page(root, pair.en)
    for page, url, lang in ((en, pair.en_url, None), (pt, pair.pt_url, "pt-BR")):
        for doc in _jsonld_docs(page, errs):
            nodes = [v for _, v, _ in _walk(doc) if isinstance(v, dict)]
            if isinstance(doc, dict):
                nodes.append(doc)
            for n in nodes:
                types = _types(n)
                if "WebPage" in types:
                    if n.get("url") != url:
                        errs.append(f"{page.rel}: WebPage url is {n.get('url')!r}, expected {url}")
                    if lang and n.get("inLanguage") != lang:
                        errs.append(f"{page.rel}: WebPage inLanguage is {n.get('inLanguage')!r}, expected {lang!r}")
                if "BreadcrumbList" in types and lang:
                    items = n.get("itemListElement", [])
                    last = items[-1].get("item") if items and isinstance(items[-1], dict) else None
                    if isinstance(last, dict):
                        last = last.get("@id")
                    if last != url:
                        errs.append(f"{page.rel}: BreadcrumbList last item is {last!r}, expected {url}")
            if lang:
                for k, v, parent in _walk(doc):
                    if isinstance(v, str) and v == pair.en_url:
                        allowed = (k == "url" and parent is not None and
                                   any(t in ("Organization", "WebSite") for t in _types(parent)))
                        allowed = allowed or (k == "@id" and v.startswith(SITE + "#"))
                        if not allowed:
                            errs.append(f"{page.rel}: JSON-LD value {v} (key {k!r}) still points to the EN URL")
    return _result("jsonld", pair.pt, errs)


def check_form_language(root: Path, pair: Pair) -> CheckResult:
    """For every form whose action starts with FORMSPREE_PREFIX: hidden 'language' == 'en' (EN) / 'pt-BR' (PT), and the PT action == the EN action. Pass with message 'no forms' when the EN page has no Formspree form (privacy)."""
    en, pt = load_page(root, pair.en), load_page(root, pair.pt)
    en_forms = [f for f in en.forms if f.action.startswith(FORMSPREE_PREFIX)]
    pt_forms = [f for f in pt.forms if f.action.startswith(FORMSPREE_PREFIX)]
    errs: list[str] = []
    if not en_forms and not pt_forms:
        return CheckResult("form_language", pair.pt, True, ["no forms"])
    if len(en_forms) != len(pt_forms):
        errs.append(f"Formspree form count differs: en={len(en_forms)} pt={len(pt_forms)}")
    for i, f in enumerate(en_forms):
        if f.hidden.get("language") != "en":
            errs.append(f"EN form {i}: hidden language is {f.hidden.get('language')!r}, expected 'en'")
    for i, f in enumerate(pt_forms):
        if f.hidden.get("language") != "pt-BR":
            errs.append(f"PT form {i}: hidden language is {f.hidden.get('language')!r}, expected 'pt-BR'")
        if i < len(en_forms) and f.action != en_forms[i].action:
            errs.append(f"PT form {i}: action {f.action} differs from EN {en_forms[i].action}")
    return _result("form_language", pair.pt, errs)


def _external_hrefs(page: Page) -> set[str]:
    """Absolute http(s) values of every <a href> that does not point at www.veripura.com (those differ by design between EN and PT)."""
    out: set[str] = set()
    for tag, attr, value in page.refs:
        if tag != "a" or attr != "href":
            continue
        value = value.strip()
        if re.match(r"https?://", value, re.IGNORECASE) and urlsplit(value).netloc.lower() != "www.veripura.com":
            out.add(value)
    return out


def check_external_links(root: Path, pair: Pair) -> CheckResult:
    """Guide pairs only (pt starts with 'pt-br/guides/'): the set of external https hrefs (sources, regulators, food.veripura.com, social) in the PT page equals the EN page's set. Other pairs pass with 'not a guide'."""
    en, pt = _external_hrefs(load_page(root, pair.en)), _external_hrefs(load_page(root, pair.pt))   # also fails fast when a file is missing
    if not pair.pt.startswith("pt-br/guides/"):
        return CheckResult("external_links", pair.pt, True, ["not a guide"])
    errs = [f"missing in PT: {u}" for u in sorted(en - pt)] + [f"only in PT: {u}" for u in sorted(pt - en)]
    return _result("external_links", pair.pt, errs)


def _plain(fragment: str) -> str:
    """Tags removed, entities decoded, whitespace collapsed."""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", fragment))).strip()


def check_guide_titles(root: Path, pairs: Sequence[Pair], lang: str) -> CheckResult:
    """For lang 'pt' (or 'en'): every a.card in the guides index has a <b> title equal to the H1 of the guide it links to, and every other guide in pairs has exactly one card. Passes with 'no guides' when pairs hold no guides index."""
    attr = "pt" if lang == "pt" else "en"
    prefix = "pt-br/guides/" if lang == "pt" else "guides/"
    index_rel = prefix + "index.html"
    guides = {getattr(p, attr) for p in pairs if getattr(p, attr).startswith(prefix)} - {index_rel}
    if index_rel not in {getattr(p, attr) for p in pairs}:
        return CheckResult("guide_titles", index_rel, True, ["no guides"])
    text = load_page(root, index_rel).text
    errs: list[str] = []
    seen: dict[str, int] = {}
    for m in re.finditer(r'<a\s+class="card"\s+href="([^"]+)"[^>]*>\s*<b>(.*?)</b>', text, re.DOTALL):
        target = resolve_ref(index_rel, m.group(1))[0]
        if target not in guides:
            errs.append(f"card links to {m.group(1)!r}, which is not a registered guide")
            continue
        seen[target] = seen.get(target, 0) + 1
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", load_page(root, target).text, re.DOTALL)
        if not h1:
            errs.append(f"{target} has no <h1>")
        elif _plain(h1.group(1)) != _plain(m.group(2)):
            errs.append(f"card title {_plain(m.group(2))!r} differs from H1 {_plain(h1.group(1))!r} of {target}")
    for g in sorted(guides):
        if seen.get(g, 0) != 1:
            errs.append(f"{g} has {seen.get(g, 0)} cards in the index, expected 1")
    return _result("guide_titles", index_rel, errs)


def check_sitemap(root: Path, pairs: Sequence[Pair]) -> CheckResult:
    """sitemap.xml parses with ElementTree; locs are unique; for each pair both en_url and pt_url are locs; each of those two <url> elements has exactly three xhtml:link (ns http://www.w3.org/1999/xhtml) rel='alternate' with hreflang/href == {('en',en_url),('pt-BR',pt_url),('x-default',en_url)}; every loc maps (url_to_repo_path) to an existing file."""
    try:
        tree = ET.fromstring((root / "sitemap.xml").read_bytes())
    except ET.ParseError as exc:
        return CheckResult("sitemap", "sitemap.xml", False, [f"sitemap.xml does not parse: {exc}"])
    errs: list[str] = []
    urls: dict[str, ET.Element] = {}
    for u in tree.findall(f"{{{SITEMAP_NS}}}url"):
        loc = (u.findtext(f"{{{SITEMAP_NS}}}loc") or "").strip()
        if loc in urls:
            errs.append(f"duplicate loc {loc}")
        urls[loc] = u
        p = url_to_repo_path(loc)
        if p is None or not (root / p).is_file():
            errs.append(f"loc {loc} does not map to an existing file")
    for pair in pairs:
        want = {("en", pair.en_url), ("pt-BR", pair.pt_url), ("x-default", pair.en_url)}
        for url in (pair.en_url, pair.pt_url):
            u = urls.get(url)
            if u is None:
                errs.append(f"{url} is missing from the sitemap")
                continue
            alts = u.findall(f"{{{XHTML_NS}}}link")
            got = [(a.get("hreflang", ""), a.get("href", "")) for a in alts if a.get("rel") == "alternate"]
            if len(alts) != 3 or set(got) != want or len(set(got)) != 3:
                errs.append(f"{url}: expected exactly the 3 xhtml:link alternates {sorted(want)}, found {sorted(got)}")
    return _result("sitemap", "sitemap.xml", errs)


def check_llms(root: Path, pairs: Sequence[Pair]) -> CheckResult:
    """llms.txt contains the heading '## Português (Brasil)' and each pair.pt_url after that heading."""
    text = (root / "llms.txt").read_bytes().decode("utf-8")
    heading = "## Português (Brasil)"
    i = text.find(heading)
    if i == -1:
        return CheckResult("llms", "llms.txt", False, [f"heading {heading!r} not found"])
    tail = text[i:]
    errs = [f"{p.pt_url} not listed after the PT heading" for p in pairs if p.pt_url not in tail]
    return _result("llms", "llms.txt", errs)


def check_registry(root: Path, pairs: Sequence[Pair]) -> CheckResult:
    """Every pair.en and pair.pt exists; every *.html under root/'pt-br' (recursive) is some pair.pt (no orphan PT page); no EN *.html outside pt-br/ that is not a pair.en contains 'name="vp-counterpart"' or 'hreflang="pt-BR"'."""
    errs: list[str] = []
    for p in pairs:
        for rel in (p.en, p.pt):
            if not (root / rel).is_file():
                errs.append(f"file not found: {rel}")
    pt_files = {p.pt for p in pairs}
    en_files = {p.en for p in pairs}
    ptdir = root / "pt-br"
    if ptdir.is_dir():
        for f in sorted(ptdir.rglob("*.html")):
            rel = f.relative_to(root).as_posix()
            if rel not in pt_files:
                errs.append(f"orphan PT page not in PAIRS: {rel}")
    for f in sorted(root.rglob("*.html")):
        rel_parts = f.relative_to(root).parts
        if rel_parts[0] == "pt-br" or any(part.startswith(".") for part in rel_parts):
            continue
        rel = "/".join(rel_parts)
        if rel in en_files:
            continue
        txt = f.read_bytes().decode("utf-8", errors="replace")
        if 'name="vp-counterpart"' in txt or 'hreflang="pt-BR"' in txt:
            errs.append(f"unpaired EN page {rel} carries vp-counterpart or hreflang pt-BR")
    return _result("registry", "registry", errs)


def check_lang_js(root: Path) -> CheckResult:
    """lang.js exists; size <= 4096 bytes; contains no 'http://' or 'https://', no 'fetch(', no 'XMLHttpRequest', no 'import ', no 'document.write'; contains 'vp-lang' and 'location.replace'; passes check_no_em_dash. (The forbidden-words scan of lang.js runs as a separate result in run_all so a broken glossary cannot mask these structural checks.)"""
    data = (root / "lang.js").read_bytes()
    text = data.decode("utf-8")
    errs: list[str] = []
    if len(data) > 4096:
        errs.append(f"lang.js is {len(data)} bytes, limit is 4096")
    for bad in ("http://", "https://", "fetch(", "XMLHttpRequest", "import ", "document.write"):
        if bad in text:
            errs.append(f"lang.js contains forbidden {bad!r}")
    for need in ("vp-lang", "location.replace"):
        if need not in text:
            errs.append(f"lang.js does not contain {need!r}")
    dash = check_no_em_dash(root, "lang.js")
    if not dash.ok:
        errs.extend(dash.messages)
    return _result("lang_js", "lang.js", errs)


def check_deploy_excludes(root: Path) -> CheckResult:
    """.github/workflows/deploy.yml exclude block contains lines 'docs/**', '.claude/**', 'tests/**'; deploy.py EXCLUDED_DIRS literal contains '"docs"' and '"tests"' (regex over the EXCLUDED_DIRS = {...} block)."""
    errs: list[str] = []
    lines = (root / ".github/workflows/deploy.yml").read_bytes().decode("utf-8").splitlines()
    block: list[str] = []
    for i, ln in enumerate(lines):
        if ln.strip().startswith("exclude:"):
            indent = len(ln) - len(ln.lstrip())
            for nxt in lines[i + 1:]:
                if nxt.strip() and len(nxt) - len(nxt.lstrip()) <= indent:
                    break
                block.append(nxt.strip())
            break
    for need in ("docs/**", ".claude/**", "tests/**"):
        if need not in block:
            errs.append(f"deploy.yml exclude block is missing {need}")
    py = (root / "deploy.py").read_bytes().decode("utf-8")
    m = re.search(r"EXCLUDED_DIRS\s*=\s*\{(.*?)\}", py, re.DOTALL)
    if not m:
        errs.append("deploy.py has no EXCLUDED_DIRS literal")
    else:
        for need in ('"docs"', '"tests"'):
            if need not in m.group(1):
                errs.append(f"deploy.py EXCLUDED_DIRS is missing {need}")
    return _result("deploy_excludes", ".github/workflows/deploy.yml", errs)


# ---------------------------------------------------------------- runner

def _safe(check: str, target: str, fn: Callable[[], CheckResult | list[CheckResult]]) -> list[CheckResult]:
    """Run fn; turn any FileNotFoundError, UnicodeDecodeError or GlossaryFormatError into a failed CheckResult."""
    try:
        res = fn()
    except (FileNotFoundError, UnicodeDecodeError, GlossaryFormatError) as exc:
        return [CheckResult(check, target, False, [f"{type(exc).__name__}: {exc}"])]
    return res if isinstance(res, list) else [res]


def run_all(root: Path = ROOT, pairs: Sequence[Pair] = PAIRS) -> list[CheckResult]:
    """Run every check above for every pair (EN and PT where applicable). check_no_em_dash, forbidden words, ptpt words and tag balance run on PT files and lang.js only. GlossaryFormatError / FileNotFoundError from one check become a failed CheckResult for that check (message = str(exc)); run_all never raises."""
    out: list[CheckResult] = []

    def add(check: str, target: str, fn: Callable[[], CheckResult | list[CheckResult]]) -> None:
        out.extend(_safe(check, target, fn))

    def terms(block: str) -> Callable[[], list[str]]:
        return lambda: read_glossary_terms(root, block)

    for pair in pairs:
        pt = pair.pt
        add("lang", pt, lambda p=pair: check_lang(root, p))
        add("charset", pt, lambda p=pair: check_charset_first(root, p))
        add("canonical_og", pt, lambda p=pair: check_canonical_and_og(root, p))
        add("hreflang", pt, lambda p=pair: check_hreflang(root, p))
        add("counterpart_switcher", pt, lambda p=pair: check_counterpart_and_switcher(root, p))
        add("em_dash", pt, lambda p=pair: check_no_em_dash(root, p.pt))
        add("forbidden", pt, lambda p=pair: check_forbidden_words(root, p.pt, read_glossary_terms(root, "forbidden"), "forbidden"))
        add("ptpt", pt, lambda p=pair: check_forbidden_words(root, p.pt, read_glossary_terms(root, "ptpt"), "ptpt"))
        add("internal_links", pt, lambda p=pair: check_internal_links(root, load_page(root, p.pt), pairs))
        add("aria_labels", pt, lambda p=pair: check_aria_labels(root, p.pt))
        add("tag_balance", pt, lambda p=pair: check_tag_balance(root, p.pt))
        add("parity", pt, lambda p=pair: check_parity(root, p))
        add("external_links", pt, lambda p=pair: check_external_links(root, p))
        add("translated_meta", pt, lambda p=pair: check_translated_meta(root, p))
        add("jsonld", pt, lambda p=pair: check_jsonld(root, p))
        add("form_language", pt, lambda p=pair: check_form_language(root, p))
    add("guide_titles", "pt-br/guides/index.html", lambda: check_guide_titles(root, pairs, "pt"))
    add("guide_titles", "guides/index.html", lambda: check_guide_titles(root, pairs, "en"))
    add("sitemap", "sitemap.xml", lambda: check_sitemap(root, pairs))
    add("llms", "llms.txt", lambda: check_llms(root, pairs))
    add("registry", "registry", lambda: check_registry(root, pairs))
    # Translated scripts under pt-br/ (for example estimator.js) are scanned like lang.js.
    for js in sorted((root / "pt-br").rglob("*.js")) if (root / "pt-br").is_dir() else []:
        rel = js.relative_to(root).as_posix()
        add("em_dash", rel, lambda r=rel: check_no_em_dash(root, r))
        add("forbidden", rel, lambda r=rel: check_forbidden_words(root, r, read_glossary_terms(root, "forbidden"), "forbidden"))
        add("ptpt", rel, lambda r=rel: check_forbidden_words(root, r, read_glossary_terms(root, "ptpt"), "ptpt"))
    add("lang_js", "lang.js", lambda: check_lang_js(root))
    add("forbidden", "lang.js", lambda: check_forbidden_words(root, "lang.js", read_glossary_terms(root, "forbidden"), "forbidden"))
    add("ptpt", "lang.js", lambda: check_forbidden_words(root, "lang.js", read_glossary_terms(root, "ptpt"), "ptpt"))
    add("deploy_excludes", ".github/workflows/deploy.yml", lambda: check_deploy_excludes(root))
    return out


def main(argv: list[str] | None = None) -> int:
    """CLI: --root PATH (default ROOT). Prints one line per result: 'PASS check target' or 'FAIL check target: message' (one line per message, indented two spaces). Last line 'N checks, F failed'. Returns 0 if F == 0 else 1."""
    ap = argparse.ArgumentParser(description="Verify the pt-BR mirror of veripura.com")
    ap.add_argument("--root", type=Path, default=ROOT)
    args = ap.parse_args(argv)
    results = run_all(args.root, PAIRS if args.root == ROOT else _pairs_for(args.root))
    failed = 0
    for r in results:
        if r.ok:
            print(f"PASS {r.check} {r.target}")
        else:
            failed += 1
            print(f"FAIL {r.check} {r.target}:")
            for m in r.messages:
                print(f"  {m}")
    print(f"{len(results)} checks, {failed} failed")
    return 0 if failed == 0 else 1


def _pairs_for(root: Path) -> Sequence[Pair]:
    """PLAN_GAP helper: the plan's main() always uses PAIRS, but the V1 test calls main(['--root', tmp]) on a fixture whose single pair is a.html. If the root has none of the PAIRS files, derive the pairs from the pt-br/ files that exist at that root."""
    if any((root / p.en).is_file() for p in PAIRS):
        return PAIRS
    found: list[Pair] = []
    for f in sorted((root / "pt-br").rglob("*.html")) if (root / "pt-br").is_dir() else []:
        rel = f.relative_to(root).as_posix()
        en = rel[len("pt-br/"):]
        url = SITE + en
        found.append(Pair(en, rel, url, SITE + rel))
    return tuple(found) or PAIRS


if __name__ == "__main__":
    sys.exit(main())
