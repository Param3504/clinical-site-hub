import { useEffect, useRef, useState } from "react";
import { buildSrcdoc } from "../lib/preview";
import type { Clinic } from "../model/clinic";

type Device = "desktop" | "tablet" | "mobile";

const WIDTHS: Record<Device, string> = { desktop: "100%", tablet: "820px", mobile: "390px" };

export function Preview({ clinic, focusId }: { clinic: Clinic; focusId: string }) {
  const [doc, setDoc] = useState("");
  const [problem, setProblem] = useState("");
  const [device, setDevice] = useState<Device>("desktop");
  const frame = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      try {
        setDoc(buildSrcdoc(clinic));
        setProblem("");
      } catch (e) {
        setProblem(e instanceof Error ? e.message : "Preview failed");
      }
    }, 350);
    return () => clearTimeout(timer);
  }, [clinic]);

  function focus(instant: boolean) {
    frame.current?.contentWindow?.postMessage({ type: "scroll-to", id: focusId, instant }, "*");
  }

  useEffect(() => {
    focus(false);
  }, [focusId]);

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
      </div>
      <div className="preview-stage">
        {problem ? (
          <p className="err">{problem}</p>
        ) : (
          <iframe ref={frame} title="Site preview" srcDoc={doc} sandbox="allow-scripts allow-modals" style={{ width: WIDTHS[device] }} onLoad={() => focus(true)} />
        )}
      </div>
    </div>
  );
}
