#!/usr/bin/env python3
"""Configure GitHub staging environment from existing local .env without printing keys."""
import argparse
from pathlib import Path
import re
import subprocess
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
REPO = "quiksillvr/weller-umc"
HOST = "iad1-shared-b7-45.dreamhost.com"
ENVIRONMENT = "staging"
REQUIRED = ("GOOGLE_DRIVE_HOMEPAGE_FOLDER_ID", "GOOGLE_DRIVE_WORSHIP_FOLDER_ID",
            "GOOGLE_DRIVE_FELLOWSHIP_FOLDER_ID", "GOOGLE_DRIVE_OUTREACH_FOLDER_ID",
            "GOOGLE_DRIVE_NEWSLETTERS_FOLDER_ID", "GOOGLE_DRIVE_ANNOUNCEMENT_FILE_ID",
            "GOOGLE_CALENDAR_ID")
OPTIONAL = ("GOOGLE_DRIVE_HISTORY_FOLDER_ID", "GOOGLE_DRIVE_CEMETERY_FOLDER_ID")
KEYS = ("GOOGLE_DRIVE_API_KEY", "GOOGLE_CALENDAR_API_KEY")

def gh_set(kind, name, value):
    subprocess.run(["gh", kind, "set", name, "--repo", REPO, "--env", ENVIRONMENT],
                   input=value, text=True, check=True)
    print("Configured " + name)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ssh-key", type=Path, default=Path.home()/".ssh/weller-staging-actions")
    parser.add_argument("--known-hosts", type=Path, default=Path.home()/".ssh/known_hosts")
    parser.add_argument("--include-historical-photos", action="store_true",
                        help="Only when History and Cemetery photos are approved for publication")
    args = parser.parse_args()
    config = dotenv_values(ROOT / ".env", interpolate=False)
    values = {name: (config.get(name) or "").strip() for name in REQUIRED + OPTIONAL + KEYS}
    missing = [name for name in REQUIRED + KEYS if not values[name]]
    if missing:
        parser.error("Missing in .env: " + ", ".join(missing))
    for name in REQUIRED + OPTIONAL:
        if values[name] and not re.fullmatch(r"[A-Za-z0-9_.@+-]+", values[name]):
            parser.error("Invalid ID: " + name)
    key = args.ssh_key.expanduser().read_text(encoding="utf-8")
    if "PRIVATE KEY-----" not in key:
        parser.error("Expected the private deployment key, not its .pub file")
    known = subprocess.run(["ssh-keygen", "-F", HOST, "-f", str(args.known_hosts.expanduser())],
                           capture_output=True, text=True, check=True).stdout
    known = "\n".join(line for line in known.splitlines() if line and not line.startswith("#")) + "\n"
    if not known.strip():
        parser.error("No verified host key found. Verify the DreamHost SSH fingerprint first.")
    subprocess.run(["gh", "auth", "status"], check=True)
    for name in KEYS:
        gh_set("secret", name, values[name])
    gh_set("secret", "STAGING_SSH_KEY", key)
    gh_set("secret", "STAGING_KNOWN_HOSTS", known)
    for name in REQUIRED:
        gh_set("variable", name, values[name])
    if args.include_historical_photos:
        for name in OPTIONAL:
            if values[name]:
                gh_set("variable", name, values[name])
    else:
        print("History/Cemetery sync not enabled by this script; review existing environment variables.")
    print("Staging settings configured. Enable the repository STAGING_SYNC_ENABLED variable only when ready.")

if __name__ == "__main__":
    main()
