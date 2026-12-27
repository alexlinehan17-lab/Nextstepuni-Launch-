/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The revealed side of a French card. Listening, reading and cloze cards whose
 * scheme is cut into rows (cards/french/answers.ts) show each priced answer as
 * a button carrying its marks; a card the parser could not cut shows its
 * lifted lines as a list over the permitted marks; writing cards place each
 * criterion on its band. The scheme's section rules sit folded under the
 * answers, where a student who wants them can open them.
 */
import React from 'react';
import type { FrenchAllocation, FrenchAnswerRow, FrenchCriterion, FrenchRubric, SecRubricCard } from '../../types/markBank';
import {
  FRENCH_ATTEMPT_ID,
  frenchCriterionMark,
  frenchMarks,
  frenchRowClaimed,
  frenchRowScoreId,
  segmentDeductionId,
  frenchRowValue,
  frenchScoreId,
  frenchShortId,
  frenchShortSwitchId,
  lowerScaleActive,
  rubricLanguage,
  type FrenchScoreId,
  type FrenchScores,
} from './frenchRubric';
import { ClaimDirections, ClaimPart, ClaimRow, MarkStrip } from './ClaimRows';
import './french-rubric.css';
import { bandMarksLabel } from './bandMarks';

/** A list marker on a lifted scheme line, for the fallback list only. */
const MARKER = /^[•\-–−‑*∗➢]\s*/;
/** Up to this many permitted marks are buttons; longer ladders take a slider. */
const STRIP_MAX = 16;
/** Some labels are the scheme's whole instruction ("Mark Ex 5 marks in line with the table
 *  below."). Those read "Your mark" on the row, and their accessible name is the instruction
 *  alone, without a trailing " mark". The scheme does not always print the full stop
 *  ("Mark by impression Ex 16 marks") or the word marks ("Mark by impression Ex 10"), and a
 *  card whose scheme prints no instruction is labelled plain "Mark": any label that opens
 *  with the word Mark is one of these. So is a printed question ("Qu’est-ce que tu aimes manger ?"). */
const isSentence = (label: string) => /^Mark\b|(?:[.?]|\bEx \d+ marks?)$/.test(label.trim());
const markName = (label: string) => isSentence(label) ? label : `${label} mark`;

const answerCaption = (allocation: FrenchAllocation): string => {
  if (allocation.ladder) {
    return allocation.ladder.map((marks, index) => `${index + 1} right earns ${marks}m`).join(' · ');
  }
  if (allocation.scoring === 'higher-segment-both') {
    return 'Two details. Claim the row for each; the scheme awards the higher detail’s mark to both.';
  }
  if (allocation.count > 1) return `The task asks for ${allocation.count} details: claim up to ${allocation.count} rows.`;
  return 'Claim the row that matches what you wrote.';
};

const FrenchAnswerRows: React.FC<{
  allocation: FrenchAllocation;
  scores: FrenchScores;
  onScore: (id: FrenchScoreId, marks: number) => void;
}> = ({ allocation, scores, onScore }) => {
  const positive = allocation.rows.filter(row => row.marks >= 0);
  const deductions = allocation.rows.filter(row => row.marks < 0);
  const details = positive.filter(row => frenchRowClaimed(row, scores));
  const perDetail = allocation.scoring === 'higher-segment-both' && deductions.length > 0;
  const claimedCount = details.length;
  const full = claimedCount >= allocation.count;
  const groups: { part?: string; rows: FrenchAnswerRow[] }[] = [];
  for (const row of positive) {
    const last = groups[groups.length - 1];
    if (last && last.part === row.part) last.rows.push(row);
    else groups.push({ part: row.part, rows: [row] });
  }
  const renderRow = (row: FrenchAnswerRow, tone: 'full' | 'partial' | 'deduction') => {
    const id = frenchRowScoreId(row.id);
    const claimed = frenchRowClaimed(row, scores);
    const value = frenchRowValue(row, scores);
    return (
      <ClaimRow
        key={row.id}
        text={row.text}
        marks={allocation.ladder ? undefined : row.marks}
        steps={row.steps}
        claimed={claimed}
        value={value}
        tone={tone}
        disabled={tone !== 'deduction' && full && !claimed}
        onToggle={() => onScore(id, claimed ? 0 : 1)}
        onStep={step => onScore(id, value === step ? 0 : Math.abs(step))}
      />
    );
  };
  return (
    <div className="mb-french-answers">
      <p className="mb-french-caption">{answerCaption(allocation)}</p>
      {groups.map((group, index) => (
        <div className="mb-french-group" key={`${group.part ?? ''}-${index}`}>
          {group.part && <ClaimPart label={group.part} />}
          {group.rows.map(row => renderRow(row, row.partial ? 'partial' : 'full'))}
        </div>
      ))}
      {perDetail && !details.length && (
        <ClaimDirections title="Deductions for each detail" notes={deductions.map(row => row.text + ' (' + row.marks + ')')} />
      )}
      {perDetail && details.map(answer => (
        <div className="mb-french-group" key={answer.id}>
          <span className="mb-claim-tag">Deductions for this detail</span>
          <ClaimPart prompt={answer.text} />
          {deductions.map(row => renderRow({
            ...row, id: segmentDeductionId(answer.id, row.id),
          }, 'deduction'))}
        </div>
      ))}
      {!perDetail && deductions.length > 0 && (
        <div className="mb-french-group">
          <span className="mb-claim-tag">Deductions the scheme prints</span>
          {deductions.map(row => renderRow(row, 'deduction'))}
        </div>
      )}
      <ClaimDirections notes={allocation.directions} />
    </div>
  );
};

