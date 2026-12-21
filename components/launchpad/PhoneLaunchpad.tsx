/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Launchpad's list of tools on a phone, sorted by what the student needs (Alex, 15 Dec 2026, choosing from
 * four: "B is the best"). Three headings, each over its tools as boxes two across; Mark Bank leads the first at
 * full width. The search is in the bar and opens full screen (LaunchpadToolSearch). An iPad and a laptop keep
 * LaunchpadToolCard's rows and boxes.
 */
import React, { useId, useState, type ReactNode } from 'react';
import { Lock } from 'lucide-react';
import type { ToolIconKey } from '../ToolIconBlob';
import ThemeArtwork from '../ThemeArtwork';
import { matchesToolSearch } from '../launchpadSearch';
import { TopBar } from '../ui/Bars';
import { SearchField } from '../ui/Field';
import { List, PressBox, Row } from '../ui/List';
import { OverScreen } from '../ui/OverScreen';
import { ToolArtwork } from './ToolMasthead';
import { toolDoorLabel } from './LaunchpadToolCard';
import './phoneLaunchpad.css';

export interface PhoneLaunchpadTool {
  id: string;
  title: string;
  description: string;
  tag: string;
  /** The student's subjects are still loading. */
  pending: boolean;
  /** The tool needs the student's subjects and they have not added them. */
  locked: boolean;
  lockedReason?: string;
  /** The counsellor who recommended it. */
  recommendation?: string;
}

interface ToolSection { id: string; title: string; lead?: string; tools: readonly string[] }

/** Every tool with a door sits under one heading, in this order (test/phoneLaunchpad.test.tsx). */
export const PHONE_TOOL_SECTIONS: readonly ToolSection[] = [
  { id: 'practise', title: 'Practise for the exam', lead: 'mark-bank', tools: ['mark-bank', 'paper-trail', 'listening-studio', 'topic-atlas', 'command-word-reflex'] },
  { id: 'on-track', title: 'Stay on track', tools: ['planner', 'war-room', 'comeback', 'coursework-companion'] },
  { id: 'next', title: 'Plan what comes next', tools: ['future-finder-revamped', 'college-compass', 'points-passport', 'how-they-did-it'] },
];

/** Two or three words under a tool's name, where its full line would not fit. */
const SHORT_WORDS: Readonly<Record<string, string>> = {
  'mark-bank': 'Exam flashcards',
  'paper-trail': 'Past papers',
  'listening-studio': 'Listening exams',
  'topic-atlas': 'Questions by topic',
  'command-word-reflex': 'Exam wording',
  planner: 'Your daily plan',
  'war-room': 'What to do first',
  comeback: 'Catching up',
  'coursework-companion': 'Projects',
  'future-finder-revamped': 'Course ideas',
  'college-compass': 'CAO, HEAR and DARE',
  'points-passport': 'Grades and points',
  'how-they-did-it': 'Real stories',
};
const shortWords = (tool: PhoneLaunchpadTool) => SHORT_WORDS[tool.id] ?? tool.description;

/** The tools under their headings. A tool no heading names joins the last one, so none is ever lost;
 *  a heading with no tools (a Junior Cycle student has fewer) is left out. */
function sortIntoSections(tools: PhoneLaunchpadTool[]) {
  const named = new Set(PHONE_TOOL_SECTIONS.flatMap(section => section.tools));
  const last = PHONE_TOOL_SECTIONS.length - 1;
  return PHONE_TOOL_SECTIONS.map((section, index) => ({
    ...section,
    tools: [
      ...section.tools.flatMap(id => tools.filter(tool => tool.id === id)),
      ...(index === last ? tools.filter(tool => !named.has(tool.id)) : []),
    ],
  })).filter(section => section.tools.length > 0);
}

/** What stands in for the words while a tool cannot be opened yet. */
function ToolState({ tool }: { tool: PhoneLaunchpadTool }) {
  if (tool.pending) return <>Checking your profile…</>;
  return <><Lock className="lpp-lock" width={14} height={14} strokeWidth={1.75} aria-hidden="true" focusable="false" />{tool.lockedReason ?? 'Add your subjects to unlock'}</>;
}

