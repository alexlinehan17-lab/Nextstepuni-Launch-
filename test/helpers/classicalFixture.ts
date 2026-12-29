import { copyFileSync, mkdirSync, readdirSync, symlinkSync } from 'node:fs';
import { join } from 'node:path';

// These small inputs have no full-deck placements. Node resolves a symlinked
// module to its real path, so copy the module as well as the builder to keep
// its import.meta.url beside the fixture's empty placement directory.
export function mountClassicalFixture(root: string, scratch: string) {
  const isolated = new Set(['scripts', 'scripts/markbank', 'components', 'components/MarkBank',
    'components/MarkBank/cards']);
  const empty = new Set(['components/MarkBank/cards/classical-studies', 'scripts/markbank/printed-answers']);
  const copy = new Set(['scripts/markbank/build-deck.mjs', 'scripts/markbank/printed-answers.mjs',
    'components/MarkBank/cards/sizes.json']);
  const mount = (relative: string) => {
    mkdirSync(join(scratch, relative), { recursive: true });
    for (const entry of readdirSync(join(root, relative))) {
      if (entry === '.git' || entry === 'node_modules') continue;
      const path = relative ? `${relative}/${entry}` : entry;
      if (empty.has(path)) mkdirSync(join(scratch, path));
      else if (isolated.has(path)) mount(path);
      else if (copy.has(path)) copyFileSync(join(root, path), join(scratch, path));
      else symlinkSync(join(root, path), join(scratch, path));
    }
  };
  mount('');
}
