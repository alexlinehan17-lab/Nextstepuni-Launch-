import { cardDataPlugin } from './vite/cardDataPlugin';
import path from 'path';
import type { IncomingMessage, ServerResponse } from 'http';
import { createFilter, defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import { VitePWA } from 'vite-plugin-pwa';
import { standaloneDocumentRoutes } from './utils/pwaNavigation';
import { createReadStream, readdirSync, readFileSync, statSync } from 'node:fs';
import type { LegalDoc } from './components/legal/legalContent';
import { LEGAL_ARCHIVE, renderLegalPage } from './components/legal/legalPage';
import { PDFJS_RESOURCE_DIRS, pdfjsResourceFile, pdfjsResourceRoot } from './components/PaperTrail/pdfjsResources';

// The app and public documents share the same copy, renderer helpers and CSS.
// Standalone documents need the shared colours without importing the app reset.
const legalStyles = () => {
  const tokens = readFileSync(new URL('./index.css', import.meta.url), 'utf8');
  const palette = Array.from(tokens.matchAll(/^(:root|\.dark) \{([\s\S]*?)^\}/gm), ([, selector, block]) => {
    const declarations = block.match(/^\s*--(?:nsu-orange|surface-canvas|ink-primary|ink-muted|outline-soft):[^;]+;/gm);
    return declarations ? selector + ' {' + declarations.join('') + '}' : '';
  }).join('\n');
  return palette + '\n' + readFileSync(new URL('./components/legal/legal-document.css', import.meta.url), 'utf8');
};

/**
 * /landing is a Firebase hosting rewrite to /landing-dev.html (firebase.json);
 * /certle and /research are rewrites to documents of their own.
 * The dev and preview servers mirror it, so the sign-in card's "See the
 * landing page" link works on localhost the way it does live.
 */
function landingRoute(): Plugin {
  const rewrite = (req: IncomingMessage, _res: ServerResponse, next: () => void) => {
    const [pathname, query] = (req.url || '').split('?');
    const isTool = /^\/tools\/(mark-bank|paper-trail|topic-atlas|planner|command-word-reflex|points-passport|future-finder|school-dashboards)\/?$/.test(pathname);
    if (pathname === '/landing' || pathname === '/faq' || pathname === '/faq/' || isTool) req.url = '/landing-dev.html' + (query ? `?${query}` : '');
    if (pathname === '/certle' || pathname === '/certle/') req.url = '/certle.html' + (query ? `?${query}` : '');
    if (pathname === '/research' || pathname === '/research/') req.url = '/research.html' + (query ? `?${query}` : '');
    if (pathname === '/research/the-dropout-equation') req.url = '/research-the-dropout-equation.html' + (query ? `?${query}` : '');
    if (pathname === '/research/the-geography-of-ambition') req.url = '/research-the-geography-of-ambition.html' + (query ? `?${query}` : '');
    if (pathname === '/research/the-choice-you-never-had') req.url = '/research-the-choice-you-never-had.html' + (query ? `?${query}` : '');
    if (pathname === '/research/around-the-corner') req.url = '/research-around-the-corner.html' + (query ? `?${query}` : '');
    next();
  };
  return {
    name: 'landing-route',
    configureServer(server) { server.middlewares.use(rewrite); },
    configurePreviewServer(server) { server.middlewares.use(rewrite); },
  };
}

function legalStaticPages(): Plugin {
  const routes: Record<string, LegalDoc> = {
    '/privacy.html': 'privacy',
    '/privacy': 'privacy',
    '/terms.html': 'terms',
    '/terms': 'terms',
  };
  return {
    name: 'legal-static-pages',
    configureServer(server) {
      server.middlewares.use((req: IncomingMessage, res: ServerResponse, next: () => void) => {
        const url = (req.url || '').split('?')[0];
        const archive = url.match(/^\/legal\/(\d{4}-\d{2}-\d{2})\/(privacy|terms)\.html$/);
        const doc = routes[url] || (archive?.[2] as LegalDoc | undefined);
        if (!doc || (archive && !LEGAL_ARCHIVE[doc].some(entry => entry.version === archive[1]))) return next();
        res.setHeader('Content-Type', 'text/html; charset=utf-8');
        res.end(renderLegalPage(doc, legalStyles(), archive?.[1]));
      });
    },
    generateBundle() {
      this.emitFile({ type: 'asset', fileName: 'privacy.html', source: renderLegalPage('privacy', legalStyles()) });
      this.emitFile({ type: 'asset', fileName: 'terms.html', source: renderLegalPage('terms', legalStyles()) });
      for (const doc of ['privacy', 'terms'] as const) {
        for (const { version } of LEGAL_ARCHIVE[doc]) this.emitFile({ type: 'asset', fileName: `legal/${version}/${doc}.html`, source: renderLegalPage(doc, legalStyles(), version) });
      }
    },
  };
}

/**
 * pdf.js runtime data (wasm decoders, CMaps, standard fonts) at the versioned
 * path the Paper Trail passes to getDocument. Served from node_modules in dev,
 * emitted into dist for production. Why the app needs it:
 * components/PaperTrail/pdfjsResources.ts.
 */
function pdfjsResources(): Plugin {
  const pkgDir = path.resolve(__dirname, 'node_modules/pdfjs-dist');
  const { version } = JSON.parse(readFileSync(path.join(pkgDir, 'package.json'), 'utf8')) as { version: string };
  const contentTypes: Record<string, string> = { '.wasm': 'application/wasm', '.js': 'text/javascript', '.ttf': 'font/ttf' };
  return {
    name: 'pdfjs-resources',
    configureServer(server) {
      server.middlewares.use((req: IncomingMessage, res: ServerResponse, next: () => void) => {
        const file = pdfjsResourceFile((req.url || '').split('?')[0], version);
        if (!file) return next();
        const abs = path.join(pkgDir, file);
        let found = false;
        try { found = statSync(abs).isFile(); } catch { /* missing */ }
        if (!found) { res.statusCode = 404; res.end(); return; }
        res.setHeader('Content-Type', contentTypes[path.extname(abs)] ?? 'application/octet-stream');
        createReadStream(abs).pipe(res);
      });
    },
    generateBundle() {
      const root = pdfjsResourceRoot(version).slice(1);
      for (const dir of PDFJS_RESOURCE_DIRS) {
        for (const name of readdirSync(path.join(pkgDir, dir))) {
          this.emitFile({ type: 'asset', fileName: `${root}${dir}/${name}`, source: readFileSync(path.join(pkgDir, dir, name)) });
        }
      }
    },
  };
}

// Keep lazy-tool payloads OUT of the precache. The runtime app-chunks
// rule (NetworkFirst on /assets/*.js) still caches each one the moment a
// student actually opens the tool, so the only thing given up is having
// it available offline before first use.
//
// Why this matters more than it looks. Every deploy rewrites every asset
// hash, so the whole precache is re-downloaded by every returning
// browser. Measured against the live site on 2026-08-28, the precache was
// 4.4MB compressed and took ~4s to pull on a fast connection with six
// parallel connections — and it runs in the background exactly while a
// student is trying to log in or sign up, competing with the auth and
// callable requests they are waiting on. Half of it, 2.24MB across 21
// files, was exam corpus and lazy tool data that nobody on the login
// screen has any use for.
//
// The subject corpora (higher-*/ordinary-*), Catch-Up Lane, Command Word
// and three.js are all behind lazy routes. Precaching them bought
// offline-before-first-use and cost every user a slow session after
// every deploy. Bad trade; they are runtime-cached instead.
//
// Only lazy chunks may be listed: bootPrecacheGuard() fails the build if
// the app shell imports one of them.
const PRECACHE_IGNORES = [
  '**/pdf.worker*.js', '**/vendor-pdfjs*.js', '**/DiagramVault*.js',
  // pdf.js decoders and fonts, fetched by the worker only when a paper
  // needs them (vite.config.ts pdfjsResources).
  '**/pdfjs-*/**',
  // Foundation decks are the same lazy subject corpora; the Irish
  // Foundation deck passed the 3 MiB precache ceiling with the 2010 paper.
  '**/higher-*.js', '**/ordinary-*.js', '**/foundation-*.js',
  // Common Level decks (LCVP, and Junior Cycle subjects set at one level).
  '**/common-*.js',
  // Subject factories and Atlas registries are fetched with their lazy
  // tools and cached by app-chunks; keep growing corpora out of install.
  '**/factory-*.js', '**/reviewed-*.js',
  // Reviewed Business rubric cards (cards/business/rubric.ts), shared
  // by both Business level decks and past the 3 MB precache ceiling.
  '**/rubric-*.js',
  '**/exam-topic-data-*.js', '**/paper-topic-data-*.js',
  '**/markbank-french-*.js',
  // Each subject filing for the Mark Bank and Topic Atlas (data/atlasModel/<subject>.json) loads when that subject opens.
  '**/atlas-asks-*.js',
  '**/catchUpLaneData*.js', '**/commandWordData*.js',
  '**/vendor-three*.js',
  // PDF export libraries — only pulled in when a student or GC actually
  // exports something.
  '**/vendor-jspdf*.js', '**/html2canvas*.js',
  // The Mark Bank audit review page (public/markbank-audit) is a standalone
  // static document for the founder, not part of the app.
  'markbank-audit/**',
  // The admin's key date calendar and its purchased month grid: fetched only when the admin opens that tab,
  // so no student's device installs them.
  '**/AdminKeyDateCalendar*',
  // A research piece's own figures and code (public/assets/research), fetched
  // only by its page on the website.
  'assets/research/**',
];
const PRECACHE_MAX_BYTES = 3 * 1024 * 1024;

/**
 * Everything the app shell imports at boot must be in the service worker
 * precache. A returning visitor's worker answers the first visit after a
 * deploy with the previous shell. Any boot import the precache does not
 * hold is then fetched from the network under its old hash, the hosting
 * rewrite answers with index.html, the module fails its MIME check, and
 * the page stays white until the student refreshes. That happened from
 * #232 (2026-10-14), when the shell started importing exam-topic-data.
 */
function bootPrecacheGuard(): Plugin {
  const ignored = createFilter(PRECACHE_IGNORES, null, { resolve: false });
  return {
    name: 'boot-precache-guard',
    apply: 'build',
    generateBundle(_options, bundle) {
      const shell = Object.values(bundle).find((out) => out.type === 'chunk' && out.isEntry && out.name === 'main');
      if (shell?.type !== 'chunk') return;
      const boot = new Set<string>();
      const visit = (fileName: string) => {
        const chunk = bundle[fileName];
        if (boot.has(fileName) || chunk?.type !== 'chunk') return;
        boot.add(fileName);
        chunk.imports.forEach(visit);
      };
      visit(shell.fileName);
      const uncached = [...boot].filter((fileName) => {
        const chunk = bundle[fileName];
        return ignored(fileName) || (chunk.type === 'chunk' && Buffer.byteLength(chunk.code) > PRECACHE_MAX_BYTES);
      });
      if (uncached.length) {
        this.error(`The app shell imports ${uncached.join(', ')} at boot, and the service worker does not precache ${uncached.length === 1 ? 'it' : 'them'}. `
          + 'The first visit after a deploy would load a white page. Keep those chunks lazy (check manualChunks), or stop excluding them from the precache.');
      }
    },
  };
}

export default defineConfig(() => {
    return {
      server: {
        port: 3000,
        host: '0.0.0.0',
      },
      plugins: [
        react(),
        cardDataPlugin(),
        landingRoute(),
        legalStaticPages(),
        pdfjsResources(),
        bootPrecacheGuard(),
        VitePWA({
          registerType: 'autoUpdate',
          // Don't auto-inject the SW registration. We register manually in
          // index.tsx, gated on !Capacitor.isNativePlatform(), so the service
          // worker never runs inside the native WebView where its
          // navigateFallback can serve a stale/white screen. (audit item 12)
          injectRegister: false,
          includeAssets: [
            'icons/north-star-favicon-32x32.png',
            'icons/north-star-apple-touch-icon.png',
            'icons/north-star-icon-192x192.png',
            'icons/north-star-icon-512x512.png',
            'fonts/*.otf',
            'fonts/abc-diatype-*.woff2',
            'fonts/dm-sans-wordmark-bold.woff2',
            'sounds/study-bloom-*.wav',
          ],
          manifest: {
            name: 'Nextstep Learning Lab',
            short_name: 'Nextstep',
            description: 'Science-backed learning strategies for exam success',
            theme_color: '#131311',
            background_color: '#FAFBF6',
            display: 'standalone',
            icons: [
              { src: '/icons/north-star-icon-192x192.png', sizes: '192x192', type: 'image/png' },
              { src: '/icons/north-star-icon-512x512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' },
              { src: '/icons/north-star-apple-touch-icon.png', sizes: '180x180', type: 'image/png', purpose: 'any' },
            ],
          },
          workbox: {
            // `injectRegister: false` is required for the Capacitor guard above,
            // but vite-plugin-pwa only adds these two auto-update settings when
            // it injects the registration itself. Without them, a newly built
            // worker installs and then waits behind every open tab. Refreshing
            // one of those tabs keeps serving the previous app shell — including
            // stale loading-screen layout — until every old tab is closed.
            // Activate the new worker immediately and take control so the
            // `autoUpdate` client can reload each tab onto the current bundle.
            skipWaiting: true,
            clientsClaim: true,
            globIgnores: PRECACHE_IGNORES,
            maximumFileSizeToCacheInBytes: PRECACHE_MAX_BYTES,
            navigateFallback: 'index.html',
            // Legal pages are real static files (privacy.html / terms.html) emitted
            // by legalStaticPages(). Keep them OUT of the SPA navigate-fallback so an
            // installed PWA serves the actual page (not the app shell) — the public
            // Privacy Policy URL Apple/users hit must resolve to the notice itself.
            // The landing page is its own document: a returning visitor's service
            // worker must not answer /landing with the cached app shell.
            navigateFallbackDenylist: standaloneDocumentRoutes,
            runtimeCaching: [
              // Paper Trail answer sidecars — small per-paper coordinate JSON on
              // Firebase Storage. SWR: serve cache instantly, refetch in the
              // background so a re-generated map self-updates. Must precede the
              // PDF rule (both are firebasestorage.googleapis.com origins).
              {
                urlPattern: /^https:\/\/firebasestorage\.googleapis\.com\/.*answers.*\.json(\?|$)/i,
                handler: 'StaleWhileRevalidate',
                options: { cacheName: 'paper-trail-answers', expiration: { maxEntries: 200, maxAgeSeconds: 60 * 60 * 24 * 30 } },
              },
              // Paper Trail marking-scheme/paper PDFs on Firebase Storage.
              // CacheFirst + rangeRequests so pdf.js range reads (206) are served
              // from a full cached copy when offline. cacheableResponse statuses
              // [200] means ONLY a full-file GET (the explicit scheme prefetch the
              // viewer fires on "Answers") is ever stored — never a partial 206 —
              // so the offline copy is always complete. Capped + purgeOnQuotaError
              // because schemes are multi-MB and the device floor is cheap phones.
              {
                urlPattern: /^https:\/\/firebasestorage\.googleapis\.com\/.*\.pdf(\?|$)/i,
                handler: 'CacheFirst',
                options: {
                  cacheName: 'paper-trail-pdfs',
                  rangeRequests: true,
                  cacheableResponse: { statuses: [200] },
                  expiration: { maxEntries: 40, maxAgeSeconds: 60 * 60 * 24 * 30, purgeOnQuotaError: true },
                },
              },
              // App JS/CSS chunks — network first, fall back to cache
              {
                urlPattern: /\/assets\/.*\.(js|css)$/i,
                handler: 'NetworkFirst',
                options: { cacheName: 'app-chunks', expiration: { maxAgeSeconds: 60 * 60 * 24 * 7 } },
              },
              // Tool icons — small PNGs that get re-arted occasionally. Must come
              // BEFORE the broad CacheFirst rule below: CacheFirst pins the first
              // cached copy forever, so a re-deployed icon at the same URL never
              // updated. StaleWhileRevalidate serves cache instantly but refetches
              // in the background, so new icon art self-updates on the next load.
              {
                urlPattern: /\/assets\/tools\/.*\.png$/i,
                handler: 'StaleWhileRevalidate',
                options: { cacheName: 'tool-icons-v1', expiration: { maxEntries: 60, maxAgeSeconds: 60 * 60 * 24 * 30 } },
              },
              // Static assets and 3D models — cache first
              // Approved Journey sprites are versioned and cached only on use.
              {
                urlPattern: /\/journey-art\/visitors\/.*\.webp$/i,
                handler: 'CacheFirst',
                options: { cacheName: 'journey-visitors-v1', expiration: { maxEntries: 24, maxAgeSeconds: 60 * 60 * 24 * 90, purgeOnQuotaError: true } },
              },
              {
                urlPattern: /\/(assets|models)\/.*\.(glb|png|jpg|svg|webp|woff2?)$/i,
                handler: 'CacheFirst',
                options: { cacheName: 'app-assets', expiration: { maxAgeSeconds: 60 * 60 * 24 * 30 } },
              },
              // Google Fonts CSS — stale-while-revalidate
              {
                urlPattern: /^https:\/\/fonts\.googleapis\.com\/.*/i,
                handler: 'StaleWhileRevalidate',
                options: { cacheName: 'google-fonts-css', expiration: { maxAgeSeconds: 60 * 60 * 24 * 365 } },
              },
              // Google Fonts files — cache first (immutable)
              {
                urlPattern: /^https:\/\/fonts\.gstatic\.com\/.*/i,
                handler: 'CacheFirst',
                options: { cacheName: 'google-fonts-files', expiration: { maxAgeSeconds: 60 * 60 * 24 * 365 } },
              },
              // DiceBear avatars are deliberately NOT cached here.
              //
              // There was a CacheFirst rule for api.dicebear.com, and it broke
              // every avatar in the app. Routing the host through the worker
              // means the request is served by fetch() inside the worker rather
              // than as a plain <img> load — and that fetch failed, so
              // CacheFirst (which throws when it has no cached entry and the
              // fetch does not resolve) rejected every avatar request. Verified
              // in the browser: with the worker controlling the page all eight
              // picker avatars fail; on the same build with the worker not in
              // control, all eight load. The dicebear-avatars cache had never
              // been created, in any client, because nothing ever succeeded.
              //
              // Without a rule here the request never reaches the worker: it is
              // an ordinary cross-origin image load, governed by img-src, which
              // has always allowed this host. The browser's own HTTP cache still
              // covers repeat views, so the only thing given up is offline
              // avatars — and offline already falls back to initials (see
              // components/Avatar.tsx). Not worth a total outage of every
              // avatar to save re-requesting a 3KB SVG.
            ],
          },
        }),
      ],
      build: {
        // The eager entry is ~470KB; the >500KB chunks (vendor-firebase, and
        // the lazy-only vendor-three / InnovationZone) are intentional, so
        // document the accepted ceiling rather than emit a warning. (item 18)
        chunkSizeWarningLimit: 1200,
        rollupOptions: {
          // Two documents: the app, and the landing page. The other *-dev.html
          // harnesses stay out of the build; the landing page is live at
          // /landing-dev.html (and /landing via a hosting rewrite).
          input: {
            main: path.resolve(__dirname, 'index.html'),
            landing: path.resolve(__dirname, 'landing-dev.html'),
            certle: path.resolve(__dirname, 'certle.html'),
            research: path.resolve(__dirname, 'research.html'),
            researchDropout: path.resolve(__dirname, 'research-the-dropout-equation.html'),
            researchAmbition: path.resolve(__dirname, 'research-the-geography-of-ambition.html'),
            researchChoice: path.resolve(__dirname, 'research-the-choice-you-never-had.html'),
            researchAroundTheCorner: path.resolve(__dirname, 'research-around-the-corner.html'),
            landingDemo: path.resolve(__dirname, 'landing-demo.html'),
          },
          output: {
            // Function form (not the object/array form) so EVERY module id is
            // classified deterministically. Audit 2026-06-01: the old object
            // form folded React into vendor-three (because @react-three/fiber
            // depends on React), leaving vendor-react a 1-byte empty chunk and
            // forcing the entry to eagerly download the 1.1MB vendor-three
            // (and vendor-jspdf) at boot just to get React. Matching React
            // first keeps it in vendor-react; three/jspdf then stay in their
            // own chunks, reachable only via the lazy Journey / PDF routes.
            manualChunks(id) {
              // Both French levels share these reviewed corpora. Give each
              // category its own chunk so the complete deck stays within cache
              // limits, and runtime-cache it with the other lazy subject decks.
              const frenchCards = id.match(/\/components\/MarkBank\/cards\/french\/(writing|reading|cloze|listening)\.(?:json|ts)$/);
              if (frenchCards) return `markbank-french-${frenchCards[1]}`;
              // Paper Trail's generated corpus index and audited exam-topic
              // registries are static data, used only by the lazy Paper Trail
              // route. Keep both outside its interactive viewer chunk, and in
              // separate chunks from each other: adding another fully audited
              // subject must not push either the renderer over the 2 MiB raw-JS
              // ceiling or the static-data chunks over the 1.2 MB warning
              // threshold. They are still fetched only when Paper Trail opens.
              // French's reviewed task identities (every writing route, cloze gap,
              // reading and listening task, 2010-2026) are the largest exam-topic
              // registry; on their own they keep exam-topic-data under the 3 MiB
              // precache ceiling instead of silently dropping it from the cache.
              // The single model: one small eager heading manifest, and one lazy chunk per subject's filing.
              const atlasModel = id.match(/\/data\/atlasModel\/([a-z0-9-]+)\.json$/);
              if (atlasModel) return atlasModel[1] === 'headings' ? 'atlas-model-headings' : `atlas-asks-${atlasModel[1]}`;
              if (id.includes('/data/examTopics/french-')) return 'exam-topic-french';
              if (id.includes('/data/examTopics/')) return 'exam-topic-data';
              if (id.includes('/data/paperTrail/')) return 'paper-topic-data';
              // The exam-topic registry resolves specifications through the
              // curriculum registry, which the app shell also imports at boot.
              // Rollup files a manual chunk's unassigned dependencies inside
              // it, so these modules landed in exam-topic-data and the shell
              // imported all ~5 MB of static exam data (with paper-topic-data
              // and exam-topic-french) on every load. Give them their own chunk.
              if (/\/(curriculumRegistry|curriculum)\.ts$/.test(id) || id.includes('/data/curriculum/')
                || /\/components\/MarkBank\/(deck\.ts|cards\/sizes\.json)$/.test(id)) return 'curriculum';
              // Vite's __vitePreload helper and Rollup's CJS interop helpers are
              // used by EVERY lazy import()/CJS dep in the eager entry. If they
              // land inside a heavy lazy vendor chunk (they were ending up in
              // vendor-jspdf), the entry statically imports that chunk and the
              // whole 422KB jspdf bundle loads at boot. Pin them to the
              // always-eager vendor-react chunk instead. (audit 2026-06-01)
              if (id.includes('vite/preload-helper') || id.includes('commonjsHelpers')) return 'vendor-react';
              if (!id.includes('node_modules')) return;
              // React core only (NOT react-reconciler — that's three-only and
              // should ride along in the lazy vendor-three graph).
              if (/node_modules\/(react|react-dom|scheduler)\//.test(id)) return 'vendor-react';
              if (/node_modules\/(firebase|@firebase)\//.test(id)) return 'vendor-firebase';
              if (id.includes('node_modules/framer-motion')) return 'vendor-framer';
              if (/node_modules\/(three|@react-three)\//.test(id)) return 'vendor-three';
              if (id.includes('node_modules/jspdf')) return 'vendor-jspdf';
              if (id.includes('node_modules/pdfjs-dist')) return 'vendor-pdfjs';
            },
          },
        },
      },
      resolve: {
        alias: {
          '@': path.resolve(__dirname, '.'),
        }
      }
    };
});
