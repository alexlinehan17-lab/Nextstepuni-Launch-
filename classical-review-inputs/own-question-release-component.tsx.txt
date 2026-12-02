/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — Topic Vault question card. One past-paper question as it was
 * actually printed: the real paper crop (diagrams, tables, source material
 * included), synthesised from the answer-map anchors, with the verified
 * marking-scheme crop behind a show/hide toggle.
 *
 * Everything degrades honestly: no sidecar / no confident region / render
 * failure → a compact row that still opens the question in the full paper.
 * We never show a crop we can't stand over.
 */

import React, { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { BookOpenCheck, Check, ChevronDown, ExternalLink, Plus, Scale } from 'lucide-react';
import type { PDFDocumentProxy } from 'pdfjs-dist';
import { type PaperAnswerMap, type PaperAnswerQuestion } from '../../types/paperTrail';
import CropView from './CropView';
import SourceMaterialReader from '../MarkBank/SourceMaterialReader';
import { paperRegionFor, schemeRegionFor } from './paperRegion';
import { vaultPdf } from './vaultDocs';
import {
  answerMapUrls,
  isAnswerMap,
  mergePaperAnchorMetadata,
  resolveSibling,
} from './vaultResolve';
import { questionLabel, type TopicSibling } from './topics';
import { sittingLabel } from './sitting';
import { lensFor } from '../../data/markingLens';
import { physicalEducationTask } from './physicalEducationTasks';
import { COLORS } from '../../design/tokens';
const PhysicalEducationTaskCard = lazy(() => import('./PhysicalEducationTaskCard'));
import { audioForPaper } from './paperRecording';
import FrenchPaperAudio from './FrenchPaperAudio';
import AudioSourcePlayer from '../MarkBank/AudioSourcePlayer';
import { asksForQuestion, isModelSubject, isQuestionAlias, markBankLinkForCards } from './atlasModel';
import { isUnpricedSectionCard, unpricedSectionChip, type SecCard } from '../../types/markBank';

const INK = '#1a1a1a';
const ACCENT = COLORS.accent;
const LVL: Record<string, string> = { higher: 'Higher', ordinary: 'Ordinary', foundation: 'Foundation', common: 'Common' };
// A few verified booklet formats deliberately allocate more than three pages
// to one Paper Trail card. Applied Mathematics questions can span four pages;
// Politics & Society groups the complete lettered short-answer and data-based
// sections into single local cards, which can span ten. Every other subject
// keeps the conservative default that rejects suspiciously distant anchors.
const paperCropPageLimit = (subjectId: string) =>
  subjectId === 'politics-and-society'
    ? 10
    : subjectId === 'applied-mathematics'
      ? 4
      : 3;

// Stable identity — CropView re-renders its (expensive) canvas whenever this
// callback's reference changes, so it must NOT be an inline closure per render
// (a scheme-reveal / review-star toggle would otherwise re-decode the crop).
const paperCropLabel = (p: number) => `Exam paper page ${p}, shown as an image — © State Examinations Commission`;

// Session-scoped answer-map memo (small JSON sidecars; null = miss — the card
// degrades to a plain open-in-paper row). PERMANENT misses stay memoised: a
// 404 (sidecar not published) or a shape/parse failure — the hosted fallback
// path is served by Firebase Hosting, whose SPA rewrite answers missing files
// with index.html (200), which isAnswerMap rejects — won't change this session,
// and every card in a feed re-asks as it scrolls into view. Only TRANSIENT
// failures (network throw, non-404 error status) are forgotten, so a retry
// after coming back online gets a fresh attempt.
const mapMemo = new Map<string, Promise<PaperAnswerMap | null>>();
const fetchOneMap = (url: string): Promise<PaperAnswerMap | null> => {
  let p = mapMemo.get(url);
  if (!p) {
    p = (async () => {
      try {
        const r = await fetch(url);
        if (!r.ok) {
          if (r.status !== 404) mapMemo.delete(url); // 5xx/429 may recover
          return null;
        }
        const v = await r.json().catch(() => null); // HTML from the SPA rewrite
        return isAnswerMap(v) ? v : null;
      } catch {
        mapMemo.delete(url); // offline / network blip — let a remount retry
        return null;
      }
    })();
    mapMemo.set(url, p);
  }
  return p;
};
/** Resolve a map that actually CARRIES question `n`. When both the verified
 *  Storage answer map and a hosted paper-only map carry it, retain the scheme
 *  crop and add the audited paper endpoints from the hosted map. A map numbered
 *  against a different question run must not shadow a later valid candidate. */
const fetchAnswerMap = async (urls: string[], n: string): Promise<PaperAnswerMap | null> => {
  let withoutN: PaperAnswerMap | null = null;
  let matched: PaperAnswerMap | null = null;
  for (const url of urls) {
    const m = await fetchOneMap(url);
    if (!m) continue;
    if (m.q.some(q => q.n === n)) {
      if (!matched) {
        matched = m;
      } else if (m.paperOnly === 1 && matched.paperOnly !== 1) {
        matched = mergePaperAnchorMetadata(matched, m, n);
      } else if (matched.paperOnly === 1 && m.paperOnly !== 1) {
        matched = mergePaperAnchorMetadata(m, matched, n);
      }
      continue;
    }
    withoutN = withoutN ?? m;
  }
  return matched ?? withoutN;
};

type CardState =
  | { s: 'idle' } // idle = not started OR in flight — both render the skeleton
  | { s: 'ready'; pdf: PDFDocumentProxy; q: PaperAnswerQuestion; region: NonNullable<ReturnType<typeof paperRegionFor>>; schemeUrl: string | null }
  | { s: 'fallback' };

interface Props {
  sibling: TopicSibling;
  saved: boolean;
  onToggleReview: () => void;
  onOpenInPaper: () => void;
  /** The heading this card is listed under. In the single model a question whose parts sit under several headings
   *  shows only the parts of this one, with the rest a tap away. */
  topicId?: string;
  onOpenTopic?: (topicId: string) => void;
}

/** Printed order of a part from its reference: "Q14(c)(iv)2" reads (c), (iv), 2. Letters, roman numerals and
 *  trailing numbers each sort by their value, so (i) comes before (iv) and (a) before (b). */
const ROMAN: Record<string, number> = { i: 1, v: 5, x: 10, l: 50 };
const romanValue = (r: string) => [...r].reduce((sum, ch, i, all) => (ROMAN[ch] < (ROMAN[all[i + 1]] ?? 0) ? sum - ROMAN[ch] : sum + ROMAN[ch]), 0);
export function printedPartKey(questionRef: string): number[] {
  const address = questionRef.replace(/^\d{4} [A-Z]{2} /, '').replace(/^.*?Q\d+/, '');
  return [...address.matchAll(/\(([^)]+)\)|(\d+)|([A-Z])/g)].map(m => {
    const token = (m[1] ?? m[2] ?? m[3]).toLowerCase();
    if (/^\d+$/.test(token)) return 1000 + Number(token);
    if (/^[ivxl]+$/.test(token) && token !== 'l') return 100 + romanValue(token);
    return token.charCodeAt(0);
  });
}
const byPrintedOrder = (a: SecCard, b: SecCard) => {
  const ka = printedPartKey(a.questionRef); const kb = printedPartKey(b.questionRef);
  for (let i = 0; i < Math.max(ka.length, kb.length); i++) { const d = (ka[i] ?? -1) - (kb[i] ?? -1); if (d) return d; }
  return 0;
};

