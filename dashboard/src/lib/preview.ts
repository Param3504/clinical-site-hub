import { toSiteConfig } from "../../../core/index.mjs";
import appJs from "../../../site-template/app.js?raw";
import componentsJs from "../../../site-template/components.js?raw";
import indexHtml from "../../../site-template/index.html?raw";
import stylesCss from "../../../site-template/styles.css?raw";
import type { Clinic } from "../model/clinic";

export function buildSrcdoc(clinic: Clinic): string {
  const config = JSON.stringify(toSiteConfig(clinic)).replace(/</g, "\\u003c");
  return indexHtml
    .replace('<link rel="stylesheet" href="styles.css">', () => `<style>${stylesCss}</style>`)
    .replace('<script src="site.config.js"></script>', () => `<script>window.SITE_CONFIG=${config};</script>`)
    .replace('<script src="components.js"></script>', () => `<script>${componentsJs}</script>`)
    .replace('<script src="app.js"></script>', () => `<script>${appJs}</script>`);
}
