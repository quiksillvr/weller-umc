# Project status

## 2026-12-27 — Phase 1: scaffold and design direction

- Agreed: Astro static frontend, royal purple/gold/cream palette, inviting photo-led home page and Life at Weller section.
- Repository is public by owner's choice. Never store secrets or private church media here.
- Initial scaffold includes responsive homepage prototype, accessible navigation, design tokens and local run instructions.
- Palette revised at owner's request: royal purple #59328a, gold #d5aa59, cream #f8f5ec, and soft lavender #e7ddf2. Initial local layout and palette approved by owner.
- Plain CSS for the first prototype to minimize dependencies; Tailwind can be added if useful.
- Current WordPress site remains live; no deployment or migration yet.

## 2026-12-28 — Phase 2: media preparation

- Verified access to the church logo and separate website photo folders. The approved folders were empty when inspected.
- Added reusable logo and photo components with local-media fallbacks; the original media stays outside the public repository.
- No Drive IDs or credentials committed. The approved photo folder will be configured through private deployment settings when synchronization is implemented.
- Still need local build verification, approved photo selections, image-specific alt text and automated sync.

## Branding update

- Website owner approved the local preview of the Faithful Refresh logo (concept 1); formal church leadership approval remains pending.
- Header prefers the horizontal SVG wordmark; footer prefers the full SVG logo; PNG and original emblem fallbacks retained. Browser favicon and optional Apple touch icon wired up.
- Brand files supplied locally under public/images/approved/; no image binaries added to Git. Local build and responsive visual checks pending.

## Homepage slideshow

- Added a reusable hero slideshow that discovers approved local images, supports manual navigation and optional seven-second rotation, and preserves the single-image/empty-folder fallback.
- Automatic playback is opt-in; navigation, focus, pointer entry, page visibility and reduced-motion changes stop playback. Controls require JavaScript, but the first photo is visible without it.
- Header location alignment confirmed by owner. Slideshow pending local testing with real photographs; Drive synchronization remains separate work.

## Homepage photo import

- Downloaded and prepared 27 owner-selected images from the approved Homepage Drive folder; converted to optimized WebP, preserved numeric order, removed metadata and added descriptive filenames. The GIF was converted to a still image.
- Removed the 12-image cap and adjusted slideshow sizing to contain entire photos rather than crop them. Photo package supplied separately, outside Git; local extraction and visual/build testing pending.
- Direct automated Drive synchronization remains planned.

## Google Drive sync (2026-12-29)

- Added Python/Pillow read-only sync for the approved link-shared Homepage folder with API-key authentication, dry run, pagination, numeric sorting, image optimization and metadata removal.
- Successful sync mirrors changes, caches unchanged optimized copies via a manifest, retains a backup of the original manual import, and leaves the last good collection intact on failures.
- Hero reads manifest alt text and respects an intentionally cleared slideshow. No photos, folder IDs or keys committed.
- Owner verified API configuration, dry run, initial download of 27 images, removal and re-addition, cache reuse, recovery from HTTP 403 and slideshow appearance. Lockfile pushed successfully. Production build status not independently verified.
- 2026-12-30: Added automatic local .env loading via python-dotenv, preserving host environment precedence. Owner verified automatic .env loading with the previously exported variables unset. Future hosting schedule and deploy secrets remain planned.

## Life at Weller photos (2026-12-30)

- Worship folder now contains 23 supported images and one MP4; the video is intentionally not included in image synchronization.
- Generalized the existing sync for optional Worship, Fellowship and Outreach collections. Each has its own manifest and optimized assets; the first naturally sorted image populates its homepage card. Existing homepage sync and manual card fallbacks are retained.
- Owner verified Worship sync (23 images) and homepage card rendering. Fellowship and Outreach still pending. Dedicated gallery pages and video integration remain planned.

- Added miniature card slideshows using the first three images in natural filename order, with staggered autoplay, pause/next controls and reduced-motion support. Owner visually verified the miniature slideshows.

- Fellowship folder contains 44 approved photographs, including two HEIF MIME types and five JPEG MIME types with HEIC filename extensions. Added pillow-heif decoding and HEIC/HEIF MIME support while retaining the existing cache and WebP optimization. Local dependency installation and Fellowship sync/render test pending.

## Calendar and migration (2026-12-30)

