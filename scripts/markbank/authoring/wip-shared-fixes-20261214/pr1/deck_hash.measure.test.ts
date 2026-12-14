// Throwaway measurement (shared-fixes worker, 14 Dec 2026): one sha256 per subject and level of the loaded deck.
// Not committed.
import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { SUBJECTS, levelsFor, loadCards } from '../components/MarkBank/deck';

const OUT = process.env.DECK_HASH_OUT!;

describe('deck hash', () => {
  it('writes one hash per subject and level', async () => {
    const rows: string[] = [];
    let total = 0;
    for (const s of SUBJECTS) {
      for (const level of levelsFor(s.id)) {
        const cards = await loadCards(s.id, level as never);
        total += cards.length;
        rows.push(`${s.id}\t${level}\t${cards.length}\t${createHash('sha256').update(JSON.stringify(cards)).digest('hex')}`);
      }
    }
    rows.push(`TOTAL\t-\t${total}\t-`);
    fs.writeFileSync(OUT, rows.join('\n') + '\n');
    expect(total).toBeGreaterThan(0);
  }, 1_800_000);
});
