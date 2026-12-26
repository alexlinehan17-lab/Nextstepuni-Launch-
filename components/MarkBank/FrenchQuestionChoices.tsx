import { useId, useState } from 'react';
import './french-rubric.css';

/** The legend over a set that takes more than one answer. */
const severalLegend = (pick: number, options: number) =>
  pick >= options ? 'Select one or more answers' : `Select ${['two', 'three', 'four', 'five', 'six'][pick - 2] ?? pick} answers`;

/** A question whose paper lets the student tick more than one box (`questionChoicesPick`). A second press takes a
 *  pick off; at the full number the rest wait until one is taken off. */
function SeveralChoices({ options, pick }: { options: string[]; pick: number }) {
  const [selected, setSelected] = useState<number[]>([]);
  return <fieldset className="mb-french-choices">
    <legend>{severalLegend(pick, options.length)}</legend>
    {options.map((option, index) => {
      const on = selected.includes(index);
      return <label key={option} className="mb-french-choice" data-selected={on}>
        <input type="checkbox" value={index} checked={on} disabled={!on && selected.length >= pick}
          onChange={() => setSelected(on ? selected.filter(one => one !== index) : [...selected, index])} />
        <span>{option}</span>
      </label>;
    })}
  </fieldset>;
}

/** A paper-side selection only. Scoring remains behind the scheme reveal. */
export default function FrenchQuestionChoices({ pick = 1, ...one }: Parameters<typeof OneChoice>[0] & {
  /** How many answers the paper lets the student tick. */
  pick?: number;
}) {
  return pick > 1 ? <SeveralChoices options={one.options} pick={pick} /> : <OneChoice {...one} />;
}

function OneChoice({ options, legend = 'Select one answer', compact = false }: {
  options: string[];
  legend?: string;
  /** Several sets on one card: smaller rows, and the legend is for screen readers only. */
  compact?: boolean;
}) {
  const group = useId();
  const [selected, setSelected] = useState<number | null>(null);
  return <fieldset className={compact ? 'mb-french-choices mb-french-choices--compact' : 'mb-french-choices'}>
    <legend>{legend}</legend>
    {options.map((option, index) => <label key={option} className="mb-french-choice" data-selected={selected === index}>
      <input type="radio" name={group} value={index} checked={selected === index} onChange={() => setSelected(index)} />
      <span>{option}</span>
    </label>)}
  </fieldset>;
}
