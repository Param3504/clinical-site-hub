import { PointerEvent, useEffect, useRef, useState } from "react";
import { fileToImage, ImageKind } from "../lib/image";
import { aspectsFor, clampEdit, defaultAspect, draw, Edit, exportEdit, INITIAL_EDIT, rotatedSize } from "../lib/imageEdit";
import type { Image } from "../model/clinic";

interface Props {
  source: Blob;
  kind: ImageKind;
  title?: string;
  position?: string;
  keepAlpha?: boolean;
  onDone: (image: Image) => void;
  onCancel: () => void;
}

const VIEW = 320;

export function ImageEditor({ source, kind, title, position, keepAlpha, onDone, onCancel }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const card = useRef<HTMLDivElement>(null);
  const cancel = useRef(onCancel);
  cancel.current = onCancel;
  const drag = useRef<{ x: number; y: number; ox: number; oy: number } | null>(null);
  const [bitmap, setBitmap] = useState<ImageBitmap | null>(null);
  const [edit, setEdit] = useState<Edit>(INITIAL_EDIT);
  const [aspect, setAspect] = useState(defaultAspect(kind));
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null;
    const focusable = () => Array.from(card.current?.querySelectorAll<HTMLElement>("button:not(:disabled), input, [href], [tabindex]:not([tabindex='-1'])") ?? []);
    focusable()[0]?.focus();
    function onKey(e: KeyboardEvent) {
      if (e.key === "Escape") {
        e.preventDefault();
        cancel.current();
        return;
      }
      if (e.key !== "Tab") return;
      const items = focusable();
      if (!items.length) return;
      const first = items[0];
      const last = items[items.length - 1];
      const active = document.activeElement;
      if (!card.current?.contains(active)) {
        e.preventDefault();
        first.focus();
      } else if (e.shiftKey && active === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && active === last) {
        e.preventDefault();
        first.focus();
      }
    }
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("keydown", onKey);
      opener?.focus?.();
    };
  }, []);

  useEffect(() => {
    let live = true;
    createImageBitmap(source)
      .then((b) => live && setBitmap(b))
      .catch(() => live && setProblem("Could not open this image"));
    return () => {
      live = false;
    };
  }, [source]);

  const ratio = bitmap ? aspect.ratio ?? (() => {
    const s = rotatedSize(bitmap, edit.turns);
    return s.w / s.h;
  })() : 1;
  const W = ratio >= 1 ? VIEW : Math.round(VIEW * ratio);
  const H = ratio >= 1 ? Math.round(VIEW / ratio) : VIEW;
  const bg = keepAlpha ? null : "#ffffff";

  useEffect(() => {
    const c = canvas.current;
    const ctx = c?.getContext("2d");
    if (!c || !ctx || !bitmap) return;
    const dpr = window.devicePixelRatio || 1;
    c.width = W * dpr;
    c.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw(ctx, bitmap, clampEdit(edit, bitmap, W, H), W, H, bg);
  }, [bitmap, edit, W, H, bg]);

  const change = (patch: Partial<Edit>) => bitmap && setEdit((e) => clampEdit({ ...e, ...patch }, bitmap, W, H));

  function down(e: PointerEvent) {
    (e.target as Element).setPointerCapture(e.pointerId);
    drag.current = { x: e.clientX, y: e.clientY, ox: edit.ox, oy: edit.oy };
  }

  function move(e: PointerEvent) {
    const d = drag.current;
    if (!d) return;
    change({ ox: d.ox + (e.clientX - d.x) / W, oy: d.oy + (e.clientY - d.y) / H });
  }

  function save() {
    if (!bitmap) return;
    try {
      onDone(exportEdit(bitmap, clampEdit(edit, bitmap, W, H), aspect.ratio, kind, !!keepAlpha));
    } catch (e) {
      setProblem(e instanceof Error ? e.message : "Could not save this image");
    }
  }

  async function asIs() {
    setBusy(true);
    try {
      onDone(await fileToImage(source as File, kind));
    } catch (e) {
      setProblem(e instanceof Error ? e.message : "Could not process this image");
      setBusy(false);
    }
  }

  return (
    <div className="modal" role="dialog" aria-modal="true" aria-label="Edit image">
      <div className="modal-card" ref={card}>
        <div className="modal-head">
          <b>{title || "Adjust image"}</b>
          {position && <span className="muted">{position}</span>}
        </div>
        <div className="editor-stage">
          {bitmap ? (
            <canvas ref={canvas} style={{ width: W, height: H }} className="editor-canvas" onPointerDown={down} onPointerMove={move} onPointerUp={() => (drag.current = null)} onPointerCancel={() => (drag.current = null)} />
          ) : (
            <p className="muted">{problem || "Loading…"}</p>
          )}
        </div>
        <p className="hint center">Drag to move. Use the slider to zoom.</p>
        <div className="editor-tools">
          <button type="button" className="btn small" onClick={() => change({ turns: (edit.turns + 3) % 4, ox: 0, oy: 0 })}>
            ⟲ Rotate left
          </button>
          <button type="button" className="btn small" onClick={() => change({ turns: (edit.turns + 1) % 4, ox: 0, oy: 0 })}>
            Rotate right ⟳
          </button>
          <button type="button" className="btn small ghost" onClick={() => setEdit(INITIAL_EDIT)}>
            Reset
          </button>
        </div>
        <label className="zoom">
          <span>Zoom</span>
          <input type="range" min={1} max={3} step={0.01} value={edit.zoom} onChange={(e) => change({ zoom: Number(e.target.value) })} />
        </label>
        {aspectsFor(kind).length > 1 && (
          <div className="aspects" role="group" aria-label="Crop shape">
            {aspectsFor(kind).map((a) => (
              <button key={a.id} type="button" className={a.id === aspect.id ? "on" : ""} onClick={() => { setAspect(a); setEdit((e) => ({ ...e, ox: 0, oy: 0 })); }}>
                {a.label}
              </button>
            ))}
          </div>
        )}
        {problem && bitmap && <p className="err">{problem}</p>}
        <div className="modal-actions">
          <button type="button" className="btn ghost" onClick={onCancel}>
            Cancel
          </button>
          <button type="button" className="btn" disabled={busy || !bitmap} onClick={asIs}>
            Use as is
          </button>
          <button type="button" className="btn primary" disabled={!bitmap} onClick={save}>
            Save
          </button>
        </div>
      </div>
    </div>
  );
}
