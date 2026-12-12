import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const templateDir = join(root, "site-template");
const clientsDir = join(root, "clients");
const distDir = join(root, "dist");
const templateFiles = ["index.html", "styles.css", "components.js", "app.js"];

function readConfig(slug) {
  const path = join(clientsDir, slug, "config.json");
  if (!existsSync(path)) throw new Error(`No config found for client "${slug}" at ${path}`);
  const config = JSON.parse(readFileSync(path, "utf8"));
  if (!config.meta || !config.meta.title) throw new Error(`${slug}: meta.title is required`);
  if (!Array.isArray(config.sections) || !config.sections.length) throw new Error(`${slug}: sections must be a non-empty list`);
  return config;
}

function build(slug) {
  const config = readConfig(slug);
  const out = join(distDir, slug);
  rmSync(out, { recursive: true, force: true });
  mkdirSync(out, { recursive: true });
  for (const file of templateFiles) cpSync(join(templateDir, file), join(out, file));
  cpSync(join(templateDir, "images"), join(out, "images"), { recursive: true });
  const clientImages = join(clientsDir, slug, "images");
  if (existsSync(clientImages)) cpSync(clientImages, join(out, "images"), { recursive: true });
  writeFileSync(join(out, "site.config.js"), `window.SITE_CONFIG = ${JSON.stringify(config, null, 2)};\n`);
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

for (const slug of slugs) console.log(`Built ${slug} -> ${build(slug)}`);
