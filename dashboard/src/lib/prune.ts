function clean(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(clean);
  if (value && typeof value === "object") {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(value)) {
      if (v === "" || v === undefined || v === null) continue;
      const c = clean(v);
      if (c && typeof c === "object" && !Array.isArray(c) && Object.keys(c).length === 0) continue;
      out[k] = c;
    }
    return out;
  }
  return value;
}

export function prune<T>(clinic: T): T {
  const copy = clean(clinic) as Record<string, unknown>;
  const hospitals = copy.hospitals as Record<string, unknown>[] | undefined;
  hospitals?.forEach((h) => {
    const t = h.timings as { extra?: { label?: string; value?: string }[] } | undefined;
    if (t?.extra) t.extra = t.extra.filter((r) => r.label && r.value);
  });
  return copy as T;
}
