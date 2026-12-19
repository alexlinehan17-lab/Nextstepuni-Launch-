import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { build, transform } from 'esbuild';
import postcss from 'postcss';

// The purchased Kobra calendar, compiled on its own. It is a separate runtime from
// approved-ui-runtime.js because it needs react-day-picker, and only the admin's
// Key date calendar uses it: that screen is lazy-loaded, so a student never
// downloads this file or that package. Refresh locally from the purchased
// originals; CI only consumes the compiled runtime and its styles.
const sourceRoot = process.env.NSU_CONTROLS_SOURCE;
const calendarSource = sourceRoot && path.join(sourceRoot, 'components/kobra/components/ui/calendar.tsx');
if (!calendarSource || !fs.existsSync(calendarSource)) {
  throw new Error('Set NSU_CONTROLS_SOURCE to the local checkout containing the purchased controls, with the calendar in components/kobra/components/ui/. Normal app builds do not require it.');
}
const root = process.cwd();
const vendor = path.join(sourceRoot, 'components/kobra');

// The same scoping step the other controls go through (it also lists the calendar's
// utility names for cn). Run this repository's copy so its packages resolve here.
execFileSync(process.execPath, [path.join(root, 'scripts/build-kobra-css.mjs')], { cwd: sourceRoot, stdio: 'inherit' });

const entry = `export { Calendar, CalendarDayButton } from ${JSON.stringify(calendarSource)};`;
const result = await build({
  stdin: { contents: entry, resolveDir: sourceRoot, loader: 'tsx' },
  bundle: true, minify: true, sourcemap: false, format: 'esm', platform: 'browser',
  target: 'es2022', packages: 'external', metafile: true, jsx: 'automatic',
  outfile: 'components/kobra-calendar-runtime.js',
  banner: { js: 'import "../design/quiet-focus.css";\n/* Compiled purchased calendar for NextStepUni. Editable originals remain local. */\nimport "./approved-ui-runtime.css";\nimport "./approved-ui-theme.css";\nimport "./kobra-calendar-runtime.css";' },
  plugins: [{ name: 'private-control-sources', setup(api) {
    api.onResolve({ filter: /(?:^|\/)sound$/ }, args => {
      if (args.path.startsWith(vendor) || args.importer.startsWith(vendor)) {
        return { path: './kobra-navigation-runtime', external: true };
      }
    });
    api.onResolve({ filter: /^@\// }, args => {
      const base = path.join(sourceRoot, args.path.slice(2));
      return { path: [base, base + '.tsx', base + '.ts'].find(file => fs.existsSync(file) && fs.statSync(file).isFile()) };
    });
    api.onLoad({ filter: /\.css$/ }, () => ({ contents: '', loader: 'empty' }));
  } }],
});

// Styles: only what the calendar adds to approved-ui-runtime.css, which the runtime
// loads first. A full second copy would re-state every shared utility later in the
// page and could change which of two equal rules wins on other Kobra controls.
const minified = (await transform(fs.readFileSync(path.join(vendor, 'scoped.css'), 'utf8'), { loader: 'css', minify: true })).code;
const approved = postcss.parse(fs.readFileSync(path.join(root, 'components/approved-ui-runtime.css'), 'utf8'));
const calendar = postcss.parse(minified);
const isKeyframes = node => node.type === 'atrule' && /keyframes$/.test(node.name);
const chainOf = node => {
  const chain = [];
  for (let parent = node.parent; parent && parent.type !== 'root'; parent = parent.parent) {
    chain.unshift(parent.type === 'atrule' ? `@${parent.name} ${parent.params}` : parent.selector);
  }
  return chain.join(' >> ');
};
const declKey = (decl, chain) => `${chain} || ${decl.prop}:${decl.value}${decl.important ? '!' : ''}`;
const ownDecls = node => node.nodes.filter(child => child.type === 'decl');
const inKeyframes = node => { for (let parent = node.parent; parent; parent = parent.parent) if (isKeyframes(parent)) return true; return false; };
// A rule is known selector by selector: the minifier joins selectors that share
// declarations, and a joined rule must not re-state the half that is already there.
const selectorKeys = (rule, selector) => ownDecls(rule).map(decl => declKey(decl, `${chainOf(rule)} >> ${selector}`));
const known = new Set();
approved.walk(node => {
  if (isKeyframes(node)) known.add(`keyframes:${node.toString()}`);
  else if (inKeyframes(node)) return;
  else if (node.type === 'rule') for (const selector of node.selectors) for (const key of selectorKeys(node, selector)) known.add(key);
  else if (node.type === 'decl' && node.parent.type === 'atrule') known.add(declKey(node, chainOf(node)));
});
calendar.walk(node => {
  if (isKeyframes(node)) { if (known.has(`keyframes:${node.toString()}`)) node.remove(); return; }
  if (inKeyframes(node)) return;
  if (node.type === 'rule') {
    const fresh = node.selectors.filter(selector => !selectorKeys(node, selector).every(key => known.has(key)));
    if (fresh.length === node.selectors.length) return;
    const nested = node.nodes.some(child => child.type !== 'decl');
    if (fresh.length) { if (!nested) node.selectors = fresh; return; }
    for (const decl of ownDecls(node)) decl.remove();
    return;
  }
  if (node.type === 'decl' && node.parent.type === 'atrule' && known.has(declKey(node, chainOf(node)))) node.remove();
});
calendar.walkComments(comment => comment.remove());
for (let pruned = true; pruned;) {
  pruned = false;
  calendar.walk(node => {
    if ((node.type === 'rule' || node.type === 'atrule') && node.nodes && node.nodes.length === 0) { node.remove(); pruned = true; }
  });
}
const delta = calendar.toString();
fs.writeFileSync(path.join(root, 'components/kobra-calendar-runtime.css'),
  '/* Compiled scoped calendar styles: only the rules approved-ui-runtime.css does not already hold. */\n' + delta + '\n');

const packages = [...new Set(Object.values(result.metafile.outputs).flatMap(output => output.imports)
  .filter(item => item.external && !item.path.startsWith('.')).map(item => item.path.startsWith('@') ? item.path.split('/').slice(0, 2).join('/') : item.path.split('/')[0]))].sort();
console.log('Calendar runtime external packages:', packages.join(', '));
console.log(`Calendar styles added: ${(Buffer.byteLength(delta) / 1024).toFixed(1)} KiB`);
