/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "Where your points came from" (Journey Points, Alex, 4 Dec 2026), on My
 * Progress's Milestones. Every line is the server's, including the ones that
 * paid nothing and why, so a student can see the rules working. Streak shields
 * are bought here too: 75 JP, two held at most.
 */
import React, { useCallback, useEffect, useState } from 'react';
import { collection, getDocs, limit, orderBy, query, type Timestamp } from 'firebase/firestore';
import { db } from '../../firebase';
import { Button } from '../ui/Button';
import { List, Row } from '../ui/List';
import { useOptionalProgress } from '../../contexts/ProgressContext';
import { JOURNEY_RATES, addDays, irishDay, type LedgerLine } from '../../functions/src/journeyRules';

export interface LedgerEntry { id: string; day: string; at: number; lines: LedgerLine[] }

const timeOf = (ms: number) => new Date(ms).toLocaleTimeString('en-IE', { hour: '2-digit', minute: '2-digit' });

function dayName(day: string, today: string): string {
  if (day === today) return 'Today';
  if (day === addDays(today, -1)) return 'Yesterday';
  return new Date(`${day}T12:00:00Z`).toLocaleDateString('en-IE', { weekday: 'long', day: 'numeric', month: 'long' });
}

/** Whether the server keeps this student's points (never the sample account or staff), and the shields they hold. */
export function usePointsRecord(): { kept: boolean; shields: number } {
  const progress = useOptionalProgress();
  return { kept: Boolean(progress?.sendJourneyEvent && progress.progressDataUid && progress.journeyView), shields: progress?.journeyView?.shields ?? 0 };
}

export default function PointsHistory() {
  const progress = useOptionalProgress();
  const uid = progress?.progressDataUid ?? null;
  const send = progress?.sendJourneyEvent;
  const view = progress?.journeyView ?? null;
  const balance = progress?.pointsData.balance ?? 0;
  const [entries, setEntries] = useState<LedgerEntry[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [shieldNote, setShieldNote] = useState('');

  const load = useCallback(() => {
    if (!uid) return;
    setFailed(false);
    getDocs(query(collection(db, 'progress', uid, 'journeyLedger'), orderBy('at', 'desc'), limit(40)))
      .then(snapshot => setEntries(snapshot.docs.map(item => {
        const data = item.data() as { day?: string; at?: Timestamp; lines?: LedgerLine[] };
        return { id: item.id, day: data.day ?? '', at: data.at?.toMillis() ?? 0, lines: data.lines ?? [] };
      }).filter(entry => entry.lines.length > 0)))
      .catch(() => setFailed(true));
  }, [uid]);
  useEffect(() => { load(); }, [load]);

  // Only a student whose points the server keeps: never the sample account or staff, which earn nothing.
  if (!send || !uid || !view) return null;
  const today = irishDay(Date.now());
  const { shieldPrice } = JOURNEY_RATES.streak;
  const shields = view?.shields ?? 0;
  const buyShield = () => {
    const outcome = send('shield-buy', 'shield');
    const line = outcome?.lines[0];
    setShieldNote(outcome && outcome.spent > 0 ? 'Shield bought. It covers the next day you miss.' : line?.reason ?? 'The shield could not be bought.');
    window.setTimeout(load, 4000);
  };

  return <PointsHistoryView entries={entries} failed={failed} today={today} shields={shields} balance={balance}
    note={shieldNote} onRetry={load}
    onBuy={() => { if (balance >= shieldPrice) buyShield(); else setShieldNote(`You need ${shieldPrice} JP; you have ${balance}.`); }} />;
}

/** The history itself, from ledger entries: by day, each line with its figure at the right. */
export function PointsHistoryView({ entries, failed, today, shields, balance, note, onBuy, onRetry }: {
  entries: LedgerEntry[] | null; failed: boolean; today: string; shields: number; balance: number;
  note: string; onBuy: () => void; onRetry: () => void;
}) {
  const days = [...new Set((entries ?? []).map(entry => entry.day))];
  const { shieldPrice, shieldMax } = JOURNEY_RATES.streak;
  return <section className="mp-sec mp-sec--ruled pm-points-history" aria-labelledby="pm-points-history-title">
    <div className="mp-sec-head">
      <p className="t-label mp-label">Journey Points</p>
      <h2 id="pm-points-history-title" className="t-heading mp-heading">Where your points came from.</h2>
    </div>
    <p className="t-sub">Every line, including the ones that paid nothing and why.</p>
    <List label="Streak shields">
      <Row title={shields === 1 ? '1 streak shield' : `${shields} streak shields`}
        meta={shields >= shieldMax ? 'Two held, the most you can hold.' : `A shield covers a day you miss. Earn one every 7 days kept, or buy one for ${shieldPrice} JP.`}
        trailing={shields < shieldMax ? <Button size="sm" aria-disabled={balance < shieldPrice || undefined}
          onClick={onBuy}>{`Buy · ${shieldPrice} JP`}</Button> : undefined} />
    </List>
    {note && <p className="t-meta" role="status">{note}</p>}
    {failed ? <p className="t-meta">Your points history couldn’t load. <Button size="sm" onClick={onRetry}>Try again</Button></p>
      : !entries ? <p className="t-meta" role="status">Loading your points…</p>
      : !entries.length ? <p className="t-meta">Nothing yet. Your next study session, card or paper starts the list.</p>
      : days.map(day => <div key={day} className="pm-points-day">
        <h3 className="t-label mp-label">{dayName(day, today)}</h3>
        <List label={dayName(day, today)}>
          {entries.filter(entry => entry.day === day).flatMap(entry => entry.lines.map((line, index) =>
            <Row key={`${entry.id}-${index}`} title={line.label}
              meta={line.reason ? `${timeOf(entry.at)} · ${line.reason}` : timeOf(entry.at)}
              value={line.jp > 0 ? `+${line.jp}` : '0'} />))}
        </List>
      </div>)}
  </section>;
}
