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

Extract the branding kit directly into this folder (not into a nested folder). SVG logos are preferred when available; PNG files and the existing logo are fallbacks. The site renders placeholders if files are absent. Use only church-approved photos, strip metadata before publishing, and review image-specific alt text and cropping. The homepage slideshow discovers all supported images directly inside `public/images/approved/homepage/` at render/build time, ordered by filename. Use descriptive names (e.g. `01-congregation-in-sanctuary.jpg`) because the prototype uses them as alt text; review them for accuracy. One image displays without controls; two or more enable previous, next and optional automatic playback. Restart the dev server after adding photos if necessary. For the initial 27-photo collection, extract the prepared homepage ZIP into `public/images/approved/`. The image files remain gitignored. Google Drive synchronization and production hosting are not yet implemented.

See PROJECT_STATUS.md for decisions and remaining work.