const PracticeLink: React.FC<{ cardIds: string[] }> = ({ cardIds }) => (
  <a href={markBankLinkForCards(cardIds)} target="_blank" rel="noopener noreferrer"
    className="mt-3 inline-flex items-center gap-1.5 rounded-lg px-3 py-2 text-[13px] font-semibold"
    style={{ color: INK, border: '1.5px solid #383838' }}>
    Practise {cardIds.length === 1 ? 'this part' : `these ${cardIds.length} parts`} in the Mark Bank <ExternalLink size={12} />
  </a>
);

/** The parts of a printed question filed under one heading (atlasModel.ts), lifted from their Mark Bank cards. */
const PartsOnThisTopic: React.FC<{ sibling: TopicSibling; topicId: string; onOpenTopic?: (id: string) => void }> = ({ sibling, topicId, onOpenTopic }) => {
  const asks = useMemo(() => asksForQuestion(sibling.subjectId, sibling.year, sibling.level, sibling.fileid, sibling.n), [sibling]);
  const here = useMemo(() => asks.filter(a => a.topics.some(t => t.id === topicId)), [asks, topicId]);
  const [cards, setCards] = useState<SecCard[] | null>(null);
  useEffect(() => {
    let cancelled = false;
    const ids = new Set(here.map(a => a.cardId));
    import('../MarkBank/deck').then(({ loadCards }) => loadCards(here[0].subjectId, sibling.level as never))
      .then(all => { if (!cancelled) setCards(all.filter(c => ids.has(c.id)).sort(byPrintedOrder)); })
      .catch(() => { if (!cancelled) setCards([]); });
    return () => { cancelled = true; };
  }, [here, sibling.level]);
  const elsewhere = useMemo(() => {
    const counts = new Map<string, { label: string; parts: number }>();
    for (const ask of asks) {
      if (ask.topics.some(t => t.id === topicId)) continue;
      for (const t of ask.topics) { const c = counts.get(t.id) ?? { label: t.label, parts: 0 }; c.parts++; counts.set(t.id, c); }
    }
    return [...counts.entries()];
  }, [asks, topicId]);
  const marks = (cards ?? []).reduce((n, c) => n + (c.totalMarks ?? 0), 0);
  let lastStem = '';
  // The printed figures these parts point at, once each and before them: shared material travels with each topic.
  const figures = [...new Map((cards ?? []).flatMap(card => {
    const figure = 'figure' in card ? card.figure : undefined;
    return figure && !figure.solution ? [[figure.src, figure] as const] : [];
  })).values()];
  return (
    <div className="px-4 pt-3 pb-4" data-testid="atlas-parts-on-topic">
      <p className="text-[10px] font-bold uppercase tracking-[0.12em]" style={{ color: '#7a7068' }}>
        On this topic: {here.length} of {asks.length} parts{cards && marks ? ` · ${marks} marks` : ''}
      </p>
      {figures.map(figure => (
        <img key={figure.src} src={figure.src} alt={figure.alt} loading="lazy" className="mt-2 rounded-md"
          style={{ maxWidth: 'min(100%, 320px)', border: '1px solid #eeebe6' }} />
      ))}
      <ol className="mt-2 space-y-2.5">
        {(cards ?? []).map(card => {
          const stem = card.stem && card.stem !== lastStem ? card.stem : '';
          if (card.stem) lastStem = card.stem;
          return (
            <li key={card.id}>
              {stem && <p className="text-[12.5px] italic mb-1" style={{ color: '#5a5550' }}>{stem}</p>}

              <div className="grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-x-3 gap-y-1 sm:grid-cols-[auto_minmax(0,1fr)_auto]">
                <span className="min-w-0 text-[12px] font-bold tabular-nums sm:min-w-16" style={{ color: INK }}>{card.questionRef.replace(/^\d{4} [A-Z]{2} /, '')}</span>
                <span data-testid="atlas-part-question" className="col-span-2 row-start-2 min-w-0 text-[13.5px] leading-snug sm:col-span-1 sm:col-start-2 sm:row-start-1" style={{ color: INK }}>{card.questionText}</span>
                <span className="col-start-2 row-start-1 text-[12px] font-semibold tabular-nums sm:col-start-3" style={{ color: '#7a7068' }}>{isUnpricedSectionCard(card) ? unpricedSectionChip(card.unpricedSection) : `${card.totalMarks}m`}</span>
              </div>
            </li>
          );
        })}
        {!cards && <li className="h-3 rounded-full animate-pulse" style={{ backgroundColor: 'var(--surface-soft)', width: '70%' }} />}
      </ol>
      {elsewhere.length > 0 && (
        <div className="mt-3 flex flex-wrap items-baseline gap-x-3 gap-y-1.5 text-[12.5px]" style={{ color: '#5a5550' }}>
          <span>The other parts are under</span>
          {elsewhere.map(([id, e]) => (
            <button key={id} type="button" onClick={() => onOpenTopic?.(id)} disabled={!onOpenTopic}
              className="rounded-md px-2 py-0.5 font-semibold underline underline-offset-2"
              style={{ color: INK, border: '1px solid #d0cdc8' }}>
              {e.label} · {e.parts} {e.parts === 1 ? 'part' : 'parts'}
            </button>
          ))}
        </div>
      )}
      <PracticeLink cardIds={here.map(a => a.cardId)} />
    </div>
  );
};

