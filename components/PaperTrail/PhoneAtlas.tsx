/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Topic Atlas's map on a phone (Alex, 15 Dec 2026): one button for the subject, level and order, then every topic on
 * one line of marks, a mark a year, under one axis. ReviseByTopic holds the choices and the data, and draws a topic's
 * own page; an iPad and a laptop keep its map.
 */
import { useEffect, useMemo, useState, type Ref } from 'react';
import { ChevronDown, ChevronRight, LayoutGrid, LockKeyhole, Search } from 'lucide-react';
import { useSubjectAccess } from '../launchpad/SubjectAccess';
import { Button, Glyph, IconButton, TextButton } from '../ui/Button';
import { ChoiceTile, SelectionBar, useRovingRadios } from '../ui/Choice';
import { SubjectDrawing } from '../ui/Drawing';
import { SearchField } from '../ui/Field';
import { PressBox } from '../ui/List';
import { Sheet } from '../ui/Sheet';
import { isModelLoaded, isModelSubject, loadAtlasModel } from './atlasModel';
import type { TopicMastery } from './topicMastery';
import { isTopicToCome } from '../MarkBank/juniorRelease';
import { defaultOrder, LEVEL_WORD, ORDER_WORD, topicMap, type TopicOrder } from './topicMap';
import { topicsForSubject, type SubjectAtlasStats, type SubjectTopic } from './topics';
import '../ui/phone-page.css';
import './phone-atlas.css';

interface MapChoice { subjectId: string; level: string | null; order: TopicOrder }

export interface PhoneAtlasProps {
  subjectId: string;
  subjects: { id: string; label: string }[];
  mineIds: string[];
  subjectLabel: (id: string) => string;
  headingRef: Ref<HTMLHeadingElement>;
  strands: { strand: { id: string; name: string }; ordered: SubjectTopic[] }[];
  /** Null where the subject's topics are not filed by level. */
  level: string | null;
  order: TopicOrder;
  onChoose: (choice: MapChoice) => void;
  stats: SubjectAtlasStats;
  yearSets: Map<string, Set<number>>;
  totalYears: number;
  masteryMap: Map<string, TopicMastery>;
  query: string;
  onQuery: (query: string) => void;
  /** A short list of topics has nothing to search. */
  searchable: boolean;
  onOpenTopic: (subtopicId: string) => void;
}

const plural = (count: number, word: string) => `${count.toLocaleString()} ${word}${count === 1 ? '' : 's'}`;
const asked = (topics: SubjectTopic[]) => topics.reduce((sum, topic) => sum + topic.count, 0);

/** Dragging the topics puts the keyboard away, as iPhone lists do: it covers the page without making it shorter, so the
 *  last topics could not be scrolled out from behind it. */
function putKeyboardAway() {
  if (document.activeElement instanceof HTMLInputElement) document.activeElement.blur();
}

