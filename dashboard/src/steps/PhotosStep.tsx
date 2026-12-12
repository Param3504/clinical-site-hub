import type { Draft } from "immer";
import { fileToImage } from "../lib/image";
import type { Hospital, Image } from "../model/clinic";
import { Group } from "../ui/fields";
import { HospitalPick } from "./HospitalPick";
import type { StepProps } from "./types";
import { useRef, useState } from "react";

const MAX = 8;

export function PhotosStep(props: StepProps) {
  const { clinic, update, errors, hospitalIndex: i } = props;
  const h = clinic.hospitals[i];
  const input = useRef<HTMLInputElement>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState("");
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));

  async function addFiles(files: FileList | null) {
    if (!files) return;
    setBusy(true);
    setProblem("");
    const room = MAX - h.gallery.length;
    const added: Image[] = [];
    for (const file of Array.from(files).slice(0, room)) {
      try {
        const img = await fileToImage(file, "photo");
        added.push({ ...img, alt: file.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ") });
      } catch (e) {
        setProblem(e instanceof Error ? e.message : "Could not read an image");
      }
    }
    if (files.length > room) setProblem(`Only ${MAX} photos are allowed. Extra files were skipped.`);
    if (added.length) set((x) => void x.gallery.push(...added));
    setBusy(false);
    if (input.current) input.current.value = "";
  }

  function move(k: number, to: number) {
    set((x) => {
      const [item] = x.gallery.splice(k, 1);
      x.gallery.splice(to, 0, item);
    });
  }

  const err = errors[`hospital.${i}.gallery`] || problem;

  return (
    <>
      <HospitalPick {...props} />
      <Group title="Hospital photos" hint="Upload 3 to 4 photos. The first photo is the banner on the site, so put the best one first.">
        <div className="gallery">
          {h.gallery.map((img, k) => (
            <div key={k} className="shot">
              <img src={img.src} alt={img.alt || `Photo ${k + 1}`} />
              {k === 0 && <span className="badge">Banner</span>}
              <input className="alt" value={img.alt} placeholder="Describe this photo" aria-label="Photo description" onChange={(e) => set((x) => void (x.gallery[k].alt = e.target.value))} />
              <div className="shot-actions">
                <button type="button" disabled={k === 0} onClick={() => move(k, k - 1)} aria-label="Move earlier">
                  ←
                </button>
                <button type="button" disabled={k === h.gallery.length - 1} onClick={() => move(k, k + 1)} aria-label="Move later">
                  →
                </button>
                <button type="button" onClick={() => set((x) => void x.gallery.splice(k, 1))}>
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
        <div className={`field${err ? " has-error" : ""}`}>
          <button type="button" className="btn" disabled={busy || h.gallery.length >= MAX} onClick={() => input.current?.click()}>
            {busy ? "Processing…" : h.gallery.length ? "Add more photos" : "Choose photos"}
          </button>
          <input ref={input} type="file" accept="image/*" multiple hidden onChange={(e) => void addFiles(e.target.files)} />
          {err && <p className="err" role="alert">{err}</p>}
        </div>
      </Group>
    </>
  );
}
