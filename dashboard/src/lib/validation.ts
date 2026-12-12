import type { Clinic } from "../model/clinic";
import type { StepId } from "../model/steps";
import { RESERVED_IDS } from "./id";

export interface Issue {
  key: string;
  message: string;
  level: "error" | "warning";
}

const PHONE = /^\+?[0-9][0-9 ()\-]{5,20}$/;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const SLUG = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const HEX = /^#[0-9a-fA-F]{6}$/;
const PINCODE = /^[0-9]{4,10}$/;

function error(key: string, message: string): Issue {
  return { key, message, level: "error" };
}

export function warning(key: string, message: string): Issue {
  return { key, message, level: "warning" };
}

function length(key: string, label: string, value: string | undefined, min: number, max: number): Issue[] {
  const text = (value || "").trim();
  if (!text) return [error(key, `${label} is required`)];
  if (text.length < min) return [error(key, `${label} should be at least ${min} characters`)];
  if (text.length > max) return [error(key, `${label} should be at most ${max} characters`)];
  return [];
}

function phone(key: string, label: string, value: string | undefined, required: boolean): Issue[] {
  const text = (value || "").trim();
  if (!text) return required ? [error(key, `${label} is required`)] : [];
  const digits = text.replace(/\D/g, "").length;
  return PHONE.test(text) && digits >= 6 && digits <= 15 ? [] : [error(key, `${label} should look like +91 80 4000 0000`)];
}

function email(key: string, label: string, value: string | undefined, required: boolean): Issue[] {
  const text = (value || "").trim();
  if (!text) return required ? [error(key, `${label} is required`)] : [];
  return EMAIL.test(text) ? [] : [error(key, `${label} is not a valid email address`)];
}

function brand(c: Clinic): Issue[] {
  const slug = c.slug.trim();
  const issues = [
    ...length("brand.name", "Name", c.brand.name, 2, 80),
    ...length("brand.tagline", "Tagline", c.brand.tagline, 3, 120),
    ...length("brand.about", "About text", c.brand.about, 20, 1200)
  ];
  if (!slug) issues.push(error("slug", "Site address is required"));
  else if (!SLUG.test(slug) || RESERVED_IDS.includes(slug)) issues.push(error("slug", "Use lowercase letters, numbers and hyphens, and avoid reserved words"));
  if (!HEX.test(c.brand.colors?.primary || "")) issues.push(error("brand.colors.primary", "Choose a brand colour"));
  if (!c.brand.logo) issues.push(warning("brand.logo", "No logo uploaded yet. A default mark will be shown"));
  return issues;
}

function contact(c: Clinic): Issue[] {
  return [
    ...phone("contact.emergencyNumber", "Emergency number", c.contact.emergencyNumber, true),
    ...email("contact.email", "Email", c.contact.email, true),
    ...phone("contact.phone", "Phone", c.contact.phone, false)
  ];
}

function hospitals(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  const seen = new Map<string, number>();
  c.hospitals.forEach((h, i) => {
    const p = `hospital.${i}`;
    issues.push(
      ...length(`${p}.name`, "Name", h.name, 2, 80),
      ...length(`${p}.kind`, "Type", h.kind, 2, 60),
      ...length(`${p}.tagline`, "Tagline", h.tagline, 3, 140),
      ...length(`${p}.about`, "About text", h.about, 20, 1200),
      ...length(`${p}.address.line1`, "Address line", h.address.line1, 2, 120),
      ...length(`${p}.address.city`, "City", h.address.city, 2, 60),
      ...phone(`${p}.contact.phone`, "Phone", h.contact.phone, true),
      ...email(`${p}.contact.email`, "Email", h.contact.email, false),
      ...phone(`${p}.emergency.number`, "Emergency number", h.emergency?.number, false)
    );
    if (h.address.pincode && !PINCODE.test(h.address.pincode)) issues.push(error(`${p}.address.pincode`, "Pincode should be 4 to 10 digits"));
    if (h.establishedYear !== undefined && (h.establishedYear < 1800 || h.establishedYear > 2100)) issues.push(error(`${p}.establishedYear`, "Enter a valid year"));
    if (h.beds !== undefined && h.beds < 0) issues.push(error(`${p}.beds`, "Beds cannot be negative"));
    if (h.address.mapUrl && !/^https?:\/\//.test(h.address.mapUrl)) issues.push(error(`${p}.address.mapUrl`, "Map link should start with https://"));
    if (seen.has(h.id)) issues.push(error(`${p}.name`, "Another hospital already has this name"));
    seen.set(h.id, i);
  });
  return issues;
}

function timings(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  c.hospitals.forEach((h, i) => {
    h.timings.weekly.forEach((d) => {
      if (d.mode !== "hours") return;
      const bad = !d.slots || d.slots.length === 0 || d.slots.some((s) => !s.open || !s.close || s.close <= s.open);
      if (bad) issues.push(error(`hospital.${i}.timings`, `${h.name || `Hospital ${i + 1}`}: closing time must be after opening time on ${d.day.toUpperCase()}`));
    });
  });
  return issues;
}

function departments(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  c.hospitals.forEach((h, i) => {
    if (h.departments.length === 0) issues.push(error(`hospital.${i}.departments`, "Add at least one department"));
    if (!h.facilities?.length) issues.push(warning(`hospital.${i}.facilities`, `${h.name || `Hospital ${i + 1}`}: no facilities added`));
  });
  return issues;
}

function photos(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  c.hospitals.forEach((h, i) => {
    const label = h.name || `Hospital ${i + 1}`;
    if (h.gallery.length === 0) issues.push(error(`hospital.${i}.gallery`, "Upload at least one photo. It becomes the banner"));
    else if (h.gallery.length < 3) issues.push(warning(`hospital.${i}.gallery`, `${label}: 3 or 4 photos look best`));
  });
  return issues;
}

function doctors(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  c.hospitals.forEach((h, i) =>
    (h.doctors || []).forEach((d, k) => {
      if (!d.name.trim()) issues.push(error(`hospital.${i}.doctors.${k}.name`, "Name is required"));
      if (!d.role.trim()) issues.push(error(`hospital.${i}.doctors.${k}.role`, "Role is required"));
    })
  );
  return issues;
}

function services(c: Clinic): Issue[] {
  const issues: Issue[] = [];
  (c.services || []).forEach((s, k) => {
    if (!s.title.trim()) issues.push(error(`service.${k}.title`, "Title is required"));
    if (!s.text.trim()) issues.push(error(`service.${k}.text`, "Description is required"));
  });
  return issues;
}

export function validateStep(id: StepId, c: Clinic): Issue[] {
  switch (id) {
    case "brand":
      return brand(c);
    case "contact":
      return contact(c);
    case "hospitals":
      return hospitals(c);
    case "timings":
      return timings(c);
    case "departments":
      return departments(c);
    case "photos":
      return photos(c);
    case "doctors":
      return doctors(c);
    case "services":
      return services(c);
    default:
      return [];
  }
}

export function errorMap(issues: Issue[]): Record<string, string> {
  const map: Record<string, string> = {};
  issues.forEach((i) => {
    if (i.level === "error" && !map[i.key]) map[i.key] = i.message;
  });
  return map;
}
