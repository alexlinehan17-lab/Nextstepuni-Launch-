/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * A page on a phone (Alex, 15 Dec 2026): the bar with its one Back, then the page on white. It opens with its
 * headline beside its drawing, and each part that can be changed is one box that says where it stands now and opens
 * the rest. Laptops and iPads keep their own pages; a screen asks usePhone() before it uses these.
 */
import { useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { ChevronRight } from 'lucide-react';
import { useBackStep } from '../../contexts/NavigationContext';
import { TopBar } from './Bars';
import { PressBox } from './List';
import './phone-page.css';

interface PhonePageProps {
  title: string;
  /** The small line over the name in the bar: where this page belongs. */
  over?: string;
  onBack: () => void;
  actions?: ReactNode;
  className?: string;
  /** Still reading the student's saved work: the page stands back until it has it. */
  loading?: boolean;
  children: ReactNode;
}

export function PhonePage({ title, over, onBack, actions, className = '', loading = false, children }: PhonePageProps) {
  return (
    <main className={`ph min-h-[100dvh] ${className}`.trim()} tabIndex={-1}>
      <div className="ph-bar"><TopBar ruled leave={{ kind: 'back', onPress: onBack }} over={over} title={title} action={actions} /></div>
      <div className="ph-body" data-loading={loading ? '' : undefined}>{children}</div>
    </main>
  );
}

/** The page's opening: its headline (and the small label over it), its drawing standing at the right. */
export function PhoneHead({ headline, label, art, id }: { headline: ReactNode; label?: string; art?: ReactNode; id?: string }) {
  return (
    <div className="ph-head">
      <div className="ph-head-words">
        {label ? <p className="t-label ph-label">{label}</p> : null}
        <h2 id={id} className="t-name">{headline}</h2>
      </div>
      {art}
    </div>
  );
}

/** One part of the page as a box you press: its small name, what it says now, and a picture of it underneath. */
export function PartBox({ name, title, label, onPress, children, className = '' }: {
  name: string; title: ReactNode;
  /** What pressing it does, for a screen reader. */
  label: string; onPress: () => void; children?: ReactNode; className?: string;
}) {
  return (
    <PressBox className={`ph-part ${className}`.trim()} label={label} onPress={onPress}>
      <span className="ph-part-top">
        <span className="ph-part-words"><span className="t-meta">{name}</span><span className="ph-part-title">{title}</span></span>
        <ChevronRight className="ph-chev" size={20} strokeWidth={1.75} aria-hidden="true" />
      </span>
      {children}
    </PressBox>
  );
}

/** A row's value in words ("6th Year"), where a readout would be figures. */
export function RowWords({ children }: { children: ReactNode }) {
  return <span className="ph-row-words">{children}</span>;
}

/** Pages inside a page (or inside a Launchpad tool, whose root is `.ph-tool`). Opening one starts it at its top; Back (the bar's, the phone's, a swipe) returns to the main
 *  page where the student left it. */
export interface InnerPage<P extends string> { page: P | null; open: (page: P) => void; back: () => void }
export function useInnerPage<P extends string>(): InnerPage<P> {
  const [page, setPage] = useState<P | null>(null);
  const left = useRef(0);
  const shown = useRef<P | null>(null);
  const back = () => setPage(null);
  useBackStep(page !== null, back);
  useLayoutEffect(() => {
    if (shown.current === page) return;
    shown.current = page;
    window.scrollTo({ top: page ? 0 : left.current, behavior: 'instant' });
    document.querySelector<HTMLElement>('.ph, .ph-tool, [data-page-root]')?.focus({ preventScroll: true });
  }, [page]);
  return { page, open: next => { left.current = window.scrollY; setPage(next); }, back };
}
