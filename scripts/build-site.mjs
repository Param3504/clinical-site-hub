import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { externalizeImages } from "../core/assets.mjs";
import { createValidator, toSiteConfig } from "../core/index.mjs";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const templateDir = join(root, "site-template");
const clientsDir = join(root, "clients");
const distDir = join(root, "dist");
const templateFiles = ["index.html", "styles.css", "components.js", "app.js"];
const schema = JSON.parse(readFileSync(join(root, "schema", "clinic.schema.json"), "utf8"));
const validateClinic = createValidator(schema);

function loadSiteConfig(slug) {
  const clinicPath = join(clientsDir, slug, "clinic.json");
  if (existsSync(clinicPath)) {
    const clinic = JSON.parse(readFileSync(clinicPath, "utf8"));
    const result = validateClinic(clinic);
    if (!result.valid) {
      const lines = result.errors.map((e) => `  ${e.path} ${e.message}`).join("\n");
      throw new Error(`${slug}: clinic.json is invalid\n${lines}`);
    }
    return toSiteConfig(clinic);
  }
  const legacyPath = join(clientsDir, slug, "config.json");
  if (existsSync(legacyPath)) return JSON.parse(readFileSync(legacyPath, "utf8"));
  throw new Error(`No clinic.json found for client "${slug}" in ${join(clientsDir, slug)}`);
}

function build(slug) {
  const config = loadSiteConfig(slug);
  const out = join(distDir, slug);
  rmSync(out, { recursive: true, force: true });
  mkdirSync(join(out, "images", "uploads"), { recursive: true });
  for (const file of templateFiles) cpSync(join(templateDir, file), join(out, file));
  cpSync(join(templateDir, "images"), join(out, "images"), { recursive: true });
  const clientImages = join(clientsDir, slug, "images");
  if (existsSync(clientImages)) cpSync(clientImages, join(out, "images"), { recursive: true });
  const finalConfig = externalizeImages(config, (name, bytes) => {
    writeFileSync(join(out, "images", "uploads", name), bytes);
  });
  writeFileSync(join(out, "site.config.js"), `window.SITE_CONFIG = ${JSON.stringify(finalConfig, null, 2)};\n`);
  return out;
}

const arg = process.argv[2];
if (!arg) {
  console.error("Usage: node scripts/build-site.mjs <client-slug> | --all");
  process.exit(1);
}

const slugs = arg === "--all"
  ? readdirSync(clientsDir, { withFileTypes: true }).filter((d) => d.isDirectory()).map((d) => d.name)
  : [arg];

try {
  for (const slug of slugs) console.log(`Built ${slug} -> ${build(slug)}`);
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
