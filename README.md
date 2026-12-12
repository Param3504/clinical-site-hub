# Clinical Site Hub

A platform for creating and managing static websites for many clients: hospital networks, clinics and other healthcare stakeholders. Each client gets its own site, generated from one shared template and one config file.

## Repository layout

| Folder | Purpose |
| --- | --- |
| `site-template/` | The single-page site: components, styles and placeholder images. Open `index.html` to preview. |
| `clients/<slug>/` | One folder per client with `config.json` (all text, images, colours, sections) and an optional `images/` folder. |
| `scripts/` | `build-site.mjs` generates a ready-to-host static site per client into `dist/<slug>/`. |
| `dashboard/` | The admin dashboard for managing clients and editing their configs (planned). |
| `docs/` | Component reference and notes. |

## Generate a client site

```bash
node scripts/build-site.mjs demo-meridian
node scripts/build-site.mjs --all
```

Output goes to `dist/<slug>/`. Open `dist/<slug>/index.html` or upload that folder to any static host. Node 18 or newer is required, with no other dependencies.

## Add a client

1. Copy `clients/demo-meridian` to `clients/<new-slug>`.
2. Edit `config.json`: brand, sections, hospitals, doctors, images.
3. Put the client's own photos in `clients/<new-slug>/images/` and point the `src` values at them.
4. Run the build script for that slug.

Every hospital section adds its own card, navigation link, footer link and booking option automatically. See [docs/components.md](docs/components.md) for all components and props.

## Roadmap

- Dashboard to create clients, edit configs through forms and preview sites live.
- Image uploads per client.
- One-click publish of each generated site.
- Validation of configs against a schema.

All names, numbers and doctors in the sample client are made up.
