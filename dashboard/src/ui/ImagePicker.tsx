import { DragEvent, useId, useRef, useState } from "react";
import { fileToImage, ImageKind } from "../lib/image";
import { ImageEditor } from "./ImageEditor";
import type { Image } from "../model/clinic";

interface Props {
  label: string;
  hint?: string;
  value: Image | undefined;
  onChange: (value: Image | undefined) => void;
  kind?: ImageKind;
  error?: string;
  required?: boolean;
}

export function ImagePicker({ label, hint, value, onChange, kind = "photo", error, required }: Props) {
  const id = useId();
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [pending, setPending] = useState<Blob | null>(null);
  const [problem, setProblem] = useState("");
  const [over, setOver] = useState(false);

  async function pick(file: File | undefined) {
    if (!file) return;
    setBusy(true);
    setProblem("");
    try {
      if (file.size > 20 * 1024 * 1024) throw new Error("This image is larger than 20 MB");
      if (file.type === "image/svg+xml") {
        const image = await fileToImage(file, kind);
        onChange({ ...image, alt: value?.alt || "" });
      } else if (file.type.startsWith("image/")) {
        setPending(file);
      } else {
        throw new Error("Please choose an image file");
      }
    } catch (e) {
      setProblem(e instanceof Error ? e.message : "Could not read this image");
    } finally {
      setBusy(false);
      if (input.current) input.current.value = "";
    }
  }

  function drop(e: DragEvent) {
    e.preventDefault();
    setOver(false);
    void pick(e.dataTransfer.files[0]);
  }

  const shown = error || problem;

  return (
    <div className={`field${shown ? " has-error" : ""}`}>
      <label htmlFor={id}>
        {label}
        {required && <span className="req"> *</span>}
      </label>
      <div
        className={`dropzone${over ? " over" : ""}${value ? " filled" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={drop}
      >
        {value ? <img className={`thumb ${kind}`} src={value.src} alt={value.alt || label} /> : <span className="placeholder">{busy ? "Processing…" : "Drop an image here or choose a file"}</span>}
        <div className="actions">
          <button type="button" className="btn small" onClick={() => input.current?.click()} disabled={busy}>
            {value ? "Replace" : "Choose file"}
          </button>
          {value && (
            <button type="button" className="btn small" onClick={async () => setPending(await (await fetch(value.src)).blob())}>
              Edit
            </button>
          )}
          {value && (
            <button type="button" className="btn small ghost" onClick={() => onChange(undefined)}>
              Remove
            </button>
          )}
        </div>
        <input id={id} ref={input} type="file" accept="image/*" hidden onChange={(e) => void pick(e.target.files?.[0])} />
      </div>
      {pending && (
        <ImageEditor
          source={pending}
          kind={kind}
          title={label}
          keepAlpha={kind !== "photo" && pending.type !== "image/jpeg"}
          onCancel={() => setPending(null)}
          onDone={(image) => {
            onChange({ ...image, alt: value?.alt || "" });
            setPending(null);
          }}
        />
      )}
      {hint && !shown && <p className="hint">{hint}</p>}
      {shown && (
        <p className="err" role="alert">
          {shown}
        </p>
      )}
    </div>
  );
}
