/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * The admin's key date calendar: what is due this week and this month, with a tick for
 * each, beside a month grid. The look is the one agreed on the mock-up of 19 December 2026.
 *
 * Only the admin opens it. The dashboard loads this file on demand (React.lazy), so no
 * student downloads it, and the dates themselves are not in the app at all: they are read
 * from the admin-only collection (utils/keyDateStore.ts, firestore.rules `adminCalendar`).
 *
 * Every control is a shared part (components/ui); the month grid is the Kobra calendar,
 * dressed in the app's ink by admin/key-dates.css. On the page the grid is a picture of the
 * month (its days are not buttons); in "Set a day" its days are the calendar's own buttons.
 */

import React, { useEffect, useMemo, useRef, useState } from 'react';
import { ChevronDown, ChevronLeft, ChevronRight, Ellipsis, Plus } from 'lucide-react';
import KobraScope from './approved-ui-runtime';
import { Calendar } from './kobra-calendar-runtime';
import './admin/key-dates.css';
import { TopBar } from './ui/Bars';
import { Button, Glyph, IconButton, TextButton } from './ui/Button';
import { SelectionMark } from './ui/Choice';
import { Field } from './ui/Field';
import { CheckRow, List, PressBox, Row } from './ui/List';
import { Menu, MenuAction, MenuLabel, MenuPanel } from './ui/Menu';
import { showMessage } from './ui/Message';
import { Sheet } from './ui/Sheet';
import { ErrorState, LoadingShape } from './ui/States';
import { useWide } from './gc/gcView';
import {
  ALL_CATEGORIES, FIRST_MONTH_INDEX, LAST_MONTH_INDEX,
  arrange, categoriesOf, clampMonth, dateReadout, dateWords, daysInMonth, daysWithItems, firstOfMonth,
  metaLine, monthIndex, monthIndexOfDate, monthLabel, monthName, monthOf, newItemId, openByMonth,
  shownDay, shownTitle, weekOf, yearOfIndex,
  type KeyDateChange, type KeyDateItem,
} from '../utils/keyDateCalendar';
import { saveInBackground } from '../utils/firestoreWrite';
import { applyChange, firestoreKeyDateStore, type KeyDateStore } from '../utils/keyDateStore';

interface AdminKeyDateCalendarProps {
  /** A phone: the calendar is its own page with its own bar, and this leads back to Overview. */
  onBack?: () => void;
  /** Where the dates are kept. The app's is the admin-only collection; the test page passes its own. */
  store?: KeyDateStore;
  /** A pretend "today", for the test page and the tests. */
  today?: Date;
}

const NOT_SAVED = 'That did not save, so it has been put back. Try again.';
const STARTS = `The calendar starts in ${monthLabel(FIRST_MONTH_INDEX)}.`;
const ENDS = `The calendar ends in ${monthLabel(LAST_MONTH_INDEX)}.`;
const MONTH_INDEXES = Array.from({ length: LAST_MONTH_INDEX - FIRST_MONTH_INDEX + 1 }, (_, i) => FIRST_MONTH_INDEX + i);
const YEARS = [...new Set(MONTH_INDEXES.map(yearOfIndex))];
const narrowWeekday = (date: Date) => date.toLocaleDateString('en-IE', { weekday: 'narrow' });
const openWords = (count: number) => (count ? `${count} open` : '');
/** A do-it-now row in a sheet carries no arrow: an arrow means "this opens something". */
const NO_ARROW = <span aria-hidden="true" />;

