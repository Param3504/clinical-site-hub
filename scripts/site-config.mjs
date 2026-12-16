import { readFileSync } from "node:fs";
import { toSiteConfig } from "../core/index.mjs";

const clinic = JSON.parse(readFileSync(0, "utf8"));
process.stdout.write(`window.SITE_CONFIG = ${JSON.stringify(toSiteConfig(clinic), null, 2)};\n`);