function ToolBox({ tool, lead, onOpen }: { tool: PhoneLaunchpadTool; lead: boolean; onOpen: (id: string) => void }) {
  return (
    <PressBox data-sound={tool.lockedReason && tool.locked ? 'blocked' : undefined} className={lead ? 'lpp-lead' : 'lpp-tile'} label={toolDoorLabel(tool)} disabled={tool.pending} onPress={() => onOpen(tool.id)}>
      <span className="lpp-art"><ToolArtwork tool={tool.id as ToolIconKey} fit={lead ? { size: 118 } : { size: 50, maxWidth: 96, maxHeight: 46 }} /></span>
      <span className="lpp-words">
        <span className={lead ? 't-name lpp-name' : 'lpp-name'}>{tool.title}</span>
        <span className={lead ? 't-sub lpp-line' : 't-meta lpp-line'}>
          {tool.pending || tool.locked ? <ToolState tool={tool} /> : lead ? tool.description : shortWords(tool)}
        </span>
        {tool.recommendation ? <span className="t-meta lpp-recommended">Recommended by {tool.recommendation}</span> : null}
      </span>
    </PressBox>
  );
}

export interface PhoneLaunchpadProps {
  tools: PhoneLaunchpadTool[];
  /** "Help me choose", with its sheet. */
  guide: ReactNode;
  /** The card dealer's picture. */
  dealer: string;
  onOpen: (id: string) => void;
}

export default function PhoneLaunchpad({ tools, guide, dealer, onOpen }: PhoneLaunchpadProps) {
  const ids = useId();
  return (
    <div className="lpp">
      <div className="lpp-opening">
        <div>
          <h2 className="t-title">What do you need?</h2>
          {guide}
        </div>
        <span className="lpp-dealer"><ThemeArtwork src={dealer} transparentBackground alt="" /></span>
      </div>
      {sortIntoSections(tools).map(section => (
        <section key={section.id} className="lpp-section" aria-labelledby={`${ids}${section.id}`}>
          <h2 id={`${ids}${section.id}`} className="t-heading">{section.title}</h2>
          <ul className="lpp-tools" aria-labelledby={`${ids}${section.id}`}>
            {section.tools.map(tool => (
              <li key={tool.id} className={tool.id === section.lead ? 'lpp-item lpp-item--lead' : 'lpp-item'}>
                <ToolBox tool={tool} lead={tool.id === section.lead} onOpen={onOpen} />
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

/** Dragging the list puts the keyboard away, as iPhone lists do. The keyboard covers the list without making
 *  it shorter, so the last tools could not be scrolled out from behind it. */
function putKeyboardAway() {
  if (document.activeElement instanceof HTMLInputElement) document.activeElement.blur();
}

/** Find a tool, over the whole screen: Close, the field, and every tool until something is typed. */
export function LaunchpadToolSearch({ tools, onOpen, onClose }: { tools: PhoneLaunchpadTool[]; onOpen: (id: string) => void; onClose: () => void }) {
  const [query, setQuery] = useState('');
  const found = sortIntoSections(tools).flatMap(section => section.tools)
    .filter(tool => matchesToolSearch({ ...tool, description: `${tool.description} ${shortWords(tool)}` }, query));
  return (
    <OverScreen label="Find a tool" onEscape={onClose} className="lpp-search">
      <TopBar leave={{ kind: 'close', onPress: onClose }}
        field={<SearchField label="Find a tool or task" placeholder="Find a tool or task" autoFocus autoComplete="off" autoCorrect="off"
          value={query} onChange={event => setQuery(event.target.value)} />} />
      <div className="lpp-results frame-foot" onTouchMove={putKeyboardAway}>
        <p className={found.length ? 'sr-only' : 't-body lpp-none'} role="status">
          {found.length ? `${found.length} ${found.length === 1 ? 'tool' : 'tools'}` : 'No matching tools.'}
        </p>
        {found.length ? (
          <List label="Tools">
            {found.map(tool => (
              <Row key={tool.id} className="lpp-row" label={toolDoorLabel(tool)} title={tool.title}
                art={<ToolArtwork tool={tool.id as ToolIconKey} fit={{ size: 34, maxWidth: 44, maxHeight: 38 }} />}
                trailing={<span className="t-meta lpp-line">{tool.pending ? 'Checking…' : tool.locked ? tool.lockedReason ?? 'Add your subjects' : shortWords(tool)}</span>}
                onPress={() => onOpen(tool.id)} />
            ))}
          </List>
        ) : null}
      </div>
    </OverScreen>
  );
}
