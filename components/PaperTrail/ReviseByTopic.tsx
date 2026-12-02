/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Paper Trail — "Revise by topic" hub (feature A1). The payoff of the 5,306
 * topic tags as a top-level surface: pick a subject → see its topics (busiest
 * first, with your own weakness overlaid from self-marks) → pick a topic → every
 * past question on it across years, one tap to open beside its scheme.
 *
 * Self-contained 3-level navigator; opening a question hands back to the parent
 * (which reuses the cross-year jump).
 */

import ToolMasthead from '../launchpad/ToolMasthead';
import SubjectPicker from '../launchpad/SubjectPicker';
import { useSubjectAccess } from '../launchpad/SubjectAccess';
import { usePulse } from '../../hooks/usePulse';
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { ArrowLeft, ChevronDown as ChevronDownIcon, Download, Search, X, Link2, Check as CheckIcon } from 'lucide-react';
import { categoryOf, logicalQuestionIdentity, siblingsFor, strandsFor, subjectAtlasStats, taggedYearsForSubject, topicLabel, topicsForSubject, topicYearSets, type SubjectTopic, type TopicSibling } from './topics';
import { addCard, hasCard, removeCard } from './reviewStore';
import { masteryForSubject, type TopicMastery } from './topicMastery';
import { downloadPack } from './revisionPack';
import VaultQuestionCard from './VaultQuestionCard';
import HorizontalTabs from '../ui/HorizontalTabs';
import { releaseVaultPdfs } from './vaultDocs';
import { buildVaultLink, consumeInitialVaultLocation, initialVaultFocus, prioritiseVaultFocus } from './vaultDeepLink';
import { examTopicTaxonomyFor } from '../../data/examTopics/registry';
import { isModelLoaded, isModelSubject, loadAtlasModel } from './atlasModel';
import { COLORS } from '../../design/tokens';

const PoliticsTopicFeed = React.lazy(() => import('./PoliticsTopicFeed'));

const INK = '#1a1a1a';
const LVL: Record<string, string> = { higher: 'HL', ordinary: 'OL', foundation: 'FL', common: 'CL' };
const CATEGORY_TINT: Record<string, { bg: string; ink: string }> = {
  stem: { bg: '#E8F1F5', ink: '#33658A' },
  language: { bg: '#EFEAF3', ink: '#5B4A7E' },
  business: { bg: '#F6EEDF', ink: '#8A6B2D' },
  'social-environmental': { bg: '#E8F2EC', ink: '#1F5F3E' },
  'practical-applied': { bg: '#ECEFF0', ink: '#46555E' },
  arts: { bg: '#F6EAED', ink: '#84495A' },
  other: { bg: 'var(--surface-soft)', ink: '#6B635A' },
};
// Curriculum sections of the index, in reading order. The tint appears only
// as the small dot beside each section eyebrow — rows stay white and ruled.
const CATEGORY_ORDER = ['stem', 'language', 'business', 'social-environmental', 'practical-applied', 'arts', 'other'] as const;

const CATEGORY_LABEL: Record<string, string> = {
  stem: 'Sciences & Maths',
  language: 'Languages',
  business: 'Business',
  'social-environmental': 'Social & Environmental',
  'practical-applied': 'Practical & Applied',
  arts: 'Arts',
  other: 'Other subjects',
};

interface Props {
  subjects: { id: string; label: string }[];
  mineIds: string[];
  uid?: string;
  subjectLabel: (id: string) => string;
  /** Subject explicitly chosen in Paper Trail before opening its topic map. */
  initialSubjectId?: string;
  /** Re-open the feed at this subject/topic — set when returning from a
   *  "Full paper" round-trip (the parent carries it on the viewer view). */
  restore?: { subjectId: string; subtopicId: string; level?: string };
  onOpenQuestion: (t: TopicSibling, origin: { subjectId: string; subtopicId: string; level?: string }) => void;
  onBack: () => void;
}

