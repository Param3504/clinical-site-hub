import type { Draft } from "immer";
import type { Clinic } from "../model/clinic";

export type Update = (recipe: (draft: Draft<Clinic>) => void) => void;

export interface StepProps {
  clinic: Clinic;
  update: Update;
  errors: Record<string, string>;
  hospitalIndex: number;
  setHospitalIndex: (index: number) => void;
}
