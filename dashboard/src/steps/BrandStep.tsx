import { slugify } from "../lib/id";
import { ColorField, Group, NumberField, Row, TextAreaField, TextField } from "../ui/fields";
import { ImagePicker } from "../ui/ImagePicker";
import type { StepProps } from "./types";

export function BrandStep({ clinic, update, errors }: StepProps) {
  const brand = clinic.brand;
  return (
    <>
      <Group title="Identity" hint="This appears in the header, footer and browser tab.">
        <TextField
          label="Clinic or network name"
          required
          value={brand.name}
          error={errors["brand.name"]}
          placeholder="Meridian Care Network"
          maxLength={80}
          onChange={(v) =>
            update((d) => {
              const previous = slugify(d.brand.name);
              d.brand.name = v;
              if (!d.slug || d.slug === previous) d.slug = slugify(v);
            })
          }
        />
        <TextField label="Site address" required value={clinic.slug} error={errors.slug} hint="Used for the site folder and subdomain, for example meridian-care" onChange={(v) => update((d) => void (d.slug = slugify(v)))} />
        <TextField label="Tagline" required value={brand.tagline} error={errors["brand.tagline"]} placeholder="Trusted care, close to home" maxLength={120} onChange={(v) => update((d) => void (d.brand.tagline = v))} />
        <TextAreaField label="About" required value={brand.about} error={errors["brand.about"]} rows={5} maxLength={1200} hint="Two or three sentences about who you are." onChange={(v) => update((d) => void (d.brand.about = v))} />
        <NumberField label="Founded in" value={brand.foundedYear} placeholder="1998" min={1800} max={2100} onChange={(v) => update((d) => void (d.brand.foundedYear = v))} />
      </Group>
      <Group title="Logo and colour" hint="A transparent PNG or an SVG looks best.">
        <Row>
          <ImagePicker label="Logo" kind="logo" value={brand.logo} onChange={(v) => update((d) => void (d.brand.logo = v))} />
          <ImagePicker label="Favicon" kind="icon" hint="Optional. Small square icon for the browser tab." value={brand.favicon} onChange={(v) => update((d) => void (d.brand.favicon = v))} />
        </Row>
        <ColorField label="Brand colour" required value={brand.colors?.primary} error={errors["brand.colors.primary"]} onChange={(v) => update((d) => void (d.brand.colors = { ...d.brand.colors, primary: v }))} />
      </Group>
    </>
  );
}
