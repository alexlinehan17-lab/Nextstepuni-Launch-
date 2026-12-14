// Throwaway measurement (14 Dec 2026): both Atlas checks plus per-subject totals. Not committed.
import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import { runAtlasModelChecks, atlasSubjectFor } from '../scripts/atlas-model/checks';
import { SUBJECTS, levelsFor, loadCards } from '../components/MarkBank/deck';
import { questionsForTopics } from '../components/PaperTrail/topics';
import { PAPER_TRAIL_SUBJECTS } from '../paperTrailData';

const OUT = process.env.MEASURE_OUT!;

describe('measure', () => {
  it('writes the numbers', async () => {
    const result = await runAtlasModelChecks();
    // Mark Bank side, per subject and level/year.
    const bank: Record<string, any> = {};
    for (const s of SUBJECTS) {
      const row = { title: s.title, atlas: atlasSubjectFor(s.id), cards: 0, byLevel: {} as Record<string, number>, byYear: {} as Record<string, number>, sittings: 0, deferred: 0, misses: 0, missReasons: {} as Record<string, number> };
      const sittings = new Set<string>();
      for (const level of levelsFor(s.id)) {
        const cards = await loadCards(s.id, level as never);
        row.cards += cards.length; row.byLevel[level] = cards.length;
        for (const c of cards) { row.byYear[c.year] = (row.byYear[c.year] ?? 0) + 1; sittings.add(`${c.year}|${c.level}`); if (/deferred/i.test(c.id) || /deferred/i.test((c as any).ref ?? '')) row.deferred++; }
      }
      row.sittings = sittings.size;
      for (const [reason, ids] of Object.entries(result.cards[s.id] ?? {})) { row.missReasons[reason] = (ids as string[]).length; row.misses += (ids as string[]).length; }
      bank[s.id] = row;
    }
    // Atlas side: every subject in the catalogue, in scope and out of scope.
    const atlas: Record<string, any> = {};
    for (const s of PAPER_TRAIL_SUBJECTS) {
      const all = questionsForTopics(s.id, null);
      if (!all.length) { atlas[s.id] = { name: s.name, cycle: s.cycle, total: 0 }; continue; }
      const lang = s.id === 'irish' ? 'iv' : 'ev';
      const row = { name: s.name, cycle: s.cycle, total: all.length, pre2010: 0, y2010to2026: 0, otherLang: 0, inScope: 0, byYear: {} as Record<string, number>, minYear: 9999, maxYear: 0, noCard: (result.questions[s.id] ?? []).length };
      for (const q of all) {
        row.minYear = Math.min(row.minYear, q.year); row.maxYear = Math.max(row.maxYear, q.year);
        if (q.year < 2010) row.pre2010++; else if (q.year <= 2026) { row.y2010to2026++; if (q.lang === lang) { row.inScope++; row.byYear[q.year] = (row.byYear[q.year] ?? 0) + 1; } else row.otherLang++; }
      }
      atlas[s.id] = row;
    }
    fs.writeFileSync(OUT, JSON.stringify({ totals: result.totals, bank, atlas, cardMisses: result.cards, questionMisses: result.questions, creditOnly: result.creditOnly }, null, 1));
    expect(result.totals.cards).toBeGreaterThan(0);
  }, 1_800_000);
});
