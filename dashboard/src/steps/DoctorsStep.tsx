import type { Draft } from "immer";
import type { Doctor, Hospital } from "../model/clinic";
import { NumberField, Row, TextField, Group } from "../ui/fields";
import { ImagePicker } from "../ui/ImagePicker";
import { HospitalPick } from "./HospitalPick";
import type { StepProps } from "./types";

export function DoctorsStep(props: StepProps) {
  const { clinic, update, errors, hospitalIndex: i } = props;
  const h = clinic.hospitals[i];
  const doctors = h.doctors || [];
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));
  const doc = (k: number, recipe: (d: Draft<Doctor>) => void) => set((x) => recipe(x.doctors![k]));
  return (
    <>
      <HospitalPick {...props} />
      {doctors.length === 0 && <p className="muted">No doctors added yet. You can skip this step.</p>}
      {doctors.map((d, k) => (
        <Group key={k} title={d.name.trim() || `Doctor ${k + 1}`}>
          <Row>
            <TextField label="Name" required value={d.name} error={errors[`hospital.${i}.doctors.${k}.name`]} placeholder="Dr. Anita Rao" onChange={(v) => doc(k, (x) => void (x.name = v))} />
            <TextField label="Role" required value={d.role} error={errors[`hospital.${i}.doctors.${k}.role`]} placeholder="Senior Cardiologist" onChange={(v) => doc(k, (x) => void (x.role = v))} />
          </Row>
          <Row>
            <TextField label="Qualifications" value={d.qualifications} placeholder="MBBS, MD, DM" onChange={(v) => doc(k, (x) => void (x.qualifications = v))} />
            <NumberField label="Years of experience" value={d.experienceYears} min={0} max={70} onChange={(v) => doc(k, (x) => void (x.experienceYears = v))} />
          </Row>
          <ImagePicker label="Photo" kind="photo" value={d.photo} onChange={(v) => doc(k, (x) => void (x.photo = v))} />
          <button type="button" className="btn small danger" onClick={() => set((x) => void x.doctors!.splice(k, 1))}>
            Remove doctor
          </button>
        </Group>
      ))}
      <button type="button" className="btn" onClick={() => set((x) => void (x.doctors = [...(x.doctors || []), { name: "", role: "" }]))}>
        + Add doctor
      </button>
    </>
  );
}
