/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import React, { useEffect, useState } from 'react';
import { collection, getCountFromServer, limit, onSnapshot, orderBy, query } from 'firebase/firestore';
import { db } from '../firebase';
import { Button } from './ui/Button';
import { EmptyState, ErrorState, LoadingShape } from './ui/States';

const pageSize = 50;
const date = new Intl.DateTimeFormat('en-IE', {
  day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'Europe/Dublin',
});
type Entry = { id: string; email: string; createdAt: Date };

export default function AdminWaitlist() {
  const [size, setSize] = useState(pageSize);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [total, setTotal] = useState<number>();
  const [more, setMore] = useState(false);
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [attempt, retry] = useState(0);

  useEffect(() => {
    const list = collection(db, 'waitlist');
    setStatus('loading');
    let revision = 0;
    const stop = onSnapshot(query(list, orderBy('createdAt', 'desc'), limit(size + 1)), snapshot => {
      const current = ++revision;
      setEntries(snapshot.docs.slice(0, size).map(doc => ({
        id: doc.id, email: doc.get('email'), createdAt: doc.get('createdAt').toDate(),
      })));
      setMore(snapshot.size > size);
      setStatus('ready');
      if (snapshot.size <= size) {
        setTotal(snapshot.size);
      } else {
        // Keep the live query bounded even when thousands of people have signed up.
        void getCountFromServer(list).then(count => {
          if (current === revision) setTotal(count.data().count);
        }).catch(() => { if (current === revision) setTotal(undefined); });
      }
    }, () => {
      revision++;
      setEntries([]);
      setTotal(undefined);
      setStatus('error');
    });
    return () => { revision++; stop(); };
  }, [size, attempt]);

  return (
    <section className="adm-waitlist" aria-labelledby="waitlist-heading">
      <header className="gc8-head adm-head">
        <h1 className="gc8-name" id="waitlist-heading">Waitlist</h1>
        <p className="gc8-sub">Public beta · September 2027</p>
        <p className="gc8-meta" aria-live="polite">
          {total !== undefined && `${total.toLocaleString('en-IE')} ${total === 1 ? 'sign-up' : 'sign-ups'}`}
          {entries.length > 0 && (total === undefined ? 'Newest first' : ' · Newest first')}
        </p>
      </header>
      {status === 'error' ? (
        <ErrorState sentence="The waitlist couldn’t load." onRetry={() => retry(value => value + 1)} />
      ) : !entries.length ? (
        status === 'loading' ? <LoadingShape rows={4} label="Loading waitlist…" /> :
          <EmptyState className="adm-empty" title="No sign-ups yet" line="Email addresses will appear here as people join." />
      ) : (
        <>
          <ul className="adm-msgs" aria-label="Waitlist sign-ups">
            {entries.map(entry => (
              <li key={entry.id} className="adm-msg">
                <span className="adm-msgtext">{entry.email}</span>
                <time className="gc8-meta" dateTime={entry.createdAt.toISOString()}>{date.format(entry.createdAt)}</time>
              </li>
            ))}
          </ul>
          {more && <div className="adm-more">
            <Button aria-disabled={status === 'loading'} onClick={() => { if (status === 'ready') setSize(value => value + pageSize); }}>
              {status === 'loading' ? 'Loading…' : 'Show more'}
            </Button>
          </div>}
        </>
      )}
    </section>
  );
}
