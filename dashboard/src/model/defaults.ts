import type { Clinic, Hospital, Timings } from "./clinic";

export const ACCENTS = ["#0f766e", "#1d4ed8", "#b4532a", "#7c3aed", "#be185d", "#0369a1"];

export const KINDS = ["Multi-speciality hospital", "Speciality hospital", "Clinic", "Diagnostic centre", "Day-care centre", "Maternity home"];

export function defaultTimings(): Timings {
  const days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"] as const;
  return {
    weeklyLabel: "Outpatient (OPD)",
    weekly: days.map((day) =>
      day === "sun"
        ? { day, mode: "closed" as const }
        : { day, mode: "hours" as const, slots: [{ open: "09:00", close: "18:00" }] }
    ),
    extra: []
  };
}

export function emptyHospital(index: number): Hospital {
  return {
    id: `hospital-${index + 1}`,
    name: "",
    kind: "",
    tagline: "",
    about: "",
    accent: ACCENTS[index % ACCENTS.length],
    address: { line1: "", city: "", state: "", pincode: "", country: "India" },
    contact: { phone: "", email: "" },
    emergency: { available: true, number: "" },
    timings: defaultTimings(),
    departments: [],
    facilities: [],
    gallery: [],
    doctors: []
  };
}

export function emptyClinic(): Clinic {
  return {
    schemaVersion: "1.0",
    slug: "",
    status: "draft",
    brand: { name: "", tagline: "", about: "", colors: { primary: ACCENTS[0] } },
    contact: { emergencyNumber: "", email: "", topbarText: "" },
    stats: [],
    services: [],
    hospitals: [emptyHospital(0)],
    booking: { enabled: true }
  };
}
