import sample from "../../../clients/demo-meridian/clinic.json";
import type { Clinic } from "../model/clinic";

const images = import.meta.glob("../../../site-template/images/*.svg", {
  query: "?inline",
  import: "default",
  eager: true
}) as Record<string, string>;

function inlineImages<T>(value: T): T {
  if (typeof value === "string") {
    if (!value.startsWith("images/")) return value;
    const name = value.slice("images/".length);
    const key = Object.keys(images).find((k) => k.endsWith(`/${name}`));
    return (key ? images[key] : value) as T;
  }
  if (Array.isArray(value)) return value.map(inlineImages) as T;
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, inlineImages(v)])) as T;
  }
  return value;
}

export function sampleClinic(): Clinic {
  return inlineImages(structuredClone(sample)) as unknown as Clinic;
}
