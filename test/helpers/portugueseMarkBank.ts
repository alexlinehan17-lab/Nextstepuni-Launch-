import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { expect } from 'vitest';

// Keep both Paper Trail receipts intact. The later Mark Bank review corrected
// marking rows on 157 of 744 Portuguese cards. The topic tags did not change.
const revisions = [
  {
    file: 'scripts/markbank/authored/portuguese.json',
    original: 'f448f2f5bbbffe4d6de697ac157da127720bc4c5cbf51221e2553744685974f9',
    reviewed: '10f2ed77e4388503c723750f37a6ced52c422b54700da529a9e47587e0329c21',
  },
  {
    file: 'components/MarkBank/cards/portuguese/higher.ts',
    original: '3ebcefadd39ab0c591a316d51877dbeb2f741229065faa878cfb5f4bf4559d25',
    reviewed: '651181636fccf92971294cca52cafd0c2edb45d281ecef9721b3710a6bc57b50',
  },
  {
    file: 'components/MarkBank/cards/portuguese/ordinary.ts',
    original: '2722198acffd05e56b8dfcb06134bf1661ad779bd504bfd86fe645d6a24abd2e',
    reviewed: 'a91804bb2c7d815894cc06fcb7b622a89db44b7303ea4e9f549183ba4ba05b1a',
  },
  {
    file: 'scripts/paper-trail/topic-tags/tags/portuguese.json',
    original: 'ac35506146a021d1c5d7fd33ffa4553e7b8de678cac03175f04fe0d569601005',
  },
];

export function expectPortugueseMarkBank(packet: string) {
  const receipt = JSON.parse(readFileSync(`${packet}/source.json`, 'utf8')) as { preservedFilesSha256: Record<string, string> };
  expect(receipt.preservedFilesSha256).toEqual(Object.fromEntries(revisions.map(row => [row.file, row.original])));
  for (const { file, original, reviewed } of revisions) {
    expect(createHash('sha256').update(readFileSync(file)).digest('hex'), file).toBe(reviewed ?? original);
  }
}
