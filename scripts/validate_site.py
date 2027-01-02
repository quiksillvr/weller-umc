#!/usr/bin/env python3
"""Offline checks of the generated Weller website; no network requests."""
import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://wellerchurch.com"
ROUTES = ("/", "/about/", "/about/history/", "/worship/", "/fellowship/",
          "/outreach/", "/events/", "/resources/", "/cemetery/", "/contact/", "/give/")
LOCAL_HOSTS = {"wellerchurch.com", "www.wellerchurch.com", "localhost", "127.0.0.1", "::1"}
LEGACY = {"/about/our-history/"}
REQUIRED_META = ("description", "viewport", "robots", "og:title", "og:description",
                 "og:type", "og:site_name", "twitter:card", "twitter:title",
                 "twitter:description")
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.refs = []
        self.meta = {}
        self.canonicals = []
        self.title_parts = []
        self.in_title = False
        self.h1 = 0
        self.lang = ""
        self.errors = []
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids[a["id"]] += 1
        if tag == "html":
            self.lang = a.get("lang") or ""
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "img":
            if "alt" not in a:
                self.errors.append("Image missing alt attribute")
            if not a.get("src") and "data-gallery-image" not in a:
                self.errors.append("Image missing src")
        if tag == "iframe" and not (a.get("title") or "").strip():
            self.errors.append("Iframe missing title")
        if tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name:
                self.meta[name] = a.get("content") or ""
                if name in ("og:image", "twitter:image"):
                    self.refs.append((name, self.meta[name]))
        if tag == "link" and "canonical" in (a.get("rel") or "").lower().split():
            self.canonicals.append(a.get("href") or "")
        elif tag in ("a", "link") and "href" in a:
            self.refs.append((tag + " href", a["href"] or ""))
        if tag in ("img", "script", "iframe", "source", "video", "audio") and a.get("src"):
            self.refs.append((tag + " src", a["src"]))
        if tag == "video" and a.get("poster"):
            self.refs.append(("video poster", a["poster"]))
        for attr in ("aria-labelledby", "aria-describedby", "aria-controls"):
            if a.get(attr):
                for target in a[attr].split():
                    self.refs.append((attr, "#" + target))

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)

    @property
    def title(self):
        return "".join(self.title_parts).strip()


def route_for(relative):
    if relative == "index.html":
        return "/"
    if relative.endswith("/index.html"):
        return "/" + relative[:-len("index.html")]
    return "/" + relative


