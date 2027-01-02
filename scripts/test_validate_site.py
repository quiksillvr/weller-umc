import tempfile
import unittest
from pathlib import Path
from validate_site import ROUTES, SITE, validate


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for route in ROUTES:
            self.page(route)
        self.write("robots.txt", "User-agent: *\nAllow: /\n")
        self.write("sitemap.xml", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"/>')
        self.write("images/photo.jpg", "fixture")

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def page(self, route, extra="", robots="noindex, nofollow"):
        meta = {"description": "Description " + route, "viewport": "width=device-width",
                "robots": robots, "og:title": "Title " + route,
                "og:description": "Description " + route, "og:type": "website",
                "og:site_name": "Weller", "twitter:card": "summary",
                "twitter:title": "Title " + route, "twitter:description": "Description " + route,
                "og:image": "http://localhost:4321/images/photo.jpg"}
        tags = "".join(f'<meta name="{k}" content="{v}">' for k,v in meta.items())
        self.write(route.lstrip("/") + "index.html",
                   f'<html lang="en"><head><title>Title {route}</title>{tags}</head>'
                   '<body><main id="main"><h1>Weller</h1>'
                   '<a href="/contact/#main">Contact</a>'
                   '<img src="/images/photo.jpg" alt="Church">'
                   '<img data-gallery-image alt="">'
                   f'{extra}</main></body></html>')

    def test_valid(self):
        errors, warnings, counts = validate(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(counts["pages"], 11)

    def test_missing_link_image_anchor_and_alt(self):
        self.page("/", '<a href="/missing/">Missing</a><a href="/contact/#missing">Anchor</a>'
                       '<img src="/missing.jpg"><a href="/calendar/missing.ics">Calendar</a>')
        errors, _, _ = validate(self.root)
        self.assertTrue(any("missing alt" in e for e in errors))
        self.assertTrue(any("Missing anchor" in e for e in errors))
        self.assertEqual(sum("Missing target" in e for e in errors), 3)

    def test_legacy_and_external(self):
        self.page("/", '<a href="https://wellerchurch.com/about/our-history/">History</a>'
                       '<a href="https://example.com/missing">External</a>')
        errors, warnings, counts = validate(self.root)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)
        self.assertEqual(counts["external"], 1)

    def test_staging_indexing_guard(self):
        self.page("/", robots="index, follow")
        errors, _, _ = validate(self.root)
        self.assertTrue(any("Staging must" in e for e in errors))

    def test_missing_page_and_duplicate_id(self):
        (self.root / "give/index.html").unlink()
        self.page("/", '<span id="main"></span>')
        errors, _, _ = validate(self.root)
        self.assertTrue(any("Expected page missing" in e for e in errors))
        self.assertTrue(any("Duplicate id" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
