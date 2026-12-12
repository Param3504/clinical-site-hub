import type { Service } from "../model/clinic";
import { Group, Row, TextAreaField, TextField } from "../ui/fields";
import type { StepProps } from "./types";

const ICONS: NonNullable<Service["icon"]>[] = ["heart", "bone", "baby", "flask", "brain", "pulse", "phone", "cal"];

export function ServicesStep({ clinic, update, errors }: StepProps) {
  const services = clinic.services || [];
  const stats = clinic.stats || [];
  return (
    <>
      <Group title="Services" hint="Shown as cards on the home page. Three to six works best.">
        {services.map((s, k) => (
          <div key={k} className="card-edit">
            <Row>
              <TextField label="Title" required value={s.title} error={errors[`service.${k}.title`]} placeholder="Heart care" onChange={(v) => update((d) => void (d.services![k].title = v))} />
              <div className="field">
                <label>Icon</label>
                <select value={s.icon || "heart"} onChange={(e) => update((d) => void (d.services![k].icon = e.target.value as Service["icon"]))}>
                  {ICONS.map((ic) => (
                    <option key={ic} value={ic}>
                      {ic}
                    </option>
                  ))}
                </select>
              </div>
            </Row>
            <TextAreaField label="Description" required value={s.text} error={errors[`service.${k}.text`]} rows={2} maxLength={240} onChange={(v) => update((d) => void (d.services![k].text = v))} />
            <button type="button" className="btn small danger" onClick={() => update((d) => void d.services!.splice(k, 1))}>
              Remove
            </button>
          </div>
        ))}
        <button type="button" className="btn small" onClick={() => update((d) => void (d.services = [...(d.services || []), { title: "", text: "", icon: "heart" }]))}>
          + Add service
        </button>
      </Group>
      <Group title="Headline numbers" hint="Leave empty to calculate them from your hospitals.">
        {stats.map((s, k) => (
          <div key={k} className="pair">
            <TextField label="Value" value={s.value} placeholder="450+" onChange={(v) => update((d) => void (d.stats![k].value = v))} />
            <TextField label="Label" value={s.label} placeholder="Doctors" onChange={(v) => update((d) => void (d.stats![k].label = v))} />
            <button type="button" className="icon" aria-label="Remove" onClick={() => update((d) => void d.stats!.splice(k, 1))}>
              ×
            </button>
          </div>
        ))}
        {stats.length < 4 && (
          <button type="button" className="btn small" onClick={() => update((d) => void (d.stats = [...(d.stats || []), { value: "", label: "" }]))}>
            + Add number
          </button>
        )}
      </Group>
    </>
  );
}
