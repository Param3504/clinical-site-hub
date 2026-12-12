import type { Draft } from "immer";
import type { Hospital } from "../model/clinic";
import { ChipInput } from "../ui/ChipInput";
import { Group } from "../ui/fields";
import { HospitalPick } from "./HospitalPick";
import type { StepProps } from "./types";

const DEPARTMENTS = ["Emergency & Trauma", "Cardiology", "Neurology", "Orthopaedics", "Paediatrics", "Obstetrics & Gynaecology", "General Medicine", "General Surgery", "Radiology", "Pathology", "Dermatology", "ENT", "Ophthalmology", "Oncology", "Dental"];
const FACILITIES = ["24x7 Pharmacy", "ICU", "Ambulance", "Cafeteria", "Parking", "Blood bank", "Pathology lab", "Wheelchair access", "Free Wi-Fi", "Prayer room"];

export function DepartmentsStep(props: StepProps) {
  const { clinic, update, errors, hospitalIndex: i } = props;
  const h = clinic.hospitals[i];
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));
  return (
    <>
      <HospitalPick {...props} />
      <Group title="Departments" hint="Type a name and press Enter, or tap a suggestion.">
        <ChipInput label="Departments" required value={h.departments} suggestions={DEPARTMENTS} error={errors[`hospital.${i}.departments`]} onChange={(v) => set((x) => void (x.departments = v))} />
      </Group>
      <Group title="Facilities">
        <ChipInput label="Facilities and amenities" value={h.facilities} suggestions={FACILITIES} onChange={(v) => set((x) => void (x.facilities = v))} />
      </Group>
    </>
  );
}