/** One key date: the tick (the whole row is the tick), its date, and the menu of what else can be done to it. */
function ItemRow({ item, wide, weekKey, onTick, onMore, actions }: {
  item: KeyDateItem;
  wide: boolean;
  weekKey: string;
  onTick: (item: KeyDateItem, done: boolean) => void;
  /** A phone: open this item's sheet of actions. */
  onMore: (item: KeyDateItem) => void;
  actions: ItemActions;
}) {
  const title = shownTitle(item);
  const readout = dateReadout(item);
  const words = dateWords(item);
  const meta = !wide && words ? `${words} · ${metaLine(item)}` : metaLine(item);
  return (
    <li className={`kdc-row${item.done ? ' kdc-row--done' : ''}`}>
      <CheckRow className="kdc-check" checked={!!item.done} onChange={done => onTick(item, done)}
        mark={<SelectionMark on={!!item.done} shape="square" />}>
        <span className="kdc-rt">
          <span className="kdc-t">{title}</span>
          <span className="gc8-meta kdc-m">{meta}</span>
        </span>
      </CheckRow>
      {wide && readout ? <span className="ui-readout kdc-date">{readout}</span> : null}
      {wide ? (
        <MenuPanel label={title} buttonLabel={`More for ${title}`} buttonClassName="kdc-more" className="kdc-rowmenu"
          chevron={false} face={<Glyph icon={Ellipsis} size={20} />}>
          <MenuAction plain title={item.thisWeek === weekKey ? 'Take off this week' : 'Do this week'} onPress={() => actions.week(item)} />
          <MenuAction plain title="Set a day" onPress={() => actions.day(item)} />
          <MenuAction plain title="Rename" onPress={() => actions.rename(item)} />
          <MenuAction plain title="Remove from the calendar" onPress={() => actions.remove(item)} />
        </MenuPanel>
      ) : (
        <IconButton label={`More for ${title}`} icon={<Glyph icon={Ellipsis} size={20} />} onClick={() => onMore(item)} />
      )}
    </li>
  );
}

interface ItemActions {
  week: (item: KeyDateItem) => void;
  day: (item: KeyDateItem) => void;
  rename: (item: KeyDateItem) => void;
  remove: (item: KeyDateItem) => void;
}

/** A group of rows under its small capitals label ("This week", "This month"). */
function Group({ label, count, empty, items, children }: {
  label: string; count?: string; empty: string; items: KeyDateItem[]; children: (item: KeyDateItem) => React.ReactNode;
}) {
  return (
    <section aria-label={label}>
      <div className="kdc-sec">
        <h2 className="gc8-label">{label}</h2>
        {count ? <span className="gc8-meta">{count}</span> : null}
      </div>
      {items.length
        ? <ul className="kdc-rows">{items.map(children)}</ul>
        : <p className="gc8-meta kdc-note">{empty}</p>}
    </section>
  );
}

/** The month as a picture: today ringed, this week's row shaded, a dot under a day that holds something. */
function MonthGrid({ shown, today, items, dated }: { shown: number; today: Date; items: KeyDateItem[]; dated: KeyDateItem[] }) {
  const week = weekOf(today);
  const first = firstOfMonth(shown);
  const last = new Date(first.getFullYear(), first.getMonth(), daysInMonth(shown));
  const weekFrom = week.start < first ? first : week.start;
  const weekTo = week.end > last ? last : week.end;
  const weekShows = weekFrom <= weekTo;
  const has = daysWithItems(items, shown).map(day => new Date(first.getFullYear(), first.getMonth(), day));
  return (
    <aside className="kdc-cal" aria-label={`${monthLabel(shown)} at a glance`}>
      <p className="gc8-label">{monthLabel(shown)}</p>
      <KobraScope className="kdc-kobra">
        <Calendar
          month={first}
          today={today}
          weekStartsOn={1}
          layout="compact"
          showOutsideDays={false}
          hideNavigation
          disableNavigation
          formatters={{ formatWeekdayName: narrowWeekday }}
          modifiers={{
            kdcHas: has,
            ...(weekShows ? { kdcWeek: { from: weekFrom, to: weekTo }, kdcWeekStart: weekFrom, kdcWeekEnd: weekTo } : null),
          }}
          modifiersClassNames={{ today: 'kdc-today', kdcHas: 'kdc-has', kdcWeek: 'kdc-wk', kdcWeekStart: 'kdc-wk0', kdcWeekEnd: 'kdc-wk1' }}
        />
      </KobraScope>
      <p className="gc8-meta kdc-key">The ring is today. The shaded row is this week. A dot means something has a day.</p>
      <div className="kdc-sec"><h2 className="gc8-label">On a day</h2></div>
      {dated.length ? (
        <ul className="kdc-rows">
          {dated.map(item => (
            <li key={item.id} className="kdc-lg">
              <span className="ui-readout">{dateReadout(item)}</span>
              <span className="kdc-lg-t">{shownTitle(item)}</span>
            </li>
          ))}
        </ul>
      ) : <p className="gc8-meta kdc-note">Nothing in this month has a day yet. Most key dates are known to the month only.</p>}
    </aside>
  );
}

