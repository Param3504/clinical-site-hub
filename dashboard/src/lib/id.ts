export const RESERVED_IDS = ["home", "services", "hospitals", "contact", "settings", "sidebar", "customize", "upgrade", "downloads"];

export function slugify(text: string): string {
  return text
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 60)
    .replace(/-+$/g, "");
}

export function uniqueSlug(base: string, taken: string[]): string {
  const root = RESERVED_IDS.includes(base) ? `${base}-hospital` : base;
  let candidate = root;
  let n = 2;
  while (taken.includes(candidate)) candidate = `${root}-${n++}`;
  return candidate;
}
