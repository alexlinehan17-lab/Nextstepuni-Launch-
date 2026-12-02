/** Only explicit, inspected regions may narrow an official-source binding. */
export function sourceBindingRegions(binding, cardId) {
  const fail = () => { throw new Error(`${cardId}: invalid inspected source-binding regions`); };
  if (binding.displayInline !== undefined && (typeof binding.displayInline !== 'boolean' || binding.regions === undefined)) fail();
  if (binding.transcripts !== undefined && (binding.regions === undefined
      || !binding.transcripts || typeof binding.transcripts !== 'object' || Array.isArray(binding.transcripts)
      || Object.entries(binding.transcripts).some(([page, text]) =>
        !binding.pages?.includes(Number(page)) || typeof text !== 'string' || !text.trim()))) fail();
  if (binding.transcriptInitiallyOpen !== undefined && (typeof binding.transcriptInitiallyOpen !== 'boolean'
      || binding.displayInline !== true || !binding.transcripts)) fail();
  if (binding.transcriptUnderlines !== undefined) {
    if (!binding.transcriptUnderlines || typeof binding.transcriptUnderlines !== 'object'
        || Array.isArray(binding.transcriptUnderlines) || !binding.transcripts) fail();
    for (const [page, phrases] of Object.entries(binding.transcriptUnderlines)) {
      const text = binding.transcripts[page];
      if (!text || !Array.isArray(phrases) || !phrases.length || phrases.some(phrase =>
        typeof phrase !== 'string' || !phrase.trim() || text.indexOf(phrase) < 0
        || text.indexOf(phrase, text.indexOf(phrase) + 1) >= 0)) fail();
      const spans = phrases.map(phrase => [text.indexOf(phrase), text.indexOf(phrase) + phrase.length]).sort((a, b) => a[0] - b[0]);
      if (spans.some((span, i) => i > 0 && span[0] < spans[i - 1][1])) fail();
    }
  }
  if (binding.regions === undefined) return {};
  if (!Array.isArray(binding.pages) || !binding.pages.length
      || binding.pages.some(page => !Number.isInteger(page) || page < 1)
      || new Set(binding.pages).size !== binding.pages.length
      || !Array.isArray(binding.regions) || !binding.regions.length) fail();
  for (const region of binding.regions) {
    if (!region || !Number.isInteger(region.p) || !binding.pages.includes(region.p)
        || !Array.isArray(region.r) || region.r.length !== 4
        || region.r.some(value => !Number.isFinite(value) || value < 0 || value > 1)
        || region.r[0] >= region.r[2] || region.r[1] >= region.r[3]
        || (region.rotate !== undefined && ![0, 90, 180, 270].includes(region.rotate))) fail();
  }
  if (binding.pages.some(page => !binding.regions.some(region => region.p === page))) fail();
  return { regions: structuredClone(binding.regions),
    ...(binding.transcripts !== undefined ? { transcripts: structuredClone(binding.transcripts) } : {}),
    ...(binding.transcriptInitiallyOpen !== undefined ? { transcriptInitiallyOpen: binding.transcriptInitiallyOpen } : {}),
    ...(binding.transcriptUnderlines !== undefined ? { transcriptUnderlines: structuredClone(binding.transcriptUnderlines) } : {}),
    ...(binding.displayInline !== undefined ? { displayInline: binding.displayInline } : {}) };
}
