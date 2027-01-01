#!/usr/bin/env python3
"""Mirror explicitly approved, link-shared Drive photo folders locally."""
import argparse
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import uuid
import warnings

from PIL import Image, ImageOps
from dotenv import load_dotenv
from pillow_heif import register_heif_opener

register_heif_opener()

ROOT = Path(__file__).resolve().parents[1]
API = "https://www.googleapis.com/drive/v3/files"
FORMATS = {"image/jpeg", "image/png", "image/webp", "image/gif", "image/avif",
           "image/heic", "image/heif", "image/heic-sequence", "image/heif-sequence"}
MAX_BYTES = 60 * 1024 * 1024
VERSION = 1
COLLECTIONS = ("homepage", "worship", "fellowship", "outreach", "history", "cemetery")
Image.MAX_IMAGE_PIXELS = 50_000_000


class SyncError(Exception):
    pass


class DriveClient:
    def __init__(self, key):
        self.key = key

    def get(self, file_id="", *, binary=False, operation="Drive request", **params):
        url = API + ("/" + file_id if file_id else "") + "?" + urlencode(params)
        # API key is sent only to Google, not in URLs or logs.
        request = Request(url, headers={"X-Goog-Api-Key": self.key})
        for attempt in range(4):
            try:
                with urlopen(request, timeout=60) as response:
                    data = response.read(MAX_BYTES + 1)
                    if len(data) > MAX_BYTES:
                        raise SyncError("Drive response exceeds the 60 MiB limit.")
                    return data if binary else json.loads(data)
            except HTTPError as exc:
                try:
                    error = json.loads(exc.read(65536)).get("error", {})
                    reasons = [entry.get("reason") for entry in
                               error.get("errors", []) + error.get("details", [])
                               if isinstance(entry, dict)]
                    reasons = [r for r in reasons if isinstance(r, str)
                               and re.fullmatch(r"[A-Za-z0-9_]{1,100}", r)]
                    message = " ".join(str(error.get("message", "")).split())[:500]
                except (ValueError, TypeError, AttributeError, OSError):
                    reasons, message = [], ""
                retryable = exc.code in (429, 500, 502, 503, 504) or (
                    exc.code == 403 and any(r in (
                        "rateLimitExceeded", "userRateLimitExceeded", "RATE_LIMIT_EXCEEDED"
                    ) for r in reasons)
                )
                detail = f"{operation}: HTTP {exc.code}"
                if reasons:
                    detail += " [" + ", ".join(dict.fromkeys(reasons)) + "]"
                if message:
                    detail += " — " + message.replace(self.key, "[redacted]")
                if not retryable or attempt == 3:
                    raise SyncError(detail) from None
                print(f"{operation}: HTTP {exc.code}; transient error, retrying.",
                      file=sys.stderr)
            except (URLError, TimeoutError, OSError):
                if attempt == 3:
                    raise SyncError("Could not reach Google Drive after retries.") from None
            time.sleep(2 ** attempt)
        raise SyncError("Google Drive request failed.")

    def list_images(self, folder_id, collection="homepage"):
        folder = self.get(folder_id, operation=f"Check {collection} folder", fields="id,mimeType,trashed", supportsAllDrives="true")
        if folder.get("mimeType") != "application/vnd.google-apps.folder" or folder.get("trashed"):
            raise SyncError("The configured Drive ID is not an active folder.")
        params = {
            "q": f"'{folder_id}' in parents and trashed = false",
            "fields": "nextPageToken,incompleteSearch,files(id,name,mimeType,size,md5Checksum,modifiedTime,description)",
            "pageSize": 100,
            "supportsAllDrives": "true",
            "includeItemsFromAllDrives": "true",
        }
        files = []
        while True:
            page = self.get(operation=f"List {collection} photographs", **params)
            if page.get("incompleteSearch"):
                raise SyncError("Drive returned an incomplete listing; existing photos retained.")
            files.extend(f for f in page.get("files", []) if f.get("mimeType") in FORMATS)
            if not page.get("nextPageToken"):
                return files
            params["pageToken"] = page["nextPageToken"]

    def download(self, item):
        if int(item.get("size") or 0) > MAX_BYTES:
            raise SyncError(f"Image exceeds the 60 MiB limit: {item['name']!r}")
        data = self.get(item["id"], binary=True, operation=f"Download {item['name']!r}",
                        alt="media", supportsAllDrives="true")
        if item.get("size") and len(data) != int(item["size"]):
            raise SyncError(f"Downloaded size does not match Drive: {item['name']!r}")
        if item.get("md5Checksum") and hashlib.md5(data).hexdigest() != item["md5Checksum"]:
            raise SyncError(f"Image changed during download: {item['name']!r}")
        return data


def natural_key(name):
    return tuple((0, int(p)) if p.isdigit() else (1, p.casefold())
                 for p in re.split(r"(\d+)", name))


def slug(name):
    text = unicodedata.normalize("NFKD", Path(name).stem).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text[:75] or "photo"


def alt_text(item):
    description = " ".join((item.get("description") or "").split())
    if description:
        return description[:300]
    name = re.sub(r"^\d+[-_ ]*", "", Path(item["name"]).stem)
    if not name or re.match(r"^(pxl|img|dsc|fb[_ -]?img|vmix|photo|image|screenshot|\d)", name, re.I):
        return "Photograph from Weller United Methodist Church"
    return re.sub(r"[-_]+", " ", name).strip()[:150] or "Life at Weller"


def fingerprint(item):
    revision = item.get("md5Checksum") or item.get("modifiedTime")
    if not revision:
        return None  # Do not reuse an unverifiable version.
    return hashlib.sha256(f"{VERSION}:{item['id']}:{revision}".encode()).hexdigest()


