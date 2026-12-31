#!/usr/bin/env python3
"""Read a dedicated public church calendar; cache only public event details."""
import argparse
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "weller-calendar" / "events.json"
TZ = ZoneInfo("America/New_York")
API = "https://www.googleapis.com/calendar/v3/calendars/"

def rfc3339(value):
    return value.isoformat(timespec="seconds")

def request_page(calendar_id, key, params):
    url = API + quote(calendar_id, safe="") + "/events?" + urlencode(params)
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers={"X-Goog-Api-Key": key}), timeout=30) as response:
                data = response.read(4 * 1024 * 1024 + 1)
                if len(data) > 4 * 1024 * 1024:
                    raise ValueError("Calendar response exceeds size limit.")
                return json.loads(data)
        except HTTPError as exc:
            try:
                err = json.loads(exc.read(65536)).get("error", {})
                reasons = [r.get("reason", "") for r in err.get("errors", [])]
                reasons = [r for r in reasons if re.fullmatch(r"[A-Za-z0-9_]{1,100}", r)]
            except (ValueError, TypeError, AttributeError, OSError):
                reasons = []
            retry = exc.code in (429, 500, 502, 503, 504) or (
                exc.code == 403 and any(r in ("rateLimitExceeded", "userRateLimitExceeded") for r in reasons))
            if not retry or attempt == 3:
                raise RuntimeError(f"Calendar API HTTP {exc.code}: {', '.join(reasons) or 'check API key, calendar ID and public sharing'}") from None
        except (URLError, TimeoutError, OSError):
            if attempt == 3:
                raise RuntimeError("Could not reach Calendar API.") from None
        time.sleep(2 ** attempt)
    raise RuntimeError("Calendar request failed.")

def parse_time(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Event time missing timezone.")
    return dt.astimezone(TZ)

def normalize(event):
    if event.get("status") == "cancelled" or event.get("visibility") in ("private", "confidential"):
        return None
    if event.get("eventType", "default") != "default":
        return None
    title = " ".join(event.get("summary", "").split())[:200]
    if not title:
        return None
    start, end = event.get("start", {}), event.get("end", {})
    if start.get("date") and end.get("date"):
        day, finish = date.fromisoformat(start["date"]), date.fromisoformat(end["date"])
        if finish <= day:
            raise ValueError("Invalid all-day event date range.")
        return {"title": title, "start": day.isoformat(), "end": finish.isoformat(), "allDay": True}
    begin, finish = parse_time(start["dateTime"]), parse_time(end["dateTime"])
    if finish < begin:
        raise ValueError("Invalid timed event range.")
    return {"title": title, "start": rfc3339(begin), "end": rfc3339(finish), "allDay": False}

def sort_key(event):
    if event["allDay"]:
        return datetime.fromisoformat(event["start"]).replace(tzinfo=TZ)
    return parse_time(event["start"])

def fetch_events(calendar_id, key, now):
    params = {
        "timeMin": rfc3339(now), "timeMax": rfc3339(now + timedelta(days=90)),
        "singleEvents": "true", "orderBy": "startTime", "showDeleted": "false",
        "timeZone": str(TZ), "maxResults": 250,
        "fields": "nextPageToken,items(summary,start,end,status,visibility,eventType)",
    }
    events, seen = [], set()
    for _ in range(40):
        page = request_page(calendar_id, key, params)
        for event in page.get("items", []):
            normalized = normalize(event)
            if normalized:
                events.append(normalized)
        token = page.get("nextPageToken")
        if not token:
            return sorted(events, key=sort_key)
        if token in seen:
            raise RuntimeError("Repeated calendar page token.")
        seen.add(token)
        params["pageToken"] = token
    raise RuntimeError("Calendar pagination limit reached; previous cache retained.")

def write_cache(data):
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=CACHE.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temporary, CACHE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Read and list events without writing the cache.")
    args = parser.parse_args()
    load_dotenv(ROOT / ".env", override=False, interpolate=False)
    key = os.environ.get("GOOGLE_CALENDAR_API_KEY", "").strip()
    calendar = os.environ.get("GOOGLE_CALENDAR_ID", "").strip()
    if not key or not calendar:
        parser.error("Set GOOGLE_CALENDAR_API_KEY and GOOGLE_CALENDAR_ID in .env or the environment.")
    if calendar.lower() == "primary":
        parser.error("Use the ID of the dedicated public church calendar, not primary.")
    try:
        now = datetime.now(timezone.utc)
        events = fetch_events(calendar, key, now)
        if args.dry_run:
            print(f"Found {len(events)} public events in the next 90 days:")
            for event in events:
                print(f"  {event['start']}  {event['title']!r}")
        else:
            write_cache({"version": 1, "updatedAt": rfc3339(now), "events": events})
            print(f"Calendar sync complete: {len(events)} public events.")
    except Exception as exc:
        print("Calendar sync failed: " + str(exc).replace(key, "[redacted]") + ". Previous cache retained.", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