/** The lifted lines as a list when they could not be cut into rows. */
const GuideList: React.FC<{ lines: readonly string[] }> = ({ lines }) => (
  <ul className="mb-french-guide">
    {lines.map((line, index) => {
      const marker = MARKER.exec(line);
      return marker
        ? <li key={index} className="mb-french-guide-answer"><span aria-hidden="true">{marker[0].trim()}</span><span dir="auto">{line.slice(marker[0].length)}</span></li>
        : <li key={index} className="mb-french-guide-note" dir="auto">{line}</li>;
    })}
  </ul>
);

const CriterionMarks: React.FC<{
  criterion: FrenchCriterion;
  selected: number | undefined;
  disabled: boolean;
  onSelect: (mark: number) => void;
}> = ({ criterion, selected, disabled, onSelect }) => {
  if (criterion.permittedMarks.length <= STRIP_MAX) {
    return <MarkStrip label={criterion.label} name={markName(criterion.label)} marks={criterion.permittedMarks} selected={selected} disabled={disabled} onSelect={onSelect} />;
  }
  return (
    <div className="mb-french-slider">
      <div>
        <span>{selected === undefined ? 'No mark selected' : 'Mark selected'}</span>
        <strong>{selected ?? '—'}</strong>
      </div>
      <input
        type="range"
        min={0}
        max={criterion.maxMarks}
        step={1}
        value={selected ?? 0}
        disabled={disabled}
        aria-label={markName(criterion.label)}
        aria-valuetext={selected === undefined ? 'No mark selected' : `${selected} marks`}
        onChange={event => onSelect(Number(event.currentTarget.value))}
      />
      <div className="mb-french-slider-ends"><span>0</span><span>{criterion.maxMarks}</span></div>
      <MarkStrip label={criterion.label} name={markName(criterion.label)} marks={[0]} selected={selected} disabled={disabled} onSelect={onSelect} />
    </div>
  );
};

/** A line the scheme marks by counting items at a printed rate (Music
 *  Composing Section B's bass notes and chords): the student sets how many
 *  they got right and the line shows the marks that count earns. The stored
 *  score is the mark (count x rate), one of the criterion's permittedMarks,
 *  so it is scored like every other criterion. */
const CountedMarks: React.FC<{
  criterion: FrenchCriterion;
  selected: number | undefined;
  disabled: boolean;
  onSelect: (mark: number) => void;
}> = ({ criterion, selected, disabled, onSelect }) => {
  const { rate, items } = criterion.counted!;
  const count = Math.round((selected ?? 0) / rate);
  const set = (next: number) => onSelect(Math.max(0, Math.min(items, next)) * rate);
  return (
    <div className="mb-french-count">
      <div className="mb-french-count-readout" aria-live="polite">
        <span>Items right</span>
        <strong>{selected === undefined ? 'Not selected' : `${count} of ${items}`}</strong>
        {selected !== undefined && <span>{count} x {rate} = {selected} {selected === 1 ? 'mark' : 'marks'}</span>}
      </div>
      <div className="mb-french-count-controls">
        <button type="button" disabled={disabled || count <= 0} aria-label="One fewer item right" onClick={() => set(count - 1)}>−</button>
        <input
          type="range"
          min={0}
          max={items}
          step={1}
          value={count}
          disabled={disabled}
          aria-label={`Number of items right, out of ${items}`}
          aria-valuetext={selected === undefined ? 'No count selected' : `${count} of ${items}`}
          onChange={event => set(Number(event.currentTarget.value))}
        />
        <button type="button" disabled={disabled || count >= items} aria-label="One more item right" onClick={() => set(count + 1)}>+</button>
      </div>
      <div className="mb-french-slider-ends"><span>0</span><span>{items}</span></div>
      <MarkStrip label={criterion.label} name={markName(criterion.label)} marks={[0]} selected={selected} disabled={disabled} onSelect={onSelect} />
    </div>
  );
};