def optimize(data, destination):
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(io.BytesIO(data)) as source:
            if source.format == "GIF":
                source.seek(0)  # Animated GIFs become still photographs.
            # For HEIF, preserve the primary image selected by the decoder.
            image = ImageOps.exif_transpose(source).convert("RGBA")
            image.thumbnail((1800, 1800), Image.Resampling.LANCZOS)
            rgb = Image.new("RGB", image.size, "#f8f5ec")
            rgb.paste(image, mask=image.getchannel("A"))
            rgb.save(destination, "WEBP", quality=84, method=4,
                     exif=b"", icc_profile=b"", xmp=b"")


def read_manifest(folder):
    path = folder / "manifest.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != VERSION or not isinstance(data.get("photos"), list):
        raise SyncError("Unrecognized homepage manifest; existing photos retained.")
    return data


def safe_file(name):
    return isinstance(name, str) and bool(re.fullmatch(r"[a-z0-9-]+\.webp", name))


def sync(client, folder_id, root=ROOT, *, collection="homepage", dry_run=False, allow_empty=False):
    if collection not in COLLECTIONS:
        raise SyncError("Unknown photo collection.")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", folder_id):
        raise SyncError("Use the folder ID only, not the Google Drive URL.")
    target = root / "public" / "images" / "approved" / collection
    work = root / ".cache" / "weller-drive"
    if dry_run:
        items = sorted(client.list_images(folder_id, collection), key=lambda f: (natural_key(f["name"]), f["id"]))
        print(f"{collection.title()}: found {len(items)} supported images:")
        for item in items:
            print("  " + repr(item["name"]))
        return
    work.mkdir(parents=True, exist_ok=True)
    with (work / "sync.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SyncError("A photo sync is already running.") from None
        items = sorted(client.list_images(folder_id, collection), key=lambda f: (natural_key(f["name"]), f["id"]))
        if not items and not allow_empty:
            raise SyncError("Drive returned zero supported images. Existing photos retained. "
                            "Use --allow-empty only if the folder was intentionally cleared.")
        target.parent.mkdir(parents=True, exist_ok=True)
        old = read_manifest(target)
        reusable = {}
        for photo in (old or {}).get("photos", []):
            name, revision = photo.get("file"), photo.get("fingerprint")
            if revision and safe_file(name) and (target / name).is_file():
                reusable[revision] = target / name

        downloaded = reused = 0
        photos = []
        with tempfile.TemporaryDirectory(prefix="stage-", dir=work) as temporary:
            stage = Path(temporary) / collection
            stage.mkdir()
            for index, item in enumerate(items, start=1):
                name = f"{index:04d}-{slug(item['name'])}.webp"
                revision = fingerprint(item)
                destination = stage / name
                if revision and revision in reusable:
                    shutil.copyfile(reusable[revision], destination)
                    reused += 1
                else:
                    optimize(client.download(item), destination)
                    downloaded += 1
                photos.append({"file": name, "alt": alt_text(item), "fingerprint": revision})
            manifest = {"version": VERSION, "photos": photos}
            (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                                 encoding="utf-8")
            # Nothing in public is touched until every photo has been prepared.
            if old == manifest and target.is_dir() and {p.name for p in target.iterdir()} == {p["file"] for p in photos} | {"manifest.json"} and downloaded == 0:
                print(f"{collection.title()} already current: {len(photos)} images.")
                return
            previous = work / (collection + "-backup-" + uuid.uuid4().hex)
            had_target = target.exists()
            if had_target:
                target.rename(previous)
            try:
                stage.rename(target)
            except BaseException:
                if had_target:
                    previous.rename(target)
                raise
            if had_target:
                if old is None:
                    print(f"Original manual photos backed up at {previous.relative_to(root)}")
                else:
                    shutil.rmtree(previous, ignore_errors=True)
        print(f"{collection.title()} sync complete: {len(photos)} photos, {downloaded} downloaded, {reused} reused.")
        print("Images removed from Drive are no longer in the synchronized folder.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="List photos without writing files.")
    parser.add_argument("--allow-empty", action="store_true", help="Allow an intentionally empty folder to clear the slideshow.")
    parser.add_argument("--collection", choices=COLLECTIONS, help="Sync just one configured collection.")
    args = parser.parse_args()
    # Host-injected environment variables take precedence over local config.
    load_dotenv(dotenv_path=ROOT / ".env", override=False, interpolate=False)
    key = os.environ.get("GOOGLE_DRIVE_API_KEY", "").strip()
    configured = {name: os.environ.get(f"GOOGLE_DRIVE_{name.upper()}_FOLDER_ID", "").strip()
                  for name in COLLECTIONS}
    if not key:
        parser.error("Set GOOGLE_DRIVE_API_KEY in .env or the environment first.")
    if args.collection and not configured[args.collection]:
        parser.error(f"Set GOOGLE_DRIVE_{args.collection.upper()}_FOLDER_ID first.")
    if not args.collection and not configured["homepage"]:
        parser.error("Set GOOGLE_DRIVE_HOMEPAGE_FOLDER_ID first.")
    if args.allow_empty and not args.collection:
        parser.error("--allow-empty requires --collection to explicitly identify the folder.")
    client = DriveClient(key)
    try:
        for name in (args.collection,) if args.collection else COLLECTIONS:
            if configured[name]:
                sync(client, configured[name], collection=name, dry_run=args.dry_run,
                     allow_empty=args.allow_empty)
    except Exception as exc:
        # Do not print URLs, credentials, or request headers.
        print(f"Sync failed: {str(exc).replace(key, '[redacted]')}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