const ReviseByTopic: React.FC<Props> = ({ subjects, mineIds, uid, subjectLabel, initialSubjectId, restore, onOpenQuestion, onBack }) => {
  // A shared "?subject=…&topic=…" link opens the vault straight at that topic
  // (consumed once per load — see vaultDeepLink; safe, never touches history).
  const [boot] = useState(() => consumeInitialVaultLocation());
  const canSelectSubject = useSubjectAccess();
  const [scope, setScope] = useState<'mine' | 'all'>(mineIds.length ? 'mine' : 'all');
  const [subjectId, setSubjectState] = useState<string | null>(() => {
    let saved = '';
    try { saved = localStorage.getItem(`atlas.subject:${uid ?? 'guest'}`) ?? ''; } catch { /* private mode */ }
    const candidates = [restore?.subjectId, initialSubjectId, boot?.subjectId, saved, ...mineIds, ...subjects.map(s => s.id)];
    return candidates.find(id => id && subjects.some(s => s.id === id && canSelectSubject(s.label))) ?? null;
  });
  const setSubjectId = (id: string) => {
    const selected = subjects.find(s => s.id === id);
    if (selected && canSelectSubject(selected.label)) setSubjectState(id);
  };
  const [previewId, setPreviewId] = useState<string | null>(null);
  useEffect(() => { if (subjectId) {try {localStorage.setItem(`atlas.subject:${uid ?? 'guest'}`,subjectId);} catch { /* private mode */ }} setPreviewId(null); },[subjectId,uid]);
  const [subtopicId, setSubtopicId] = useState<string | null>(restore?.subjectId === subjectId ? restore.subtopicId : boot?.subjectId === subjectId ? boot.subtopicId ?? null : null);
  const [copied, pulseCopied, clearCopied] = usePulse(2000);
  const [sort, setSort] = useState<'reference' | 'busiest' | 'frequent'>('busiest');
  // A card's "Topic Atlas" link (atlasModel.atlasLinkForCard) also names its question: open the topic on that
  // question's year and level.
  const [focus] = useState(() => (boot ? initialVaultFocus() : null));
  const [levelFilter, setLevelFilter] = useState<'all' | string>(restore?.subjectId === subjectId ? restore.level ?? 'all' : focus?.level ?? 'all');
  const [yearFilter, setYearFilter] = useState<'all' | number>(focus?.year ?? 'all');
  const [topicQuery, setTopicQuery] = useState('');
  const [politicsView, setPoliticsView] = useState<'tasks' | 'papers'>('tasks');
  const [revVer, setRevVer] = useState(0); // bump to re-read review-deck membership
  // Language preference — English by default, remembered per device. The feed
  // shows one edition per question; the other stays a click away.
  const [langPref, setLangPref] = useState<'ev' | 'iv'>(() => {
    if (focus?.fileid) return /IV(?:-deferred)?\.pdf$/i.test(focus.fileid) ? 'iv' : 'ev';
    try { return localStorage.getItem('atlas.lang') === 'iv' ? 'iv' : 'ev'; } catch { return 'ev'; }
  });
  const pickLang = (l: 'ev' | 'iv') => {
    setLangPref(l);
    try { localStorage.setItem('atlas.lang', l); } catch { /* private mode */ }
  };

  // The vault feed keeps a small pool of open PDFs — release them on exit.
  useEffect(() => () => releaseVaultPdfs(), []);
  // Drilling in/out replaces the whole view, so the focused element vanishes
  // and focus falls back to <body>. Land keyboard/screen-reader users on the
  // new level's heading instead (skipping the initial mount — no focus theft).
  const level = subjectId ? (subtopicId ? 2 : 1) : 0;
  const headingRef = useRef<HTMLHeadingElement | null>(null);
  const prevLevel = useRef(level);
  useEffect(() => {
    if (prevLevel.current !== level) headingRef.current?.focus();
    prevLevel.current = level;
  }, [level]);
  // A new topic starts with fresh level + year filters.
  const focusUsed = useRef(false);
  const filterScope = useRef<string | null>(null);
  useEffect(() => {
    // Replayed setup for the same topic must keep its link focus or the
    // student's selected filters. A different topic still starts afresh.
    const scope = JSON.stringify([subtopicId, subjectId, restore?.subjectId, restore?.subtopicId, restore?.level]);
    if (filterScope.current === scope) return;
    filterScope.current = scope;
    if (!focusUsed.current && focus && boot?.subjectId === subjectId && boot?.subtopicId === subtopicId) {
      focusUsed.current = true;
      setLevelFilter(focus.level ?? 'all');
      setYearFilter(focus.year ?? 'all');
      return;
    }
    setLevelFilter(restore?.subjectId === subjectId && restore?.subtopicId === subtopicId ? restore.level ?? 'all' : 'all');
    setYearFilter('all');
  }, [subtopicId, subjectId, restore?.subjectId, restore?.subtopicId, restore?.level]);
  // Reset the topic search when switching subjects.
  useEffect(() => { setTopicQuery(''); }, [subjectId]);
  // Audited exam taxonomies have a deliberate reference order. Canonical
  // syllabus taxonomies retain the Atlas's existing busiest-first default.
  useEffect(() => {
    setSort(subjectId && examTopicTaxonomyFor(subjectId) ? 'reference' : 'busiest');
  }, [subjectId]);
  // The "Copied" confirmation is per-topic.
  useEffect(() => { clearCopied(); }, [subtopicId, clearCopied]);

  const copyTopicLink = async () => {
    if (!subjectId || !subtopicId) return;
    const url = buildVaultLink(subjectId, subtopicId);
    try {
      await navigator.clipboard.writeText(url);
      pulseCopied();
    } catch {
      // Clipboard blocked (insecure context / permissions) — surface the URL so
      // the student can still copy it by hand rather than failing silently.
      window.prompt('Copy this link to share the topic:', url);
    }
  };

  const toggleReview = (q: TopicSibling) => {
    const id = { subjectId: q.subjectId, year: q.year, level: q.level, lang: q.lang, fileid: q.fileid, n: q.n };
    if (hasCard(uid, id)) removeCard(uid, id);
    else addCard(uid, id, subtopicId ?? undefined, Date.now());
    setRevVer(v => v + 1);
  };

  // The single model: a subject's filing (which part sits under which heading) loads when the subject opens.
  const [modelReady, setModelReady] = useState(0);
  const modelPending = Boolean(subjectId && isModelSubject(subjectId) && !isModelLoaded(subjectId));
  useEffect(() => {
    if (!subjectId || !isModelSubject(subjectId) || isModelLoaded(subjectId)) return;
    let live = true;
    loadAtlasModel(subjectId).then(() => { if (live) setModelReady(v => v + 1); });
    return () => { live = false; };
  }, [subjectId]);

  // Per-topic mastery for the chosen subject (accuracy + FSRS retention).
  const masteryMap = useMemo(() => {
    void revVer; // recompute after adding cards changes retention signals
    void modelReady;
    const m = new Map<string, TopicMastery>();
    if (subjectId) for (const t of masteryForSubject(uid, subjectId)) m.set(t.subtopicId, t);
    return m;
  }, [subjectId, uid, revVer, modelReady]);

  const baseTopics: SubjectTopic[] = useMemo(() => { void modelReady; return subjectId ? topicsForSubject(subjectId) : []; }, [subjectId, modelReady]);
  const totalYears = useMemo(() => (subjectId ? taggedYearsForSubject(subjectId) : 0), [subjectId]);
  const sortedTopics: SubjectTopic[] = useMemo(() => {
    if (sort === 'busiest') return baseTopics; // already count-sorted
    if (sort === 'reference' && subjectId) {
      const taxonomy = examTopicTaxonomyFor(subjectId);
      const order = new Map(
        taxonomy?.groups.flatMap(group => group.topicIds).map((id, index) => [id, index]) ?? [],
      );
      return [...baseTopics].sort((a, b) =>
        (order.get(a.subtopicId) ?? Number.MAX_SAFE_INTEGER) -
        (order.get(b.subtopicId) ?? Number.MAX_SAFE_INTEGER));
    }
    return [...baseTopics].sort((a, b) => b.years - a.years || b.count - a.count || a.label.localeCompare(b.label));
  }, [baseTopics, sort, subjectId]);
  // Type-to-filter topics — subjects like Geography carry 40+ topics.
  const topics: SubjectTopic[] = useMemo(() => {
    const q = topicQuery.trim().toLowerCase();
    if (!q) return sortedTopics;
    return sortedTopics.filter(t => t.label.toLowerCase().includes(q));
  }, [sortedTopics, topicQuery]);
  const allEditions = useMemo(
    () => { void modelReady; return subjectId && subtopicId ? siblingsFor(subjectId, subtopicId) : []; },
    [subjectId, subtopicId, modelReady],
  );
  const hasIrish = useMemo(() => allEditions.some(q => q.lang === 'iv'), [allEditions]);
  // One edition per printed question: the preferred language where it exists,
  // the other edition otherwise (an Irish-only sitting still shows under
  // English, marked as Gaeilge on the card).
  const questions = useMemo(() => {
    const byQ = new Map<string, TopicSibling>();
    for (const q of allEditions) {
      const key = logicalQuestionIdentity(q);
      const cur = byQ.get(key);
      if (!cur || (cur.lang !== langPref && q.lang === langPref)) byQ.set(key, q);
    }
    return [...byQ.values()].sort((a, b) => b.year - a.year || a.level.localeCompare(b.level) || a.n.localeCompare(b.n, undefined, { numeric: true }));
  }, [allEditions, langPref]);

  if (modelPending) {
    return <div className="w-full max-w-2xl mx-auto pb-12"><p role="status" className="text-[13px] py-6" style={{ color: '#7a7068' }}>Loading this subject’s topics…</p></div>;
  }

  if (subjectId === 'politics-and-society' && subtopicId && politicsView === 'tasks') {
    return <div className="w-full max-w-2xl mx-auto pb-12">
      <button onClick={() => setSubtopicId(null)} className="mb-5 flex items-center gap-2 rounded-lg border-2 border-[#383838] px-3 py-2 text-sm font-semibold"><ArrowLeft size={15} /> Politics and Society</button>
      <h2 ref={headingRef} tabIndex={-1} className="mb-3 text-2xl font-semibold outline-none" style={{ fontFamily: "'Source Serif 4', serif" }}>{topicLabel(subtopicId)}</h2>
      <button onClick={() => setPoliticsView('papers')} className="mb-5 rounded-lg border-2 border-[#383838] px-3 py-2 text-sm font-semibold">Browse full printed questions</button>
      <React.Suspense fallback={<p role="status">Loading practice tasks…</p>}>
        <PoliticsTopicFeed key={subtopicId} topicId={subtopicId} />
      </React.Suspense>
    </div>;
  }

  // ── Level 2: the feed — one edition per question, newest first, real
  //    paper crops with the scheme a tap below. Quiet text controls. ──
  if (subjectId && subtopicId) {
    const years = new Set(questions.map(q => q.year));
    const referenceEntries = examTopicTaxonomyFor(subjectId)?.topics
      .find(topic => topic.id === subtopicId)?.officialQuestionKeys.length ?? 0;
    const referenceOnly = questions.length === 0 && referenceEntries > 0;
    const levels = [...new Set(questions.map(q => q.level))];
    const yearList = [...years].sort((a, b) => b - a);
    const inYear = yearFilter === 'all' ? questions : questions.filter(q => q.year === yearFilter);
    const filtered = levelFilter === 'all' ? inYear : inYear.filter(q => q.level === levelFilter);
    const shown = prioritiseVaultFocus(filtered, boot?.subjectId === subjectId && boot?.subtopicId === subtopicId ? focus : null);
    const levelCount = (l: string) => (l === 'all' ? inYear.length : inYear.filter(q => q.level === l).length);
    return (
      <div className="w-full max-w-2xl mx-auto pb-12">
        <button onClick={() => setSubtopicId(null)} className="flex items-center gap-1.5 text-[13px] font-medium mb-5" style={{ color: '#7a7068' }}>
          <ArrowLeft size={15} /> {subjectLabel(subjectId)}
        </button>
        <p className="mb-1 text-[10px] font-bold uppercase tracking-[0.15em]" style={{ color: (CATEGORY_TINT[categoryOf(subjectId) as string] ?? CATEGORY_TINT.other).ink }}>
          {subjectLabel(subjectId)} · {CATEGORY_LABEL[categoryOf(subjectId) as string] ?? 'Topic Atlas'}
        </p>
        <h2 ref={headingRef} tabIndex={-1} className="text-[26px] font-semibold mb-1 outline-none text-[#1a1a1a] dark:text-zinc-100" style={{ fontFamily: "'Source Serif 4', serif" }}>{topicLabel(subtopicId)}</h2>
        {referenceOnly ? (
          <p aria-live="polite" className="text-[13px] mb-5 tabular-nums" style={{ color: '#8d857c' }}>
            {referenceEntries} reference entr{referenceEntries === 1 ? 'y' : 'ies'} · official source files pending
          </p>
        ) : shown.length === questions.length ? (
          <div className="mb-5 flex items-center" aria-label={`${questions.length} questions across ${years.size} years, marking scheme beneath each`}>
            {[
              { v: String(questions.length), l: questions.length === 1 ? 'Question' : 'Questions' },
              { v: String(years.size), l: years.size === 1 ? 'Year' : 'Years' },
              { v: levels.map(l => LVL[l] ?? l).join(' · ') || 'All levels', l: 'Levels' },
            ].map((cell, i) => (
              <div key={cell.l} className={i > 0 ? 'border-l pl-4 sm:pl-5' : ''} style={{ borderColor: '#eeebe6', paddingRight: 18 }}>
                <p className="text-[16px] font-semibold tabular-nums leading-tight" style={{ fontFamily: "'Source Serif 4', serif", color: INK }}>{cell.v}</p>
                <p className="mt-0.5 text-[9px] font-bold uppercase tracking-[0.14em]" style={{ color: '#9e9186' }}>{cell.l}</p>
              </div>
            ))}
          </div>
        ) : (
          <p aria-live="polite" className="text-[13px] mb-5 tabular-nums" style={{ color: '#8d857c' }}>
            {shown.length} of {questions.length} questions{yearFilter !== 'all' ? ` · ${yearFilter}` : ''}{levelFilter !== 'all' ? ` · ${LVL[levelFilter] ?? levelFilter}` : ''}
          </p>
        )}

        <div className="flex items-center gap-x-5 gap-y-3 flex-wrap pb-3 mb-6" style={{ borderBottom: '1px solid var(--hairline)' }}>
          {levels.length > 1 && (
            <HorizontalTabs
              variant="pill"
              size="sm"
              label="Level"
              className="shrink-0"
              value={levelFilter}
              onChange={l => setLevelFilter(l)}
              options={['all', ...levels].map(l => ({ value: l, label: `${l === 'all' ? 'All levels' : LVL[l] ?? l} ${levelCount(l)}` }))}
            />
          )}
          {hasIrish && (
            <HorizontalTabs
              variant="pill"
              size="sm"
              label="Language"
              className="shrink-0"
              value={langPref}
              onChange={pickLang}
              options={[{ value: 'ev', label: 'English' }, { value: 'iv', label: 'Gaeilge' }]}
            />
          )}
          {yearList.length > 3 && (
            <div className="relative">
              <select
                value={yearFilter === 'all' ? 'all' : String(yearFilter)}
                onChange={e => setYearFilter(e.target.value === 'all' ? 'all' : Number(e.target.value))}
                aria-label="Year"
                className={`appearance-none cursor-pointer rounded-[10px] py-[8px] pl-3 pr-8 text-[12.5px] font-semibold outline-none transition-colors ${
                  yearFilter === 'all'
                    ? 'bg-zinc-100 text-[#8d857c] hover:text-[#57534e] dark:bg-surface-soft dark:text-zinc-400'
                    : 'bg-white text-[#1a1a1a] shadow-[0_1px_2px_rgba(26,23,20,0.10)] ring-1 ring-[#E5E1DA] dark:bg-zinc-600 dark:text-white dark:ring-zinc-600'
                }`}
              >
                <option value="all">All years</option>
                {yearList.map(y => <option key={y} value={y}>{y}</option>)}
              </select>
              <ChevronDownIcon size={14} aria-hidden="true" className="pointer-events-none absolute right-2.5 top-1/2 -translate-y-1/2" style={{ color: '#8d857c' }} />
            </div>
          )}
          <span className="flex-1" />
          {questions.length > 0 && (
            <button
              onClick={() => downloadPack({
                subjectLabel: subjectLabel(subjectId),
                topicLabel: topicLabel(subtopicId),
                questions: shown.length ? shown : questions,
                dateIso: new Date(Date.now()).toISOString().slice(0, 10),
              })}
              className="flex items-center gap-1.5 text-[12.5px] font-medium transition-colors hover:text-[#1a1a1a]"
              style={{ color: '#8d857c' }}
            >
              <Download size={13} /> Export
            </button>
          )}
          <button
            onClick={copyTopicLink}
            aria-label="Copy a shareable link to this topic"
            className="flex items-center gap-1.5 text-[12.5px] font-medium transition-colors hover:text-[#1a1a1a]"
            style={copied ? { color: '#1F5F3E' } : { color: '#8d857c' }}
          >
            {copied ? <><CheckIcon size={13} /> Copied</> : <><Link2 size={13} /> Share</>}
          </button>
        </div>

        {subjectId === 'politics-and-society' && <button onClick={() => setPoliticsView('tasks')} className="mb-5 rounded-lg border-2 border-[#383838] px-3 py-2 text-sm font-semibold">Browse individual practice tasks</button>}

        <div className="space-y-5">
          {referenceOnly ? (
            <p className="text-[13px] py-3 leading-relaxed" style={{ color: '#8d857c' }}>
              This reference topic is retained, but its official question material is not available in the local SEC corpus yet.
            </p>
          ) : shown.length === 0 ? (
            <p className="text-[13px] py-3" style={{ color: '#8d857c' }}>
              No questions match that filter. <button onClick={() => { setLevelFilter('all'); setYearFilter('all'); }} className="font-semibold underline" style={{ color: INK }}>Show all</button>
            </p>
          ) : shown.map(q => {
            void revVer; // recompute membership when the deck changes
            const saved = hasCard(uid, { subjectId: q.subjectId, year: q.year, level: q.level, lang: q.lang, fileid: q.fileid, n: q.n });
            return (
              <VaultQuestionCard
                key={`${q.year}-${q.level}-${q.lang}-${q.fileid}-${q.n}`}
                sibling={q}
                saved={saved}
                onToggleReview={() => toggleReview(q)}
                onOpenInPaper={() => onOpenQuestion(q, { subjectId, subtopicId, ...(levelFilter !== 'all' ? { level: levelFilter } : {}) })}
                topicId={subtopicId}
                onOpenTopic={id => setSubtopicId(id)}
              />
            );
          })}
        </div>
      </div>
    );
  }

  // ── Level 1: the topic map — an editorial index: curriculum units as
  //    ruled sections, each topic a quiet row with its cross-year record. ──
  if (subjectId) {
    const examTaxonomy = examTopicTaxonomyFor(subjectId);
    const stats = subjectAtlasStats(subjectId);
    const yearSets = topicYearSets(subjectId);
    const strands = strandsFor(subjectId, topics.map(t => t.subtopicId));
    const topicById = new Map(topics.map(t => [t.subtopicId, t]));
    return (
      <div className="lp-atlas pb-12">
        <ToolMasthead tool="topic-atlas" eyebrow="Follow the topic" title="Topic Atlas." subtitle="Past questions, connected by what they ask." />
        <div className="lp-atlas-controls"><SubjectPicker value={subjectId} options={subjects.map(s => ({value:s.id,label:s.label}))} onChange={setSubjectId} /><p className="lp-body">{stats.questions.toLocaleString()} questions · {stats.yearMin}–{stats.yearMax}</p></div>
        <div className="lp-atlas-workspace"><section>
        <div className="flex items-center gap-x-5 gap-y-3 flex-wrap pb-3 mb-2" style={{ borderBottom: '1px solid var(--hairline)' }}>
          <HorizontalTabs
            variant="pill"
            size="sm"
            label="Sort topics"
            className="shrink-0"
            value={sort}
            onChange={s => setSort(s)}
            options={([...(examTaxonomy ? ['reference'] as const : []), 'busiest', 'frequent'] as const).map(s => ({
              value: s,
              label: s === 'reference' ? 'A–Z' : s === 'busiest' ? 'Most asked' : 'Most recurrent',
            }))}
          />
          <span className="flex-1" />
          {sortedTopics.length > 8 && (
            <div className="relative">
              <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" style={{ color: '#a8a29e' }} />
              <input
                type="text"
                value={topicQuery}
                onChange={e => setTopicQuery(e.target.value)}
                placeholder="Search topics"
                aria-label="Search topics"
                className="w-48 appearance-none rounded-[10px] bg-zinc-100 py-[8px] pl-8 pr-8 text-[13px] outline-none transition-shadow placeholder:text-[#a8a29e] focus:ring-2 focus:ring-accent/28 dark:bg-surface-soft dark:text-zinc-100"
                style={{ color: INK }}
              />
              {topicQuery && (
                <button onClick={() => setTopicQuery('')} aria-label="Clear search"
                  className="absolute right-2.5 top-1/2 -translate-y-1/2" style={{ color: '#a8a29e' }}>
                  <X size={13} />
                </button>
              )}
            </div>
          )}
        </div>
        {topics.length === 0 ? (
          <p className="text-[13px] py-4" style={{ color: '#8d857c' }}>
            No topics match “{topicQuery.trim()}”. <button onClick={() => setTopicQuery('')} className="font-semibold underline" style={{ color: INK }}>Clear</button>
          </p>
        ) : (() => {
          // Contents numbering runs continuously through the whole volume,
          // so the strand sections read like chapters of one book.
          const referenceOrder = new Map(examTaxonomy?.groups.flatMap(group => group.topicIds).map((id, index) => [id, index]) ?? []);
          const orderedByStrand = strands
            .map(strand => {
              const strandTopics = strand.subtopicIds
                .map(id => topicById.get(id))
                .filter((t): t is SubjectTopic => !!t);
              const ordered = [...strandTopics].sort((a, b) =>
                sort === 'reference'
                  ? (referenceOrder.get(a.subtopicId) ?? Number.MAX_SAFE_INTEGER) - (referenceOrder.get(b.subtopicId) ?? Number.MAX_SAFE_INTEGER)
                  : sort === 'busiest'
                  ? b.count - a.count || b.years - a.years || a.label.localeCompare(b.label)
                  : b.years - a.years || b.count - a.count || a.label.localeCompare(b.label));
              return { strand, ordered };
            })
            .filter(entry => entry.ordered.length > 0);
          const contentsNo = new Map<string, number>();
          let running = 0;
          for (const entry of orderedByStrand) for (const t of entry.ordered) contentsNo.set(t.subtopicId, ++running);
          return orderedByStrand.map(({ strand, ordered }) => (
            <section key={strand.id} className="mt-7">
              <div className="flex items-center gap-3 mb-1">
                <h3 className="shrink-0 text-[11px] font-bold uppercase tracking-[0.14em]" style={{ color: '#9e9186' }}>{strand.name}</h3>
                <span className="flex-1 h-px" style={{ backgroundColor: '#e7e3de' }} />
                <span className="shrink-0 text-[12px] tabular-nums" style={{ color: '#b3aca3' }}>
                  {ordered.reduce((a, t) => a + t.count, 0).toLocaleString()} q
                </span>
              </div>
              <div className="space-y-2">
                {ordered.map(t => {
                  const m = masteryMap.get(t.subtopicId);
                  const masteryColor = m ? (m.mastery >= 70 ? '#3A8D5F' : COLORS.accent) : null;
                  const asked = yearSets.get(t.subtopicId) ?? new Set<number>();
                  return (
                    <button
                      key={t.subtopicId}
                      onClick={() => setSubtopicId(t.subtopicId)} onFocus={() => setPreviewId(t.subtopicId)}
                      className="group w-full flex items-center gap-3.5 rounded-xl border border-[#E5E1DA] bg-white px-4 py-3 text-left transition-all duration-150 hover:-translate-y-[1px] hover:border-[#383838] dark:border-zinc-700 dark:bg-surface-paper dark:hover:border-zinc-400"
                    >
                      <span aria-hidden="true" className="w-6 shrink-0 text-right text-[13px] tabular-nums" style={{ fontFamily: "'Source Serif 4', serif", color: '#b3aca3' }}>
                        {String(contentsNo.get(t.subtopicId) ?? 0).padStart(2, '0')}
                      </span>
                      <span className="flex-1 min-w-0">
                        <span className="block text-[15.5px] leading-snug text-[#1a1a1a] dark:text-zinc-100" style={{ fontFamily: "'Source Serif 4', serif" }}>{t.label}</span>
                        <span className="block sm:hidden text-[11.5px] mt-0.5 tabular-nums" style={{ color: '#9e9186' }}>{t.count} questions · {t.years} of {totalYears} years</span>
                      </span>
                      {masteryMap.size > 0 && (
                        <span className="shrink-0 w-10 text-right text-[11px] font-semibold tabular-nums" style={{ color: masteryColor ?? '#d8d3cc' }}>
                          {m ? `${m.mastery}%` : ''}
                        </span>
                      )}
                      <span className="shrink-0 w-10 text-right text-[13px] tabular-nums" style={{ color: '#8d857c' }}>{t.count}</span>
                      <span className="shrink-0 hidden sm:flex items-center gap-[2px]" aria-label={`Asked in ${t.years} of ${totalYears} years`}>
                        {stats.years.map(y => (
                          <span
                            key={y}
                            title={String(y)}
                            className="inline-block w-[4.5px] h-[13px] rounded-[2px] transition-colors"
                            style={{ backgroundColor: asked.has(y) ? 'rgba(var(--nsu-orange-rgb), 0.55)' : 'var(--surface-soft)' }}
                          />
                        ))}
                      </span>
                    </button>
                  );
                })}
              </div>
            </section>
          ));
        })()}
        <p className="lp-body mt-5 text-xs">Frequency describes past papers, not what will appear next.</p>
        </section><aside className="lp-panel lp-atlas-preview">{(() => {const selected = topics.find(t => t.subtopicId === previewId) ?? topics[0];return selected ? <><p className="lp-eyebrow">Selected topic</p><h2 className="lp-title">{selected.label}</h2><p className="lp-body">{selected.count} questions · {selected.years} of {totalYears} years</p><p className="lp-body mt-5">Browse the original questions and open each with its linked marking scheme.</p><button className="lp-button w-full mt-6" onClick={() => setSubtopicId(selected.subtopicId)}>Explore this topic <span aria-hidden="true">→</span></button></> : <p className="lp-body">Choose a topic from the map.</p>;})()}</aside></div>
      </div>
    );
  }

  // ── Level 0: the index — curriculum sections, one ruled row per subject.
  //    Structure and data carry the page; no decoration repeats per row. ──
  const shownSubjects = (scope === 'mine' ? subjects.filter(s => mineIds.includes(s.id)) : subjects);
  const totalQ = subjects.reduce((a, s) => a + subjectAtlasStats(s.id).questions, 0);
  const totalTopics = subjects.reduce((a, s) => a + topicsForSubject(s.id).length, 0);
  const span = subjects.reduce(
    (acc, s) => { const st = subjectAtlasStats(s.id); return { lo: Math.min(acc.lo, st.yearMin), hi: Math.max(acc.hi, st.yearMax) }; },
    { lo: Infinity, hi: 0 },
  );
  const grouped = CATEGORY_ORDER
    .map(cat => ({ cat, items: shownSubjects.filter(s => (categoryOf(s.id) as string) === cat) }))
    .filter(g => g.items.length > 0);
  return (
    <div className="w-full max-w-2xl mx-auto pb-12">
      <button onClick={onBack} className="flex items-center gap-1.5 text-[13px] font-medium mb-5" style={{ color: '#7a7068' }}>
        <ArrowLeft size={15} /> Paper Trail
      </button>
      <h2 ref={headingRef} tabIndex={-1} className="text-[28px] font-semibold mb-1 outline-none text-[#1a1a1a] dark:text-zinc-100" style={{ fontFamily: "'Source Serif 4', serif" }}>
        Topic Atlas
      </h2>
      <p className="text-[14px] leading-relaxed mb-5 max-w-[52ch]" style={{ color: '#5a5550' }}>
        Every question the SEC has asked, mapped by topic.
      </p>
      {subjects.length === 0 ? (
        <p className="text-[13.5px] py-4" style={{ color: '#5a5550' }}>
          The atlas is being charted subject by subject — check back soon.
        </p>
      ) : (
        <>
          {/* The record, stated once — cells divided by hairlines. */}
          <div className="grid grid-cols-3 sm:grid-cols-4 mb-6 py-3.5" style={{ borderTop: '1px solid var(--hairline)', borderBottom: '1px solid var(--hairline)' }}>
            {[
              { v: subjects.length.toLocaleString(), l: subjects.length === 1 ? 'Subject' : 'Subjects' },
              { v: totalTopics.toLocaleString(), l: 'Topics' },
              { v: totalQ.toLocaleString(), l: 'Questions' },
              { v: span.lo <= span.hi ? `${span.lo}–${span.hi}` : '—', l: 'Years', wide: true },
            ].map((cell, i) => (
              <div key={cell.l} className={`${i > 0 ? 'pl-4 sm:pl-5' : ''} ${cell.wide ? 'hidden sm:block' : ''}`} style={i > 0 ? { borderLeft: '1px solid #eeebe6' } : undefined}>
                <p className="text-[19px] font-semibold tabular-nums leading-tight" style={{ fontFamily: "'Source Serif 4', serif", color: INK }}>{cell.v}</p>
                <p className="text-[9.5px] font-bold uppercase tracking-[0.14em] mt-0.5" style={{ color: '#9e9186' }}>{cell.l}</p>
              </div>
            ))}
          </div>
          {mineIds.length > 0 && (
            <HorizontalTabs
              variant="pill"
              size="sm"
              label="Subject scope"
              className="w-fit mb-2"
              value={scope}
              onChange={sc => setScope(sc)}
              options={[{ value: 'mine', label: 'My subjects' }, { value: 'all', label: 'All subjects' }]}
            />
          )}
          {grouped.map(group => {
            const tint = CATEGORY_TINT[group.cat] ?? CATEGORY_TINT.other;
            return (
            <section key={group.cat} className="mt-7">
              <div className="flex items-center gap-2.5 mb-3">
                <span aria-hidden="true" className="inline-block w-[7px] h-[7px] rounded-full shrink-0" style={{ backgroundColor: tint.ink }} />
                <h3 className="shrink-0 text-[11px] font-bold uppercase tracking-[0.14em]" style={{ color: '#9e9186' }}>{CATEGORY_LABEL[group.cat] ?? 'Other subjects'}</h3>
                <span className="flex-1 h-px" style={{ backgroundColor: '#e7e3de' }} />
                <span className="shrink-0 text-[12px] tabular-nums" style={{ color: '#b3aca3' }}>{group.items.length}</span>
              </div>
              {/* Each subject is a volume: a duotone cover carrying its own
                  sixteen-year signature, a white spine of type below. */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {group.items.map(s => {
                  const st = subjectAtlasStats(s.id);
                  const peak = Math.max(1, ...st.perYear.values());
                  return (
                    <button
                      key={s.id}
                      onClick={() => setSubjectId(s.id)}
                      disabled={!canSelectSubject(s.label)}
                      aria-label={`${s.label} — ${st.questions.toLocaleString()} questions across ${topicsForSubject(s.id).length} topics, ${st.yearMin} to ${st.yearMax}`}
                      className="group text-left rounded-2xl overflow-hidden bg-white dark:bg-surface-paper transition-transform duration-200 hover:-translate-y-0.5"
                      style={{ border: '1.5px solid #383838' }}
                    >
                      <span className="block px-5 pt-3.5 pb-3" style={{ backgroundColor: tint.bg }}>
                        <span className="flex items-baseline justify-between gap-3">
                          <span className="text-[9.5px] font-bold uppercase tracking-[0.15em]" style={{ color: tint.ink }}>
                            {st.questions.toLocaleString()} questions
                          </span>
                          <span className="text-[10.5px] font-semibold tabular-nums" style={{ color: tint.ink, opacity: 0.72 }}>{st.yearMin}–{st.yearMax}</span>
                        </span>
                        <span className="mt-2.5 flex items-end gap-[3px] h-[34px]" aria-hidden="true">
                          {st.years.map(y => (
                            <span
                              key={y}
                              title={`${y}: ${st.perYear.get(y) ?? 0} questions`}
                              className="flex-1 rounded-[2px] transition-opacity duration-200 group-hover:opacity-60"
                              style={{
                                height: `${Math.max(12, Math.round(((st.perYear.get(y) ?? 0) / peak) * 100))}%`,
                                backgroundColor: tint.ink,
                                opacity: 0.34,
                              }}
                            />
                          ))}
                        </span>
                      </span>
                      <span className="block px-5 pt-3.5 pb-4">
                        <span className="block text-[19px] leading-snug" style={{ fontFamily: "'Source Serif 4', serif", color: INK }}>{s.label}</span>
                        <span className="mt-1 block text-[12.5px] tabular-nums" style={{ color: '#8d857c' }}>
                          {topicsForSubject(s.id).length} topics mapped
                        </span>
                      </span>
                    </button>
                  );
                })}
              </div>
            </section>
            );
          })}
        </>
      )}
    </div>
  );
};

export default ReviseByTopic;
