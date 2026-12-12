import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { externalizeImages } from "../core/assets.mjs";
import { createValidator, formatTime, groupWeekly, rangeLabel, softFrom, timingItems, toSiteConfig } from "../core/index.mjs";

const schema = JSON.parse(readFileSync(new URL("../schema/clinic.schema.json", import.meta.url), "utf8"));
const clinic = JSON.parse(readFileSync(new URL("../clients/demo-meridian/clinic.json", import.meta.url), "utf8"));
const validate = createValidator(schema);

test("formats 24 hour times", () => {
  assert.equal(formatTime("08:00"), "8:00 am");
  assert.equal(formatTime("00:30"), "12:30 am");
  assert.equal(formatTime("12:00"), "12:00 pm");
  assert.equal(formatTime("19:45"), "7:45 pm");
});

test("labels day ranges", () => {
  assert.equal(rangeLabel(["mon", "tue", "wed", "thu", "fri", "sat"]), "Mon – Sat");
  assert.equal(rangeLabel(["mon", "wed"]), "Mon, Wed");
  assert.equal(rangeLabel(["sat", "sun"]), "Sat, Sun");
  assert.equal(rangeLabel(["mon", "tue", "thu"]), "Mon, Tue, Thu");
});

test("groups weekly timings by identical hours", () => {
  const weekly = [
    { day: "mon", mode: "hours", slots: [{ open: "09:00", close: "17:00" }] },
    { day: "tue", mode: "hours", slots: [{ open: "09:00", close: "17:00" }] },
    { day: "wed", mode: "hours", slots: [{ open: "09:00", close: "17:00" }] },
    { day: "thu", mode: "hours", slots: [{ open: "10:00", close: "14:00" }] },
    { day: "fri", mode: "open24" },
    { day: "sat", mode: "closed" },
    { day: "sun", mode: "closed" }
  ];
  const grouped = groupWeekly(weekly);
  assert.deepEqual(grouped.open, [
    { days: "Mon – Wed", text: "9:00 am – 5:00 pm" },
    { days: "Thu", text: "10:00 am – 2:00 pm" },
    { days: "Fri", text: "24 hours" }
  ]);
  assert.equal(grouped.closed, "Sat, Sun");
});

test("builds timing lines with emergency and extras", () => {
  const items = timingItems(clinic.hospitals[0].timings, { emergencyAvailable: true });
  assert.deepEqual(items[0], { label: "Emergency", value: "24 hours, every day" });
  assert.deepEqual(items[1], { label: "Outpatient (OPD)", value: "Mon – Sat, 8:00 am – 8:00 pm" });
  assert.deepEqual(items[2], { label: "Closed", value: "Sun" });
  assert.deepEqual(items[3], { label: "Visiting hours", value: "Daily, 4:00 pm – 7:00 pm" });
});

test("sample clinic matches the schema", () => {
  const result = validate(clinic);
  assert.deepEqual(result.errors, []);
  assert.equal(result.valid, true);
});

test("schema rejects broken clinics", () => {
  const broken = structuredClone(clinic);
  delete broken.brand.name;
  broken.hospitals[0].id = "settings";
  broken.hospitals[0].timings.weekly = broken.hospitals[0].timings.weekly.slice(0, 3);
  const result = validate(broken);
  assert.equal(result.valid, false);
  assert.ok(result.errors.length >= 3);
});

test("derives a soft colour from the primary colour", () => {
  assert.match(softFrom("#0f766e"), /^#[0-9a-f]{6}$/);
  assert.equal(softFrom("#000000", 1), "#ffffff");
  assert.equal(softFrom("not-a-colour"), softFrom("#0f766e"));
});

test("transforms a clinic into ordered site sections", () => {
  const config = toSiteConfig(clinic);
  const types = config.sections.map((s) => s.type);
  assert.deepEqual(types, ["topbar", "navbar", "hero", "stats", "services", "hospitalCards", "hospital", "hospital", "booking", "footer"]);
  assert.equal(config.theme.accent, "#0f766e");
  const ids = config.sections.filter((s) => s.id).map((s) => s.id);
  assert.deepEqual(ids, ["home", "services", "hospitals", "city-general", "lakeside-womens", "contact"]);
  const stats = config.sections.find((s) => s.type === "stats").props.items;
  assert.deepEqual(stats.map((s) => s.value), ["2", "450", "7", "24/7"]);
  const first = config.sections.find((s) => s.id === "city-general").props;
  assert.equal(first.contact.address, "12 Residency Road, Bengaluru, Karnataka 560025");
  assert.equal(first.banner.src, "images/h1-1-exterior.svg");
  assert.equal(first.team.items[0].detail, "MD, DM Cardiology · 18 yrs");
  assert.ok(!JSON.stringify(config).includes("undefined"));
});

test("single hospital sites skip the hospital cards", () => {
  const single = structuredClone(clinic);
  single.hospitals = [single.hospitals[0]];
  const types = toSiteConfig(single).sections.map((s) => s.type);
  assert.ok(!types.includes("hospitalCards"));
});

test("moves embedded images into files", () => {
  const png = "data:image/png;base64,iVBORw0KGgo=";
  const files = [];
  const output = externalizeImages({ logo: { src: png }, list: [{ src: png }, { src: "images/a.svg" }] }, (name, bytes) => files.push({ name, bytes }));
  assert.match(output.logo.src, /^images\/uploads\/[0-9a-f]{12}\.png$/);
  assert.equal(output.logo.src, output.list[0].src);
  assert.equal(output.list[1].src, "images/a.svg");
  assert.equal(files.length, 2);
});
