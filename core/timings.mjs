export const WEEK = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];

const SHORT = { mon: "Mon", tue: "Tue", wed: "Wed", thu: "Thu", fri: "Fri", sat: "Sat", sun: "Sun" };

export function formatTime(value) {
  const [h, m] = value.split(":").map(Number);
  const suffix = h >= 12 ? "pm" : "am";
  const hour = h % 12 === 0 ? 12 : h % 12;
  return `${hour}:${String(m).padStart(2, "0")} ${suffix}`;
}

export function describeDay(day) {
  if (!day || day.mode === "closed") return null;
  if (day.mode === "open24") return "24 hours";
  const slots = (day.slots || []).filter((s) => s.open && s.close);
  if (!slots.length) return null;
  return slots.map((s) => `${formatTime(s.open)} – ${formatTime(s.close)}`).join(", ");
}

export function rangeLabel(days) {
  const indexes = days.map((d) => WEEK.indexOf(d)).filter((i) => i >= 0).sort((a, b) => a - b);
  const runs = [];
  for (const i of indexes) {
    const last = runs[runs.length - 1];
    if (last && last[last.length - 1] === i - 1) last.push(i);
    else runs.push([i]);
  }
  return runs
    .map((run) => {
      if (run.length >= 3) return `${SHORT[WEEK[run[0]]]} – ${SHORT[WEEK[run[run.length - 1]]]}`;
      return run.map((i) => SHORT[WEEK[i]]).join(", ");
    })
    .join(", ");
}

export function groupWeekly(weekly) {
  const groups = new Map();
  const closed = [];
  for (const day of WEEK) {
    const text = describeDay((weekly || []).find((d) => d.day === day));
    if (!text) {
      closed.push(day);
      continue;
    }
    if (!groups.has(text)) groups.set(text, []);
    groups.get(text).push(day);
  }
  return {
    open: [...groups].map(([text, days]) => ({ days: rangeLabel(days), text })),
    closed: rangeLabel(closed)
  };
}

export function timingItems(timings, options = {}) {
  const items = [];
  const t = timings || {};
  if (options.emergencyAvailable) items.push({ label: "Emergency", value: "24 hours, every day" });
  const grouped = groupWeekly(t.weekly);
  const label = t.weeklyLabel || "Outpatient (OPD)";
  grouped.open.forEach((g) => items.push({ label, value: `${g.days}, ${g.text}` }));
  if (grouped.closed && grouped.open.length) items.push({ label: "Closed", value: grouped.closed });
  (t.extra || []).forEach((e) => items.push({ label: e.label, value: e.value }));
  if ((t.holidays || []).length) items.push({ label: "Holidays", value: "Timings may differ on public holidays" });
  return items;
}
