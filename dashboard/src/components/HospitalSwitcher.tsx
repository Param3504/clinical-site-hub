import type { Clinic } from "../model/clinic";

interface Props {
  clinic: Clinic;
  index: number;
  onSelect: (index: number) => void;
  onAdd?: () => void;
  onRemove?: () => void;
}

export function HospitalSwitcher({ clinic, index, onSelect, onAdd, onRemove }: Props) {
  return (
    <div className="switcher" role="tablist" aria-label="Hospitals">
      {clinic.hospitals.map((h, i) => (
        <button key={`${h.id}-${i}`} type="button" role="tab" aria-selected={i === index} className={`tab${i === index ? " on" : ""}`} onClick={() => onSelect(i)}>
          <span className="swatch-dot" style={{ background: h.accent || "#0f766e" }} />
          {h.name.trim() || `Hospital ${i + 1}`}
        </button>
      ))}
      {onAdd && (
        <button type="button" className="tab add" onClick={onAdd}>
          + Add hospital
        </button>
      )}
      {onRemove && clinic.hospitals.length > 1 && (
        <button type="button" className="tab remove" onClick={onRemove}>
          Remove this hospital
        </button>
      )}
    </div>
  );
}
