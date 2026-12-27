/** A revision index is narrower than a specification. It must not replace the
 * planner's specification, stored outcome ids or the wording on a past paper. */
export interface HeadingCitation {
  document: string;
  source: string;
  date: string;
  fileSha256: string;
}

export interface StudyHeading {
  id: string;
  code: string;
  title: string;
  page: number;
  pdfPage: number;
  printed: string;
  level?: string;
}

export interface StudyTopicSource extends HeadingCitation {
  subjectId: string;
  specificationId: string;
  /** Paper sections are permitted only on recognised non-curricular papers. */
  basis?: 'paper-sections';
  firstExamYear: number;
  former?: HeadingCitation & { topics: StudyHeading[] };
  levels: string[];
  /** A prescribed reading list or separate level syllabus can override the default citation. */
  groups: Array<Partial<HeadingCitation> & {
    id: string;
    title: string;
    page: number;
    pdfPage: number;
    level?: string;
    topics: StudyHeading[];
  }>;
}

/** The punctuation in a source heading is significant, including en dashes.
 * Only separate a strand's printed prefix where the interface has its own field. */
export function strandHeading(title: string) {
  const at = title.indexOf(': ');
  return at < 0 ? { label: '', title } : { label: title.slice(0, at), title: title.slice(at + 2) };
}
