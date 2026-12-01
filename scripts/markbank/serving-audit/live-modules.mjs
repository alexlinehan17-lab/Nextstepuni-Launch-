/** Read public production JavaScript in memory. No account data or writes. */
import vm from 'node:vm';
import { createHash } from 'node:crypto';

export function liveModules(base) {
  const modules = new Map();
  const sources = new Map();
  const links = new Map();
  const evaluations = new Map();
  const context = vm.createContext({
    console, URL, URLSearchParams, TextEncoder, TextDecoder, structuredClone,
    setTimeout, clearTimeout, queueMicrotask,
    document: {
      createElement: () => ({ relList: { supports: () => true }, addEventListener() {} }),
      querySelector: () => null, querySelectorAll: () => [], getElementsByTagName: () => [],
      head: { appendChild() {} },
    },
    window: { dispatchEvent: () => true },
    Event: class { constructor(type, options) { this.type = type; Object.assign(this, options); } },
  });
  async function source(url) {
    if (!sources.has(url)) sources.set(url, (async () => {
      const response = await fetch(url);
      if (!response.ok) throw new Error(`${response.status}: ${url}`);
      const text = await response.text();
      if (!/javascript/.test(response.headers.get('content-type') ?? '')) throw new Error(`Not JavaScript: ${url}`);
      return { text, bytes: Buffer.byteLength(text), sha256: createHash('sha256').update(text).digest('hex') };
    })());
    return sources.get(url);
  }
  async function module(url) {
    if (!modules.has(url)) modules.set(url, (async () => {
      const { text } = await source(url);
      return new vm.SourceTextModule(text, {
        context, identifier: url,
        initializeImportMeta: meta => { meta.url = url; },
        importModuleDynamically: async (specifier, parent) => evaluated(new URL(specifier, parent.identifier).href),
      });
    })());
    return modules.get(url);
  }
  async function evaluated(url) {
    const mod = await module(url);
    if (mod.status === 'unlinked') {
      if (!links.has(url)) links.set(url, mod.link((specifier, parent) => module(new URL(specifier, parent.identifier).href)));
      await links.get(url);
    }
    if (mod.status === 'linked') {
      if (!evaluations.has(url)) evaluations.set(url, mod.evaluate());
      await evaluations.get(url);
    }
    if (mod.status === 'errored') throw mod.error;
    return mod;
  }
  return {
    source: path => source(new URL(path, base).href),
    load: async path => (await evaluated(new URL(path, base).href)).namespace,
    evidence: async () => Promise.all([...sources].map(async ([url, result]) => {
      const { bytes, sha256 } = await result; return { url, bytes, sha256 };
    })),
  };
}
