import { useMemo } from "react";
import { createValidator } from "../../../core/index.mjs";
import schema from "../../../schema/clinic.schema.json";
import { prune } from "../lib/prune";
import { downloadText } from "../lib/download";
import type { Clinic } from "../model/clinic";
import { Group } from "../ui/fields";
import type { StepProps } from "./types";

const validate = createValidator(schema);

export function ReviewStep({ clinic }: StepProps) {
  const pruned = useMemo(() => prune(clinic), [clinic]);
  const result = useMemo(() => validate(pruned as unknown as Record<string, unknown>), [pruned]);
  const c: Clinic = clinic;
  const total = c.hospitals.reduce((n, h) => n + h.gallery.length, 0);
  return (
    <>
      <Group title="Summary">
        <ul className="summary">
          <li><b>{c.brand.name || "Unnamed clinic"}</b> at <code>{c.slug || "no-address"}</code></li>
          <li>{c.hospitals.length} {c.hospitals.length === 1 ? "hospital" : "hospitals"}, {total} photos</li>
          <li>{(c.services || []).length} services, {c.hospitals.reduce((n, h) => n + (h.doctors || []).length, 0)} doctors</li>
        </ul>
      </Group>
      <Group title="Check">
        {result.valid ? (
          <p className="ok">Everything is valid. The site is ready to generate.</p>
        ) : (
          <>
            <p className="err">Fix these before the site can be generated:</p>
            <ul className="problems">
              {result.errors.slice(0, 40).map((e, k) => (
                <li key={k}>
                  <code>{e.path || "/"}</code> {e.message}
                </li>
              ))}
            </ul>
          </>
        )}
      </Group>
      <button type="button" className="btn primary" disabled={!result.valid} onClick={() => downloadText(`${c.slug}.json`, JSON.stringify(pruned, null, 2))}>
        Download clinic.json
      </button>
    </>
  );
}