const LegacyVaultQuestionCard: React.FC<Props> = ({ sibling, saved, onToggleReview, onOpenInPaper, topicId, onOpenTopic }) => {
  // The single model: when this question's parts sit under several headings, the card leads with the parts filed
  // under this one and keeps the whole printed question one tap away. So does an older row that lists a question
  // again (a question alias): its cards are filed on the question it stands for.
  const practice = useMemo(() => {
    if (!topicId || !isModelSubject(sibling.subjectId)) return { cardIds: [], splitParts: false };
    const asks = asksForQuestion(sibling.subjectId, sibling.year, sibling.level, sibling.fileid, sibling.n);
    const here = asks.filter(a => a.topics.some(t => t.id === topicId));
    return {
      cardIds: here.map(a => a.cardId),
      splitParts: here.length > 0 && (here.length < asks.length || isQuestionAlias(sibling.subjectId, sibling.year, sibling.level, sibling.fileid, sibling.n)),
    };
  }, [sibling, topicId]);
  const { splitParts } = practice;
  const [wholeOpen, setWholeOpen] = useState(false);
  const [visible, setVisible] = useState(false);
  const [state, setState] = useState<CardState>({ s: 'idle' });
  const [lensOpen, setLensOpen] = useState(false);
  const [schemeOpen, setSchemeOpen] = useState(false);
  const [schemePdf, setSchemePdf] = useState<PDFDocumentProxy | null>(null);
  const [schemeFailed, setSchemeFailed] = useState(false);
  const rootRef = useRef<HTMLDivElement | null>(null);

  const resolved = useMemo(() => resolveSibling(sibling), [sibling]);
  const audioSource = useMemo(() => audioForPaper(sibling), [sibling]);
  // Marking Lens — the scheme-grounded marks breakdown, where one is authored.
  // Independent of the crop state: it teaches even when no crop can render.
  const lens = useMemo(() => lensFor(sibling), [sibling]);

  // Render lazily — a topic feed can span dozens of multi-MB papers.
  useEffect(() => {
    const el = rootRef.current;
    if (!el || visible) return;
    if (!('IntersectionObserver' in window)) { setVisible(true); return; }
    const obs = new IntersectionObserver(
      entries => { if (entries.some(e => e.isIntersecting)) { setVisible(true); obs.disconnect(); } },
      { rootMargin: '400px 0px' },
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, [visible]);

  useEffect(() => {
    if (!visible || state.s !== 'idle') return;
    if (!resolved) { setState({ s: 'fallback' }); return; }
    // NB: no intermediate "loading" setState here — state.s is in the deps, so
    // a self-triggered transition re-runs this effect and its cleanup would
    // cancel the in-flight load. The skeleton renders for 'idle' anyway.
    let cancelled = false;
    (async () => {
      const map = await fetchAnswerMap(answerMapUrls(resolved), sibling.n);
      if (cancelled) return;
      const q = map?.q.find(x => x.n === sibling.n);
      const cropLimit = Math.max(
        paperCropPageLimit(sibling.subjectId),
        map?.maxCropPages ?? 0,
      );
      const region = map && q ? paperRegionFor(map.q, sibling.n, cropLimit) : null;
      if (!q || !region) { setState({ s: 'fallback' }); return; }
      try {
        const pdf = await vaultPdf(resolved.paperUrl);
        if (cancelled) return;
        setState({ s: 'ready', pdf, q, region, schemeUrl: resolved.schemeUrl });
      } catch {
        if (!cancelled) setState({ s: 'fallback' });
      }
    })();
    return () => { cancelled = true; };
  }, [visible, state.s, resolved, sibling.n]);

  // Scheme reveal — loads the scheme PDF on first open.
  useEffect(() => {
    if (!schemeOpen || schemePdf || state.s !== 'ready' || !state.schemeUrl) return;
    let cancelled = false;
    vaultPdf(state.schemeUrl)
      .then(pdf => { if (!cancelled) setSchemePdf(pdf); })
      .catch(() => { if (!cancelled) setSchemeFailed(true); });
    return () => { cancelled = true; };
  }, [schemeOpen, schemePdf, state]);

  const meta = [
    LVL[sibling.level] ?? sibling.level,
    sittingLabel(sibling.fileid),
    sibling.paperKey === 'p1' ? 'Paper 1' : sibling.paperKey === 'p2' ? 'Paper 2' : null,
    sibling.lang === 'iv' ? 'Gaeilge' : null,
  ].filter(Boolean) as string[];

  const canReveal = state.s === 'ready' && state.schemeUrl !== null && state.q.mode === 'crop';
  const isAccountingTask = sibling.subjectId === 'accounting' && state.s === 'ready' && Boolean(state.q.practiceTask);

  return (
    <div
      ref={rootRef}
      // Card stays white in dark mode (design system: all cards white) — the
      // inline ink text depends on it.
      className="rounded-2xl bg-white overflow-hidden"
      style={{ border: '1.5px solid #383838' }}
    >
      {/* Header row */}
      <div className="flex items-center gap-2.5 px-4 py-2.5" style={{ borderBottom: '1px solid #eeebe6' }}>
        <span className="text-[19px] font-bold tabular-nums shrink-0" style={{ fontFamily: "'Source Serif 4', serif", color: INK }}>
          {sibling.year}
        </span>
        <span className="min-w-0 truncate text-[13px]" style={{ color: '#7a7068' }}>
          {[...meta, (state.s === 'ready' && state.q.label) || questionLabel(sibling)].join(' · ')}
        </span>
        <span className="flex-1" />
        <button
          onClick={onToggleReview}
          aria-pressed={saved}
          aria-label={saved ? 'Remove from daily review' : 'Add to daily review'}
          title={saved ? 'In your daily review' : 'Add to daily review'}
          className="shrink-0 w-7 h-7 rounded-lg flex items-center justify-center transition-colors hover:bg-[#f5f4f2]"
          style={saved ? { color: '#1F5F3E' } : { color: '#9e9186' }}
        >
          {saved ? <Check size={14} /> : <Plus size={14} />}
        </button>
        <button
          onClick={onOpenInPaper}
          className="shrink-0 flex items-center gap-1 text-[11.5px] font-semibold"
          style={{ color: '#9e9186' }}
          title="Open in the full paper"
        >
          Full paper <ExternalLink size={12} />
        </button>
      </div>

      {/* Body */}
      {/* Keep the printed question and its choice/marks intact when all its cards share one topic. */}
      {!splitParts && practice.cardIds.length > 0 && (
        <div className="px-4 pb-3"><PracticeLink cardIds={practice.cardIds} /></div>
      )}
      {splitParts && topicId && <PartsOnThisTopic sibling={sibling} topicId={topicId} onOpenTopic={onOpenTopic} />}
      {splitParts && (
        <button type="button" onClick={() => setWholeOpen(v => !v)} aria-expanded={wholeOpen}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 text-[13px] font-semibold"
          style={{ color: INK, borderTop: '1px solid #eeebe6' }}>
          {wholeOpen ? 'Hide the whole printed question' : 'Show the whole printed question'}
          <ChevronDown size={14} className="transition-transform" style={wholeOpen ? { transform: 'rotate(180deg)' } : undefined} />
        </button>
      )}
      {visible && audioSource && <FrenchPaperAudio source={audioSource} />}
      {splitParts && !wholeOpen ? null : state.s === 'ready' ? (
        // Stays light in dark mode too — the card itself is forced white
        // (design system), so a zinc-950 strip here read as a black band.
        <div className="px-3 pt-3 pb-1 bg-[#fafafa]">
          {state.q.practiceTask && (
            <div className="px-1 pb-4" style={{ color: INK }}>
              <p className="text-[13px] font-semibold whitespace-pre-line">{state.q.practiceTask.prompt}</p>
              {state.q.practiceTask.focus && <p className="text-[13px] mt-2">{state.q.practiceTask.focus}</p>}
              <p className="text-[12px] mt-2 font-semibold">{state.q.practiceTask.marks} marks · Full figures and instructions {isAccountingTask ? 'in the source reader' : 'below'}</p>
            </div>
          )}
          {state.q.audioMaterial && <AudioSourcePlayer source={state.q.audioMaterial} />}
          {state.q.practiceInstruction && <p className="mb-3 text-sm font-semibold text-[#2a2520]">{state.q.practiceInstruction}</p>}
          {isAccountingTask ? (
            <div className="mark-bank-theme pb-3">
              <SourceMaterialReader subjectId={sibling.subjectId} year={sibling.year} paperFileid={sibling.fileid}
                source={{ kind: 'source-table', label: `Question ${sibling.n}`, title: 'Figures, tables and instructions',
                  pages: [...new Set(state.region.map(region => region.p))],
                  regions: state.region.map(region => ({ ...region, r: region.r ?? [0, 0, 1, 1] })),
                  presentationNote: 'Original examination pages, preserving every table, figure and adjustment.',
                  attribution: '© State Examinations Commission' }} />
            </div>
          ) : <CropView
            pdf={state.pdf}
            region={state.region}
            ariaLabel={paperCropLabel}
            failText="Couldn’t render this question — open the full paper."
          />}
        </div>
      ) : state.s === 'fallback' ? (
        <button onClick={onOpenInPaper} className="w-full text-left px-4 py-3 text-[13px]" style={{ color: '#5a5550' }}>
          This question can’t be shown as a crop yet — <span className="font-semibold" style={{ color: ACCENT }}>open it in the full paper →</span>
        </button>
      ) : (
        <div className="px-4 py-6">
          <div className="h-3 rounded-full mb-2 animate-pulse" style={{ backgroundColor: 'var(--surface-soft)', width: '82%' }} />
          <div className="h-3 rounded-full mb-2 animate-pulse" style={{ backgroundColor: 'var(--surface-soft)', width: '64%' }} />
          <div className="h-3 rounded-full animate-pulse" style={{ backgroundColor: 'var(--surface-soft)', width: '73%' }} />
        </div>
      )}

      {/* Marking Lens — how the marks are given (scheme-grounded) */}
      {lens && (
        <div style={{ borderTop: '1px solid #eeebe6' }}>
          <button
            onClick={() => setLensOpen(v => !v)}
            aria-expanded={lensOpen}
            className="w-full flex items-center justify-center gap-2 px-4 py-2.5 text-[13px] font-semibold transition-colors"
            style={lensOpen ? { color: INK } : { color: ACCENT }}
          >
            <Scale size={15} />
            How the marks are given
            <ChevronDown size={14} className="transition-transform" style={lensOpen ? { transform: 'rotate(180deg)' } : undefined} />
          </button>
          {lensOpen && (
            <div className="px-3 pt-3 pb-3" style={{ backgroundColor: '#FDEEDF' }}>
              <div className="flex items-start justify-between gap-3 px-1 mb-2.5">
                <p className="text-[12.5px] italic leading-snug" style={{ color: COLORS.accentDarkText }}>{lens.headline}</p>
                <span
                  className="shrink-0 text-[11px] font-bold px-2.5 py-1 rounded-full bg-white tabular-nums"
                  style={{ color: COLORS.accentDarkText, border: '1px solid rgba(var(--nsu-orange-rgb), 0.35)' }}
                >
                  {lens.totalMarks} marks
                </span>
              </div>
              <div className="space-y-1.5">
                {lens.parts.map((p, i) => (
                  <div
                    key={i}
                    className="flex items-start gap-3 rounded-xl bg-white px-3 py-2.5"
                    style={{ border: '1px solid rgba(var(--nsu-orange-rgb), 0.25)' }}
                  >
                    <span className="flex-1 min-w-0">
                      <span className="flex items-baseline gap-2 flex-wrap">
                        {p.part && (
                          <span className="text-[10px] font-bold uppercase tracking-[0.06em]" style={{ color: COLORS.accentDarkText }}>{p.part}</span>
                        )}
                        <span className="text-[12.5px] font-semibold" style={{ color: INK }}>{p.task}</span>
                      </span>
                      <span className="block text-[11.5px] font-bold mt-0.5 tabular-nums" style={{ color: COLORS.accentDarkText }}>{p.notation}</span>
                      <span className="block text-[12px] mt-0.5 leading-snug" style={{ color: '#5a5550' }}>{p.decoded}</span>
                    </span>
                    <span className="shrink-0 text-right" aria-label={`${p.marks} marks`}>
                      <span className="text-[18px] font-bold tabular-nums" style={{ fontFamily: "'Source Serif 4', serif", color: INK }}>{p.marks}</span>
                      <span className="text-[10px] font-semibold ml-0.5" style={{ color: '#9e9186' }}>m</span>
                    </span>
                  </div>
                ))}
              </div>
              {lens.pitfall && (
                <div className="mt-2 rounded-r-xl bg-white px-3 py-2.5" style={{ borderLeft: '3px solid var(--nsu-orange)' }}>
                  <p className="text-[12px] italic leading-snug" style={{ color: COLORS.accentDarkText }}>Where marks are lost: {lens.pitfall.text}</p>
                  <p className="text-[10px] mt-1" style={{ color: '#9e9186' }}>{lens.pitfall.cite}</p>
                </div>
              )}
              <p className="text-[10px] font-bold uppercase tracking-[0.12em] mt-2.5 px-1" style={{ color: COLORS.accentDarkText }}>
                {lens.cite} — © State Examinations Commission
              </p>
            </div>
          )}
        </div>
      )}

      {/* Answer toggle */}
      {state.s === 'ready' && (
        canReveal ? (
          <div style={{ borderTop: '1px solid #eeebe6' }}>
            <button
              onClick={() => setSchemeOpen(v => !v)}
              aria-expanded={schemeOpen}
              className="w-full flex items-center justify-center gap-2 px-4 py-2.5 text-[13px] font-semibold transition-colors"
              style={schemeOpen ? { color: INK } : { color: ACCENT }}
            >
              <BookOpenCheck size={15} />
              {schemeOpen ? 'Hide the marking scheme' : 'Show the marking scheme'}
              <ChevronDown size={14} className="transition-transform" style={schemeOpen ? { transform: 'rotate(180deg)' } : undefined} />
            </button>
            {schemeOpen && (
              <div className="px-3 pt-1 pb-2">
                <p className="text-[10px] font-bold uppercase tracking-[0.12em] mb-2 px-1" style={{ color: '#9e9186' }}>
                  Marking scheme — © State Examinations Commission
                </p>
                {state.s === 'ready' && state.q.schemeNote && (
                  <p className="text-[13px] leading-relaxed mb-3 px-1" style={{ color: INK }}>
                    {state.q.schemeNote}
                  </p>
                )}
                {isAccountingTask ? (
                  <div className="mark-bank-theme">
                    <SourceMaterialReader subjectId={sibling.subjectId} year={sibling.year} paperFileid={sibling.fileid}
                      source={{ kind: 'marking-scheme', label: `Question ${sibling.n}`, title: 'Worked solution and mark allocation',
                        pages: [...new Set(schemeRegionFor(state.q).map(region => region.p))],
                        regions: schemeRegionFor(state.q).map(region => ({ ...region, r: region.r ?? [0, 0, 1, 1] })),
                        presentationNote: 'Original SEC marking scheme. Use the allocation for this task; page numbers refer to the PDF.',
                        attribution: '© State Examinations Commission' }} />
                  </div>
                ) : schemePdf && state.s === 'ready' ? (
                  <CropView pdf={schemePdf} region={schemeRegionFor(state.q)} trim responsive />
                ) : schemeFailed ? (
                  <p className="text-[12px] py-3 text-center" style={{ color: '#5a5550' }}>
                    Couldn’t load the scheme — open the question in the full paper instead.
                  </p>
                ) : (
                  <div className="h-3 rounded-full my-4 animate-pulse mx-1" style={{ backgroundColor: 'var(--surface-soft)', width: '70%' }} />
                )}
              </div>
            )}
          </div>
        ) : (
          <button
            onClick={onOpenInPaper}
            className="w-full flex items-center justify-center gap-2 px-4 py-2.5 text-[13px] font-semibold"
            style={{ color: ACCENT, borderTop: '2px solid var(--outline-soft)' }}
          >
            <BookOpenCheck size={15} /> Open beside its marking scheme
          </button>
        )
      )}

    </div>
  );
};

const VaultQuestionCard: React.FC<Props> = props => {
  const task = physicalEducationTask(props.sibling);
  if (task) return <Suspense fallback={<p role="status">Loading question…</p>}>
    <PhysicalEducationTaskCard key={task.cardId} task={task} saved={props.saved} onToggleReview={props.onToggleReview} onOpenInPaper={props.onOpenInPaper} />
  </Suspense>;
  return <LegacyVaultQuestionCard {...props} />;
};
export default VaultQuestionCard;
