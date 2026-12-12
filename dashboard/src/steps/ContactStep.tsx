import { Group, Row, TextField } from "../ui/fields";
import type { StepProps } from "./types";

export function ContactStep({ clinic, update, errors }: StepProps) {
  const c = clinic.contact;
  return (
    <Group title="Network contact" hint="Shown in the top bar, the booking section and the footer.">
      <Row>
        <TextField label="Emergency number" required value={c.emergencyNumber} error={errors["contact.emergencyNumber"]} placeholder="+91 80 4000 0000" type="tel" onChange={(v) => update((d) => void (d.contact.emergencyNumber = v))} />
        <TextField label="General phone" value={c.phone} error={errors["contact.phone"]} placeholder="+91 80 4000 0001" type="tel" onChange={(v) => update((d) => void (d.contact.phone = v))} />
      </Row>
      <TextField label="Email" required value={c.email} error={errors["contact.email"]} placeholder="hello@yourclinic.com" type="email" onChange={(v) => update((d) => void (d.contact.email = v))} />
      <TextField label="Top bar message" value={c.topbarText} placeholder="Trusted care, close to home" maxLength={120} hint="Short line on the left of the top bar. Leave empty to reuse the tagline." onChange={(v) => update((d) => void (d.contact.topbarText = v))} />
      <TextField label="Support hours" value={c.supportHours} placeholder="Phone support 8 am – 8 pm" maxLength={120} onChange={(v) => update((d) => void (d.contact.supportHours = v))} />
    </Group>
  );
}
