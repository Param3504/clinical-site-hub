# Dashboard

The admin panel for the hub. Planned scope:

- List, create and archive clients.
- Edit each client's `config.json` through forms, one form per component (hero, services, hospitals, doctors, hours, gallery).
- Upload and manage images per client.
- Live preview of the generated site.
- Build and publish a client's site.

The dashboard reads and writes the same `clients/<slug>/config.json` files that `scripts/build-site.mjs` uses, so the generator and the dashboard share one source of truth.
