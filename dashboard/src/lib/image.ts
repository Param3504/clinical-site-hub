import type { Image } from "../model/clinic";

export type ImageKind = "photo" | "logo" | "icon";

const MAX_SIDE: Record<ImageKind, number> = { photo: 1600, logo: 600, icon: 128 };
const MAX_BYTES = 20 * 1024 * 1024;

function toBase64(text: string): string {
  const bytes = new TextEncoder().encode(text);
  let binary = "";
  bytes.forEach((b) => (binary += String.fromCharCode(b)));
  return btoa(binary);
}

export async function fileToImage(file: File, kind: ImageKind): Promise<Image> {
  if (!file.type.startsWith("image/")) throw new Error("Please choose an image file");
  if (file.size > MAX_BYTES) throw new Error("This image is larger than 20 MB");
  if (file.type === "image/svg+xml") {
    return { src: `data:image/svg+xml;base64,${toBase64(await file.text())}`, alt: "" };
  }
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, MAX_SIDE[kind] / Math.max(bitmap.width, bitmap.height));
  const width = Math.max(1, Math.round(bitmap.width * scale));
  const height = Math.max(1, Math.round(bitmap.height * scale));
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Could not process this image");
  const keepAlpha = kind !== "photo" && (file.type === "image/png" || file.type === "image/webp");
  if (!keepAlpha) {
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(0, 0, width, height);
  }
  ctx.drawImage(bitmap, 0, 0, width, height);
  bitmap.close();
  const src = canvas.toDataURL(keepAlpha ? "image/png" : "image/jpeg", 0.86);
  return { src, alt: "", width, height };
}
