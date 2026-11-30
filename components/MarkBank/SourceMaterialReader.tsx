import './mathematics.css';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Mark Bank — source-material reader.
 *
 * Some cards are not answerable from their prompt alone. This reader opens the
 * exact printed source pages or companion illustration sheets from Paper
 * Trail's SEC corpus before the marking-scheme reveal. Pages stay as PDF
 * renders rather than retyped HTML so layout, imagery, emphasis and examination
 * context cannot drift.
 */

import { lockBodyScroll } from '../../utils/bodyScrollLock';
import React, {
  useCallback,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from 'react';
import { createPortal } from 'react-dom';
import type { PDFDocumentProxy } from 'pdfjs-dist';
import type { CardSourceMaterial } from '../../types/markBank';
import CropView from '../PaperTrail/CropView';
import PdfRuler from './PdfRuler';
import { paperStoragePath, paperUrl } from '../PaperTrail/storage';
import { vaultPdf } from '../PaperTrail/vaultDocs';
import { archiveSubjectId } from '../PaperTrail/atlasModel';

interface SourceMaterialReaderProps {
  source: CardSourceMaterial;
  subjectId: string;
  /** The card's citation: an Early Modern History paper is filed apart from Later Modern (archiveSubjectId). */
  questionRef?: string;
  year: number;
  paperFileid: string;
  documentKind?: 'paper' | 'scheme';
  /** The trigger sits between paragraphs rather than at a card's foot. */
  inline?: boolean;
  /** The label already names the document ("OFFICIAL MARKING SCHEME"), so the
   *  reader's heading does not repeat the material name after it. */
  labelNamesMaterial?: boolean;
}

// Some official companions (an aerial photograph, an older legend) are
// published as a single image rather than a PDF. Keep their real extension so
// the exact SEC file is shown, never a re-encoded copy.
const IMAGE_FILE = /\.(?:jpe?g|png)$/i;
const withPdfExtension = (fileid: string) =>
  fileid.toLowerCase().endsWith('.pdf') || IMAGE_FILE.test(fileid) ? fileid : `${fileid}.pdf`;

const clamp = (value: number, max: number) => Math.max(0, Math.min(max, value));

/**
 * What the pages of a `source-illustration` actually are.
 *
 * The reader called every one an "illustration sheet", which is true only of
 * Art's companion booklet: most are pages of the card's own question paper
 * (Economics, Agricultural Science, Geography Part 1, the sciences), and the
 * other companions are Classical Studies' Paper X and Geography's map,
 * photograph and legend. With no separate file the pages are the question
 * paper; a separate file is named by subject, and an Irish-version edition
 * of the paper is still the question paper.
 */
export function illustrationDocument(subjectId: string, source: Pick<CardSourceMaterial, 'label' | 'sourceFileid'>): string {
  if (!source.sourceFileid) return 'question paper';
  if (subjectId === 'art') return 'illustration sheet';
  if (subjectId === 'classical-studies') return 'Paper X';
  if (subjectId === 'geography') {
    if (/legend/i.test(source.label)) return 'map legend';
    if (/photograph/i.test(source.label)) return 'aerial photograph';
    if (/\bmap\b/i.test(source.label)) return 'OS map';
  }
  return 'question paper';
}

const PageStackIcon = () => (
  <svg width="25" height="25" viewBox="0 0 25 25" fill="none" aria-hidden="true">
    <rect x="6.25" y="3.25" width="13.5" height="17.5" rx="2.25" stroke="currentColor" strokeWidth="1.5" />
    <path d="M3.75 7.25v11.1a2.9 2.9 0 0 0 2.9 2.9H16" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
    <path d="M9.25 8h7.5M9.25 11.25h7.5M9.25 14.5h5" stroke="currentColor" strokeWidth="1.35" strokeLinecap="round" />
  </svg>
);

const ArrowIcon: React.FC<{ direction: 'left' | 'right' }> = ({ direction }) => (
  <svg width="17" height="17" viewBox="0 0 20 20" fill="none" aria-hidden="true">
    <path
      d={direction === 'left' ? 'M12.5 4.5 7 10l5.5 5.5' : 'M7.5 4.5 13 10l-5.5 5.5'}
      stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round"
    />
  </svg>
);

const CloseIcon = () => (
  <svg width="18" height="18" viewBox="0 0 20 20" fill="none" aria-hidden="true">
    <path d="m5 5 10 10M15 5 5 15" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" />
  </svg>
);

/** Subjects whose source notes hold instructions needed before the reveal: they
 *  wrap in full and stay visible on phones (index.css .mb-source-notes-full). */
const SOURCE_NOTES_FULL = new Set(['maths', 'physics', 'home-economics', 'japanese', 'russian', 'lcvp']);

const SourceMaterialReader: React.FC<SourceMaterialReaderProps> = ({
  source, subjectId, questionRef, year, paperFileid, documentKind = 'paper', inline = false, labelNamesMaterial = false,
}) => {
  const isIllustration = source.kind === 'source-illustration';
  const isMathematicsPage = subjectId === 'maths' && (source.kind === 'source-question' || source.kind === 'source-scheme');
  const isImage = IMAGE_FILE.test(paperFileid);
  const isScheme = documentKind === 'scheme' || source.documentKind === 'scheme' || source.kind === 'marking-scheme' || source.kind === 'source-scheme';
  const isAccounting = subjectId === 'accounting';
  const maxZoom = isAccounting ? 3 : 2;
  const isSupplementary = source.kind === 'supplementary-text';
  const isLinked = source.kind === 'linked-reading';
  const readings = source.readings ?? [];
  const texts = source.texts ?? [];
  const itemCount = isLinked ? readings.length : isSupplementary ? texts.length : source.pages.length;
  const materialLabel = isSupplementary || isLinked ? 'supplementary reading'
    : source.kind === 'source-scheme' || (isAccounting && isScheme) ? 'worked solution' : isScheme ? 'marking scheme'
    : source.kind === 'source-table' ? 'accounting data'
    : source.kind === 'source-data' ? 'source material'
    : source.kind === 'exam-material' ? 'exam material'
    : source.kind === 'source-paper' || source.kind === 'source-question' ? 'question pages'
    : isIllustration ? illustrationDocument(subjectId, source) : 'source text';
  // "ILLUSTRATION SHEET · Q1 · illustration sheet", "OS MAP · OS map": where
  // the label already names the document, it is not named twice.
  const headingNamesMaterial = labelNamesMaterial
    || (isIllustration && source.label.toLowerCase().includes(materialLabel.toLowerCase()));
  // Where the reader opens (openAt.ts): the page that holds the card's own
  // question, never a cover, and how far down that page the question begins.
  // Without it, the top of the first page, as before.
  const startIndex = Math.max(0, source.openAt ? source.pages.indexOf(source.openAt.page) : 0);
  const startY = source.pageRotations?.[source.pages[startIndex]] ? undefined : source.openAt?.y;
  const [open, setOpen] = useState(false);
  const [pdf, setPdf] = useState<PDFDocumentProxy | null>(null);
  const [failed, setFailed] = useState(false);
  const [pageIndex, setPageIndex] = useState(startIndex);
  const [zoom, setZoom] = useState(1);
  const [measuring, setMeasuring] = useState(false);
  const [measurement, setMeasurement] = useState<number | null>(null);
  const triggerRef = useRef<HTMLButtonElement | null>(null);
  const closeRef = useRef<HTMLButtonElement | null>(null);
  const trackRef = useRef<HTMLDivElement | null>(null);
  const startPanRef = useRef<HTMLDivElement | null>(null);
  const landed = useRef(false);
  const scrollFrame = useRef<number | null>(null);
  const requestedPage = useRef<number | null>(null);
  const swipeStart = useRef<{ x: number; y: number; pointerId: number } | null>(null);

  const url = useMemo(() => paperUrl(paperStoragePath(
    // The corpus's folder for this document, which is not always the deck id
    // (archiveSubjectId): Home Economics is filed as home-economics-s-and-s and
    // an Early Modern History paper as history-early-modern, which the reader
    // used to miss ("That page did not load" on every such card).
    'lc', archiveSubjectId(subjectId, { questionRef, scheme: isScheme }), source.sourceYear ?? year,
    isScheme ? 'scheme' : 'paper', withPdfExtension(source.sourceFileid ?? paperFileid),
  )), [paperFileid, source.sourceFileid, source.sourceYear, subjectId, questionRef, year, isScheme]);
  const regions = useMemo(
    () => source.pages.map((page, index) => {
      const crop = source.regions?.[index];
      if (!source.regions?.length) return [{ p: page }];
      if (Array.isArray(source.regions[0])) return [{ p: page, r: Array.isArray(crop) ? crop : undefined }];
      return source.regions.filter((region): region is { p: number; r: [number, number, number, number]; rotate?: 0 | 90 | 180 | 270 } => !Array.isArray(region) && region.p === page);
    }),
    [source.pages, source.regions],
  );
  const pageAriaLabel = useCallback(
    (page: number) => `${source.label}, PDF page ${page}, shown as an image — © State Examinations Commission`,
    [source.label],
  );

  const close = useCallback(() => {
    setOpen(false);
    requestAnimationFrame(() => triggerRef.current?.focus());
  }, []);

  const show = useCallback(() => {
    setFailed(false);
    requestedPage.current = null;
    landed.current = false;
    setPageIndex(startIndex);
    setZoom(1);
    setMeasuring(false);
    setMeasurement(null);
    setOpen(true);
  }, [startIndex]);

  // Open on the card's own page: move the page strip there at once, before it
  // is painted, so the student never sees the cover slide past.
  useLayoutEffect(() => {
    const track = trackRef.current;
    if (!open || startIndex === 0 || !track) return;
    requestedPage.current = startIndex;
    const smooth = track.style.scrollBehavior;
    track.style.scrollBehavior = 'auto';
    track.scrollLeft = startIndex * track.clientWidth;
    track.style.scrollBehavior = smooth;
    if (track.clientWidth === 0) requestedPage.current = null;
  }, [open, startIndex]);

  // ...and at the question's own height on that page, once the page has been
  // drawn and has a height. Once only: a student who has already scrolled, or
  // who zooms later, is never moved again.
  useEffect(() => {
    const pan = startPanRef.current;
    if (!open || startY === undefined || !pan || typeof ResizeObserver === 'undefined') return;
    const stop = () => { landed.current = true; };
    const land = () => {
      if (landed.current) return;
      const canvas = pan.querySelector('canvas');
      const box = canvas?.getBoundingClientRect();
      if (!box || box.height < 40) return;
      landed.current = true;
      pan.scrollTop = Math.max(0, box.top - pan.getBoundingClientRect().top + pan.scrollTop + startY * box.height);
    };
    const observer = new ResizeObserver(land);
    observer.observe(pan.firstElementChild ?? pan);
    pan.addEventListener('wheel', stop, { passive: true });
    pan.addEventListener('touchstart', stop, { passive: true });
    land();
    return () => {
      observer.disconnect();
      pan.removeEventListener('wheel', stop);
      pan.removeEventListener('touchstart', stop);
    };
  }, [open, pdf, startY]);

  useEffect(() => {
    if (!open || isImage || isSupplementary || isLinked) return;
    let cancelled = false;
    setFailed(false);
    setPdf(null);
    vaultPdf(url)
      .then(document => { if (!cancelled) setPdf(document); })
      .catch(() => { if (!cancelled) setFailed(true); });
    return () => { cancelled = true; };
  }, [open, url, isImage, isSupplementary, isLinked]);

  useEffect(() => {
    if (!open) return;
    const releaseScroll = lockBodyScroll();
    // Advancing to the last page disables the focused Next button. Browsers
    // can then move focus to the body, outside the dialog's key handler.
    const escape = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      event.preventDefault();
      event.stopPropagation();
      close();
    };
    document.addEventListener('keydown', escape, true);
    requestAnimationFrame(() => closeRef.current?.focus());
    return () => {
      document.removeEventListener('keydown', escape, true);
      releaseScroll();
      if (scrollFrame.current !== null) cancelAnimationFrame(scrollFrame.current);
    };
  }, [open, close]);

  const goTo = useCallback((next: number) => {
    const index = clamp(next, itemCount - 1);
    const activeControl = document.activeElement;
    requestedPage.current = index;
    setPageIndex(index);
    const track = trackRef.current;
    if (track && typeof track.scrollTo === 'function') {
      // Move only the page strip. scrollIntoView also scrolls the review behind
      // this dialog, leaving the question displaced when the reader closes.
      track.scrollTo({ left: index * track.clientWidth, behavior: 'smooth' });
    }
    // Reaching the first/last item disables the arrow that was just pressed.
    // Keep keyboard focus in the reader when the browser blurs that control.
    requestAnimationFrame(() => {
      if (activeControl instanceof HTMLButtonElement && activeControl.disabled) {
        activeControl.closest('[role="dialog"]')
          ?.querySelector<HTMLButtonElement>('[aria-current="page"]')?.focus();
      }
    });
  }, [itemCount]);

  const trackScrolled = useCallback(() => {
    if (scrollFrame.current !== null) cancelAnimationFrame(scrollFrame.current);
    scrollFrame.current = requestAnimationFrame(() => {
      const track = trackRef.current;
      if (!track || track.clientWidth === 0) return;
      // Intermediate smooth-scroll positions must not undo a second Next click.
      if (requestedPage.current !== null) {
        if (Math.abs(track.scrollLeft - requestedPage.current * track.clientWidth) > 1) return;
        requestedPage.current = null;
      }
      setPageIndex(clamp(Math.round(track.scrollLeft / track.clientWidth), itemCount - 1));
    });
  }, [itemCount]);

  const swipeStarted = useCallback((event: React.PointerEvent<HTMLDivElement>) => {
    if (measuring || zoom !== 1 || event.isPrimary === false) return;
    requestedPage.current = null;
    swipeStart.current = { x: event.clientX, y: event.clientY, pointerId: event.pointerId };
    try { event.currentTarget.setPointerCapture?.(event.pointerId); } catch { /* capture is an enhancement */ }
  }, [measuring, zoom]);

  const completeSwipe = useCallback((x: number, y: number, pointerId: number) => {
    const start = swipeStart.current;
    if (measuring || !start || start.pointerId !== pointerId || zoom !== 1) return;
    swipeStart.current = null;
    const dx = x - start.x;
    const dy = y - start.y;
    // Direction-aware so an ordinary vertical read never turns a page. The
    // distance is deliberately physical rather than a fraction of viewport:
    // 54px still feels intentional on a 390px phone but is not laborious on a
    // desktop trackpad or tablet.
    if (Math.abs(dx) < 54 || Math.abs(dx) < Math.abs(dy) * 1.15) return;
    goTo(pageIndex + (dx < 0 ? 1 : -1));
  }, [goTo, measuring, pageIndex, zoom]);

  const swipeFinished = useCallback((event: React.PointerEvent<HTMLDivElement>) => {
    completeSwipe(event.clientX, event.clientY, event.pointerId);
  }, [completeSwipe]);

  // CDP/device emulators may expose drag as mouse events without the matching
  // PointerEvent sequence. Real touch uses the pointer path above; this fallback
  // also makes a desktop click-and-drag feel like the same physical reader.
  const mouseSwipeStarted = useCallback((event: React.MouseEvent<HTMLDivElement>) => {
    if (measuring || zoom !== 1 || event.button !== 0) return;
    requestedPage.current = null;
    swipeStart.current = { x: event.clientX, y: event.clientY, pointerId: -1 };
  }, [measuring, zoom]);

  const mouseSwipeFinished = useCallback((event: React.MouseEvent<HTMLDivElement>) => {
    if (swipeStart.current?.pointerId !== -1) return;
    completeSwipe(event.clientX, event.clientY, -1);
  }, [completeSwipe]);

  // Keep an explicit touch path as well as Pointer Events. It matters inside
  // older WKWebView shells, where touch events are present but pointer capture
  // has historically been inconsistent during nested overflow scrolling.
  const touchSwipeStarted = useCallback((event: React.TouchEvent<HTMLDivElement>) => {
    if (measuring || zoom !== 1 || event.touches.length !== 1) return;
    requestedPage.current = null;
    const touch = event.touches[0];
    swipeStart.current = { x: touch.clientX, y: touch.clientY, pointerId: -2 };
  }, [measuring, zoom]);

  const touchSwipeFinished = useCallback((event: React.TouchEvent<HTMLDivElement>) => {
    const touch = event.changedTouches[0];
    if (!touch || swipeStart.current?.pointerId !== -2) return;
    completeSwipe(touch.clientX, touch.clientY, -2);
  }, [completeSwipe]);

  const trapDialogKeys = useCallback((event: React.KeyboardEvent<HTMLDivElement>) => {
    if (event.key !== 'Tab') return;
    const controls = Array.from(event.currentTarget.querySelectorAll<HTMLElement>(
      'button:not([disabled]), a[href], [tabindex]:not([tabindex="-1"])',
    )).filter(control => !control.hasAttribute('hidden'));
    if (!controls.length) return;
    const first = controls[0];
    const last = controls[controls.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    } else if (!controls.includes(document.activeElement as HTMLElement)) {
      event.preventDefault();
      first.focus();
    }
  }, []);

  const modal = open && typeof document !== 'undefined' ? createPortal(
    <div className="mark-bank-theme mb-source-reader-overlay frame-dialog">
      <div
        className={`mb-source-reader-dialog${isAccounting ? ' mb-source-reader-accounting' : ''}${isMathematicsPage ? ' mb-source-reader-question' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-labelledby="mb-source-reader-title"
        onKeyDown={trapDialogKeys}
      >
        <header className={`mb-source-reader-header${isLinked ? ' mb-source-reader-header-linked' : ''}`}>
          <div className="mb-source-reader-heading">
            <span>{headingNamesMaterial ? source.label : `${source.label} · ${materialLabel}`}</span>
            <h2 id="mb-source-reader-title">{source.title}</h2>
            {source.measurementRequired && (
              <div className="mb-source-reader-measure">
                <button type="button" aria-pressed={measuring} onClick={() => { setMeasuring(value => !value); setMeasurement(null); }}>
                  {measuring ? 'Finish measuring' : 'Measure in cm'}
                </button>
                <span aria-live="polite">{measuring
                  ? measurement === null ? 'Select two endpoints on the page.' : `${measurement.toFixed(2)} cm on the printed page`
                  : 'Uses the original printed scale at any zoom.'}</span>
              </div>
            )}
          </div>
          {!isLinked && <div className="mb-source-reader-tools" aria-label="Page display controls">
            <button
              type="button"
              onClick={() => setZoom(value => Math.max(1, Number((value - 0.25).toFixed(2))))}
              disabled={zoom <= 1}
              aria-label="Zoom out"
              title="Zoom out"
            >
              <span aria-hidden="true">−</span>
            </button>
            <span aria-live="polite">{Math.round(zoom * 100)}%</span>
            <button
              type="button"
              onClick={() => setZoom(value => Math.min(maxZoom, Number((value + 0.25).toFixed(2))))}
              disabled={zoom >= maxZoom}
              aria-label="Zoom in"
              title="Zoom in"
            >
              <span aria-hidden="true">+</span>
            </button>
          </div>}
          <button ref={closeRef} type="button" className="mb-source-reader-close" onClick={close} aria-label={`Close ${materialLabel}`}>
            <CloseIcon />
          </button>
        </header>

        {isLinked ? (
          <div className="mb-source-reader-reading-list">
            <p>{source.presentationNote}</p>
            {readings.map(reading => (
              <article key={reading.sourceUrl}>
                <h3>{reading.title}</h3>
                <p>{reading.author} · {reading.edition}</p>
                <p>{reading.location}</p>
                <a href={reading.sourceUrl} target="_blank" rel="noreferrer">
                  Read {reading.title}{' '}<span>Opens in a new tab</span>
                </a>
              </article>
            ))}
          </div>
        ) : <div
          ref={trackRef}
          className="mb-source-reader-track"
          onScroll={trackScrolled}
          onPointerDown={swipeStarted}
          onPointerUp={swipeFinished}
          onPointerCancel={() => { swipeStart.current = null; }}
          onMouseDown={mouseSwipeStarted}
          onMouseUp={mouseSwipeFinished}
          onTouchStart={touchSwipeStarted}
          onTouchEnd={touchSwipeFinished}
          style={{ touchAction: zoom === 1 ? 'pan-y' : 'auto' }}
          aria-label={`${source.label} ${isSupplementary ? 'poems' : 'pages'}`}
        >
          {isSupplementary ? texts.map((text, index) => (
            <section key={text.title} className="mb-source-reader-slide" aria-label={`Poem ${index + 1} of ${itemCount}`}>
              <div className="mb-source-reader-page-meta">
                <span>Supplementary reading</span><span>{index + 1} / {itemCount}</span>
              </div>
              <div className="mb-source-reader-page-pan">
                <article className="mb-source-reader-poem" style={{ fontSize: `${zoom}em` }}>
                  <h3>{text.title}</h3>
                  <p className="mb-source-reader-poet">{text.author}</p>
                  {text.stanzas.map((lines, stanza) => (
                    <p className="mb-source-reader-stanza" key={stanza}>
                      {lines.map((line, number) => <span key={number}>{line}</span>)}
                    </p>
                  ))}
                </article>
              </div>
            </section>
          )) : source.pages.map((page, index) => (
            <section
              key={page}
              className="mb-source-reader-slide"
              aria-label={`Source page ${index + 1} of ${source.pages.length}`}
            >
              <div className="mb-source-reader-page-meta">
                <span>PDF page {page}</span>
                <span>{index + 1} / {source.pages.length}</span>
              </div>
              <div className="mb-source-reader-page-pan" ref={index === startIndex ? startPanRef : undefined}>
                <div
                  className="mb-source-reader-paper"
                  // Enlarged, the page is wider than the reader and pans; the 900px
                  // reading width is for the fitted page only.
                  style={{ width: `${zoom * 100}%`, ...(zoom > 1 ? { maxWidth: 'none' } : null) }}
                >
                  {isImage ? (
                    failed ? (
                      <div className="mb-source-reader-failed">
                        <strong>That image did not load.</strong>
                        <span>You can open the original examination image below.</span>
                      </div>
                    ) : (
                      <img
                        src={url}
                        alt={pageAriaLabel(page)}
                        onError={() => setFailed(true)}
                        style={{ display: 'block', width: '100%', height: 'auto' }}
                      />
                    )
                  ) : pdf ? (
                    source.measurementRequired ? (
                    /* A printed-scale task (Maths) measures on the page itself. */
                    <div style={{ position: 'relative' }}>
                    <CropView
                      key={`${page}-${zoom}`}
                      pdf={pdf}
                      region={regions[index]}
                      rotation={source.pageRotations?.[page] ?? 0}
                      ariaLabel={pageAriaLabel}
                      maxWidth={isAccounting ? 3300 : isMathematicsPage ? 2400 : Math.min(2400, Math.round(900 * zoom))}
                      failText="This printed page could not be rendered. Open the original paper below."
                    />
                      {measuring && pageIndex === index && (
                        <PdfRuler pdf={pdf} page={page} onMeasure={setMeasurement} />
                      )}
                    </div>
                    ) : (
                    <CropView
                      key={`${page}-${zoom}`}
                      pdf={pdf}
                      region={regions[index]}
                      rotation={source.pageRotations?.[page] ?? 0}
                      ariaLabel={pageAriaLabel}
                      maxWidth={isAccounting ? 3300 : isMathematicsPage ? 2400 : Math.min(2400, Math.round(900 * zoom))}
                      failText="This printed page could not be rendered. Open the original paper below."
                    />
                    )
                  ) : failed ? (
                    <div className="mb-source-reader-failed">
                      <strong>That page did not load.</strong>
                      <span>You can retry or open the original examination document.</span>
                      <button type="button" onClick={() => { setFailed(false); setPdf(null); vaultPdf(url).then(setPdf).catch(() => setFailed(true)); }}>
                        Try again
                      </button>
                    </div>
                  ) : (
                    <div className="mb-source-reader-loading" aria-label="Loading source page">
                      <span />
                      <span />
                      <span />
                      <span />
                    </div>
                  )}
                </div>
              </div>
            </section>
          ))}
        </div>}

        <footer className="mb-source-reader-footer">
          <div className={`mb-source-reader-provenance${SOURCE_NOTES_FULL.has(subjectId) ? ' mb-source-notes-full' : ''}`}>
            <strong>{isSupplementary ? texts[pageIndex]?.edition : source.attribution}</strong>
            {!isLinked && <span>{source.presentationNote}</span>}
            {!isLinked && <a href={isSupplementary ? texts[pageIndex]?.sourceUrl : isImage ? url : `${url}#page=${source.pages[pageIndex]}`} target="_blank" rel="noreferrer">
              {isSupplementary ? 'View this edition and attribution' : `Open the original ${isScheme ? 'marking scheme' : isIllustration && materialLabel !== 'question paper' ? materialLabel : 'paper'}`}
            </a>}
          </div>
          {!isLinked && <div className="mb-source-reader-navigation">
            <button
              type="button" onClick={() => goTo(pageIndex - 1)} disabled={pageIndex === 0}
              aria-label={isSupplementary ? 'Previous poem' : 'Previous source page'}
            >
              <ArrowIcon direction="left" />
            </button>
            <div className="mb-source-reader-dots" aria-label={`${isSupplementary ? 'Poem' : 'Page'} ${pageIndex + 1} of ${itemCount}`}>
              {Array.from({ length: itemCount }, (_, index) => (
                <button
                  key={index}
                  type="button"
                  onClick={() => goTo(index)}
                  aria-label={isSupplementary ? `Read ${texts[index].title}` : `Go to source page ${index + 1}`}
                  aria-current={index === pageIndex ? 'page' : undefined}
                />
              ))}
            </div>
            <button
              type="button" onClick={() => goTo(pageIndex + 1)} disabled={pageIndex === itemCount - 1}
              aria-label={isSupplementary ? 'Next poem' : 'Next source page'}
            >
              <ArrowIcon direction="right" />
            </button>
          </div>}
        </footer>
      </div>
    </div>,
    document.body,
  ) : null;

  return (
    <>
      {source.recordingUnpublished && (
        <p data-testid="mb-recording-unpublished"
          style={{ margin: '12px 0 0', font: "400 14px/1.5 'DM Sans', system-ui, sans-serif", color: 'var(--mb-muted)' }}>
          {RECORDING_UNPUBLISHED}
        </p>
      )}
      <button type="button" ref={triggerRef}
        className={`mb-source-material-trigger${inline ? ' mb-source-material-trigger-inline' : ''}`}
        onClick={show}>
        <span className="mb-source-material-icon"><PageStackIcon /></span>
        <span className="mb-source-material-copy">
          <span>{isMathematicsPage ? `Open ${materialLabel}` : isAccounting && isScheme ? 'Open worked solution' : source.kind === 'source-table' ? 'Open accounting data' : `${source.kind === 'marking-scheme' || source.kind === 'exam-material' ? 'Open' : 'Read'} ${source.label}`}</span>
          <strong>{source.title}</strong>
          <small>
            {isLinked ? `${itemCount} poems · published reading copies` : isSupplementary ? `${itemCount} poems · supplementary reading editions` :
              `${itemCount} printed ${itemCount === 1 ? 'page' : 'pages'} · ${source.kind === 'source-scheme' ? 'official worked solution' : isScheme ? 'official marking guidance' : source.kind === 'source-table' ? 'original tables and figures' : source.kind === 'source-data' ? 'original documents and graphics' : source.kind === 'exam-material' ? 'original examination material' : isIllustration ? 'official examination imagery' : 'exact examination text'}`}
          </small>
        </span>
        <span className="mb-source-material-open" aria-hidden="true">
          <ArrowIcon direction="right" />
        </span>
      </button>
      {modal}
    </>
  );
};

/** Approved wording (coordinator, 2026-11-11) for a listening card whose recording the SEC never published. */
export const RECORDING_UNPUBLISHED = 'The SEC has not published the recording for this paper. The question and the scheme’s answer are shown as printed.';

export default SourceMaterialReader;
