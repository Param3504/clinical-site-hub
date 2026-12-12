import type { Draft } from "immer";
import type { DayTiming, Hospital, Weekday } from "../model/clinic";
import { Group, TextField } from "../ui/fields";
import { HospitalPick } from "./HospitalPick";
import type { StepProps } from "./types";

const NAMES: Record<Weekday, string> = { mon: "Monday", tue: "Tuesday", wed: "Wednesday", thu: "Thursday", fri: "Friday", sat: "Saturday", sun: "Sunday" };

export function TimingsStep(props: StepProps) {
  const { clinic, update, errors, hospitalIndex: i } = props;
  const h = clinic.hospitals[i];
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));
  const day = (k: number, recipe: (d: Draft<DayTiming>) => void) => set((x) => recipe(x.timings.weekly[k]));

  function copyFirstToAll() {
    set((x) => {
      const src = x.timings.weekly[0];
      x.timings.weekly.forEach((d, k) => {
        if (k === 0) return;
        d.mode = src.mode;
        d.slots = src.slots ? src.slots.map((s) => ({ ...s })) : undefined;
      });
    });
  }

  return (
    <>
      <HospitalPick {...props} />
      <Group title="Outpatient (OPD) hours" hint="Pick open, 24 hours or closed for each day. Add a second slot for a lunch break.">
        <TextField label="Label" value={h.timings.weeklyLabel} placeholder="Outpatient (OPD)" onChange={(v) => set((x) => void (x.timings.weeklyLabel = v))} />
        <div className="week">
          {h.timings.weekly.map((d, k) => (
            <div key={d.day} className="day">
              <b>{NAMES[d.day]}</b>
              <select value={d.mode} onChange={(e) => day(k, (x) => {
                x.mode = e.target.value as DayTiming["mode"];
                x.slots = x.mode === "hours" ? (x.slots && x.slots.length ? x.slots : [{ open: "09:00", close: "18:00" }]) : undefined;
              })}>
                <option value="hours">Open</option>
                <option value="open24">24 hours</option>
                <option value="closed">Closed</option>
              </select>
              {d.mode === "hours" && (
                <div className="slots">
                  {(d.slots || []).map((s, n) => (
                    <div key={n} className="slot">
                      <input type="time" value={s.open} onChange={(e) => day(k, (x) => void (x.slots![n].open = e.target.value))} />
                      <span>to</span>
                      <input type="time" value={s.close} onChange={(e) => day(k, (x) => void (x.slots![n].close = e.target.value))} />
                      {(d.slots || []).length > 1 && (
                        <button type="button" className="icon" aria-label="Remove slot" onClick={() => day(k, (x) => void x.slots!.splice(n, 1))}>
                          ×
                        </button>
                      )}
                    </div>
                  ))}
                  {(d.slots || []).length < 3 && (
                    <button type="button" className="link" onClick={() => day(k, (x) => void x.slots!.push({ open: "14:00", close: "18:00" }))}>
                      + Add slot
                    </button>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
        <button type="button" className="btn small" onClick={copyFirstToAll}>
          Copy Monday to all days
        </button>
        {errors[`hospital.${i}.timings`] && <p className="err">{errors[`hospital.${i}.timings`]}</p>}
      </Group>
      <Group title="Other timings" hint="For example visiting hours or pharmacy hours.">
        {(h.timings.extra || []).map((row, k) => (
          <div key={k} className="pair">
            <TextField label="Label" value={row.label} placeholder="Visiting hours" onChange={(v) => set((x) => void (x.timings.extra![k].label = v))} />
            <TextField label="Hours" value={row.value} placeholder="Daily, 4:00 pm – 7:00 pm" onChange={(v) => set((x) => void (x.timings.extra![k].value = v))} />
            <button type="button" className="icon" aria-label="Remove" onClick={() => set((x) => void x.timings.extra!.splice(k, 1))}>
              ×
            </button>
          </div>
        ))}
        <button type="button" className="btn small" onClick={() => set((x) => void (x.timings.extra = [...(x.timings.extra || []), { label: "", value: "" }]))}>
          + Add timing
        </button>
      </Group>
    </>
  );
}
