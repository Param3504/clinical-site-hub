import { produce } from "immer";
import { lazy, Suspense, type ComponentType, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { HospitalSwitcher } from "./components/HospitalSwitcher";
import { ClientList } from "./components/ClientList";
import { Stepper } from "./components/Stepper";
import { API_URL, ApiError, loadClientDraft, publishClient, saveClientDraft, type ClientRow } from "./lib/api";
import { downloadText } from "./lib/download";
import { prune } from "./lib/prune";
import { sampleClinic } from "./lib/sample";
import { clearDraft, loadDraft, saveDraft } from "./lib/storage";
import { errorMap, validateStep } from "./lib/validation";
import type { Clinic } from "./model/clinic";
import { emptyClinic } from "./model/defaults";
import { STEPS } from "./model/steps";
import { BrandStep } from "./steps/BrandStep";
import { ContactStep } from "./steps/ContactStep";
import { DepartmentsStep } from "./steps/DepartmentsStep";
import { DoctorsStep } from "./steps/DoctorsStep";
import { HospitalsStep } from "./steps/HospitalsStep";
import { PhotosStep } from "./steps/PhotosStep";
import { ServicesStep } from "./steps/ServicesStep";
import { TimingsStep } from "./steps/TimingsStep";
import type { StepProps, Update } from "./steps/types";

const Preview = lazy(() => import("./components/Preview").then((m) => ({ default: m.Preview })));
const ReviewStep = lazy(() => import("./steps/ReviewStep").then((m) => ({ default: m.ReviewStep })));

const STEP_VIEWS: Record<string, ComponentType<StepProps>> = {
  brand: BrandStep,
  contact: ContactStep,
  hospitals: HospitalsStep,
  timings: TimingsStep,
  departments: DepartmentsStep,
  photos: PhotosStep,
  doctors: DoctorsStep,
  services: ServicesStep,
  review: ReviewStep
};

export function App() {
  const [client, setClient] = useState<ClientRow | null>(null);
  const [initial, setInitial] = useState<Clinic | null>(null);
  const [loadError, setLoadError] = useState("");

  async function open(row: ClientRow) {
    setLoadError("");
    try {
      const { data } = await loadClientDraft(row.id);
      setInitial({ ...emptyClinic(), ...data } as Clinic);
      setClient(row);
    } catch (e) {
      setLoadError(e instanceof Error ? e.message : "Could not open this client");
    }
  }

  function close() {
    setClient(null);
    setInitial(null);
  }

  if (!API_URL) return <Editor />;
  if (client && initial) return <Editor key={client.id} remote={{ client, initial, onBack: close }} />;
  return (
    <>
      {loadError && (
        <p className="err banner" role="alert">
          {loadError}
        </p>
      )}
      <ClientList onOpen={open} />
    </>
  );
}

interface Remote {
  client: ClientRow;
  initial: Clinic;
  onBack: () => void;
}

function Editor({ remote }: { remote?: Remote }) {
  const [clinic, setClinic] = useState<Clinic>(remote?.initial ?? emptyClinic());
  const [publishMsg, setPublishMsg] = useState("");
  const [publishing, setPublishing] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [furthest, setFurthest] = useState(0);
  const [hospitalIndex, setHospitalIndex] = useState(0);
  const [completed, setCompleted] = useState<string[]>([]);
  const [showErrors, setShowErrors] = useState(false);
  const [ready, setReady] = useState(false);
  const [saved, setSaved] = useState<"idle" | "saving" | "saved">("idle");
  const [view, setView] = useState<"edit" | "preview">("edit");
  const timer = useRef<ReturnType<typeof setTimeout>>();

  useEffect(() => {
    if (remote) {
      setReady(true);
      return;
    }
    loadDraft().then((d) => {
      if (d) {
        setClinic(d.clinic);
        setStepIndex(d.stepIndex);
        setFurthest(d.furthest);
        setHospitalIndex(Math.min(d.hospitalIndex, d.clinic.hospitals.length - 1));
        setCompleted(d.completed);
      }
      setReady(true);
    });
  }, [remote]);

  useEffect(() => {
    if (!ready) return;
    setSaved("saving");
    clearTimeout(timer.current);
    timer.current = setTimeout(() => {
      if (remote) {
        saveClientDraft(remote.client.id, clinic).then(
          () => setSaved("saved"),
          (e) => {
            setSaved("idle");
            setPublishMsg(e instanceof Error ? `Autosave failed: ${e.message}` : "Autosave failed");
          }
        );
        return;
      }
      saveDraft({ clinic, stepIndex, furthest, hospitalIndex, completed }).then(() => setSaved("saved"));
    }, 600);
    return () => clearTimeout(timer.current);
  }, [ready, remote, clinic, stepIndex, furthest, hospitalIndex, completed]);

  async function publish() {
    if (!remote) return;
    setPublishing(true);
    setPublishMsg("");
    try {
      await saveClientDraft(remote.client.id, clinic);
      const out = await publishClient(remote.client.id);
      setPublishMsg(out.client.site_url ? `Published version ${out.version}: ${out.client.site_url}` : `Published version ${out.version}`);
    } catch (e) {
      setPublishMsg(e instanceof ApiError || e instanceof Error ? e.message : "Publish failed");
    } finally {
      setPublishing(false);
    }
  }

  const update: Update = useCallback((recipe) => setClinic((c) => produce(c, recipe)), []);

  const step = STEPS[stepIndex];
  const issues = useMemo(() => validateStep(step.id, clinic), [step.id, clinic]);
  const errors = useMemo(() => (showErrors ? errorMap(issues) : {}), [showErrors, issues]);
  const blocking = issues.filter((i) => i.level === "error").length;
  const warnings = issues.filter((i) => i.level === "warning");

  const isDone = (id: string) => completed.includes(id);

  function go(index: number) {
    setShowErrors(false);
    setStepIndex(index);
  }

  function next() {
    if (blocking > 0) {
      setShowErrors(true);
      return;
    }
    setCompleted((c) => (c.includes(step.id) ? c : [...c, step.id]));
    const target = Math.min(stepIndex + 1, STEPS.length - 1);
    setFurthest((f) => Math.max(f, target));
    go(target);
  }

  function loadSample() {
    setClinic(sampleClinic());
    setHospitalIndex(0);
    setCompleted(STEPS.slice(0, 8).map((s) => s.id));
    setFurthest(STEPS.length - 1);
    setShowErrors(false);
  }

  async function reset() {
    if (!window.confirm("Start over? This clears everything you have entered.")) return;
    if (!remote) await clearDraft();
    setClinic(emptyClinic());
    setStepIndex(0);
    setFurthest(0);
    setHospitalIndex(0);
    setCompleted([]);
    setShowErrors(false);
  }

  function exportJson() {
    downloadText(`${clinic.slug || "clinic"}.json`, JSON.stringify(prune(clinic), null, 2));
  }

  const View = STEP_VIEWS[step.id];
  const focusId = step.id === "hospitals" || step.id === "timings" || step.id === "departments" || step.id === "photos" || step.id === "doctors" ? clinic.hospitals[hospitalIndex]?.id || "home" : step.id === "services" ? "services" : step.id === "contact" ? "contact" : "home";

  if (!ready) return <div className="boot">Loading…</div>;

  return (
    <div className={`app view-${view}`}>
      <header className="top">
        <div className="logo-mark">+</div>
        <div className="title">
          <b>Clinical Site Hub</b>
          <small>{clinic.brand.name.trim() || "New clinic"}</small>
        </div>
        <span className={`save ${saved}`}>{saved === "saving" ? "Saving…" : saved === "saved" ? "Draft saved" : ""}</span>
        {publishMsg && <span className="publish-msg">{publishMsg}</span>}
        <div className="top-actions">
          {remote && (
            <>
              <button type="button" className="btn ghost" onClick={remote.onBack}>
                All clients
              </button>
              <button type="button" className="btn primary" disabled={publishing} onClick={publish}>
                {publishing ? "Publishing…" : "Publish"}
              </button>
            </>
          )}
          <button type="button" className="btn ghost" onClick={loadSample}>
            Load sample
          </button>
          <button type="button" className="btn ghost" onClick={exportJson}>
            Export JSON
          </button>
          <button type="button" className="btn ghost danger" onClick={reset}>
            Reset
          </button>
        </div>
      </header>
      <div className="mobile-tabs" role="tablist" aria-label="View">
        <button type="button" role="tab" aria-selected={view === "edit"} className={view === "edit" ? "on" : ""} onClick={() => setView("edit")}>
          Edit
        </button>
        <button type="button" role="tab" aria-selected={view === "preview"} className={view === "preview" ? "on" : ""} onClick={() => setView("preview")}>
          Preview
        </button>
      </div>
      <div className="body">
        <aside className="side">
          <Stepper current={stepIndex} furthest={furthest} done={isDone} onSelect={go} />
        </aside>
        <main className="form">
          <div className="form-head">
            <p className="eyebrow">
              Step {stepIndex + 1} of {STEPS.length}
            </p>
            <h1>{step.title}</h1>
            <p className="muted">{step.hint}</p>
          </div>
          {View ? (
            <Suspense fallback={null}>
              <View clinic={clinic} update={update} errors={errors} hospitalIndex={hospitalIndex} setHospitalIndex={setHospitalIndex} />
            </Suspense>
          ) : (
            <div className="soon">
              {step.id !== "review" && (
                <HospitalSwitcher clinic={clinic} index={hospitalIndex} onSelect={setHospitalIndex} />
              )}
              <p>This step is coming in the next increment.</p>
            </div>
          )}
          {warnings.length > 0 && (
            <ul className="warnings">
              {warnings.map((w) => (
                <li key={w.key}>{w.message}</li>
              ))}
            </ul>
          )}
          {showErrors && blocking > 0 && (
            <p className="err banner" role="alert">
              Please fix {blocking} {blocking === 1 ? "field" : "fields"} above to continue.
            </p>
          )}
          <div className="nav">
            <button type="button" className="btn" disabled={stepIndex === 0} onClick={() => go(stepIndex - 1)}>
              Back
            </button>
            <button type="button" className="btn primary" disabled={stepIndex === STEPS.length - 1} onClick={next}>
              Next
            </button>
          </div>
        </main>
        <section className="pane">
          <Suspense fallback={null}>
            <Preview clinic={clinic} focusId={focusId} view={view} />
          </Suspense>
        </section>
      </div>
    </div>
  );
}