export default function AdminKeyDateCalendar({ onBack, store = firestoreKeyDateStore, today: givenToday }: AdminKeyDateCalendarProps) {
  const wide = useWide();
  // The laptop layout follows the dashboard's own rule (window width); these three only tune it.
  const twoColumns = useWide(1200);
  const roomy = useWide(1360);
  const tight = !useWide(1100);
  const wideClass = ['kdc kdc--wide', twoColumns ? 'kdc--two' : '', roomy ? 'kdc--roomy' : '', tight ? 'kdc--tight' : ''].filter(Boolean).join(' ');
  const [today] = useState(() => givenToday ?? new Date());
  const week = useMemo(() => weekOf(today), [today]);

  const [items, setItems] = useState<KeyDateItem[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let live = true;
    store.load()
      .then(list => { if (live) { setItems(list); setFailed(false); } })
      .catch(() => { if (live) setFailed(true); });
    return () => { live = false; };
  }, [store, attempt]);

  const [shown, setShown] = useState(() => clampMonth(monthIndexOfDate(today)));
  const [category, setCategory] = useState<string>(ALL_CATEGORIES);
  const [stillOpen, setStillOpen] = useState(false);

  /* What is open over the page: one thing at a time. */
  const [over, setOver] = useState<null | 'months' | 'category' | 'add' | 'removed'>(null);
  const [moreFor, setMoreFor] = useState<string | null>(null);
  const [dayFor, setDayFor] = useState<string | null>(null);
  const [renameFor, setRenameFor] = useState<string | null>(null);
  const [newName, setNewName] = useState('');
  const [add, setAdd] = useState({ title: '', day: '', category: '', titleError: '', dayError: '' });
  const addTitle = useRef<HTMLInputElement>(null);

  const all = useMemo(() => items ?? [], [items]);
  const view = useMemo(() => arrange(all, { today, shown, category }), [all, today, shown, category]);
  const categories = useMemo(() => categoriesOf(all), [all]);
  const open = useMemo(() => openByMonth(all), [all]);
  const find = (id: string | null) => (id ? all.find(item => item.id === id) : undefined);
  const moreItem = find(moreFor);
  const dayItem = find(dayFor);
  const renameItem = find(renameFor);

  /** Change one item on screen at once, save it, and put it back with a message if the save fails. */
  const change = (id: string, patch: KeyDateChange) => {
    const before = all.find(item => item.id === id);
    if (!before) return;
    setItems(list => list && list.map(item => (item.id === id ? applyChange(item, patch) : item)));
    saveInBackground(store.change(id, patch), 'KeyDates.change', () => {
      setItems(list => list && list.map(item => (item.id === id ? before : item)));
      showMessage(NOT_SAVED, { urgent: true });
    }, { silent: true });
  };

  const tick = (item: KeyDateItem, done: boolean) =>
    change(item.id, done ? { done: true, doneAt: new Date().toISOString() } : { done: null, doneAt: null });

  const actions: ItemActions = {
    week: item => { setMoreFor(null); change(item.id, { thisWeek: item.thisWeek === week.key ? null : week.key }); },
    day: item => { setMoreFor(null); setDayFor(item.id); },
    rename: item => { setMoreFor(null); setNewName(''); setRenameFor(item.id); },
    remove: item => {
      setMoreFor(null);
      change(item.id, { hidden: true });
      showMessage('Removed from the calendar.', { action: { label: 'Undo', onPress: () => change(item.id, { hidden: null }) } });
    },
  };

  const goTo = (index: number) => { setShown(clampMonth(index)); setOver(null); };
  const step = (by: 1 | -1) => {
    const next = shown + by;
    if (next < FIRST_MONTH_INDEX) showMessage(STARTS);
    else if (next > LAST_MONTH_INDEX) showMessage(ENDS);
    else setShown(next);
  };
  const goToday = () => {
    const index = monthIndexOfDate(today);
    if (index < FIRST_MONTH_INDEX) showMessage(STARTS);
    else if (index > LAST_MONTH_INDEX) showMessage(ENDS);
    setShown(clampMonth(index));
  };

  const setDay = (item: KeyDateItem, day: number | null) => {
    setDayFor(null);
    if (day === null) change(item.id, { customDay: item.day ? 0 : null });
    else change(item.id, { customDay: day === item.day && !item.endDay ? null : day });
  };

  const saveName = () => {
    const name = newName.trim();
    const item = renameItem;
    setRenameFor(null);
    if (!item || !name || name === shownTitle(item)) return;
    change(item.id, { customTitle: name === item.title ? null : name });
  };

  const openAdd = () => {
    setAdd({ title: '', day: '', category: category !== ALL_CATEGORIES ? category : categories[0] ?? '', titleError: '', dayError: '' });
    setOver('add');
  };
  const saveAdd = () => {
    const title = add.title.trim();
    const dayText = add.day.trim();
    const day = dayText ? Number(dayText) : 0;
    const titleError = title ? '' : 'Give it a name first.';
    const dayError = dayText && !(Number.isInteger(day) && day >= 1 && day <= daysInMonth(shown))
      ? `${monthName(shown)} has days 1 to ${daysInMonth(shown)}.` : '';
    if (titleError || dayError) {
      setAdd(now => ({ ...now, titleError, dayError }));
      if (titleError) addTitle.current?.focus();
      return;
    }
    const item: KeyDateItem = {
      id: newItemId(), month: monthOf(shown), title, category: add.category || 'Other', source: 'Added by you', added: true,
      ...(day ? { day } : null),
    };
    setOver(null);
    setItems(list => [...(list ?? []), item]);
    saveInBackground(store.add(item), 'KeyDates.add', () => {
      setItems(list => list && list.filter(other => other.id !== item.id));
      showMessage(NOT_SAVED, { urgent: true });
    }, { silent: true });
  };

  const row = (item: KeyDateItem) => (
    <ItemRow key={item.id} item={item} wide={wide} weekKey={week.key} onTick={tick} onMore={it => setMoreFor(it.id)} actions={actions} />
  );

  const monthFace = (
    <>
      <span className="gc8-title">{monthLabel(shown)}</span>
      <Glyph icon={ChevronDown} size={20} />
    </>
  );
  const monthControl = wide ? (
    <MenuPanel label="Choose a month" buttonLabel={`${monthLabel(shown)}. Choose a month`} buttonClassName="kdc-month" className="kdc-monthmenu"
      chevron={false} align="start" face={monthFace} open={over === 'months'} onOpenChange={next => setOver(next ? 'months' : null)}>
      <div className="kdc-months">
        {YEARS.map(year => (
          <div key={year}>
            <MenuLabel>{year}</MenuLabel>
            {MONTH_INDEXES.filter(index => yearOfIndex(index) === year).map(index => (
              <MenuAction key={index} plain onPress={() => goTo(index)} title={
                <span className={`kdc-mrow${index === shown ? ' kdc-cur' : ''}`}>
                  <span>{monthName(index)}</span>
                  <span className="ui-readout">{openWords(open[index])}</span>
                </span>
              } />
            ))}
          </div>
        ))}
      </div>
    </MenuPanel>
  ) : (
    <TextButton className="kdc-month" aria-label={`${monthLabel(shown)}. Choose a month`} onClick={() => setOver('months')}>
      {monthFace}
    </TextButton>
  );

  const stepper = (
    <div className="kdc-nav">
      <IconButton label="The month before" icon={<Glyph icon={ChevronLeft} />} onClick={() => step(-1)} />
      <IconButton label="The month after" icon={<Glyph icon={ChevronRight} />} onClick={() => step(1)} />
    </div>
  );
  const categoryLabel = category === ALL_CATEGORIES ? 'All categories' : category;
  const categoryControl = wide ? (
    <Menu label="Category" value={category} onChange={setCategory}
      options={[{ value: ALL_CATEGORIES, label: 'All categories' }, ...categories.map(name => ({ value: name, label: name }))]} />
  ) : (
    <Button className="gc8-ib" aria-label={`Category: ${categoryLabel}`} onClick={() => setOver('category')}>
      {categoryLabel}<Glyph icon={ChevronDown} size={16} />
    </Button>
  );
  const todayControl = <Button onClick={goToday}>Today</Button>;
  const addControl = (
    <Button className={wide ? 'gc8-ib' : 'gc8-ib kdc-full'} block={!wide} onClick={openAdd}>
      <Glyph icon={Plus} size={16} />Add a date
    </Button>
  );

  const groups = (
    <>
      {view.showsWeek ? (
        <Group label="This week" count={view.weekLabel} empty="Nothing is set for this week." items={view.week}>{row}</Group>
      ) : null}
      <Group label={view.isCurrent ? 'This month' : `In ${monthName(shown)}`} count={`${view.monthDone} of ${view.monthAll.length} done`}
        empty={view.showsWeek && view.week.length ? 'Nothing else this month.' : 'Nothing in this month.'} items={view.month}>{row}</Group>
    </>
  );
  const removedLink = (
    <TextButton tone="quiet" className="kdc-removed" onClick={() => setOver('removed')}>
      Removed items ({view.removed.length})
    </TextButton>
  );
  const grid = <MonthGrid shown={shown} today={today} items={all.filter(item => !item.hidden)} dated={view.dated} />;

  let page: React.ReactNode;
  if (failed) {
    page = <ErrorState sentence="The key dates could not be loaded." onRetry={() => { setFailed(false); setAttempt(n => n + 1); }} />;
  } else if (!items) {
    page = <LoadingShape rows={6} label="Loading the key dates" />;
  } else if (!wide && stillOpen) {
    page = (
      <div className="kdc">
        <header className="gc8-head">
          <h1 className="gc8-title">Still open</h1>
          <p className="gc8-sub">From earlier months. Tick one when it is done.</p>
        </header>
        {view.earlier.length
          ? <ul className="kdc-rows" aria-label="Still open from earlier months">{view.earlier.map(row)}</ul>
          : <p className="gc8-meta kdc-note">Nothing is left open from earlier months.</p>}
      </div>
    );
  } else if (wide) {
    page = (
      <div className={wideClass}>
        <header className="kdc-hero">
          <div>
            <h1 className="kdc-h1">{monthControl}</h1>
            <p className="gc8-sub kdc-sub">{view.subLine}</p>
          </div>
          <div className="kdc-ctl">{stepper}{todayControl}{categoryControl}{addControl}</div>
        </header>
        <div className="kdc-two">
          <div>
            {groups}
            {view.isCurrent ? (
              <Group label="Still open from earlier months" count={`${view.earlier.length} open`}
                empty="Nothing is left open from earlier months." items={view.earlier}>{row}</Group>
            ) : null}
            {removedLink}
          </div>
          {grid}
        </div>
      </div>
    );
  } else {
    page = (
      <div className="kdc">
        <header className="kdc-hero">
          <h1 className="kdc-h1">{monthControl}</h1>
          {stepper}
        </header>
        <p className="gc8-sub kdc-sub">{view.subLine}</p>
        <div className="kdc-ctl">{categoryControl}{todayControl}</div>
        {groups}
        {view.earlier.length ? (
          <PressBox className="kdc-box" onPress={() => setStillOpen(true)}>
            <span>{view.earlier.length} still open from earlier months</span>
            <Glyph icon={ChevronRight} size={20} />
          </PressBox>
        ) : null}
        {addControl}
        {grid}
        {removedLink}
      </div>
    );
  }

  const dayIndex = dayItem ? monthIndex(dayItem.month) : shown;
  const dayChosen = dayItem ? shownDay(dayItem) : undefined;
  const sheets = (
    <>
      {/* A phone: the month, the category and one item's actions come up as sheets. */}
      <Sheet open={!wide && over === 'months'} onClose={() => setOver(null)} title="Choose a month" titleSize="small">
        <div className="kdc-sheetcols">
          {YEARS.map(year => (
            <div key={year}>
              <p className="gc8-label">{year}</p>
              <List className="kdc-picks" label={`${year}`}>
                {MONTH_INDEXES.filter(index => yearOfIndex(index) === year).map(index => (
                  <Row key={index} title={monthName(index)} value={openWords(open[index]) || undefined}
                    selected={index === shown} onPress={() => goTo(index)} />
                ))}
              </List>
            </div>
          ))}
        </div>
      </Sheet>
      <Sheet open={!wide && over === 'category'} onClose={() => setOver(null)} title="Category" titleSize="small">
        <List className="kdc-picks" label="Category">
          {[ALL_CATEGORIES, ...categories].map(name => (
            <Row key={name} title={name === ALL_CATEGORIES ? 'All categories' : name} selected={name === category}
              onPress={() => { setCategory(name); setOver(null); }} />
          ))}
        </List>
      </Sheet>
      <Sheet open={!wide && !!moreItem} onClose={() => setMoreFor(null)} title={moreItem ? shownTitle(moreItem) : ''} titleSize="small">
        {moreItem ? (
          <List className="kdc-picks" label="What to do with it">
            <Row title={moreItem.thisWeek === week.key ? 'Take off this week' : 'Do this week'} trailing={NO_ARROW} onPress={() => actions.week(moreItem)} />
            <Row title="Set a day" onPress={() => actions.day(moreItem)} />
            <Row title="Rename" onPress={() => actions.rename(moreItem)} />
            <Row title="Remove from the calendar" trailing={NO_ARROW} onPress={() => actions.remove(moreItem)} />
          </List>
        ) : null}
      </Sheet>

      <Sheet open={!!dayItem} onClose={() => setDayFor(null)} title={`Choose a day in ${monthName(dayIndex)}`} titleSize="small">
        {dayItem ? (
          <div className="kdc-form">
            <p className="gc8-sub">{shownTitle(dayItem)}</p>
            <KobraScope className="kdc-kobra kdc-pick">
              <Calendar
                mode="single"
                selected={dayChosen ? new Date(yearOfIndex(dayIndex), dayIndex % 12, dayChosen) : undefined}
                onSelect={date => (date ? setDay(dayItem, date.getDate()) : setDayFor(null))}
                month={firstOfMonth(dayIndex)}
                today={today}
                weekStartsOn={1}
                layout="compact"
                showOutsideDays={false}
                hideNavigation
                disableNavigation
                formatters={{ formatWeekdayName: narrowWeekday }}
                modifiersClassNames={{ today: 'kdc-today' }}
              />
            </KobraScope>
            <div className="kdc-acts">
              <TextButton onClick={() => setDay(dayItem, null)}>No day, just the month</TextButton>
            </div>
          </div>
        ) : null}
      </Sheet>

      <Sheet open={!!renameItem} onClose={() => setRenameFor(null)} title="Rename" titleSize="small"
        footer={<Button kind="main" size="lg" block onClick={saveName}>Save the name</Button>}>
        {renameItem ? (
          <form className="kdc-form" onSubmit={event => { event.preventDefault(); saveName(); }}>
            <Field label="New name" value={newName} placeholder={shownTitle(renameItem)} autoComplete="off"
              onChange={event => setNewName(event.target.value)} />
          </form>
        ) : null}
      </Sheet>

      <Sheet open={over === 'add'} onClose={() => setOver(null)} title="Add a date" titleSize="small"
        footer={<Button kind="main" size="lg" block onClick={saveAdd}>Add to {monthName(shown)}</Button>}>
        <form className="kdc-form" onSubmit={event => { event.preventDefault(); saveAdd(); }}>
          <Field ref={addTitle} label="What is it?" value={add.title} autoComplete="off" error={add.titleError || undefined}
            onChange={event => setAdd(now => ({ ...now, title: event.target.value, titleError: '' }))} />
          <Field label="Day of the month, if it has one" value={add.day} inputMode="numeric" autoComplete="off" error={add.dayError || undefined}
            onChange={event => setAdd(now => ({ ...now, day: event.target.value, dayError: '' }))} />
          {categories.length ? (
            <Menu block label="Category" value={add.category} onChange={value => setAdd(now => ({ ...now, category: value }))}
              options={categories.map(name => ({ value: name, label: name }))} />
          ) : null}
        </form>
      </Sheet>

      <Sheet open={over === 'removed'} onClose={() => setOver(null)} title="Removed items" titleSize="small">
        <p className="gc8-sub">These are off the calendar. Put one back at any time.</p>
        {view.removed.length ? (
          <ul className="kdc-rows" aria-label="Removed items">
            {view.removed.map(item => (
              <li key={item.id} className="kdc-row">
                <span className="kdc-rt kdc-check">
                  <span className="kdc-t">{shownTitle(item)}</span>
                  <span className="gc8-meta kdc-m">{monthLabel(monthIndex(item.month))} · {metaLine(item)}</span>
                </span>
                <Button size="sm" aria-label={`Put back ${shownTitle(item)}`} onClick={() => change(item.id, { hidden: null })}>Put back</Button>
              </li>
            ))}
          </ul>
        ) : <p className="gc8-meta kdc-note">Nothing has been removed.</p>}
      </Sheet>
    </>
  );

  if (!onBack) return <>{page}{sheets}</>;
  return (
    <>
      {stillOpen
        ? <TopBar className="gc8-placebar adm-pagebar" title="Still open" leave={{ kind: 'back', onPress: () => setStillOpen(false), label: 'Back to the calendar' }} />
        : <TopBar className="gc8-placebar adm-pagebar" title="Key date calendar" leave={{ kind: 'back', onPress: onBack, label: 'Back to Overview' }} />}
      <main className="gc8-main adm-main">{page}</main>
      {sheets}
    </>
  );
}
