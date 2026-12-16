# Dashboard

The admin panel for the hub: a Vite, React and TypeScript app with a stepper form (brand, contact, hospitals, timings, departments, photos, doctors, services, review).

- Edits one clinic at a time and autosaves the draft in the browser.
- Uploads and edits images, which are stored in the JSON as data URLs.
- Shows a live preview of the generated site.
- Validates against `schema/clinic.schema.json` on the review step and exports `clinic.json`.

Put the exported file in `clients/<slug>/clinic.json` and run `node scripts/build-site.mjs <slug>` from the repo root to generate the site.

## Commands

```bash
npm run dashboard
npm run build -w dashboard
npm run gen:types -w dashboard
```

Listing, archiving and publishing clients is not built yet.

## Backend mode

Set `VITE_API_URL` to the backend address at build time to show a client list (admin token entered at sign in and kept for the browser session), autosave drafts to the API and publish from the editor. When it is unset the dashboard keeps the local browser draft mode.
