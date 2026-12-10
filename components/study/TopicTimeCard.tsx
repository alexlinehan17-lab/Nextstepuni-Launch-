import React, { useRef, useState } from 'react';
import { Sheet } from '../ui/Sheet';
import { Button } from '../ui/Button';
import { Field } from '../ui/Field';
import type { StudyTopicAllocation, StudyTopicSelection } from '../../types/studyTopics';
import { validTopicAllocations } from '../../services/studyTopicHistory';
import { CURRICULUM_SPECIFICATIONS } from '../../curriculumRegistry';
import { formatStudyTime } from '../../utils/studyTime';

interface Props { selection: StudyTopicSelection; seconds: number; allocations: StudyTopicAllocation[]; onClose: () => void; onApply: (value: StudyTopicAllocation[]) => void }
export default function TopicTimeCard({ selection, seconds, allocations, onClose, onApply }: Props) {
  const [draft, setDraft] = useState(allocations);
  const spec = CURRICULUM_SPECIFICATIONS.find(item => item.id === selection.specificationId);
  const names = new Map(spec?.groups.flatMap(group => [[group.id, group.title], ...group.topics.map(topic => [topic.id, topic.title])]) as [string, string][]);
  const total = draft.reduce((sum, item) => sum + item.seconds, 0);
  const valid = validTopicAllocations(selection, draft, seconds);
  const rows = useRef<HTMLDivElement>(null);
  // The shared Sheet (area 12, 29 Nov 2026). Every word kept; "Adjust the split ..." now stands above
  // Keep this split, the system's way of saying what is missing (it went with a silent disabled button).
  return <Sheet open onClose={onClose} title="Where the time went." className="tt-sheet"
    footer={<Button kind="main" size="lg" block missing={valid ? undefined : { sentence: 'Adjust the split to match your recorded time.', goTo: rows }} onClick={() => onApply(draft)}>Keep this split</Button>}>
    <p className="t-label tt-over">Your study record</p>
    <p className="t-sub">{`Share ${formatStudyTime(seconds)} between the topics you worked on.`}</p>
    <div ref={rows} className="topic-time-rows">{draft.map(item => <div key={item.topicId}>
      <strong className="t-row">{names.get(item.topicId) ?? item.topicId}</strong>
      <Field label="Minutes" type="number" inputMode="numeric" min="0" max={Math.floor(seconds / 60)} step="1" value={Math.floor(item.seconds / 60)} onChange={event => setDraft(previous => previous.map(row => row.topicId === item.topicId ? { ...row, seconds: Math.max(0, Math.floor(Number(event.target.value))) * 60 + row.seconds % 60 } : row))} />
      <Field label="Seconds" type="number" inputMode="numeric" min="0" max="59" step="1" value={item.seconds % 60} onChange={event => setDraft(previous => previous.map(row => row.topicId === item.topicId ? { ...row, seconds: Math.floor(row.seconds / 60) * 60 + Math.max(0, Math.min(59, Math.floor(Number(event.target.value)))) } : row))} />
    </div>)}</div>
    <p className="t-meta" role="status">{formatStudyTime(total)} allocated of {formatStudyTime(seconds)}.</p>
  </Sheet>;
}
