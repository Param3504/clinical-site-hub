import type { Draft } from "immer";
import { ImageEditor } from "../ui/ImageEditor";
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
  const [problem, setProblem] = useState("");
  const set = (recipe: (draft: Draft<Hospital>) => void) => update((d) => recipe(d.hospitals[i]));

  const [queue, setQueue] = useState<Blob[]>([]);
  const [editing, setEditing] = useState<number | null>(null);
  const [editSource, setEditSource] = useState<Blob | null>(null);

  function addFiles(files: FileList | null) {
    if (!files) return;
    setProblem("");
    const room = MAX - h.gallery.length;
    const picked = Array.from(files).filter((f) => f.type.startsWith("image/"));
    if (picked.length > room) setProblem(`Only ${MAX} photos are allowed. Extra files were skipped.`);
    setQueue(picked.slice(0, room));
    if (input.current) input.current.value = "";
  }

  function finish(image: Image) {
    if (editing !== null) {
      const k = editing;
      set((x) => void (x.gallery[k] = { ...image, alt: x.gallery[k].alt }));
      setEditing(null);
      setEditSource(null);
      return;
    }
    const file = queue[0] as File;
    const alt = (file.name || "").replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ");
    set((x) => void x.gallery.push({ ...image, alt }));
    setQueue((q) => q.slice(1));
  }

  function cancel() {
    if (editing !== null) {
      setEditing(null);
      setEditSource(null);
    } else setQueue((q) => q.slice(1));
  }

  async function edit(k: number) {
    setEditSource(await (await fetch(h.gallery[k].src)).blob());
    setEditing(k);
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
                <button type="button" onClick={() => void edit(k)}>
                  Edit
                </button>
                <button type="button" onClick={() => set((x) => void x.gallery.splice(k, 1))}>
                  Remove
                </button>
              </div>
            </div>
          ))}
        </div>
        <div className={`field${err ? " has-error" : ""}`}>
          <button type="button" className="btn" disabled={h.gallery.length >= MAX} onClick={() => input.current?.click()}>
            {h.gallery.length ? "Add more photos" : "Choose photos"}
          </button>
          <input ref={input} type="file" accept="image/*" multiple hidden onChange={(e) => addFiles(e.target.files)} />
          {err && <p className="err" role="alert">{err}</p>}
        </div>
      </Group>
      {(editSource || queue.length > 0) && (
        <ImageEditor
          key={editing !== null ? `edit-${editing}` : `new-${queue.length}`}
          source={editSource || queue[0]}
          kind="photo"
          title={editing !== null ? `Edit photo ${editing + 1}` : "Adjust photo"}
          position={editing === null && queue.length > 1 ? `${queue.length} left` : undefined}
          onDone={finish}
          onCancel={cancel}
        />
      )}
    </>
  );
}
