# Component reference

The page is rendered from `site.config.js` (`window.SITE_CONFIG`). Sections render in array order. Each section is `{ type, id?, nav?, props }`.

- `id`: anchor id for the section (letters, digits, hyphens).
- `nav`: if set, the section appears in the navbar and footer with this label.
- Images are always `{ src, alt }` (gallery items also have `caption`). A broken image falls back to a grey placeholder.

## Config root

| Key | Notes |
| --- | --- |
| `meta.title`, `meta.description` | Page title and description |
| `theme.accent`, `theme.accentSoft` | Default brand colours |
| `sections` | Ordered list of components |

## Components

| type | props |
| --- | --- |
| `topbar` | `left`, `emergencyLabel`, `emergencyNumber` |
| `navbar` | `brand`, `cta {label, target}`. Links come from sections with `nav` |
| `hero` | `eyebrow`, `title`, `text`, `primary {label, target}`, `secondary {label, target}`, `image` |
| `stats` | `items [{value, label}]` |
| `services` | `eyebrow`, `title`, `text?`, `items [{icon, title, text}]`. Icons: heart, bone, baby, flask, brain, pulse, phone, cal |
| `hospitalCards` | `eyebrow`, `title`. Cards are built automatically from every `hospital` section. Pass `items` to override |
| `hospital` | See below. One per hospital or clinic |
| `booking` | `eyebrow`, `title`, `text`, `email`, `phone`, `submitLabel`, `successMessage`, `errorMessage`. Hospital dropdown is built from `hospital` sections |
| `footer` | `about`, `note`. Links are built automatically |

## hospital props

`name`, `kind`, `tagline`, `accent`, `accentSoft`, `banner` (image), `actions {bookLabel, callLabel, callNumber}`, `facts [{label, value}]`, `about {eyebrow, title, text}`, `hours {title, items [{label, value}]}`, `departments {title, items []}`, `facilities {title, items []}`, `gallery {eyebrow, title, items [{src, alt, caption}]}`, `team {eyebrow, title, items [{name, role, detail, photo?}]}`, `contact {title, address, phone, email, mapNote}`.

## Making it dynamic

1. Your dashboard stores one config object per clinic or stakeholder.
2. To publish a site, write that object to `site.config.js` as `window.SITE_CONFIG = {...};` and upload it with the other files.
3. To add a hospital, add another `hospital` section. Its card, footer link and booking option appear automatically.
4. To hide a block, remove that section. To reorder, change the array order.
5. To swap an image, change its `src` to an uploaded file path or URL.
