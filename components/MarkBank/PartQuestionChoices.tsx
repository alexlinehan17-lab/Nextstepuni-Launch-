import type { ReactNode } from 'react';
import FrenchQuestionChoices from './FrenchQuestionChoices';
import { splitPartChoices } from './partChoices';

/** One printed question whose tick-box parts share one mark: each part keeps its own
 *  options to tick, under its own words. Marking stays behind the scheme reveal. */
export default function PartQuestionChoices({ text, parts, renderText }: {
  text: string;
  parts: { part: string; options: string[] }[];
  renderText: (text: string) => ReactNode;
}) {
  return <>{splitPartChoices(text, parts).map(section => <div key={section.part} className="mb-part-choices">
    {renderText(section.text)}
    <FrenchQuestionChoices options={section.options} legend={`Part (${section.part}): select one answer`} compact />
  </div>)}</>;
}
