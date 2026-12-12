import { HospitalSwitcher } from "../components/HospitalSwitcher";
import type { StepProps } from "./types";

export function HospitalPick({ clinic, hospitalIndex, setHospitalIndex }: StepProps) {
  if (clinic.hospitals.length < 2) return null;
  return <HospitalSwitcher clinic={clinic} index={hospitalIndex} onSelect={setHospitalIndex} />;
}
