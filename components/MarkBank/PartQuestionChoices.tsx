import type { ReactNode } from 'react';
import FrenchQuestionChoices from './FrenchQuestionChoices';
import { partLabel, splitPartChoices } from './partChoices';

/** One printed question whose tick-box parts share one mark: each part keeps its own
 *  options to tick, under its own words. Marking stays behind the scheme reveal. A part
 *  with nothing to tick (answered in words or a drawing, or its choices printed as
 *  drawings) keeps only its words. */
export default function PartQuestionChoices({ text, parts, renderText }: {
  text: string;
  parts: { part: string; options: string[] }[];
  renderText: (text: string) => ReactNode;
}) {
  return <>{splitPartChoices(text, parts).map(section => <div key={section.part} className="mb-part-choices">
    {renderText(section.text)}
    {section.options.length > 0 && <FrenchQuestionChoices options={section.options} legend={`Part ${partLabel(section.part)}: select one answer`} compact />}
  </div>)}</>;
}
