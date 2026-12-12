export const STEPS = [
  { id: "brand", title: "Brand", hint: "Name, logo and colours" },
  { id: "contact", title: "Contact", hint: "Emergency line and email" },
  { id: "hospitals", title: "Hospitals", hint: "Details and address" },
  { id: "timings", title: "Timings", hint: "Opening hours" },
  { id: "departments", title: "Departments", hint: "Departments and facilities" },
  { id: "photos", title: "Photos", hint: "Upload hospital images" },
  { id: "doctors", title: "Doctors", hint: "Team members" },
  { id: "services", title: "Services", hint: "What you treat" },
  { id: "review", title: "Review", hint: "Check and export" }
] as const;

export type StepId = (typeof STEPS)[number]["id"];
