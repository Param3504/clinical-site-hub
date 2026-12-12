import type { Image } from "../model/clinic";
import type { ImageKind } from "./image";

export interface Edit {
  turns: number;
  zoom: number;
  ox: number;
  oy: number;
}

export const INITIAL_EDIT: Edit = { turns: 0, zoom: 1, ox: 0, oy: 0 };

export interface AspectOption {
  id: string;
  label: string;
  ratio: number | null;
}

const ALL: AspectOption[] = [
  { id: "original", label: "Original", ratio: null },
  { id: "16:9", label: "16:9", ratio: 16 / 9 },
  { id: "4:3", label: "4:3", ratio: 4 / 3 },
  { id: "1:1", label: "Square", ratio: 1 },
  { id: "3:4", label: "Portrait", ratio: 3 / 4 }
];

export function aspectsFor(kind: ImageKind): AspectOption[] {
  if (kind === "photo") return ALL;
  if (kind === "logo") return [ALL[0], ALL[3]];
  return [ALL[3]];
}

export function defaultAspect(kind: ImageKind): AspectOption {
  return kind === "icon" ? ALL[3] : ALL[0];
}

export function rotatedSize(bitmap: ImageBitmap, turns: number): { w: number; h: number } {
  return turns % 2 === 0 ? { w: bitmap.width, h: bitmap.height } : { w: bitmap.height, h: bitmap.width };
}

export function clampEdit(edit: Edit, bitmap: ImageBitmap, W: number, H: number): Edit {
  const { w, h } = rotatedSize(bitmap, edit.turns);
  const s = Math.max(W / w, H / h) * edit.zoom;
  const maxX = Math.max(0, (w * s - W) / 2) / W;
  const maxY = Math.max(0, (h * s - H) / 2) / H;
  return { ...edit, ox: Math.min(maxX, Math.max(-maxX, edit.ox)), oy: Math.min(maxY, Math.max(-maxY, edit.oy)) };
}

export function draw(ctx: CanvasRenderingContext2D, bitmap: ImageBitmap, edit: Edit, W: number, H: number, background: string | null) {
  ctx.clearRect(0, 0, W, H);
  if (background) {
    ctx.fillStyle = background;
    ctx.fillRect(0, 0, W, H);
  }
  const { w, h } = rotatedSize(bitmap, edit.turns);
  const s = Math.max(W / w, H / h) * edit.zoom;
  ctx.save();
  ctx.translate(W / 2 + edit.ox * W, H / 2 + edit.oy * H);
  ctx.rotate((edit.turns * Math.PI) / 2);
  ctx.scale(s, s);
  ctx.drawImage(bitmap, -bitmap.width / 2, -bitmap.height / 2);
  ctx.restore();
}

const MAX_SIDE: Record<ImageKind, number> = { photo: 1600, logo: 600, icon: 128 };

export function exportEdit(bitmap: ImageBitmap, edit: Edit, ratio: number | null, kind: ImageKind, keepAlpha: boolean): Image {
  const { w, h } = rotatedSize(bitmap, edit.turns);
  const r = ratio ?? w / h;
  let W = r >= 1 ? Math.min(MAX_SIDE[kind], Math.max(w, h * r)) : Math.min(MAX_SIDE[kind] * r, Math.max(w / r, h) * r);
  let H = W / r;
  const longest = Math.max(W, H);
  if (longest > MAX_SIDE[kind]) {
    const k = MAX_SIDE[kind] / longest;
    W *= k;
    H *= k;
  }
  W = Math.max(1, Math.round(W));
  H = Math.max(1, Math.round(H));
  const canvas = document.createElement("canvas");
  canvas.width = W;
  canvas.height = H;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Could not process this image");
  draw(ctx, bitmap, clampEdit(edit, bitmap, W, H), W, H, keepAlpha ? null : "#ffffff");
  return { src: canvas.toDataURL(keepAlpha ? "image/png" : "image/jpeg", 0.86), alt: "", width: W, height: H };
}
