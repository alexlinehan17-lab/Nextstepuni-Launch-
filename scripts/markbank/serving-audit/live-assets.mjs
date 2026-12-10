import assert from 'node:assert/strict';

/** Resolve named chunks through the public entry's reachable asset graph. */
export async function discoverLiveChunks(source, entry, names, limit = 64) {
  const staticsQueue = [entry], lazyQueue = [], seen = new Set(), found = new Map(names.map(name => [name, new Set()]));
  while ((staticsQueue.length || lazyQueue.length) && seen.size < limit) {
    const asset = staticsQueue.length ? staticsQueue.shift() : lazyQueue.shift();
    if (seen.has(asset)) continue;
    seen.add(asset);
    const { text } = await source(asset);
    const references = [...new Set([...text.matchAll(/["']((?:\.\/|\/?assets\/)[\w-]+\.js)["']/g)]
      .map(match => '/assets/' + match[1].split('/').pop()))];
    for (const reference of references) for (const name of names) {
      if (reference.startsWith(`/assets/${name}-`)) found.get(name).add(reference);
    }
    for (const [name, matches] of found) assert.ok(matches.size <= 1, `${name}: ambiguous deployed chunks`);
    if ([...found.values()].every(matches => matches.size === 1)) {
      return { assets: Object.fromEntries([...found].map(([name, matches]) => [name, [...matches][0]])), traversed: [...seen] };
    }
    // Static imports carry the prefetch helpers. Search them before the long
    // map of lazy subject/module assets, while still following either form.
    const statics = [...text.matchAll(/(?:\bfrom\s*|\bimport\s*)["'](\.\/[\w-]+\.js)["']/g)]
      .map(match => '/assets/' + match[1].split('/').pop());
    staticsQueue.push(...statics.filter(next => !seen.has(next)));
    lazyQueue.push(...references.filter(next => !seen.has(next)));
  }
  throw new Error(`Missing deployed chunks after ${seen.size} assets: ${[...found].filter(([, matches]) => !matches.size).map(([name]) => name).join(', ')}`);
}
