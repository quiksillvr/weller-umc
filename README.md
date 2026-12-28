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

See PROJECT_STATUS.md for decisions and remaining work.
