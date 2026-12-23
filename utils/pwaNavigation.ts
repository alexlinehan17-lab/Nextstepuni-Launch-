/** Workbox matches pathname + search, so standalone documents must also be
 * excluded when they carry query parameters (including embedded previews). */
export const standaloneDocumentRoutes = [
  /^\/components(?:\/|\?|$)/,
  /^\/markbank-audit(?:\/|\?|$)/,
  /^\/(?:privacy|terms)(?:\.html)?(?:\?|$)/,
  /^\/legal\/\d{4}-\d{2}-\d{2}\/(?:privacy|terms)\.html(?:\?|$)/,
  /^\/landing(?:-dev\.html|-demo\.html)?(?:\?|$)/,
  /^\/faq\/?(?:\?|$)/,
  /^\/tools\/[a-z-]+\/?(?:\?|$)/,
  /^\/certle(?:\.html|\/)?(?:\?|$)/,
  /^\/research(?:\.html|-[a-z0-9-]+\.html|\/[a-z0-9-]*)?(?:\?|$)/,
];
