import { readFileSync, writeFileSync } from "node:fs";
import { compile } from "json-schema-to-typescript";

const schema = JSON.parse(readFileSync(new URL("../../schema/clinic.schema.json", import.meta.url), "utf8"));
const dropped = new Set(["minItems", "maxItems", "not", "$id"]);

function clean(node) {
  if (Array.isArray(node)) return node.map(clean);
  if (node && typeof node === "object") {
    return Object.fromEntries(Object.entries(node).filter(([key]) => !dropped.has(key)).map(([key, value]) => [key, clean(value)]));
  }
  return node;
}

const output = await compile(clean(schema), "Clinic", {
  bannerComment: "/* Generated from schema/clinic.schema.json by scripts/gen-types.mjs. Do not edit by hand. */",
  additionalProperties: false
});
writeFileSync(new URL("../src/model/clinic.d.ts", import.meta.url), output);
console.log("Wrote src/model/clinic.d.ts");
