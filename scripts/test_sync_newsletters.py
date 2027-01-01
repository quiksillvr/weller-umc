import unittest
from sync_newsletters import issue_date, list_newsletters

class NewsletterTests(unittest.TestCase):
    def test_names(self):
        for name, expected in [
            ("2026-09-Newsletter.pdf", "2026-09"),
            ("June-2021-Newsletter.pdf", "2021-06"),
            ("December-2019-Newsletter-7.pdf", "2019-12"),
            ("2027_1_Tidings.pdf", "2027-01"),
            ("November Newsletter.pdf", None),
            ("2026-13-Newsletter.pdf", None),
        ]:
            with self.subTest(name=name):
                self.assertEqual(issue_date(name), expected)

    def test_pagination_and_variants(self):
        class Client:
            def get(self, fid="", **params):
                if fid:
                    return {"mimeType": "application/vnd.google-apps.folder"}
                if not params.get("pageToken"):
                    return {"nextPageToken": "next", "files": [{"id":"a","name":"2026-01-Newsletter.pdf","mimeType":"application/pdf"}]}
                return {"files": [{"id":"b","name":"January-2026-Newsletter-1.pdf","mimeType":"application/pdf"}]}
        result = list_newsletters(Client(), "folder")
        self.assertEqual(len(result), 2)
        self.assertTrue(all(e["issue"] == "2026-01" for e in result))

if __name__ == "__main__":
    unittest.main()
