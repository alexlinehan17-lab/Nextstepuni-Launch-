import React, { Suspense } from 'react';
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, beforeAll, beforeEach, expect, it, vi } from 'vitest';
import type { SecCard } from '../types/markBank';

const gate = vi.hoisted(() => ({ blocked: false, promise: Promise.resolve() }));
vi.mock('../utils/bootParams', () => ({ getBootParam: (key: string) => ({
  tool: 'mark-bank', mbsubject: 'lcvp', mblevel: 'common', cards: 'lcvp-2010-cl-b2ii',
} as Record<string, string>)[key] ?? null }));
vi.mock('../components/MarkBank/MarkBankLibrary', () => ({ default: ({ subjectId, error, onRetry }: { subjectId: string; error: boolean; onRetry: () => void }) => {
  if (gate.blocked) throw gate.promise;
  return <div data-testid="library-subject">{subjectId}{error && <button onClick={onRetry}>Retry loading questions</button>}</div>;
} }));
vi.mock('../components/MarkBank/SessionScreen', () => ({ default: ({ cards }: { cards: SecCard[] }) =>
  <div data-testid="linked-session">{cards.map(card => card.id).join(',')}</div> }));

import MarkBank from '../components/MarkBank/MarkBank';
import { __resetMarkBankDeepLinkForTest } from '../components/MarkBank/markBankDeepLink';
import { loadCards } from '../components/MarkBank/deck';
import * as deck from '../components/MarkBank/deck';
import { loadAtlasModel } from '../components/PaperTrail/atlasModel';

beforeAll(async () => { await Promise.all([loadCards('lcvp', 'common'), loadAtlasModel('lcvp')]); });
beforeEach(() => { __resetMarkBankDeepLinkForTest(); gate.blocked = false; localStorage.clear(); });
afterEach(() => { cleanup(); vi.restoreAllMocks(); });
const subjects = [{ subjectName: 'Politics and Society', level: 'higher' }];

it('retains the requested task when React retries an uncommitted initial render', async () => {
  let resume!: () => void;
  gate.blocked = true;
  gate.promise = new Promise<void>(resolve => { resume = () => { gate.blocked = false; resolve(); }; });
  render(<Suspense fallback={<div>Loading the card view</div>}><MarkBank studentSubjects={subjects} /></Suspense>);
  expect(screen.getByText('Loading the card view')).toBeVisible();
  await act(async () => { resume(); });
  expect(await screen.findByTestId('linked-session', {}, { timeout: 5000 })).toHaveTextContent('lcvp-2010-cl-b2ii');
});

it('does not replay the boot link when returning after its session has opened', async () => {
  const first = render(<MarkBank studentSubjects={subjects} />);
  expect(await screen.findByTestId('linked-session')).toHaveTextContent('lcvp-2010-cl-b2ii');
  first.unmount();
  render(<MarkBank studentSubjects={subjects} />);
  expect(screen.getByTestId('library-subject')).toHaveTextContent('politics-and-society');
});

it('opens the original requested task after a failed deck load is retried', async () => {
  vi.spyOn(deck, 'loadCards').mockRejectedValueOnce(new Error('Temporary deck download failure'));
  render(<MarkBank studentSubjects={subjects} />);
  fireEvent.click(await screen.findByRole('button', { name: 'Retry loading questions' }));
  expect(await screen.findByTestId('linked-session')).toHaveTextContent('lcvp-2010-cl-b2ii');
});