export default function FrenchRubricPanel({ card, scores, onScore }: {
  card: SecRubricCard & { rubric: FrenchRubric };
  scores: FrenchScores;
  onScore: (id: FrenchScoreId, marks: number) => void;
}) {
  const { rubric } = card;
  const attempted = scores[FRENCH_ATTEMPT_ID] === 1;
  const guided = !!rubric.answerGuide?.length;
  const allocation = rubric.allocation;
  const selectedCriterionMark = (criterion: FrenchCriterion): number | undefined => {
    if (criterion.requiresAttempt && !attempted) return undefined;
    if (criterion.zeroWhenZero && (scores[frenchScoreId(criterion.zeroWhenZero)] ?? 0) === 0) return undefined;
    const placed = scores[frenchScoreId(criterion.id)];
    const permitted = criterion.lowerScale && lowerScaleActive(rubric.criteria, criterion, scores)
      ? criterion.lowerScale.permittedMarks : criterion.permittedMarks;
    return placed !== undefined && permitted.includes(placed) ? placed : undefined;
  };
  const hasPlacement = allocation
    ? allocation.rows.some(row => {
      const placed = scores[frenchRowScoreId(row.id)];
      return placed !== undefined && (row.steps ?? [0, 1]).includes(row.steps && row.marks < 0 ? -placed : placed);
    })
    : rubric.criteria.some(criterion => selectedCriterionMark(criterion) !== undefined);
  return <div className="mb-french-rubric">
    <p className="mb-french-eyebrow">SEC {rubricLanguage(card.subjectId)} marking scheme</p>
    <h3>{allocation ? 'Claim each answer you gave, as the scheme prices it.' : 'Assess your response'}</h3>
    {!guided && rubric.taskRequirements.length > 0 && <ul className="mb-french-requirements">
      {rubric.taskRequirements.map((text, index) => <li key={index} dir="auto">{text}</li>)}
    </ul>}
    {allocation && <FrenchAnswerRows allocation={allocation} scores={scores} onScore={onScore} />}
    {!allocation && rubric.answerGuide && <section className="mb-french-answer-guide" aria-label="Accepted answers and partial credit">
      <p className="mb-french-caption">Accepted answers and partial credit, as the scheme prints them.</p>
      <GuideList lines={rubric.answerGuide} />
    </section>}
    {rubric.criteria.some(criterion => criterion.requiresAttempt) &&
      <button type="button" className="mb-french-attempt" aria-pressed={attempted}
        onClick={() => onScore(FRENCH_ATTEMPT_ID, attempted ? 0 : 1)}>
        {attempted ? 'Attempt recorded' : 'Confirm a communicative task was attempted'}
      </button>}
    {!allocation && rubric.criteria.map(criterion => {
      const id = frenchScoreId(criterion.id);
      const gate = criterion.zeroWhenZero ? rubric.criteria.find(other => other.id === criterion.zeroWhenZero) : undefined;
      const gated = !!gate && (scores[frenchScoreId(gate.id)] ?? 0) === 0;
      const attemptBlocked = !!criterion.requiresAttempt && !attempted;
      const disabled = attemptBlocked || gated;
      // A printed lower scale ("Lower E") replaces the criterion's own marks
      // and bands while its rule applies; every other criterion is as it was.
      const lower = criterion.lowerScale;
      const lowered = lowerScaleActive(rubric.criteria, criterion, scores);
      const scale: FrenchCriterion = lower && lowered
        ? { ...criterion, maxMarks: lower.maxMarks, permittedMarks: lower.permittedMarks, bands: lower.bands }
        : criterion;
      const selected = selectedCriterionMark(criterion);
      const content = lower ? lower.contentCriteria.reduce((sum, other) => {
        const named = rubric.criteria.find(k => k.id === other);
        return sum + (named ? frenchCriterionMark(rubric.criteria, named, scores) : 0);
      }, 0) : 0;
      // One "under N words" switch serves the card (frenchShortSwitchId): the
      // printed rule and its button sit once, under the first criterion with a
      // word count, and every lowered criterion reads it (each German and
      // Italian criterion is its own switch). A scale switched on by the word
      // count alone reports the switch, not a content total.
      const shortId = frenchShortSwitchId(rubric.criteria, criterion);
      const short = lower ? scores[shortId] === 1 : false;
      const hasSwitch = shortId === frenchShortId(criterion.id);
      const switchLabel = rubric.criteria.find(k => frenchShortId(k.id) === shortId)?.label;
      const wordsOnly = !!lower && lower.contentCriteria.length === 0;
      return <section key={criterion.id} className="mb-french-criterion">
        <div className="mb-french-criterion-heading"><h4>{criterion.label}</h4><span>/ {scale.maxMarks}</span></div>
        {criterion.guidance.map((text, index) => <p key={index} dir="auto">{text}</p>)}
        {attemptBlocked && <p>Language marks require an attempted communicative task.</p>}
        {gated && !attemptBlocked && <p>{criterion.label} marks require a {gate!.label} mark above 0.</p>}
        {lower && <div className="mb-french-lower" aria-live="polite">
          {hasSwitch && <p className="mb-french-lower-rule">{lower.rule}</p>}
          {lower.wordsUnder !== undefined && hasSwitch && <button type="button" className="mb-french-attempt" aria-pressed={short}
            onClick={() => onScore(shortId, short ? 0 : 1)}>
            {short ? `Recorded: my answer is under ${lower.wordsUnder} words` : `My answer is under ${lower.wordsUnder} words`}
          </button>}
          <p className="mb-french-lower-status">
            <strong>{lowered ? `${lower.label} scale applies` : 'Full scale applies'}</strong>
            {wordsOnly
              ? ` · ${short ? `your answer is under ${lower.wordsUnder} words` : `you have not said your answer is under ${lower.wordsUnder} words`}${hasSwitch ? '' : ` (set under ${switchLabel})`}. `
              : ` · your content marks add to ${content}${short ? ', and your answer is under ' + lower.wordsUnder + ' words' : ''}. `}
            {lowered ? `${criterion.label} is placed out of ${lower.maxMarks}.` : `${criterion.label} is placed out of ${criterion.maxMarks}.`}
          </p>
        </div>}
        {scale.bands?.map(band => <div key={band.label + band.marks[0]} className="mb-french-band">
          <strong>{band.label} · {bandMarksLabel(band.marks)}</strong>
          <ul>{band.guidance.map((text, index) => <li key={index} dir="auto">{text}</li>)}</ul>
        </div>)}
        <div className="mb-french-score">
          <span>{criterion.counted ? 'Count the items you got right' : isSentence(criterion.label) ? 'Your mark' : `${criterion.label} mark`}</span>
          {criterion.counted
            ? <CountedMarks criterion={scale} selected={selected} disabled={disabled} onSelect={mark => onScore(id, mark)} />
            : <CriterionMarks criterion={scale} selected={selected} disabled={disabled} onSelect={mark => onScore(id, mark)} />}
        </div>
      </section>;
    })}
    {guided && rubric.taskRequirements.length > 0 && <details className="mb-french-rules">
      <summary>Scheme rules for this section</summary>
      <ul>{rubric.taskRequirements.map((text, index) => <li key={index} dir="auto">{text}</li>)}</ul>
    </details>}
    <div className="mb-french-total" aria-live="polite"><span>Your placement</span><strong aria-label={hasPlacement ? undefined : 'No marks selected'}>{hasPlacement ? frenchMarks(card, scores) : '—'} / {card.totalMarks}</strong></div>
    {rubric.markingGuideNote && <p className="mb-french-note">{rubric.markingGuideNote}</p>}
    {rubric.practiceNotes && rubric.practiceNotes.length > 0 &&
      <section className="mb-french-practice" aria-label="NextStepUni practice notes">
        <p className="mb-french-eyebrow">NextStepUni practice notes</p>
        <p className="mb-french-practice-source">Our guidance for using this card. Not part of the SEC marking scheme.</p>
        <ul>{rubric.practiceNotes.map((text, index) => <li key={index}>{text}</li>)}</ul>
      </section>}
  </div>;
}
