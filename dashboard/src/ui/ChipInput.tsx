import { KeyboardEvent, useId, useState } from "react";

interface Props {
  label: string;
  hint?: string;
  value: string[] | undefined;
  onChange: (value: string[]) => void;
  suggestions?: string[];
  placeholder?: string;
  error?: string;
  required?: boolean;
}

export function ChipInput({ label, hint, value, onChange, suggestions = [], placeholder, error, required }: Props) {
  const id = useId();
  const [text, setText] = useState("");
  const items = value || [];

  function add(raw: string) {
    const parts = raw.split(",").map((t) => t.trim()).filter(Boolean);
    if (!parts.length) return;
    const next = [...items];
    parts.forEach((p) => {
      if (!next.some((x) => x.toLowerCase() === p.toLowerCase())) next.push(p);
    });
    onChange(next);
    setText("");
  }

  function key(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === "Enter" || e.key === ",") {
      e.preventDefault();
      add(text);
    } else if (e.key === "Backspace" && !text && items.length) {
      onChange(items.slice(0, -1));
    }
  }

  const free = suggestions.filter((s) => !items.some((x) => x.toLowerCase() === s.toLowerCase()));

  return (
    <div className={`field${error ? " has-error" : ""}`}>
      <label htmlFor={id}>
        {label}
        {required && <span className="req"> *</span>}
      </label>
      <div className="chips">
        {items.map((item) => (
          <span key={item} className="chip">
            {item}
            <button type="button" aria-label={`Remove ${item}`} onClick={() => onChange(items.filter((x) => x !== item))}>
              ×
            </button>
          </span>
        ))}
        <input id={id} value={text} placeholder={items.length ? "" : placeholder || "Type and press Enter"} onChange={(e) => setText(e.target.value)} onKeyDown={key} onBlur={() => add(text)} />
      </div>
      {free.length > 0 && (
        <div className="suggest">
          {free.slice(0, 10).map((s) => (
            <button key={s} type="button" onClick={() => add(s)}>
              + {s}
            </button>
          ))}
        </div>
      )}
      {hint && !error && <p className="hint">{hint}</p>}
      {error && <p className="err" role="alert">{error}</p>}
    </div>
  );
}