- Homepage, Worship, Fellowship and Outreach photographs visually approved by owner (104 photos selected across collections; subject to ongoing edits).
- Owner approved initial navigation and migration scope: omit weekly bulletins and dedicated leadership page; include History under About Us and a separate Cemetery page. Resources will cover newsletters, prayer requests and helpful links. Worship will include online worship and sermon-by-phone.
- Existing site uses Simple Calendar. Added separate read-only Calendar sync, local cached public events, six-event homepage list and /events/ list. Owner configured the public calendar and separate API key and visually confirmed the homepage's six live events. Added per-event Google Calendar links and static iCalendar downloads for both event lists; Owner confirmed the event export works and requested replacing the expanding disclosure with compact Google and Apple-style calendar icons. Both pages now use direct links with accessible labels and 44px targets. Updated layout/build verification pending. No deployment or scheduled refresh yet.

- Added shared site header and footer in BaseLayout, active navigation links, accessible responsive menu, About Us dropdown (About Weller and Our History), and draft routes for all agreed sections. Give Online is a placeholder until the existing provider is confirmed. Existing homepage and calendar content retained. Local build and visual testing pending.

## Worship page and galleries

- Added Worship page with regular 8:30 AM traditional and 10:30 AM contemporary services, address, calendar link, public YouTube/Facebook links and click-to-call sermon number. Sources: existing homepage and Baltimore-Washington Conference online worship directory; verify current social destinations before launch.
- Added reusable manifest-driven PhotoGallery with lazy-loaded thumbnails, native modal dialog, contained full-image viewing, keyboard arrows/Escape, swipe navigation and focus restoration. Existing approved media stays local, no new dependencies. Homepage Life at Weller titles link to their respective pages. Local build, mobile and social link testing pending.

- Owner visually approved Worship. Added Fellowship page with activity examples from existing public church information and reusable manifest-driven gallery for the 44-photo Fellowship collection. Links to Facebook Events (WellerUMC page handle from church publications; exact Events tab needs manual verification) and synchronized church calendar instead of a Facebook feed, as requested. No new API or credentials. Local build and visual test pending.

- Owner visually approved Fellowship. Added Outreach page with Thurmont Food Bank, Care Team, Mission Central and Operation Christmas Child, based on the existing site’s mission and ministry navigation and accessible Food Bank, Mission Central and Thurmont Ministerium pages. Care Team and Operation Christmas Child details should be confirmed with church staff; no schedules or individual contacts assumed. Includes existing contact route, Facebook Events, church calendar and all approved Outreach photos through PhotoGallery. Contact page remains a draft. Local visual/build test pending.

- Owner visually approved Outreach. Added About Weller and Our History pages; responsive alternating timeline with mobile single-column layout, founding trustees, 1977 presidential visit highlight, source links, 2030 bicentennial invitation and optional History photo sync/gallery. Sources: Weller's old website, George Wireman chapter 10, Thurmont Historical Society, Nancy Rice's Catoctin Banner article and official UMC denominational history. Use 1946 for the national EUB merger, not 1947 as listed on the old website. The first burial's identity is disputed between the church account and Wireman; omitted until records confirm. No external photographs copied. Timeline-to-photo mapping deferred until dates and permissions are known. History folder ID and local build/visual verification pending.

- Owner approved History PDF link. Added Cemetery page covering Weller family heritage, Civil War veterans and Heffner memorial, Find a Grave listing, visitor directions, independent Blue Ridge Cemetery, historical 1942 map PDF link and contact information. The church's existing history identifies the elder Jacob Weller as first burial; the historical society confirms the younger Jacob rests beside his father. Attributed the first-burial account rather than asserting it without qualification. Added optional Cemetery image collection and gallery eyebrow. Folder contains nine images and one PDF; photo contents, publication rights and anonymous PDF access not verified. Some filenames suggest third-party cemetery photographs; replace or secure permission before publication. Existing contact number from church information should be confirmed; no pricing, hours or plot availability invented. Local build/visual testing pending.

- Added a homepage Facebook updates section below Upcoming Events with Meta's public Page Plugin timeline iframe, responsive width, lazy loading and always-visible direct Facebook Page and Events links. No tokens, API keys or new dependencies. Facebook receives third-party requests when loaded. Verify public timeline renders locally and on hosted site, logged out and on mobile; Meta restrictions or privacy blockers may prevent the feed. No live deployment.

- Owner confirmed Facebook feed works. Added Resources page with Tidings of Weller newsletter archive, newest dated edition, collapsible year groups, undated group, faith resources and links to Worship, Events, Outreach and Contact. Newsletter Drive folder contains 70 PDFs, including duplicate-month variants and four filenames missing a year. No Drive files renamed or deleted; older month-year names parse automatically. Use existing API key with new sync:newsletters metadata cache; links depend on public Drive access. No PDF contents copied, reviewed for publication or added to GitHub. Sermon PDFs remain separate. Local tests, filename cleanup, signed-out PDF access and content review pending.

