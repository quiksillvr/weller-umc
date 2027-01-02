# Weller UMC website redesign

A static Astro prototype for Weller United Methodist Church in Thurmont, Maryland. The existing WordPress site remains untouched.

## Local development

Use a supported Node.js LTS release (22.23.4 or later; see Astro's current requirements).

```sh
npm install
npm run dev
```

Open http://localhost:4321. To verify a production build, run `npm run build`. Run `npm run preview` to preview the build.

Commit the generated package-lock.json after the first successful install to pin dependency resolution.

## Content and privacy

This is a public repository. Do not commit credentials, internal church records, unapproved photographs, or personal data. Photography placeholders are intentional. Use public-approved images only, with appropriate permission. Keep the current site live while developing. The prototype includes a noindex directive; that is not access control.

## Local photo preview

Create `public/images/approved/` and put approved media there. This directory is intentionally gitignored; the eventual build pipeline must populate it before building. Restart the dev server after adding files if needed.

| File | Use |
| --- | --- |
| weller-horizontal-logo.svg (or .png) | Header wordmark |
| weller-full-logo.svg (or .png) | Footer lockup |
| weller-emblem.svg (or .png), weller-logo.png | Fallback emblem |
| favicon.svg, favicon.png, favicon.ico | Browser tab icon |
| apple-touch-icon.png | iOS home screen icon (optional) |
| homepage/01-congregation.jpg, homepage/02-church-picnic.webp, etc. | Homepage slideshow (JPG, PNG, WebP or AVIF) |
| hero.webp | Single welcome image fallback |
| worship.webp | Worship card |
| fellowship.webp | Fellowship card |
| outreach.webp | Outreach card |

Extract the branding kit directly into this folder (not into a nested folder). SVG logos are preferred when available; PNG files and the existing logo are fallbacks. The site renders placeholders if files are absent. Use only church-approved photos, strip metadata before publishing, and review image-specific alt text and cropping. The homepage slideshow discovers all supported images directly inside `public/images/approved/homepage/` at render/build time, ordered by filename. Use descriptive names (e.g. `01-congregation-in-sanctuary.jpg`) because the prototype uses them as alt text; review them for accuracy. One image displays without controls; two or more enable previous, next and optional automatic playback. Restart the dev server after adding photos if necessary. For the initial 27-photo collection, extract the prepared homepage ZIP into `public/images/approved/`. The image files remain gitignored. The manual import remains a fallback until the first successful sync. Production hosting is not yet configured.

## Google Drive homepage sync

The script mirrors only explicitly configured, link-shared approved photo folders (Homepage, Worship, Fellowship and Outreach). It never writes to Drive. Create a Google Cloud project, enable the Google Drive API, and create an API key restricted to the Google Drive API. The folder and its children must be readable without a user login; for private folders, a different OAuth/service-account setup would be required.

On Ubuntu, from the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-sync.txt

# First-time setup only: do not overwrite an existing .env.
if [ ! -e .env ]; then cp .env.example .env; fi
chmod 600 .env
nano .env # Fill in the API key and approved Homepage folder ID.

npm run sync:drive -- --dry-run
npm run sync:drive
npm run build
```

Do not commit the API key, folder configuration, photos or backups. The sync loads the project-root .env automatically, without overriding environment variables supplied by the shell or hosting platform. The file is gitignored and plaintext; restrict its permissions to 600. Never place credentials in public/ or use a PUBLIC_ variable name. For future unattended deployment, configure the key and folder ID as host secrets, run the sync before the static build, and only publish if both succeed.

The sync lists all direct children with pagination, supports JPEG, PNG, WebP, AVIF, GIF, HEIC and HEIF, and orders photos naturally by filename. It creates metadata-free WebP copies up to 1800 pixels without cropping, preserves original Drive files, reuses unchanged optimized copies, and removes deleted images from the local managed folder after a successful sync. GIFs are converted to their first frame; HEIC/HEIF uses the primary image via pillow-heif. Pillow detects actual image contents, so JPEG files with HEIC extensions are also handled. Drive file descriptions are used as alt text; descriptive filenames or a generic church-photo label are fallbacks. Review these descriptions before launch.

The first successful sync saves the previous manual homepage folder under gitignored .cache/weller-drive/. A failed download or conversion leaves existing media untouched. An unexpectedly empty source is rejected; pass --collection homepage --allow-empty (or the relevant collection name) only to intentionally clear that collection. No automatic schedule or hosting deployment is configured yet. Restart Astro after syncing for local preview.

## Life at Weller photo collections

Set the optional GOOGLE_DRIVE_WORSHIP_FOLDER_ID, GOOGLE_DRIVE_FELLOWSHIP_FOLDER_ID and GOOGLE_DRIVE_OUTREACH_FOLDER_ID in the ignored .env as each approved folder is ready. All configured collections are synchronized with npm run sync:drive. Use npm run sync:drive -- --collection worship --dry-run to inspect just Worship, or omit --dry-run to sync it. Unsupported files, including videos, are ignored. Each collection has its own image directory, manifest and cache reuse; failures leave the affected collection's last good images intact, but earlier successful collections may already have updated. An intentionally empty collection needs --collection NAME --allow-empty.

The first three supported images in each collection's natural filename order form its homepage mini slideshow (e.g. 1, 2, 3; no renaming required). Remaining images stay available for future galleries. Cards rotate gently with staggered start times, pause offscreen or on hover, and provide pause/play and next buttons. Reduced-motion preferences disable autoplay initially and remove fades. Zero images show the placeholder; one image stays static. Existing manually supplied card images are fallbacks until a manifest exists. Restart Astro after sync. No Drive IDs or API keys belong in Git.

## Google Calendar sync

Use only a dedicated, already-public church events calendar, not a personal or internal calendar. In the existing Weller Website Cloud project, enable Google Calendar API and create a separate key restricted to Calendar API. Keep the Drive key unchanged. Copy the public calendar's Calendar ID from Google Calendar > Settings and sharing > Integrate calendar, or the existing WordPress Simple Calendar configuration. Set GOOGLE_CALENDAR_API_KEY and GOOGLE_CALENDAR_ID in the ignored .env.

With the existing Python virtual environment activated:

```sh
npm run sync:calendar -- --dry-run
npm run sync:calendar
npm run build
```

This read-only sync fetches the next 90 days, expands recurring events and keeps only titles and start/end times of public default events. Private/confidential and cancelled events are excluded; no attendee details or descriptions are downloaded. It writes an atomic local cache under ignored .cache/weller-calendar/. The homepage shows up to six upcoming events and /events/ lists the synced 90-day window. Times use America/New_York, including all-day events. Missing or older-than-48-hour cache falls back to the existing church website on the next render/build. Failed sync leaves the cache unchanged. Rebuild or restart Astro after syncing; scheduled sync and deployment are not configured yet. The existing Drive synchronization remains independent.

Each event on both pages has two compact, keyboard-accessible calendar icon links (Google and Apple-style iCalendar export), with tooltips and screen-reader labels. No expanding menu or layout shift. Google Calendar opens a prefilled event draft; Apple Calendar, Outlook and compatible apps can import the generated .ics file. These static files use the same cached event information, preserve exact timed/all-day dates and contain no credentials. Saving an individual event is a copy, not a subscription; subsequent changes to the church calendar will not update that copy. No extra dependencies or calendar API permissions are required.

Test calendar link and iCalendar generation with `node --test tests/calendar.test.mjs`.

## Worship and photo galleries

The Worship page uses the shared layout and links to the regular services calendar, YouTube, Facebook and sermon-by-phone. The reusable PhotoGallery component reads all photos from the specified approved collection's existing manifest, preserving its order. Select a thumbnail to open a native modal viewer; use arrow buttons, keyboard arrows or horizontal swipes to navigate, and Escape or Close to exit. Without JavaScript, thumbnail links open the image directly. Photos remain in the ignored approved-media directory. No new dependency or API configuration is needed.

## About and History

The About page introduces Weller's faith and community. The History page includes a responsive historical timeline, source links, founding trustees, a bicentennial invitation and the existing reusable PhotoGallery. Set GOOGLE_DRIVE_HISTORY_FOLDER_ID in the ignored .env to the approved History folder and run npm run sync:drive -- --collection history. With no manifest the gallery displays an empty-state message. Photos use natural filename order, so use chronological prefixes and descriptive filenames or Drive descriptions. Obtain permission for archival photos before sharing. The optional collection is skipped if unconfigured; existing photo collections are unchanged. Timeline images may be matched to milestones later once dates and permissions are verified.

## Cemetery

The Cemetery page links to Find a Grave, historical sources, the neighboring Blue Ridge Cemetery boundary map and the 1942 map PDF in Google Drive. The PDF is linked, not imported by the photo sync. Configure GOOGLE_DRIVE_CEMETERY_FOLDER_ID in the ignored .env and run npm run sync:drive -- --collection cemetery. This optional collection uses the same gallery, natural filename ordering and image optimization as History. Only publish photos with permission; replace third-party reference images with approved original photos before launch. Confirm anonymous PDF access and current office contact information, policies and plot availability with church staff.

## Facebook updates

The homepage embeds Weller's public Facebook Page timeline using Meta's Page Plugin iframe (no Graph API key, access token or SDK). The feed is lazy loaded, sized to its container and capped at 500 px wide, and the direct Page and Events links remain available even if browser privacy settings or Facebook restrictions prevent the embed from displaying. Facebook receives a browser request when the embed loads; review third-party content/privacy requirements before launch. The embed depends on Meta's service and does not store posts in the repository. Verify on desktop/mobile and while signed out of Facebook.

## Newsletter archive

Set GOOGLE_DRIVE_NEWSLETTERS_FOLDER_ID in .env to the approved public newsletter folder. Run npm run sync:newsletters -- --dry-run to preview filenames and inferred issue dates, then npm run sync:newsletters and restart/rebuild Astro. Uses the existing Drive API key and writes only a metadata index to ignored .cache/weller-newsletters/index.json; no PDFs are copied to the site. Links open the PDF in Google Drive. Use YYYY-MM-Newsletter.pdf for future issues; older Month-YYYY-Newsletter names also work. Undated files are listed separately; upload times are not treated as issue dates. Multiple files for the same month remain visible with their original names until reviewed and deduplicated. Only approved public PDFs belong in the folder. Verify signed-out access. Run python3 -m unittest discover -s scripts -p test_sync_newsletters.py to test date parsing and pagination. Include sync:newsletters in the future scheduled build workflow. Sermon archives remain separate and unpublished.

## Contact and visiting

The Contact page uses the office details in the October 2026 church newsletter (confirm with staff before launch), links to phone and email, includes a lazy-loaded Google Maps iframe and external directions link, and shares regular Sunday worship times. Prayer requests use a pre-addressed email link or phone contact, not a stored web form. No new secrets, dependency, mail service or Maps API key are required. Verify the map on the local and hosted site; Google receives a third-party request when the map loads. The Resources prayer link points to the dedicated section and the homepage visit section links to Contact.

## Pre-launch polish

The shared footer now uses the approved logo, address, Sunday worship times, internal navigation, contact links and Facebook/YouTube links. The calendar's unavailable-state links point to Contact and Facebook rather than the old WordPress homepage. Existing history citations to the old site remain intentionally; preserve the original source material and update those links or configure redirects before retiring WordPress. The staging site retains its noindex,nofollow meta directive; it is not access control. Remove it only when the production launch is approved. Review the giving destination, content permissions, current contact details, signed-out PDF/map/social access, mobile layouts and production build before deployment.

## SEO and social sharing

All 11 main HTML routes have unique descriptions, Open Graph and X card metadata. Canonical URLs use https://wellerchurch.com/ once indexing is explicitly enabled. Production builds also generate a sitemap.xml of the 11 routes, robots.txt referencing the sitemap, and Church JSON-LD on the homepage. Local development always uses noindex,nofollow. Staging builds default to noindex,nofollow, no canonical URL or structured data, an empty sitemap, and no sitemap declaration in robots.txt. Crawlers must be able to read noindex; this is not access control. Use password protection for private staging. Only after approval, set PUBLIC_SITE_INDEXABLE=true for the production build (not staging). Confirm the production domain, validate rendered metadata, remove any hosting-level noindex, submit the sitemap to Google Search Console, and configure redirects from old WordPress URLs. Do not assume ranking or indexing is guaranteed.

Choose a church-approved landscape photo and run python3 scripts/prepare_social_image.py ~/Downloads/church-photo.jpg (add --fit contain to avoid cropping). The script uses existing Pillow, produces public/images/approved/social-share.jpg (1200x630 JPEG, metadata removed), and is independent of photo sync. Keep this generated asset in the staging/deployment media workflow; it is ignored by Git, as are other approved images. If absent, an approved PNG logo is used if available; otherwise image tags are omitted. Verify the image visually, then check Facebook Sharing Debugger after the new site is publicly reachable. No third-party analytics or new dependencies added.

Run node --test tests/seo.test.mjs and npm run build. Inspect dist/index.html, dist/robots.txt and dist/sitemap.xml. Keep the indexing flag false until approved launch.

## Homepage announcement

Create a dedicated Google Doc named Website Announcement (or UTF-8 announcement.txt) in the approved website Drive folders. Leave the document body empty when no announcement is needed; the file title is not published. Share with anyone with the link as Viewer, and give Editor access only to authorized staff. Add the file ID (not folder ID) to GOOGLE_DRIVE_ANNOUNCEMENT_FILE_ID in .env. Keep this ID stable; edit the original file rather than replacing it. Use the existing Drive API key. Google Doc export with the existing key must be tested; a plain-text file is the fallback if export is restricted.

Run npm run sync:announcement -- --dry-run, then npm run sync:announcement. Rebuild or restart Astro. Nonblank text appears above the homepage hero; empty or whitespace-only text hides it entirely. Text is escaped, line breaks are preserved, and the message is limited to 2000 characters. The ignored cache is .cache/weller-announcement/message.json. Failed synchronization returns a nonzero exit and retains the previous cache: stop deployment on failure and notify the webmaster rather than assume the announcement was cleared. No credentials or announcement content are committed.

Emergency publication is NOT instant: the production site is static. Before relying on this for weather closures, configure a frequent announcement sync/rebuild/deploy (target one minute, plus processing time; other content every five minutes), a manual immediate publish workflow, failure alerts, and check hosting/CDN caching. Verify a live test message and its removal. Include the exact service date in closure announcements, clear the document when the announcement ends, and also use established church notification channels such as Facebook. Keep private information out of the announcement file.

## Build validation

Run npm run build:checked to build and validate staging in one command, or npm run validate to inspect existing dist output. The dependency-free Python validator checks expected HTML routes, titles/descriptions, main headings, duplicate IDs, basic image/iframe accessibility, internal href/src references, anchor and ARIA targets, social image paths, calendar downloads and basic calendar envelopes, robots and sitemap. It does not fetch external URLs, inspect browser-rendered JS/CSS or guarantee accessibility. The known original WordPress history URL is a warning in staging and an error in production until preserved/replaced with a working local destination. Review warnings before deployment. Run python3 -m unittest discover -s scripts -p test_validate_site.py for fixture tests.

At approved launch, build with PUBLIC_SITE_INDEXABLE=true and run npm run validate -- --production; never use the staging checked-build command for production. Validation must exit zero before deployment; leave the last working site untouched on errors. A successful offline check is not a replacement for mobile, accessibility, external link and live hosting testing.

## GitHub Actions staging deployment

The workflow `.github/workflows/staging.yml` builds on GitHub-hosted Linux, not DreamHost. Only `quiksillvr/weller-umc` may run the deployment job, and the repository variable `STAGING_SYNC_ENABLED` must be `true`. It runs on pushes to feature/initial-astro or main and supports manual dispatch and a five-minute cron schedule once the workflow is on main. GitHub schedules can run late and public repository schedules may be disabled after 60 days without repository activity. Do not rely on this alone for emergency notices.

Create a GitHub environment named staging in Settings > Environments. Limit deployment branches to feature/initial-astro and main. The dedicated staging SSH user must have an authorized deployment key, independent of your personal key. On your laptop, create it with `ssh-keygen -t ed25519 -f ~/.ssh/weller-staging-actions -C weller-staging-actions -N ''`, then install only the public key with `ssh-copy-id -i ~/.ssh/weller-staging-actions.pub dh_syjg4k@iad1-shared-b7-45.dreamhost.com`. Test with `ssh -i ~/.ssh/weller-staging-actions -o IdentitiesOnly=yes -o BatchMode=yes dh_syjg4k@iad1-shared-b7-45.dreamhost.com true`. Verify DreamHost's host fingerprint through a trusted source before using its known_hosts entry. Never paste private keys or API keys into chat, commits, or logs.

Install/authenticate GitHub CLI (gh auth login). From the project root in your venv, run `python3 scripts/configure_staging_actions.py`. This reads the existing local .env, puts API keys and the dedicated SSH key/known_hosts in staging environment secrets, and copies the configured public content IDs into staging environment variables. The optional History/Cemetery variables are not enabled by default; only enable them after photo rights review using --include-historical-photos. Existing optional variables are not cleared automatically. Review them in GitHub. Do not enable the workflow until the existing staging site has its approved branding and social-share.jpg. Only approved public photos, announcements, newsletters and calendar data belong in these sources.

Stop any laptop demo sync loop before the first Actions run. After setting up the environment, run `gh variable set STAGING_SYNC_ENABLED --repo quiksillvr/weller-umc --body true` then on feature/initial-astro run `git commit --allow-empty -m "Test staging deployment"` and `git push`. Inspect Actions logs and verify the staging homepage, event list, image upload and announcement removal. Do not merge the draft PR just to enable a schedule without review. Once the workflow is on main, the schedule becomes eligible to run; until then use branch pushes for testing. To stop automation, set the repository variable to false and cancel any in-progress job.

The job restores existing optimized approved media from the staging document root, syncs Drive and Calendar, runs tests, builds and validates, then mirrors only dist/ into the dedicated staging directory with delayed updates/deletions and root hidden files excluded. This removes obsolete generated files from the staging website; it never targets the live domain or WordPress. The staging site's current public HTTPS access is required for the final smoke test. No private content cache or build artifact is uploaded to GitHub. Each run currently rebuilds; rsync checks file contents and transfers changes only. Deployment is not a fully atomic release switch; network failures during transfer may require a retry. A one-minute announcement service, robust atomic releases and alerting are separate future work. Review GitHub usage and Google API quotas before enabling continuous schedules.

See PROJECT_STATUS.md for decisions and remaining work.
