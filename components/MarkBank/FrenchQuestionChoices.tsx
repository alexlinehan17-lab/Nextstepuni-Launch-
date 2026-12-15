import { useId, useState } from 'react';
import './french-rubric.css';

/** A paper-side selection only. Scoring remains behind the scheme reveal. */
export default function FrenchQuestionChoices({ options, legend = 'Select one answer', compact = false }: {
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
