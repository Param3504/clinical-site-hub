import { useEffect, useMemo, useRef, useState } from "react";
import { toSiteConfig } from "../../../core/index.mjs";
import { buildSrcdoc } from "../lib/preview";
import type { Clinic } from "../model/clinic";

type Device = "desktop" | "tablet" | "mobile";

const WIDTHS: Record<Device, string> = { desktop: "100%", tablet: "820px", mobile: "390px" };

export function Preview({ clinic, focusId, view }: { clinic: Clinic; focusId: string; view: string }) {
  const [problem, setProblem] = useState("");
  const [device, setDevice] = useState<Device>("desktop");
  const frame = useRef<HTMLIFrameElement>(null);
  const latest = useRef(clinic);
  const loaded = useRef(false);
  const initial = useMemo(() => buildSrcdoc(clinic), []);

  function send(message: unknown) {
    frame.current?.contentWindow?.postMessage(message, "*");
  }

  function push() {
    try {
      send({ type: "config", config: toSiteConfig(latest.current) });
      setProblem("");
    } catch (e) {
      setProblem(e instanceof Error ? e.message : "Preview failed");
    }
  }

  useEffect(() => {
    latest.current = clinic;
    if (!loaded.current) return;
    const timer = setTimeout(push, 250);
    return () => clearTimeout(timer);
  }, [clinic]);

  useEffect(() => {
    send({ type: "scroll-to", id: focusId, instant: true });
  }, [focusId, view]);

  function openInTab() {
    const url = URL.createObjectURL(new Blob([buildSrcdoc(latest.current)], { type: "text/html" }));
    window.open(url, "_blank");
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }

  return (
    <div className="preview">
      <div className="preview-bar">
        <b>Live preview</b>
        <div className="devices" role="group" aria-label="Preview size">
          {(["desktop", "tablet", "mobile"] as Device[]).map((d) => (
            <button key={d} type="button" className={d === device ? "on" : ""} onClick={() => setDevice(d)}>
              {d}
            </button>
          ))}
        </div>
        <button type="button" className="btn small" onClick={openInTab}>
          Open in new tab ↗
        </button>
      </div>
      {problem && <p className="err preview-err">{problem}</p>}
      <div className="preview-stage">
        <iframe
          ref={frame}
          title="Site preview"
          srcDoc={initial}
          sandbox="allow-scripts allow-modals"
          style={{ width: WIDTHS[device] }}
          onLoad={() => {
            loaded.current = true;
            push();
            send({ type: "scroll-to", id: focusId, instant: true });
          }}
        />
      </div>
    </div>
  );
}
