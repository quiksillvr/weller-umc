import unittest
from sync_announcement import normalize_message, fetch_message, SyncError

class AnnouncementTests(unittest.TestCase):
    def test_blank_and_whitespace(self):
        for value in [b"", b" \r\n\t", b"\xef\xbb\xbf\n"]:
            self.assertEqual(normalize_message(value), "")

    def test_text(self):
        self.assertEqual(normalize_message(b"Closed Sunday.\r\nStay safe!"), "Closed Sunday.\nStay safe!")
        self.assertEqual(normalize_message(b"<script>"), "<script>")

    def test_limits(self):
        for value in [b"x" * 2001, b"x" * 16001, b"\x00"]:
            with self.assertRaises(SyncError):
                normalize_message(value)

    def test_file_types(self):
        class Client:
            def __init__(self, mime):
                self.mime = mime
            def get(self, file_id, **params):
                if params.get("binary"):
                    if self.mime == "application/vnd.google-apps.document":
                        assert file_id == "abc/export" and params["mimeType"] == "text/plain"
                    else:
                        assert file_id == "abc" and params["alt"] == "media"
                    return b"Church closed."
                return {"mimeType": self.mime}
        for mime in ["text/plain", "application/vnd.google-apps.document"]:
            self.assertEqual(fetch_message(Client(mime), "abc"), "Church closed.")
        with self.assertRaises(SyncError):
            fetch_message(Client("application/pdf"), "abc")

if __name__ == "__main__":
    unittest.main()
