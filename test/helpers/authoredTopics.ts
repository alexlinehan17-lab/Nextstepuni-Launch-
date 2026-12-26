import { expect } from 'vitest';

interface Filing {
  asks: Record<string, [string[], string]>;
  groups: { topics: string[] }[];
  previous?: Record<string, string[]>;
}

// A retired outcome keeps its exact set of authored cards. Today's study topics are
// determined from each question and reviewed separately in atlasModelChecks.test.
export function expectSavedTopics(filing: Filing, id: string, authored: string[]) {
  const active = new Set(filing.groups.flatMap(group => group.topics));
  const filed = filing.asks[id]?.[0] ?? [];
  expect(filed.length, id).toBeGreaterThan(0);
  expect(filed.every(topic => active.has(topic)), id).toBe(true);
  const old = Object.entries(filing.previous ?? {})
    .filter(([, parts]) => parts.includes(id)).map(([topic]) => topic);
  expect(old.sort(), id).toEqual(authored.filter(topic => !active.has(topic)).sort());
}
