import { createHash } from "node:crypto";

const EXTENSIONS = {
  "image/jpeg": "jpg",
  "image/png": "png",
  "image/webp": "webp",
  "image/gif": "gif",
  "image/svg+xml": "svg"
};

const DATA_URL = /^data:(image\/[a-z0-9.+-]+)(;base64)?,(.*)$/is;

export function externalizeImages(value, emit) {
  if (typeof value === "string") {
    const match = DATA_URL.exec(value);
    if (!match || !EXTENSIONS[match[1]]) return value;
    const bytes = match[2] ? Buffer.from(match[3], "base64") : Buffer.from(decodeURIComponent(match[3]));
    const name = `${createHash("sha1").update(bytes).digest("hex").slice(0, 12)}.${EXTENSIONS[match[1]]}`;
    emit(name, bytes);
    return `images/uploads/${name}`;
  }
  if (Array.isArray(value)) return value.map((item) => externalizeImages(item, emit));
  if (value && typeof value === "object") {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, externalizeImages(item, emit)]));
  }
  return value;
}
