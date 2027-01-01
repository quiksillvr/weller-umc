#!/usr/bin/env python3
"""Cache an index of approved public newsletter PDFs in Google Drive."""
import argparse
import calendar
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
CACHE = ROOT / ".cache" / "weller-newsletters" / "index.json"
MONTHS = {name.lower(): i for i, name in enumerate(calendar.month_name) if i}
MONTHS.update({name.lower(): i for i, name in enumerate(calendar.month_abbr) if i})

def issue_date(name):
    """Use the edition date, never the Drive upload timestamp."""
    stem = Path(name).stem.lower()
    numeric = re.search(r"(?<!\d)(20\d{2})[-_ ]+(0?[1-9]|1[0-2])(?!\d)", stem)
    if numeric:
        return f"{int(numeric[1]):04d}-{int(numeric[2]):02d}"
    words = re.findall(r"[a-z]+|\d+", stem)
    years = {int(w) for w in words if re.fullmatch(r"20\d{2}", w)}
    months = {MONTHS[w] for w in words if w in MONTHS}
    if len(years) == 1 and len(months) == 1:
        return f"{years.pop():04d}-{months.pop():02d}"
    return None

def list_newsletters(client, folder_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]+", folder_id):
        raise SyncError("Use the folder ID, not a URL.")
    folder = client.get(folder_id, fields="id,mimeType,trashed", supportsAllDrives="true")
    if folder.get("mimeType") != "application/vnd.google-apps.folder" or folder.get("trashed"):
        raise SyncError("The configured ID is not an active Drive folder.")
    params = {
        "q": f"'{folder_id}' in parents and trashed = false and mimeType = 'application/pdf'",
        "fields": "nextPageToken,incompleteSearch,files(id,name,mimeType,size,resourceKey)",
        "pageSize": 100, "supportsAllDrives": "true", "includeItemsFromAllDrives": "true",
    }
    entries, seen, tokens = [], set(), set()
    for _ in range(100):
        page = client.get(operation="List newsletter PDFs", **params)
        if page.get("incompleteSearch"):
            raise SyncError("Incomplete Drive listing.")
        for file in page.get("files", []):
            fid, name = file.get("id", ""), file.get("name", "")
            if file.get("mimeType") != "application/pdf" or not name.lower().endswith(".pdf"):
                continue
            if not re.fullmatch(r"[A-Za-z0-9_-]+", fid) or fid in seen:
                continue
            seen.add(fid)
            item = {"id": fid, "name": name, "issue": issue_date(name)}
            key = file.get("resourceKey")
            if key and re.fullmatch(r"[A-Za-z0-9_-]+", key):
                item["resourceKey"] = key
            entries.append(item)
        token = page.get("nextPageToken")
        if not token:
            return sorted(entries, key=lambda e: (e["issue"] or "", e["name"].casefold(), e["id"]), reverse=True)
        if token in tokens:
            raise SyncError("Repeated Drive page token.")
        tokens.add(token)
        params["pageToken"] = token
    raise SyncError("Drive pagination limit reached.")

def write_cache(entries):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump({"version": 1, "updatedAt": datetime.now(timezone.utc).isoformat(), "entries": entries}, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temp, CACHE)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-empty", action="store_true")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env", override=False, interpolate=False)
    key = os.environ.get("GOOGLE_DRIVE_API_KEY", "").strip()
    folder = os.environ.get("GOOGLE_DRIVE_NEWSLETTERS_FOLDER_ID", "").strip()
    if not key or not folder:
        parser.error("Set GOOGLE_DRIVE_API_KEY and GOOGLE_DRIVE_NEWSLETTERS_FOLDER_ID in .env.")
    try:
        entries = list_newsletters(DriveClient(key), folder)
        print(f"Found {len(entries)} newsletter PDFs.")
        for item in entries:
            if args.dry_run or item["issue"] is None:
                print(f"  {item['issue'] or 'UNDATED'}  {item['name']!r}")
        if not args.dry_run:
            if not entries and not args.allow_empty:
                raise SyncError("Folder is empty; use --allow-empty to intentionally clear the index.")
            write_cache(entries)
            print("Newsletter index synchronized.")
        return 0
    except Exception as exc:
        print("Newsletter sync failed: " + str(exc).replace(key, "[redacted]") + ". Previous index retained.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
