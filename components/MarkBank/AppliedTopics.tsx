/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useMemo, useState, type ReactNode } from 'react';
import { useOpenInPlace } from '../launchpad/openInPlace';
import { List, Row } from '../ui/List';
import { Menu } from '../ui/Menu';
import { isListeningSection, paperSections, sectionsInTopic } from '../PaperTrail/atlasModel';
import { logicalQuestionIdentity, siblingsFor } from '../PaperTrail/topics';
import { buildVaultLink } from '../PaperTrail/vaultDeepLink';
import type { StrandRef } from './deck';

/** Until a practice deck is available the same topic opens its printed
 * questions. A bilingual booklet counts once, as in the Atlas. */
export default function AppliedTopics({ subjectId, wide, strands, subjectPicker }: {
  subjectId: string; wide: boolean; strands: StrandRef[]; subjectPicker: ReactNode;
}) {
  const open = useOpenInPlace();
  const [section, setSection] = useState('all');
  const { groups, names } = useMemo(() => {
    const groups = strands.map(strand => ({
      ...strand,
      topics: strand.topics.map(topic => {
        let hasListening = false;
        const questions = siblingsFor(subjectId, topic.id).flatMap(q => {
          const all = sectionsInTopic(topic.id, q.subjectId, q.year, q.level, q.fileid, q.n);
          const parts = all.filter(part => !isListeningSection(subjectId, part));
          if (parts.length !== all.length) hasListening = true;
          return parts.length ? [{ key: logicalQuestionIdentity(q), parts }] : [];
        });
        return { ...topic, questions, hasListening };
      }),
    }));
    const names = paperSections(groups.flatMap(g => g.topics.flatMap(t => t.questions.flatMap(q => q.parts))));
    return { groups, names };
  }, [strands, subjectId]);

  function showQuestions(topic: string, hasListening: boolean) {
    const url = new URL(buildVaultLink(subjectId, topic));
    if (section !== 'all') url.searchParams.set('section', section);
    else if (hasListening) url.searchParams.set('section', 'written');
    if (open) open(url.href);
    else window.location.assign(url.href);
  }

  const intro = <>
    {subjectPicker}
    <section className="mb-sec mb-now">
      <h1 className="t-title">Past questions</h1>
      <p className="t-sub">Choose a topic to see its questions in Topic Atlas.</p>
    </section>
    {names.length > 1 && <div className="mb-sec">
      <Menu block label="Paper section" value={section} onChange={setSection}
        options={[{ value: 'all', label: 'All sections' }, ...names.map(name => ({ value: name, label: name }))]} />
    </div>}
  </>;
  const topics = groups.map(group => {
    const title = group.label ? group.label + ': ' + group.title : group.title;
    return <section key={group.id} className="mb-sec">
      <div className="mb-sec-head"><h2 className="t-heading">{title}</h2></div>
      {group.id === 'former' && <p className="t-sub">These questions cover material no longer examined.</p>}
      <List label={title}>{group.topics.map(t => {
        const selected = section === 'all' ? t.questions : t.questions.filter(q => q.parts.some(p => p.paperSection === section));
        const count = new Set(selected.map(q => q.key)).size;
        const meta = count ? count.toLocaleString() + (count === 1 ? ' question' : ' questions')
          : section === 'all' ? 'No past questions' : 'None in this section';
        return <Row key={t.id} title={t.title} meta={meta} onPress={count ? () => showQuestions(t.id, t.hasListening) : undefined} />;
      })}</List>
    </section>;
  });
  return wide
    ? <div className="mb-page mb-cols"><div className="mb-col">{intro}</div><div className="mb-col mb-side">{topics}</div></div>
    : <div className="mb-page">{intro}{topics}</div>;
}
