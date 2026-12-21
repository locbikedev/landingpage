#!/usr/bin/env python3
"""Move the site to another address in one step. No dependencies.

    python3 tools/set-domain.py https://locbikepocos.com.br/
    python3 tools/set-domain.py https://locbikedev.github.io/landingpage/   # back to GitHub's address

Takes the current address from the canonical link in index.html and swaps it for the new one in
every absolute URL (canonical, og:url, og:image, business data, robots.txt, sitemap.xml).
It also points the <base> of 404.html at the new path, and writes the CNAME file GitHub Pages
needs for a custom domain (or removes it when going back to a github.io address).

Only push the result once the domain's DNS points at GitHub Pages: as soon as CNAME is live,
GitHub redirects the github.io address to the domain.
"""

import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
FILES = ["index.html", "robots.txt", "sitemap.xml"]  # not README.md: it names both addresses on purpose


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    new = sys.argv[1].strip()
    if not new.endswith("/"):
        new += "/"
    url = urlparse(new)
    if url.scheme != "https" or not url.hostname or url.query or url.fragment:
        sys.exit(f"Give the full https address, e.g. https://locbikepocos.com.br/ (got {sys.argv[1]!r})")
    if not url.hostname.endswith(".github.io") and url.path != "/":
        sys.exit("A custom domain is served from its root: give just the domain, e.g. https://locbikepocos.com.br/")

    index = (ROOT / "index.html").read_text(encoding="utf-8")
    found = re.search(r'<link rel="canonical" href="([^"]+)"', index)
    if not found:
        sys.exit("index.html has no canonical link to take the current address from")
    old = found[1]
    if old == new:
        print(f"Already at {new}")

    for name in FILES:
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        count = text.count(old)
        if count and old != new:
            path.write_text(text.replace(old, new), encoding="utf-8")
        print(f"{name}: {count} address(es) updated")

    page404 = ROOT / "404.html"
    text = page404.read_text(encoding="utf-8")
    text, count = re.subn(r'<base href="[^"]*">', f'<base href="{url.path}">', text)
    if count != 1:
        sys.exit('404.html: expected exactly one <base href="..."> tag')
    page404.write_text(text, encoding="utf-8")
    print(f'404.html: <base href="{url.path}">')

    cname = ROOT / "CNAME"
    if url.hostname.endswith(".github.io"):
        if cname.exists():
            cname.unlink()
            print("CNAME: removed (back on a github.io address)")
    else:
        cname.write_text(url.hostname + "\n", encoding="utf-8")
        print(f"CNAME: {url.hostname}")

    print("Now run python3 tools/check.py, and only push once DNS points at GitHub Pages.")


if __name__ == "__main__":
    main()
