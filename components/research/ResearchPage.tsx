import { usePublicTheme } from '../landing/usePublicTheme';
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The Research pages, under the landing page's own top bar: the list at
 * /research and each report at /research/<name>. Like CERTLE they are
 * documents of their own (research.html, research-around-the-corner.html),
 * so each can be linked, shared and found by a search engine.
 *
 * A report keeps the look it was approved in. Its styles, markup and code are
 * written by its own project into public/assets/research/<name>/ and shown here
 * inside a shadow root, so neither side's styles reach the other. The site
 * allows no inline script, so the report's code arrives as one file.
 */

import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { TextButton } from '../ui/Button';
import { COPY } from '../landing/copy';
import { Container, Display, Eyebrow, Lede } from '../landing/primitives';
import PublicHeader from '../landing/sections/PublicHeader';
import { FONT } from '../landing/theme';
import { RESEARCH_ENTRIES } from './entries';
import { presentReport } from './corner';
import { ReportArticle } from './ReportArticle';
import { ReportCover } from './ReportCover';

declare global {
  interface Window { DESERT_ROOT?: ShadowRoot }
}

const Index: React.FC = () => {
  const [preview, setPreview] = useState<string | null>(null);
  const selected = preview ?? RESEARCH_ENTRIES[0]?.href;
  const expanded = useRef<HTMLAnchorElement>(null);

  // The chosen row moves when a taller preview above it closes. Keep it in view
  // and transfer keyboard focus from the removed button to the report link.
  useLayoutEffect(() => {
    if (!preview || !expanded.current) return;
    expanded.current.focus({ preventScroll: true });
    expanded.current.scrollIntoView({ block: 'start', behavior: 'instant' });
  }, [preview]);

  return (
    <>
      <Container className="research-head">
        <Eyebrow as="p" className="m-0">NextStepUni</Eyebrow>
        <Display as="h1" size="hero" className="research-title">Research</Display>
        <Lede className="research-lede">
          Reports, studies and pilots on education in Ireland. Explore the findings and see how we reached them.
        </Lede>
      </Container>
      <Container className="research-body">
        <ul className="research-list">
          {RESEARCH_ENTRIES.map(({ href, title, deck, kind, date, cover }) => (
            <li key={href}>
              {selected === href ? (
                <a className="research-lead" href={href} ref={expanded}>
                  <span className="research-cover">
                    <ReportCover cover={cover} />
                  </span>
                  <span className="research-lead-text">
                    <span className="research-kind">{kind} · {date}</span>
                    <Display as="h2" size="section" className="research-lead-title">{title}</Display>
                    <span className="research-deck">{deck}</span>
                    <span className="research-read">Read the {kind.toLowerCase()}<span aria-hidden="true">→</span></span>
                  </span>
                </a>
              ) : (
                <>
                  <TextButton className="research-row" aria-label={`Preview ${title}`} aria-expanded={false} onClick={() => setPreview(href)}>
                    <span className="research-kind">{kind} · {date}</span>
                    <span className="research-row-title">{title}</span>
                    <span className="research-row-deck">{deck}</span>
                  </TextButton>
                  <a className="research-row-go" href={href} aria-label={`Read ${title}`}>
                    <span aria-hidden="true">→</span>
                  </a>
                </>
              )}
            </li>
          ))}
        </ul>
      </Container>
    </>
  );
};

const PIECE = '/assets/research/around-the-corner';

const AroundTheCorner: React.FC<{ dark: boolean }> = ({ dark }) => {
  const host = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const el = host.current;
    if (!el) return;
    let off = false;
    const read = (file: string) => fetch(`${PIECE}/${file}`).then(r => {
      if (!r.ok) throw new Error(file);
      return r.text();
    });
    Promise.all([read('piece.css'), read('piece.html')]).then(([css, html]) => {
      if (off || el.shadowRoot) return;
      const root = el.attachShadow({ mode: 'open' });
      const style = document.createElement('style');
      style.textContent = css;
      const body = document.createElement('template');
      body.innerHTML = html;
      root.append(style, body.content);

      // A link to a part of the report: the browser cannot find a heading inside a shadow root by itself.
      const go = (id: string, smooth: boolean) => {
        const to = id ? root.getElementById(id) : null;
        if (!to) return false;
        to.closest('details')?.setAttribute('open', '');
        if (id === 'method') to.querySelector('details')?.setAttribute('open', '');
        const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        to.scrollIntoView({ behavior: smooth && !still ? 'smooth' : 'auto', block: 'start' });
        return true;
      };
      root.addEventListener('click', e => {
        const a = e.target instanceof Element ? e.target.closest('a[href^="#"]') : null;
        const id = a?.getAttribute('href')?.slice(1) ?? '';
        if (!a || !go(id, true)) return;
        e.preventDefault();
        window.history.replaceState(null, '', `#${id}`);
      });

      window.DESERT_ROOT = root;
      const code = document.createElement('script');
      code.src = `${PIECE}/piece.js`;
      code.onload = () => {
        if (off) return;
        presentReport(root, PIECE);
        go(decodeURIComponent(window.location.hash.slice(1)), false);
      };
      code.onerror = () => setFailed(true);
      document.head.appendChild(code);
    }).catch(() => { if (!off) setFailed(true); });
    return () => { off = true; };
  }, []);

  if (failed) {
    return (
      <Container className="research-failed">
        <Display as="h1" size="sub">This report did not load.</Display>
        <p><a href="/research/around-the-corner">Try again</a></p>
      </Container>
    );
  }
  return <div ref={host} className="research-piece" data-theme={dark ? 'dark' : 'light'} />;
};

const ResearchFooter: React.FC = () => (
  <footer className="research-footer">
    <Container className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 py-5" style={{ fontFamily: FONT.sans, fontSize: 13, color: 'var(--research-faint)' }}>
      <nav aria-label="Legal" className="flex flex-wrap gap-x-6 gap-y-2">
        {COPY.footer.links.map(l => <a key={l.href} href={l.href} style={{ color: 'var(--research-ink)', textDecoration: 'none', fontWeight: 600 }}>{l.label}</a>)}
        <a href={`mailto:${COPY.brand.supportEmail}`} style={{ color: 'var(--research-ink)', textDecoration: 'none', fontWeight: 600 }}>{COPY.footer.contact}</a>
      </nav>
      <span>{COPY.footer.small}</span>
    </Container>
  </footer>
);

const ResearchPage: React.FC<{ view: 'index' | 'the-dropout-equation' | 'the-geography-of-ambition' | 'around-the-corner' | 'the-choice-you-never-had' }> = ({ view }) => {
  const [dark, setDark] = usePublicTheme();
  return <div className="concept landing-page research-page">
    <PublicHeader dark={dark} onTheme={() => setDark(!dark)} />
    <main>
      {view === 'index' ? <Index /> : view === 'around-the-corner' ? <AroundTheCorner dark={dark} /> : (
        <ReportArticle view={view} dark={dark} />
      )}
    </main>
    <ResearchFooter />
  </div>;
};

export default ResearchPage;