def validate(root, production=False):
    root = Path(root).resolve()
    errors, warnings = [], []
    pages = {}
    titles, descriptions = {}, {}
    checked = 0
    external = set()

    def error(source, message):
        errors.append(f"{source}: {message}")

    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root).as_posix()
        try:
            pages[rel] = Page(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as exc:
            error(rel, f"Cannot parse HTML: {exc}")
    for route in ROUTES:
        relative = route.lstrip("/") + "index.html"
        if relative not in pages:
            error(relative, "Expected page missing; run npm run build")

    for rel, page in pages.items():
        route = route_for(rel)
        for message in page.errors:
            error(rel, message)
        if not page.lang:
            error(rel, "Missing html lang")
        if page.h1 != 1:
            error(rel, f"Expected one h1, found {page.h1}")
        for id_, count in page.ids.items():
            if count > 1:
                error(rel, f"Duplicate id {id_!r}")
        if "main" not in page.ids:
            error(rel, "Missing #main skip-link destination")
        if not page.title:
            error(rel, "Missing page title")
        elif page.title in titles:
            error(rel, f"Duplicate title (also {titles[page.title]})")
        titles[page.title] = rel
        for key in REQUIRED_META:
            if not page.meta.get(key, "").strip():
                error(rel, f"Missing metadata: {key}")
        description = page.meta.get("description", "").strip()
        if description and description in descriptions:
            error(rel, f"Duplicate description (also {descriptions[description]})")
        descriptions[description] = rel
        directives = {x.strip().lower() for x in page.meta.get("robots", "").split(",")}
        if production:
            if not {"index", "follow"} <= directives or {"noindex", "nofollow"} & directives:
                error(rel, "Production indexing directives incorrect")
            if page.canonicals != [SITE + route]:
                error(rel, f"Expected canonical {SITE + route}")
            if page.meta.get("og:url") != SITE + route:
                error(rel, "Incorrect production og:url")
            for key in ("og:image", "twitter:image"):
                if not page.meta.get(key, "").startswith(SITE + "/"):
                    error(rel, f"Missing or non-production {key}")
        else:
            if not {"noindex", "nofollow"} <= directives:
                error(rel, "Staging must contain noindex,nofollow")
            if page.canonicals:
                error(rel, "Staging should not publish a canonical URL")
        if not page.meta.get("og:image"):
            warnings.append(f"{rel}: No social sharing image")
        for kind, raw in page.refs:
            if not raw.strip():
                error(rel, f"Empty {kind}")
                continue
            try:
                url = urlsplit(urljoin(SITE + route, raw))
            except ValueError:
                error(rel, f"Invalid {kind}: {raw}")
                continue
            if url.scheme in ("mailto", "tel", "data", "blob"):
                continue
            if url.scheme not in ("http", "https"):
                error(rel, f"Unexpected URL scheme: {raw}")
                continue
            if url.hostname not in LOCAL_HOSTS:
                external.add(raw)
                continue
            checked += 1
            try:
                path = unquote(url.path, errors="strict")
                fragment = unquote(url.fragment, errors="strict")
                if "\\" in path or "\x00" in path:
                    raise ValueError("invalid path")
                target = (root / path.lstrip("/")).resolve()
                if not target.is_relative_to(root):
                    raise ValueError("path escapes dist")
            except (ValueError, OSError, UnicodeError):
                error(rel, f"Invalid internal URL: {raw}")
                continue
            if target.is_dir() or path.endswith("/"):
                target = target / "index.html"
            elif not target.is_file() and not target.suffix:
                target = target / "index.html"
            if not target.is_file():
                if path in LEGACY and not production:
                    warnings.append(f"{rel}: Legacy source requires preservation or redirect before launch: {raw}")
                else:
                    error(rel, f"Missing target ({kind}): {raw}")
                continue
            dest = target.relative_to(root).as_posix()
            if fragment and dest in pages and fragment not in pages[dest].ids:
                error(rel, f"Missing anchor ({kind}): {raw}")

    robots = root / "robots.txt"
    sitemap = root / "sitemap.xml"
    if not robots.is_file():
        error("robots.txt", "Missing file")
    else:
        lines = robots.read_text(encoding="utf-8").splitlines()
        declarations = [line.split(":", 1)[1].strip() for line in lines
                        if line.lower().startswith("sitemap:")]
        if declarations != ([SITE + "/sitemap.xml"] if production else []):
            error("robots.txt", "Unexpected sitemap declaration for selected mode")
    try:
        tree = ET.parse(sitemap)
        if tree.getroot().tag != "{" + NS["s"] + "}urlset":
            error("sitemap.xml", "Invalid sitemap root element")
        urls = [item.text for item in tree.findall("s:url/s:loc", NS)]
        expected = [SITE + route for route in ROUTES] if production else []
        if Counter(urls) != Counter(expected):
            error("sitemap.xml", "Incorrect URLs for selected mode")
    except (OSError, ET.ParseError) as exc:
        error("sitemap.xml", f"Cannot read sitemap: {exc}")

    calendars = sorted((root / "calendar").glob("*.ics"))
    for calendar in calendars:
        try:
            lines = calendar.read_text(encoding="utf-8").splitlines()
            if not lines or lines[0] != "BEGIN:VCALENDAR" or lines[-1] != "END:VCALENDAR" or "BEGIN:VEVENT" not in lines or "END:VEVENT" not in lines:
                error(calendar.relative_to(root), "Invalid calendar envelope")
        except (OSError, UnicodeError) as exc:
            error(calendar.relative_to(root), str(exc))
    return errors, warnings, {"pages": len(pages), "references": checked,
                               "calendars": len(calendars), "external": len(external)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    parser.add_argument("--production", action="store_true", help="Require live SEO settings; default checks staging")
    args = parser.parse_args()
    errors, warnings, counts = validate(args.dist, args.production)
    print("Weller website validation (" + ("production" if args.production else "staging") + ")")
    for message in warnings:
        print("WARNING:", message)
    for message in errors:
        print("ERROR:", message)
    print(f"{counts['pages']} HTML pages | {counts['references']} local references | "
          f"{counts['calendars']} calendar files | {counts['external']} external URLs (not fetched)")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    print("Validation FAILED" if errors else "Validation PASSED")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
