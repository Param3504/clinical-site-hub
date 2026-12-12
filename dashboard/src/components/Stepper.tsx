import { STEPS } from "../model/steps";

interface Props {
  current: number;
  furthest: number;
  done: (id: string) => boolean;
  onSelect: (index: number) => void;
}

export function Stepper({ current, furthest, done, onSelect }: Props) {
  return (
    <nav className="stepper" aria-label="Steps">
      <ol>
        {STEPS.map((step, i) => {
          const complete = done(step.id);
          const locked = i > furthest;
          const state = i === current ? "current" : complete ? "done" : locked ? "locked" : "open";
          return (
            <li key={step.id} className={`step ${state}`}>
              <button type="button" disabled={locked} ref={i === current ? (el) => el?.scrollIntoView({ block: "nearest", inline: "center" }) : undefined} onClick={() => onSelect(i)} aria-current={i === current ? "step" : undefined}>
                <span className="dot">{complete && i !== current ? "✓" : i + 1}</span>
                <span className="text">
                  <b>{step.title}</b>
                  <small>{step.hint}</small>
                </span>
              </button>
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