export function PhoneAtlas({ subjectId, subjects, mineIds, subjectLabel, headingRef, strands, level, order, onChoose, stats, yearSets, totalYears, masteryMap, query, onQuery, searchable, onOpenTopic }: PhoneAtlasProps) {
  const [choosing, setChoosing] = useState(false);
  const [searching, setSearching] = useState(Boolean(query));
  const years = stats.years;
  const words = [subjectLabel(subjectId), level && LEVEL_WORD[level]].filter(Boolean).join(', ');
  return (
    <div className="ph-tool pat">
      <h2 ref={headingRef} tabIndex={-1} className="t-name pat-title">Every question, mapped by topic.</h2>
      <div className="pat-choice">
        <PressBox className="pat-subject" label={`Choose topics: ${words}`} expanded={choosing} onPress={() => setChoosing(true)}>
          <span className="pat-subject-art"><SubjectDrawing subject={subjectLabel(subjectId)} size={34} maxWidth={40} maxHeight={38} eager /></span>
          <span className="pat-subject-name">{words}</span>
          <Glyph icon={ChevronDown} size={20} />
        </PressBox>
        {searchable || query ? (
          <IconButton className="pat-search" label={searching ? 'Close search' : 'Search topics'} icon={<Glyph icon={Search} size={20} />} aria-expanded={searching}
            onClick={() => { if (searching) onQuery(''); setSearching(!searching); }} />
        ) : null}
      </div>
      {searching ? <SearchField autoFocus className="pat-field" label="Search topics" placeholder="Search topics" value={query} onChange={event => onQuery(event.target.value)} /> : null}

      {strands.length ? <div onTouchMove={putKeyboardAway}>
        <div className="pat-head">
          <p className="t-sub">{plural(level ? strands.reduce((sum, { strand, ordered }) => strand.id === 'former' ? sum : sum + asked(ordered), 0) : stats.questions, 'question')}, {ORDER_WORD[order]}</p>
          {years.length ? (
            <div className="pat-line t-meta" aria-hidden="true">
              <span className="pat-axis">
                <span>{years[0]}</span>
                {years.length > 2 ? <span>{years[Math.floor((years.length - 1) / 2)]}</span> : null}
                {years.length > 1 ? <span>{years[years.length - 1]}</span> : null}
              </span>
              <span>Questions</span>
            </div>
          ) : null}
        </div>
        {strands.map(({ strand, ordered }) => (
          <section key={strand.id} aria-label={strand.name}>
            {strands.length > 1 ? (
              <div className="pat-strand"><h3 className="t-label">{strand.name}</h3><span className="t-meta">{plural(asked(ordered), 'question')}</span></div>
            ) : null}
            {strand.id === 'former' && <p className="t-sub">These questions cover material no longer examined. They are excluded from current course totals.</p>}
            <ul className="pat-topics">
              {ordered.map(topic => {
                const mastery = masteryMap.get(topic.subtopicId);
                const inked = yearSets.get(topic.subtopicId);
                return (
                  <li key={topic.subtopicId}>
                    <PressBox className="pat-topic" onPress={() => onOpenTopic(topic.subtopicId)}>
                      <span className="pat-topic-body">
                        <span className="pat-topic-name"><span>{topic.label}</span>{mastery ? <span className="t-meta">{mastery.mastery}% mastery</span> : null}</span>
                        {isTopicToCome(topic.subtopicId) ? <span className="t-meta">Still to come</span> : <span className="pat-line">
                          <span className="pat-marks" role="img" aria-label={`Asked in ${topic.years} of ${totalYears} years`}>
                            {years.map(year => <i key={year} data-on={inked?.has(year) ? '' : undefined} />)}
                          </span>
                          <span className="t-meta pat-count">{topic.count}<span className="sr-only"> {topic.count === 1 ? 'question' : 'questions'}</span></span>
                        </span>}
                      </span>
                      <Glyph icon={ChevronRight} size={20} />
                    </PressBox>
                  </li>
                );
              })}
            </ul>
          </section>
        ))}
        <p className="t-meta pat-foot">Each mark is a year, inked when the topic came up. It describes past papers, not what will appear next.</p>
      </div> : query.trim() ? (
        <p className="t-sub pat-none">No {level ? `${LEVEL_WORD[level]} ` : ''}topics match “{query.trim()}”. <TextButton onClick={() => onQuery('')}>Clear</TextButton></p>
      ) : null}

      {choosing ? (
        <ChooseTopics start={{ subjectId, level, order }} subjects={subjects} mineIds={mineIds} onClose={() => setChoosing(false)}
          onChoose={choice => { setChoosing(false); setSearching(false); onQuery(''); onChoose(choice); }} />
      ) : null}
    </div>
  );
}

