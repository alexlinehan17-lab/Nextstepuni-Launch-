/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Source side of the shared study index. The app reads its generated manifest.
 * No lookup by similar-sounding title and no fallback to another exam year.
 */
import type { HeadingCitation, StudyTopicSource } from '../../data/curriculum/studyTopics';
import { studyTopicsForCohort } from '../../curriculumRegistry';

export const sources = import.meta.glob('../../data/curriculum/studyTopics/*.json', {
  import: 'default', eager: true,
}) as Record<string, StudyTopicSource>;

export function publishedStudyTopics(subject: string, examYear: number) {
  const record = sources[`../../data/curriculum/studyTopics/${subject}.json`];
  if (!record || !studyTopicsForCohort(record, subject, examYear)) {
    throw new Error(`${subject}: no matching source for examination in ${examYear}`);
  }
  const ids = new Set<string>();
  const checkLocation = (row: { id: string; page: number; pdfPage: number; title: string; level?: string }) => {
    if (!row.id || ids.has(row.id) || !row.title.trim() ||
        !Number.isInteger(row.page) || !Number.isInteger(row.pdfPage) || row.page < 1 || row.pdfPage < 1 ||
        (row.level && !record.levels.includes(row.level))) {
      throw new Error(`${subject}: invalid or repeated heading ${row.id}`);
    }
    ids.add(row.id);
  };
  const validateCitation = (citation: Partial<HeadingCitation>) => {
    const { document, source, date, fileSha256 } = citation;
    if (!document?.trim() || !source || !date || !fileSha256) {
      throw new Error(`${subject}: incomplete course citation`);
    }
    const official = citation === record && record.basis === 'paper-sections'
      ? source.startsWith(`papers/lc/${subject}/${record.firstExamYear}/paper/`) &&
        /^LC\w+\.pdf$/.test(source.split('/').pop() ?? '')
      : /^https:\/\/(?:[\w-]+\.)*(?:curriculumonline|ncca)\.ie\//i.test(source) ||
        // Department of Education prescribed Irish texts, Circular 0071/2025.
        (subject === 'irish' && record.groups.some(group => group === citation) &&
          source === 'https://assets.gov.ie/static/documents/5b8e6718/Circular_0071.2025.pdf') ||
        // The LCA language skills appear in the front-page directions of each local paper.
        (['lca-french', 'lca-spanish', 'lca-italian', 'lca-german'].includes(subject) &&
          record.groups.some(group => group === citation) && source.startsWith(`papers/lca/${subject}/2026/paper/`) &&
          /^LB\w+\.pdf$/.test(source.split('/').pop() ?? '')) ||
        // The school hosts the former Department module descriptor.
        (subject === 'lca-mathematical-applications' && citation === record.former &&
          source === 'https://mayfieldcommunityschool.ie/wp-content/uploads/2016/06/LCA-Maths.pdf') ||
        // Maynooth's archive of the Department's pre-Project Maths syllabus.
        (subject === 'maths' && citation === record.former &&
          source === 'https://archive.maths.nuim.ie/staff/dmalone/StateExamPapers/MathsSyllabus1993.pdf');
    if (!official ||
      !/^\d{4}-\d{2}-\d{2}$/.test(date) || !/^[a-f0-9]{64}$/.test(fileSha256)) {
      throw new Error(`${subject}: incomplete course citation`);
    }
  };
  validateCitation(record);
  if (record.former) validateCitation(record.former);
  for (const group of record.groups) {
    if ('document' in group || 'source' in group || 'date' in group || 'fileSha256' in group) {
      validateCitation(group);
    }
  }
  const sections = record.groups.slice();
  if (record.former) {
    const { topics } = record.former;
    if (!topics.length || topics.some(t => !t.id.startsWith(`former-${subject}-`))) {
      throw new Error(`${subject}: former syllabus topics must have separate ids`);
    }
    const { page, pdfPage } = topics[0];
    sections.push({ id: 'former', title: 'Former syllabus', topics, page, pdfPage });
  }
  const groups = sections.map(group => {
    checkLocation(group);
    if (!group.topics.length) throw new Error(`${subject}: empty group ${group.id}`);
    return { id: group.id, level: group.level ?? 'all', label: group.title, topics: group.topics.map(topic => {
      checkLocation(topic);
      if (!topic.printed.includes(topic.title)) throw new Error(`${subject}: ${topic.id} differs from its printed heading`);
      return topic.id;
    }) };
  });
  const topics = sections.flatMap(group => group.topics.map(({ id, code, title, level }) =>
    ({ id, level: level ?? group.level ?? 'all', code, title })));
  const headingSource = `${record.document} (${record.date}), data/curriculum/studyTopics/${subject}.json`;
  return { groups, topics, headingSource };
}
