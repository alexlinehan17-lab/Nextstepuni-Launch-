/** @license SPDX-License-Identifier: Apache-2.0 */
import React, { createContext, useContext, useLayoutEffect, useRef } from 'react';
import type { Reference } from '../data/references/types';
import { Citation, type CitationSource } from './approved-ui-runtime';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from './approved-ui-runtime';
import { BrandBook } from './learning/BrandBook';

const ModuleReferencesContext = createContext<Reference[]>([]);
export const ModuleReferencesProvider = ModuleReferencesContext.Provider;
export function referenceUrl(reference: Reference) {
  return reference.doi ? `https://doi.org/${reference.doi}` : reference.url ?? (reference.repoPath ? `/${reference.repoPath.replace(/^\//, '')}` : undefined);
}
export function citationSource(reference: Reference): CitationSource {
  return {
    name: reference.source,
    title: reference.title,
    url: referenceUrl(reference) ?? '',
    description: reference.authors,
    date: String(reference.year),
    icon: <BrandBook size={14} />,
  };
}
/** A reference after a claim: the source's number in the module's own list ("Sources & further reading"), small,
 *  grey and raised, as in a printed book (Alex, 3 Dec 2026: "References – A"). `n={[1, 2]}` reads "1,2", and so
 *  do two references written together (the second is marked `data-joined` and draws the comma). The number is text
 *  in the line, held to the word or stop before it; Kobra's citation button lies over it with the tap pad and
 *  opens today's source card. A screen reader hears the button ("Source: <journal>"), not the number. */
export const Cite: React.FC<{ n: number | number[] }> = ({ n }) => {
  const references = useContext(ModuleReferencesContext);
  const numbers = (Array.isArray(n) ? n : [n]).filter(index => references[index - 1]);
  const sources = numbers.map(index => citationSource(references[index - 1]));
  const mark = useRef<HTMLSpanElement>(null);
  useLayoutEffect(() => {
    const element = mark.current;
    if (!element) return;
    const before = element.previousSibling;
    element.toggleAttribute('data-joined', before instanceof HTMLElement && before.classList.contains('mr-cite'));
  });
  if (!sources.length) return <span className="mr-citation-unavailable" title="Source details unavailable">Source</span>;
  return (
    <span ref={mark} className="mr-cite t-cite">
      <span className="mr-cite-n" aria-hidden="true">{numbers.join(',')}</span>
      <Citation sources={sources} className="mr-citation" />
    </span>
  );
};
export const ReferencesModal: React.FC<{ open: boolean; onClose: () => void; references: Reference[] }> = ({ open, onClose, references }) => (
  <Dialog open={open} onOpenChange={value => { if (!value) onClose(); }}>
    <DialogContent className="mr-reference-dialog" size="lg">
      <DialogHeader><DialogTitle>Sources &amp; further reading</DialogTitle><DialogDescription>The sources behind this module.</DialogDescription></DialogHeader>
      {/* Each source shows its number, so "2" in a sentence is "2" here (Alex, 3 Dec 2026). */}
      <ol className="mr-reference-list">{references.map((reference, index) => <li key={reference.id}>
        <span className="mr-reference-n t-cite" aria-hidden="true">{index + 1}</span>
        <BrandBook size={27} /><div><p>{reference.authors} ({reference.year})</p>
        {referenceUrl(reference) ? <a href={referenceUrl(reference)} target="_blank" rel="noopener noreferrer">{reference.title} ↗</a> : <strong>{reference.title}</strong>}
        <p><em>{reference.source}</em></p></div>
      </li>)}</ol>
    </DialogContent>
  </Dialog>
);