- Owner visually approved Resources. Added Contact page with address, office phone and emails, office hours from October 2026 Tidings of Weller (Tue/Thu 8–4:30; Wed 8–11:30), Sunday worship times, lazy-loaded Google Maps iframe and directions fallback, prayer request email/phone and social/newsletter links. No web form or stored prayer details. Homepage visit CTA now links to Contact; Resources prayer card links to prayer section. Confirm office details, map display, visitor links and privacy requirements before launch. Local build and visual testing pending. Give Online remains the final main page.

- Owner visually approved Contact. Implemented final Give Online page with existing Tithe.ly destination linked by https://wellerchurch.com/give/ (general giving portal https://tithe.ly/give_new/www/), instructions to verify the church name and location before payment, Sunday offering envelopes and church-office contact for mailed gifts. No payment form, account credentials, transactions, new provider or external scripts. Before launch, confirm the church-specific Tithe.ly giving URL with the treasurer and verify the organization displayed at the destination; mailing instructions also need confirmation. Local visual/build testing pending. All main pages implemented; next phase is polish, QA and staging.

- Owner visually approved Give Online; all main pages now visually reviewed where reported. Replaced prototype footer with responsive four-column shared footer, approved logo, Sunday worship and address, directions, internal quick links, contact links and Facebook/YouTube. Removed obsolete WordPress homepage fallback from calendar; missing photographs now show neutral Life at Weller text. Added keyboard focus outline for newsletter archive summaries. Retained original historical citations intentionally (archive and update before WordPress retirement); kept noindex,nofollow staging protection unchanged. No new dependencies or API keys, no live deployment. Footer local visual/build check pending.

- Owner visually approved footer. Added page-specific SEO metadata for 11 HTML routes, Open Graph/X metadata, opt-in canonical URLs, production Church structured data, static sitemap and robots endpoints, and optional 1200x630 social-photo preparation script using existing Pillow. Production domain assumed to remain https://wellerchurch.com/. Staging and dev remain noindex by default; production opt-in requires PUBLIC_SITE_INDEXABLE=true at build and dev cannot enable it. No launch, Search Console submission, indexing or hosting changes performed. Choose approved social photo and carry it into deployment; test generated HTML, image rendering and sitemap locally; after launch verify social previews and legacy redirects. Added Node tests; full local build/test pending.

- Owner confirmed all seven Node tests passed and successful static build of 11 pages with 30 calendar downloads; generated social-share.jpg from approved homepage photo and verified appearance. Added optional homepage announcement above hero with dedicated Drive file ID, Google Doc/plain-text input, trimmed blank hides banner, escaped text, atomic ignored cache, dry run, failure retention and tests. No Drive file created or public sharing changed. Local Drive export and build tests pending; configure announcement sync and fast/manual deployment plus failure alerts and caching checks before relying on this for emergencies. No live changes.

- Owner confirmed announcement works locally and approved target sync intervals: announcement every minute and other Drive/Calendar content every five minutes; scheduled deployment, change detection, locking and alerts still pending hosting setup. Added offline Python dist validator, npm run validate, npm run build:checked and fixture tests. Checks 11 expected pages, HTML internal links/assets/anchors, ARIA references, image alt presence, iframe title, metadata, calendar files, robots and sitemap; external links not fetched. Known legacy history references warn on staging and block production until migrated. No live deployment. Local fixture and generated-site validation pending.

- Owner created dedicated DreamHost staging site and confirmed HTTPS/SSH and staging validation (11 pages, 635 references, zero errors, two expected legacy warnings), then manually deployed and removed reviewer authentication. Added guarded GitHub Actions staging workflow, trusted action commit pins, environment setup utility, SSH host pinning, test/sync/build/validation, staged-file-only rsync mirror, and public noindex smoke test. The workflow targets staging exclusively and is off until STAGING_SYNC_ENABLED is true. No secrets installed or deployment run by assistant. Default branch main must contain workflow before scheduled/manual dispatch; first test via development branch push. GitHub five-minute schedules are best effort; one-minute emergency sync not implemented. Existing media restored from staging, History/Cemetery sync opt-in after approval, no public cache uploads. Setup, first run, failure handling and schedule activation pending.

## Next steps

- [ ] Install dependencies locally, commit lockfile, run build and view homepage on desktop/mobile.
- [ ] Obtain approved church logo and photo samples; identify a dedicated approved Google Drive folder.
- [ ] Confirm site content, service times, navigation and church leadership design feedback.
- [ ] Add events, worship, ministries, galleries, contact and accessibility checks.
- [ ] Evaluate WordPress content editing versus simpler CMS; integrate Google Drive/Calendar and videos.
- [ ] Configure secret handling, test staging, verify redirects and launch only after approval.

No API credentials, actual photographs, production deployment, or live WordPress changes in this phase.
