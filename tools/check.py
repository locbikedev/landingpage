#!/usr/bin/env python3
"""Consistency checks for the hand-written page. No dependencies: python3 tools/check.py

Errors (exit code 1):
  - text marked data-t / attributes listed in data-t-attr without an English or Spanish entry
  - duplicate ids, links (#…) and data-dialog-open pointing at ids that don't exist
  - a card that disagrees with its own dialog: title, price, distance, elevation, duration, level
Warnings:
  - dictionary entries nothing uses any more
  - [placeholder] text still on the page
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "404.html"]
LANGS = ["en", "es"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent = tag, attrs, parent
        self.children = []  # Nodes and strings

    def text(self):
        parts = [c if isinstance(c, str) else c.text() for c in self.children]
        return " ".join("".join(parts).split())

    def own_text(self):
        """Text without visually-hidden helpers (e.g. the elevation's screen-reader suffix)."""
        parts = []
        for c in self.children:
            if isinstance(c, str):
                parts.append(c)
            elif "visually-hidden" not in c.classes():
                parts.append(c.own_text())
        return " ".join("".join(parts).split())

    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    def find_all(self, tag=None, cls=None, **attrs):
        for n in self.walk():
            if tag and n.tag != tag:
                continue
            if cls and cls not in n.classes():
                continue
            if any(n.attrs.get(k.replace("_", "-")) != v for k, v in attrs.items()):
                continue
            yield n

    def find(self, *args, **kwargs):
        return next(self.find_all(*args, **kwargs), None)


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root", {}, None)

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {k: (v if v is not None else "") for k, v in attrs}, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(path):
    p = Parser()
    p.feed(path.read_text(encoding="utf-8"))
    return p.root


def load_dict(lang):
    src = (ROOT / f"assets/js/i18n-{lang}.js").read_text(encoding="utf-8")
    return json.loads(src[src.index("{") : src.rindex("}") + 1])


def translatable(root):
    """Every string things18n looks up on this page."""
    for n in root.walk():
        if "data-t" in n.attrs and n.text():
            yield n.text()
        for name in n.attrs.get("data-t-attr", "").split():
            if n.attrs.get(name):
                yield n.attrs[name]


def money(text):
    """'R$ 1.290,00' / 'R$ 690' → 1290.0 / 690.0"""
    m = re.search(r"R\$\s*([\d.]+)(?:,(\d{2}))?", text)
    return float(m[1].replace(".", "") + "." + (m[2] or "0")) if m else None


def norm(text):
    """'+1.100 m' and '1.100 m' compare equal; so do '4 a 5 h' and '4 a 5 h'."""
    return text.lstrip("+").strip()


def main():
    errors, warnings = [], []
    dicts = {lang: load_dict(lang) for lang in LANGS}
    used = set()

    for page in PAGES:
        root = parse(ROOT / page)
        keys = set(translatable(root))
        used |= keys
        for lang, d in dicts.items():
            for key in sorted(keys - d.keys()):
                errors.append(f"{page}: no {lang} translation for {key[:90]!r}")

        for n in root.walk():
            if n.tag == "script":  # code and JSON, not page text
                continue
            for c in n.children:
                if isinstance(c, str):
                    for m in re.finditer(r"\[[^\]\n]{2,60}\]", c):
                        warnings.append(f"{page}: placeholder {m[0]} still on the page")

        if page != "index.html":
            continue

        ids = [n.attrs["id"] for n in root.walk() if n.attrs.get("id")]
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"index.html: id #{i} is used more than once")
        targets = [n.attrs["href"][1:] for n in root.find_all("a") if n.attrs.get("href", "").startswith("#")]
        targets += [n.attrs["data-dialog-open"] for n in root.walk() if "data-dialog-open" in n.attrs]
        for t in sorted(set(targets) - set(ids) - {""}):
            errors.append(f"index.html: link to #{t}, but nothing has that id")

        for card in root.find_all("article", cls="card"):
            dialog = card.find("dialog")
            if not dialog:
                continue
            where = f"card #{card.attrs.get('id', '?')}"
            title = card.find(cls="card__title")
            dialog_title = dialog.find("h3")
            if title and dialog_title and title.text() != dialog_title.text():
                errors.append(f"{where}: title {title.text()!r} but the dialog says {dialog_title.text()!r}")

            price = card.find(cls="card__price")
            dialog_prices = [money(dd.text()) for dd in dialog.find_all("dd") if dd.parent.parent.attrs.get("class") == "tour-prices"]
            dialog_prices = [p for p in dialog_prices if p is not None]
            if price and dialog_prices:
                shown = money(price.text())
                expected = min(dialog_prices) if "a partir de" in price.text() else dialog_prices[0]
                if shown != expected:
                    errors.append(f"{where}: card shows R$ {shown:g}, the dialog's prices say R$ {expected:g}")

            facts = {}
            for row in dialog.find_all("div"):
                dt, dd = row.find("dt"), row.find("dd")
                if dt and dd and row.parent.attrs.get("class") == "tour-facts":
                    facts[dt.text()] = dd.text()
            for li in card.find_all("li"):
                fact = {"distance": "Distância", "elevation": "Elevação acumulada", "time": "Duração", "level": "Nível"}.get(li.attrs.get("data-icon"))
                if not fact:
                    continue
                if fact not in facts:
                    errors.append(f"{where}: card shows {li.own_text()!r} but the dialog has no {fact}")
                elif norm(li.own_text()) != norm(facts[fact]):
                    errors.append(f"{where}: card shows {fact} {li.own_text()!r}, the dialog says {facts[fact]!r}")

    js = (ROOT / "assets/js/main.js").read_text(encoding="utf-8")
    for lang, d in dicts.items():
        for key in d:
            if key not in used and json.dumps(key, ensure_ascii=False) not in js:
                warnings.append(f"i18n-{lang}.js: {key[:90]!r} isn't used anywhere")

    check_address(errors)

    for w in dict.fromkeys(warnings):
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"{len(errors)} error(s), {len(set(warnings))} warning(s)")
    return 1 if errors else 0


