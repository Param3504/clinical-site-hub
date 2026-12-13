# Clinical Site Hub

A platform for creating and managing static websites for many clients: hospital networks, clinics and other healthcare stakeholders. A client fills in a step-by-step form (text, timings, doctors, logo and photos) and the site is generated from one JSON document.

## How it fits together

```
dashboard (stepper form)  ->  clinic.json  ->  core/to-site-config  ->  site-template  ->  dist/<client>/
```

| Folder | Purpose |
| --- | --- |
| `schema/` | `clinic.schema.json`, the full description of one client: brand, contact, hospitals, timings, departments, doctors, photos, SEO and more. |
| `core/` | Shared logic: validation, timings formatting, `toSiteConfig` (clinic JSON to site sections) and image extraction. |
| `site-template/` | The single-page site and its components. Open `index.html` to preview the sample config. |
| `clients/<slug>/` | One folder per client with `clinic.json` and an optional `images/` folder. |
| `scripts/` | `build-site.mjs` validates a clinic and generates a static site into `dist/<slug>/`. |
| `dashboard/` | The admin dashboard with the stepper form, live preview, photo uploads and JSON export. |
| `backend/` | A standalone FastAPI draft for storing clinics. It is not connected to the dashboard yet. |
| `docs/` | Component reference and schema coverage. |
| `tests/` | Tests for the core logic and the dashboard helper functions. |

## Generate a client site

```bash
npm install
node scripts/build-site.mjs demo-meridian
node scripts/build-site.mjs --all
npm test
```

Run the dashboard with `npm run dashboard` and build it with `npm run build -w dashboard`.

Output goes to `dist/<slug>/`. Open `dist/<slug>/index.html` or upload that folder to any static host. Images embedded in `clinic.json` as data URLs are written out as real files in `dist/<slug>/images/uploads/`.

## Add a client

1. Create `clients/<new-slug>/clinic.json` (copy `clients/demo-meridian/clinic.json`, or export one from the dashboard).
2. Run `node scripts/build-site.mjs <new-slug>`. Invalid files are rejected with the exact field that is wrong.

Every hospital added to the JSON gets its own section, card, footer link and booking option automatically. Stats are derived from the hospitals unless set explicitly.

## Roadmap

Built in increments. See [docs/schema-coverage.md](docs/schema-coverage.md) for which schema fields the form and the site already support.

- [x] Clinic schema, transformer and generator
- [x] Dashboard stepper with live preview and photo uploads
- [ ] Per-client storage and a client list
- [ ] Site publishing and custom domains
- [ ] Testimonials, FAQs, health packages, insurance and accreditation sections

All names, numbers and doctors in the sample client are made up.