/** Subject, level and order in one sheet; its button counts the topics the choice shows. */
function ChooseTopics({ start, subjects, mineIds, onClose, onChoose }: {
  start: MapChoice; subjects: { id: string; label: string }[]; mineIds: string[];
  onClose: () => void; onChoose: (choice: MapChoice) => void;
}) {
  const [choice, setChoice] = useState(start);
  const canSelect = useSubjectAccess();
  // The student's own subjects, and the one open; the rest behind "All subjects".
  const own = subjects.filter(subject => mineIds.includes(subject.id) || subject.id === start.subjectId);
  const [all, setAll] = useState(!mineIds.length);
  const shown = all ? subjects : own;
  const tiles = shown.filter(subject => canSelect(subject.label));
  const pickSubject = (subjectId: string) => setChoice({ subjectId, level: null, order: subjectId === start.subjectId ? start.order : defaultOrder(subjectId) });
  const roving = useRovingRadios(tiles.length, tiles.findIndex(subject => subject.id === choice.subjectId), index => pickSubject(tiles[index].id));

  // A subject's filing loads when it is first looked at.
  const [loaded, setLoaded] = useState(0);
  const ready = !isModelSubject(choice.subjectId) || isModelLoaded(choice.subjectId);
  useEffect(() => {
    if (ready) return undefined;
    let live = true;
    void loadAtlasModel(choice.subjectId).then(() => { if (live) setLoaded(count => count + 1); });
    return () => { live = false; };
  }, [choice.subjectId, ready]);
  const map = useMemo(() => { void loaded; return ready ? topicMap(choice.subjectId, topicsForSubject(choice.subjectId), choice.level, choice.order) : null; }, [choice, ready, loaded]);
  const count = map?.orderedByStrand.reduce((sum, entry) => sum + entry.ordered.length, 0);

  return (
    <Sheet open onClose={onClose} title="Choose topics" className="pat-sheet"
      footer={<Button kind="main" block arrow="forward" onClick={() => onChoose({ ...choice, level: map?.activeLevel ?? choice.level })}>{count === undefined ? 'Show topics' : `Show ${plural(count, 'topic')}`}</Button>}>
      <p className="t-label" id="pat-subjects">{all ? 'All subjects' : 'Your subjects'}</p>
      <div className="pat-tiles" role="radiogroup" aria-labelledby="pat-subjects">
        {shown.map(subject => {
          const index = tiles.indexOf(subject);
          const chosen = subject.id === choice.subjectId;
          return (
            <ChoiceTile key={subject.id} chosen={chosen} compact className="pat-tile"
              aria-label={index < 0 ? `${subject.label}, available in the app` : undefined} disabled={index < 0}
              ref={index < 0 ? undefined : element => { roving.refs.current[index] = element; }}
              tabIndex={index < 0 ? undefined : roving.tabIndexOf(index)} onKeyDown={index < 0 ? undefined : event => roving.onKeyDown(event, index)}
              onClick={() => pickSubject(subject.id)}
              label={<>
                <span className="pat-tile-art">{index < 0 ? <Glyph icon={LockKeyhole} /> : <SubjectDrawing subject={subject.label} size={50} maxWidth={60} maxHeight={56} />}</span>
                <span className="pat-tile-name">{subject.label}</span>
              </>} />
          );
        })}
        {all || own.length === subjects.length ? null : (
          <PressBox className="pat-tile" onPress={() => setAll(true)}>
            <span className="pat-tile-art"><Glyph icon={LayoutGrid} /></span>
            <span className="pat-tile-name">All subjects</span>
          </PressBox>
        )}
      </div>
      {map?.activeLevel ? <>
        <p className="t-label">Level</p>
        <SelectionBar label="Level" size="md" value={map.activeLevel} onChange={level => setChoice({ ...choice, level })}
          options={map.levelOptions.map(value => ({ value: value as string, label: LEVEL_WORD[value] }))} />
      </> : null}
      <p className="t-label">Order</p>
      <SelectionBar label="Order" size="md" value={choice.order} onChange={order => setChoice({ ...choice, order })}
        options={(map?.orders ?? [choice.order]).map(value => ({ value, label: ORDER_WORD[value] }))} />
    </Sheet>
  );
}