def check_address(errors):
    """The site's own address must agree everywhere: canonical, link previews, business data,
    robots.txt, sitemap.xml, the 404 page's <base> and the CNAME file (tools/set-domain.py sets them all)."""
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', index)
    if not canonical:
        errors.append("index.html: no canonical link")
        return
    base = canonical[1]
    host, path = re.match(r"https://([^/]+)(/.*)", base).groups()
    fix = " (run tools/set-domain.py to set the address everywhere)"

    for prop in ("og:url", "og:image"):
        m = re.search(rf'<meta property="{prop}" content="([^"]+)"', index)
        if not m or not m[1].startswith(base):
            errors.append(f"index.html: {prop} isn't on {base}{fix}")

    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', index, re.S):
        try:
            data = json.loads(block)
        except ValueError as e:
            errors.append(f"index.html: the business data (ld+json) isn't valid JSON: {e}")
            continue
        for url in re.findall(r'"(https://[^"]+)"', json.dumps(data)):
            if "github.io" in url or host in url:
                if not url.startswith(base):
                    errors.append(f"index.html: business data has {url}, not on {base}{fix}")

    for name, pattern in (("robots.txt", r"Sitemap: (\S+)"), ("sitemap.xml", r"<loc>([^<]+)</loc>")):
        for url in re.findall(pattern, (ROOT / name).read_text(encoding="utf-8")):
            if not url.startswith(base):
                errors.append(f"{name}: {url} isn't on {base}{fix}")

    base404 = re.search(r'<base href="([^"]*)">', (ROOT / "404.html").read_text(encoding="utf-8"))
    if not base404 or base404[1] != path:
        errors.append(f'404.html: <base href> should be "{path}"{fix}')

    cname = ROOT / "CNAME"
    if host.endswith(".github.io"):
        if cname.exists():
            errors.append(f"CNAME exists, but the canonical address is still {base}{fix}")
    elif not cname.exists() or cname.read_text(encoding="utf-8").strip() != host:
        errors.append(f"CNAME should contain {host}{fix}")


if __name__ == "__main__":
    sys.exit(main())
