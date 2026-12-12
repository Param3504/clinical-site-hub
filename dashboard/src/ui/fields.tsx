import { ReactNode, useId } from "react";
import { ACCENTS } from "../model/defaults";

interface ShellProps {
  label: string;
  hint?: string;
  error?: string;
  required?: boolean;
  className?: string;
}

function Shell({ label, hint, error, required, className, htmlFor, children }: ShellProps & { htmlFor: string; children: ReactNode }) {
  return (
    <div className={`field${error ? " has-error" : ""}${className ? ` ${className}` : ""}`}>
      <label htmlFor={htmlFor}>
        {label}
        {required && <span className="req"> *</span>}
      </label>
      {children}
      {hint && !error && <p className="hint">{hint}</p>}
      {error && (
        <p className="err" role="alert">
          {error}
        </p>
      )}
    </div>
  );
}

export function TextField(props: ShellProps & { value: string | undefined; onChange: (v: string) => void; placeholder?: string; type?: string; list?: string; maxLength?: number }) {
  const id = useId();
  return (
    <Shell {...props} htmlFor={id}>
      <input id={id} type={props.type || "text"} value={props.value ?? ""} placeholder={props.placeholder} list={props.list} maxLength={props.maxLength} onChange={(e) => props.onChange(e.target.value)} />
    </Shell>
  );
}

export function TextAreaField(props: ShellProps & { value: string | undefined; onChange: (v: string) => void; placeholder?: string; rows?: number; maxLength?: number }) {
  const id = useId();
  const length = (props.value || "").length;
  return (
    <Shell {...props} htmlFor={id}>
      <textarea id={id} rows={props.rows || 4} value={props.value ?? ""} placeholder={props.placeholder} maxLength={props.maxLength} onChange={(e) => props.onChange(e.target.value)} />
      {props.maxLength && (
        <span className="counter">
          {length}/{props.maxLength}
        </span>
      )}
    </Shell>
  );
}

export function NumberField(props: ShellProps & { value: number | undefined; onChange: (v: number | undefined) => void; placeholder?: string; min?: number; max?: number }) {
  const id = useId();
  return (
    <Shell {...props} htmlFor={id}>
      <input
        id={id}
        type="number"
        inputMode="numeric"
        min={props.min}
        max={props.max}
        value={props.value ?? ""}
        placeholder={props.placeholder}
        onChange={(e) => props.onChange(e.target.value === "" ? undefined : Number(e.target.value))}
      />
    </Shell>
  );
}

export function ColorField(props: ShellProps & { value: string | undefined; onChange: (v: string) => void }) {
  const id = useId();
  const value = props.value || ACCENTS[0];
  return (
    <Shell {...props} htmlFor={id}>
      <div className="color-row">
        <input id={id} type="color" value={value} onChange={(e) => props.onChange(e.target.value)} />
        <code>{value}</code>
        <div className="swatches">
          {ACCENTS.map((c) => (
            <button key={c} type="button" className={`swatch${c === value ? " on" : ""}`} style={{ background: c }} aria-label={`Use ${c}`} onClick={() => props.onChange(c)} />
          ))}
        </div>
      </div>
    </Shell>
  );
}

export function CheckField({ label, hint, checked, onChange }: { label: string; hint?: string; checked: boolean; onChange: (v: boolean) => void }) {
  const id = useId();
  return (
    <div className="field check">
      <input id={id} type="checkbox" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <label htmlFor={id}>
        {label}
        {hint && <span className="hint"> {hint}</span>}
      </label>
    </div>
  );
}

export function Group({ title, hint, children }: { title: string; hint?: string; children: ReactNode }) {
  return (
    <section className="group">
      <h3>{title}</h3>
      {hint && <p className="muted">{hint}</p>}
      <div className="group-body">{children}</div>
    </section>
  );
}

export function Row({ children }: { children: ReactNode }) {
  return <div className="row">{children}</div>;
}
