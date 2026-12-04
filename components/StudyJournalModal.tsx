/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import React, { useMemo, useState } from 'react';
import { type StudyReflection } from '../types';
import { Sheet } from './ui/Sheet';
import { Button } from './ui/Button';
import { ChoiceTile } from './ui/Choice';
import './study-journal.css';

const SESSION_LABELS: Record<string, string> = { 'new-learning': 'New Learning', practice: 'Practice', revision: 'Revision' };
interface StudyJournalModalProps { isOpen: boolean; onClose: () => void; reflections: StudyReflection[] }

const StudyJournalModal: React.FC<StudyJournalModalProps> = ({ isOpen, onClose, reflections }) => {
  const [subjectFilter, setSubjectFilter] = useState<string | null>(null);
  const subjects = useMemo(() => Array.from(new Set(reflections.map(reflection => reflection.subjectName))).sort(), [reflections]);
  const grouped = useMemo(() => {
    const list = subjectFilter ? reflections.filter(reflection => reflection.subjectName === subjectFilter) : reflections;
    const map = new Map<string, StudyReflection[]>();
    for (const reflection of [...list].sort((a,b) => b.timestamp - a.timestamp)) {
      const entries = map.get(reflection.dateKey) || [];
      entries.push(reflection);
      map.set(reflection.dateKey, entries);
    }
    return Array.from(map.entries());
  }, [reflections,subjectFilter]);
  const formatDate = (dateKey: string) => {
    const parts = dateKey.split('-');
    return new Date(Number(parts[0]),Number(parts[1]) - 1,Number(parts[2])).toLocaleDateString('en-IE',{ weekday: 'short', month: 'short', day: 'numeric' });
  };
  const totalPoints = reflections.reduce((sum,reflection) => sum + reflection.pointsEarned,0);
  // The shared Sheet (area 12, 29 Nov 2026): the title in sentence case, every word and control kept.
  return <Sheet open={isOpen} onClose={onClose} title="Study journal" className="sj-sheet" footer={<>
    <Button kind="main" size="lg" block onClick={onClose}>Back to study</Button>
    <p className="t-meta sj-private">Private to you</p>
  </>}>
    <p className="t-label sj-over">Your study</p>
    <p className="t-sub sj-sum">{`${reflections.length} reflections · ${totalPoints} JP earned`}</p>
    {subjects.length > 1 && <div className="sj-filters" role="group" aria-label="Filter reflections by subject">
      <ChoiceTile compact kind="toggle" chosen={!subjectFilter} label="All" onClick={() => setSubjectFilter(null)} />
      {subjects.map(subject => <ChoiceTile key={subject} compact kind="toggle" chosen={subjectFilter === subject} label={subject} onClick={() => setSubjectFilter(subjectFilter === subject ? null : subject)} />)}
    </div>}
    {grouped.length === 0 ? <div className="sj-empty"><p className="t-label">Your first entry</p><h3 className="t-heading">A place to look back.</h3><p className="t-sub">Complete a study session and keep a thought about what worked. Your reflections will appear here.</p></div> : grouped.map(([dateKey,entries]) => <section key={dateKey} className="sj-group">
      <p className="t-label">{formatDate(dateKey)}</p>
      {entries.map((entry,index) => <article key={`${entry.blockId}-${index}`} className="sj-entry"><header><h3 className="t-row">{entry.subjectName}</h3><span className="t-meta">{SESSION_LABELS[entry.sessionType]} · +{entry.pointsEarned} JP</span></header><p className="t-sub">{entry.reflection}</p></article>)}
    </section>)}
  </Sheet>;
};
export default StudyJournalModal;
