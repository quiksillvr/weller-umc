#!/usr/bin/env python3
"""Synchronize one explicitly approved public announcement from Google Drive."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from dotenv import load_dotenv
from sync_homepage import DriveClient, SyncError

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "weller-announcement" / "message.json"
MAX_BYTES = 16000
MAX_CHARS = 2000

def normalize_message(data):
    if len(data) > MAX_BYTES:
        raise SyncError("Announcement file is too large.")
    message = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").strip()
    if len(message) > MAX_CHARS:
        raise SyncError("Announcement exceeds 2000 characters.")
    if any(ord(c) < 32 and c not in "\n\t" for c in message):
        raise SyncError("Announcement contains non-text control characters.")
    return message

def fetch_message(client, file_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", file_id):
        raise SyncError("Use the announcement file ID, not the sharing URL.")
    info = client.get(file_id, operation="Check announcement file",
                      fields="id,name,mimeType,trashed,size", supportsAllDrives="true")
    if info.get("trashed"):
        raise SyncError("Announcement file is in the trash.")
    mime = info.get("mimeType")
    if mime == "application/vnd.google-apps.document":
        data = client.get(file_id + "/export", binary=True,
                          operation="Export announcement Google Doc", mimeType="text/plain")
    elif mime == "text/plain":
        if int(info.get("size") or 0) > MAX_BYTES:
            raise SyncError("Announcement file is too large.")
        data = client.get(file_id, binary=True, operation="Download announcement text",
                          alt="media", supportsAllDrives="true")
    else:
        raise SyncError("Announcement must be a Google Doc or plain-text file.")
    return normalize_message(data)

def write_cache(message):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump({"version": 1, "message": message,
                       "updatedAt": datetime.now(timezone.utc).isoformat()}, file, ensure_ascii=False)
            file.write("\n")
        os.replace(temporary, CACHE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Preview without changing cache.")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env", override=False, interpolate=False)
    key = os.environ.get("GOOGLE_DRIVE_API_KEY", "").strip()
    file_id = os.environ.get("GOOGLE_DRIVE_ANNOUNCEMENT_FILE_ID", "").strip()
    if not key or not file_id:
        parser.error("Set GOOGLE_DRIVE_API_KEY and GOOGLE_DRIVE_ANNOUNCEMENT_FILE_ID in .env.")
    try:
        message = fetch_message(DriveClient(key), file_id)
        if not args.dry_run:
            write_cache(message)
        print("Announcement active:" if message else "Announcement empty: banner hidden.")
        if message:
            print(message)
        return 0
    except Exception as exc:
        print("Announcement sync failed: " + str(exc).replace(key, "[redacted]") +
              ". Previous cache retained; do not publish this build.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
