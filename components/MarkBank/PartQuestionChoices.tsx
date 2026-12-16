import type { ReactNode } from 'react';
import FrenchQuestionChoices from './FrenchQuestionChoices';
import { isTableRow, partName, splitPartChoices } from './partChoices';

/** One printed question whose tick-box parts share one mark: each part keeps its own
 *  options to tick, under its own words. Marking stays behind the scheme reveal. A part
 *  with nothing to tick (answered in words or a drawing, or its choices printed as
 *  drawings) keeps only its words. A row of a printed tick table whose words are a picture
 *  (a logo) is named by its place in the table, under the printed table. */
export default function PartQuestionChoices({ text, parts, renderText }: {
  text: string;
  parts: { part: string; options: string[] }[];
  renderText: (text: string) => ReactNode;
}) {
  return <>{splitPartChoices(text, parts).map(section => <div key={section.part} className="mb-part-choices">
    {section.text ? renderText(section.text)
      : isTableRow(section.part) && <p className="t-meta" style={{ margin: '8px 0 4px' }}>{partName(section.part)}</p>}
    {section.options.length > 0 && <FrenchQuestionChoices options={section.options} legend={`${partName(section.part)}: select one answer`} compact />}
  </div>)}</>;
}
