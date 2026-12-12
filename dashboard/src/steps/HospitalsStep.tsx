import type { Draft } from "immer";
import { HospitalSwitcher } from "../components/HospitalSwitcher";
import { slugify, uniqueSlug } from "../lib/id";
import { ColorField, Group, NumberField, Row, TextAreaField, TextField, CheckField } from "../ui/fields";
import { KINDS, emptyHospital } from "../model/defaults";
import type { Hospital } from "../model/clinic";
import type { StepProps } from "./types";

export function HospitalsStep({ clinic, update, errors, hospitalIndex, setHospitalIndex }: StepProps) {
  const i = hospitalIndex;
  const h = clinic.hospitals[i];
  const e = (key: string) => errors[`hospital.${i}.${key}`];
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));

  function add() {
    update((d) => void d.hospitals.push(emptyHospital(d.hospitals.length)));
    setHospitalIndex(clinic.hospitals.length);
  }

  function remove() {
    if (!window.confirm(`Remove ${h.name.trim() || `Hospital ${i + 1}`}? Its photos, timings and doctors will be deleted.`)) return;
    update((d) => void d.hospitals.splice(i, 1));
    setHospitalIndex(Math.max(0, i - 1));
  }

  function rename(value: string) {
    update((d) => {
      const target = d.hospitals[i];
      target.name = value;
      const taken = d.hospitals.filter((_, k) => k !== i).map((x) => x.id);
      target.id = uniqueSlug(slugify(value) || `hospital-${i + 1}`, taken);
    });
  }

  return (
    <>
      <HospitalSwitcher clinic={clinic} index={i} onSelect={setHospitalIndex} onAdd={add} onRemove={remove} />
      <datalist id="hospital-kinds">
        {KINDS.map((k) => (
          <option key={k} value={k} />
        ))}
      </datalist>
      <Group title="Basics">
        <Row>
          <TextField label="Hospital name" required value={h.name} error={e("name")} placeholder="City General Hospital" maxLength={80} onChange={rename} />
          <TextField label="Type" required value={h.kind} error={e("kind")} list="hospital-kinds" placeholder="Multi-speciality hospital" maxLength={60} onChange={(v) => set((x) => void (x.kind = v))} />
        </Row>
        <TextField label="Tagline" required value={h.tagline} error={e("tagline")} placeholder="Complete care in the heart of the city" maxLength={140} onChange={(v) => set((x) => void (x.tagline = v))} />
        <TextAreaField label="About this hospital" required value={h.about} error={e("about")} rows={4} maxLength={1200} onChange={(v) => set((x) => void (x.about = v))} />
        <Row>
          <NumberField label="Established in" value={h.establishedYear} error={e("establishedYear")} placeholder="1998" min={1800} max={2100} onChange={(v) => set((x) => void (x.establishedYear = v))} />
          <NumberField label="Number of beds" value={h.beds} error={e("beds")} placeholder="300" min={0} onChange={(v) => set((x) => void (x.beds = v))} />
        </Row>
        <ColorField label="Accent colour" value={h.accent} hint="Tints this hospital's section on the site." onChange={(v) => set((x) => void (x.accent = v))} />
      </Group>
      <Group title="Address">
        <TextField label="Address line" required value={h.address.line1} error={e("address.line1")} placeholder="12 Residency Road" onChange={(v) => set((x) => void (x.address.line1 = v))} />
        <Row>
          <TextField label="Area or line 2" value={h.address.line2} onChange={(v) => set((x) => void (x.address.line2 = v))} />
          <TextField label="Landmark" value={h.address.landmark} onChange={(v) => set((x) => void (x.address.landmark = v))} />
        </Row>
        <Row>
          <TextField label="City" required value={h.address.city} error={e("address.city")} placeholder="Bengaluru" onChange={(v) => set((x) => void (x.address.city = v))} />
          <TextField label="State" value={h.address.state} placeholder="Karnataka" onChange={(v) => set((x) => void (x.address.state = v))} />
          <TextField label="Pincode" value={h.address.pincode} error={e("address.pincode")} placeholder="560025" onChange={(v) => set((x) => void (x.address.pincode = v))} />
        </Row>
        <TextField label="Google Maps link" value={h.address.mapUrl} error={e("address.mapUrl")} placeholder="https://maps.google.com/..." hint="Optional. Adds an Open in Maps button." onChange={(v) => set((x) => void (x.address.mapUrl = v || undefined))} />
      </Group>
      <Group title="Contact and emergency">
        <Row>
          <TextField label="Phone" required value={h.contact.phone} error={e("contact.phone")} placeholder="+91 80 4000 1111" type="tel" onChange={(v) => set((x) => void (x.contact.phone = v))} />
          <TextField label="Email" value={h.contact.email} error={e("contact.email")} placeholder="city@yourclinic.com" type="email" onChange={(v) => set((x) => void (x.contact.email = v))} />
        </Row>
        <CheckField label="Emergency care available 24 hours" checked={!!h.emergency?.available} onChange={(v) => set((x) => void (x.emergency = { ...x.emergency, available: v }))} />
        <TextField label="Emergency number" value={h.emergency?.number} error={e("emergency.number")} placeholder="Leave empty to use the network number" type="tel" onChange={(v) => set((x) => void (x.emergency = { ...x.emergency, number: v || undefined }))} />
      </Group>
    </>
  );
}
