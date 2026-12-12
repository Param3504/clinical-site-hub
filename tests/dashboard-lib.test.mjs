import assert from "node:assert/strict";
import { test } from "node:test";
import { RESERVED_IDS, slugify, uniqueSlug } from "../dashboard/src/lib/id.ts";
import { prune } from "../dashboard/src/lib/prune.ts";

test("slugify lowercases and collapses separators", () => {
  assert.equal(slugify("  Meridian Heart & Care!  "), "meridian-heart-care");
  assert.equal(slugify("---"), "");
});

test("slugify caps length without a trailing hyphen", () => {
  const slug = slugify(`${"a".repeat(59)} bbbb`);
  assert.ok(slug.length <= 60);
  assert.ok(!slug.endsWith("-"));
});

test("uniqueSlug avoids taken and reserved ids", () => {
  assert.equal(uniqueSlug("city", []), "city");
  assert.equal(uniqueSlug("city", ["city", "city-2"]), "city-3");
  assert.ok(RESERVED_IDS.includes("home"));
  assert.equal(uniqueSlug("home", []), "home-hospital");
});

test("prune drops empty values and empty objects but keeps zero and false", () => {
  const result = prune({ a: "", b: null, c: undefined, d: 0, e: false, f: { g: "" }, h: { i: "x" } });
  assert.deepEqual(result, { d: 0, e: false, h: { i: "x" } });
});

test("prune cleans nested arrays and incomplete extra timings", () => {
  const result = prune({
    hospitals: [
      { name: "A", note: "", timings: { extra: [{ label: "Lab", value: "8 to 5" }, { label: "Pharmacy", value: "" }, { label: "", value: "x" }] } }
    ]
  });
  assert.deepEqual(result, { hospitals: [{ name: "A", timings: { extra: [{ label: "Lab", value: "8 to 5" }] } }] });
});

test("prune does not mutate its input", () => {
  const input = { a: "", b: { c: "d" } };
  prune(input);
  assert.deepEqual(input, { a: "", b: { c: "d" } });
});
