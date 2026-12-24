import { TextButton } from '../ui/Button';
import { Menu } from '../ui/Menu';
import React, { useState } from 'react';
import { mark, Metrics } from './ReportKit';
type School = { c: string; x: number; y: number; km: number; size: number };
export type SchoolData = {
  points: School[];
  counties: { n: string; b: number[]; d: string }[];
  pairs: Record<number, number[][]>;
};
const fmt = (n: number) => n.toLocaleString('en-IE');
const total = (a: School[]) => a.reduce((n, s) => n + s.size, 0);
const median = (a: School[]) => {
  const d = a.map((s) => s.km).sort((a, b) => a - b);
  return (d[Math.floor((d.length - 1) / 2)] + d[Math.floor(d.length / 2)]) / 2;
};
const dec = (n: number) => n.toFixed(1);
const shade = (i: number) => 'var(--r' + (i + 1) + ')';
function stats(points: School[], r: number) {
  const far = points.filter((p) => p.km > r);
  return [median(points), far.length, total(far), (100 * far.length) / points.length];
}
const display = (n: number, i: number) => (i === 0 ? dec(n) + ' km' : i === 3 ? dec(n) + '%' : fmt(n));
function schoolLabel(p: School, all: School[]) {
  return (
    'School ' +
    (all.indexOf(p) + 1) +
    ' · ' +
    p.c +
    '\n' +
    p.size +
    ' first-year LC pupils\nNearest school · ' +
    (p.km < 1 ? Math.round(p.km * 1000) + ' m' : p.km.toFixed(2) + ' km')
  );
}
export function CountyMap({ data }: { data: SchoolData }) {
  const [metric, pick] = useState(3),
    [r, setR] = useState(5),
    [pins, toggle] = useState(false);
  const [county, select] = useState(''),
    [hot, hover] = useState('');
  const counties = data.counties
    .filter((c) => c.n !== 'Northern Ireland')
    .map((c) => {
      const points = data.points.filter((p) => p.c === c.n);
      return { ...c, points, values: stats(points, r) };
    })
    .sort((a, b) => b.values[metric] - a.values[metric] || a.n.localeCompare(b.n));
  const focus = counties.find((c) => c.n === county);
  const pts = focus?.points ?? data.points,
    vals = stats(pts, r);
  const labels = [
    'Typical distance',
    'Schools over ' + r + ' km',
    'Pupils over ' + r + ' km',
    'Share of schools',
  ];
  const notes = [
    'Median to the next school',
    'of ' + pts.length + ' schools',
    'of ' + fmt(total(pts)) + ' first-year LC pupils',
    'More than ' + r + ' km away',
  ];
  const bounds = [
    [0.5, 1, 2, 5],
    [1, 4, 8, 12],
    [100, 300, 600, 1000],
    [10, 25, 50, 75],
  ][metric];
  const color = (x: number) => shade(bounds.filter((b) => x > b).length);
  const [x, y, x2, y2] = focus?.b ?? [0, 0, 1000, 1280];
  const w = x2 - x + 40,
    h = y2 - y + 40,
    unit = Math.max(w, h) / 1280;
  const highlighted = counties.find((c) => c.n === hot);
  function choose(n: string) {
    select(n);
    hover('');
    const figure = document.querySelector<HTMLElement>('.ch-map');
    if (figure && figure.getBoundingClientRect().top < -80) figure.scrollIntoView({ block: 'start' });
  }
  return (
    <figure className="ch-map">
      <div className="toolrow">
        <h3>{county || 'Ireland'}</h3>
        {focus ? (
          <TextButton onClick={() => choose('')}>← All counties</TextButton>
        ) : (
          <label className="switch">
            <input type="checkbox" checked={pins} onChange={() => toggle(!pins)} />
            Show schools
          </label>
        )}
        <Menu
          label="Distance threshold"
          options={[2, 5, 10, 15].map((n) => ({ value: String(n), label: n + ' km' }))}
          value={String(r)}
          onChange={(value) => setR(Number(value))}
        />
      </div>
      <Metrics
        label="Shade counties by"
        current={metric}
        onPick={pick}
        items={labels.map((label, i) => ({
          label,
          value: display(vals[i], i),
          note: notes[i],
        }))}
      />
      <div className="map-body">
        <div className="county-drawing">
          <svg
            viewBox={[x - 20, y - 20, w, h].join(' ')}
            role="group"
            aria-label={
              (county || 'Ireland') + ' by ' + labels[metric] + '. County values are listed alongside.'
            }
          >
            {data.counties.map((c) => {
              const row = counties.find((a) => a.n === c.n);
              const enabled = row && !focus;
              return (
                <path
                  key={c.n}
                  data-detail={
                    enabled
                      ? c.n + ' · ' + labels[metric] + ' · ' + display(row.values[metric], metric)
                      : undefined
                  }
                  d={c.d}
                  fill={row && (!focus || c.n === county) ? color(row.values[metric]) : 'var(--ni)'}
                  opacity={hot && hot !== c.n ? 0.6 : 1}
                  stroke="var(--pg)"
                  strokeWidth={unit * 2}
                  style={{ cursor: enabled ? 'pointer' : 'default' }}
                  onMouseEnter={() => enabled && hover(c.n)}
                  onMouseLeave={() => hover('')}
                  onClick={() => enabled && choose(c.n)}
                />
              );
            })}
            {(pins || focus) &&
              pts.map((p, i) => (
                <g key={i} transform={'translate(' + p.x + ' ' + p.y + ')'}>
                  <path
                    d="M0 0h0.001"
                    vectorEffect="non-scaling-stroke"
                    strokeLinecap="round"
                    stroke={p.km > r ? 'var(--page)' : 'var(--ink)'}
                    strokeWidth={focus ? (p.km > r ? 12 : 9) : p.km > r ? 9.5 : 7}
                  />
                  <path
                    d="M0 0h0.001"
                    vectorEffect="non-scaling-stroke"
                    strokeLinecap="round"
                    stroke={p.km > r ? 'var(--ink)' : 'var(--page)'}
                    strokeWidth={focus ? (p.km > r ? 9 : 6) : p.km > r ? 7 : 4.4}
                  />
                  <circle
                    {...mark(
                      schoolLabel(p, data.points) + '\n' + (p.km > r ? 'Over ' : 'Within ') + r + ' km',
                      i,
                    )}
                    r={unit * 14}
                    fill="transparent"
                  />
                </g>
              ))}
          </svg>
          <div className="map-tip" aria-live="polite">
            {highlighted
              ? highlighted.n + ' · ' + display(highlighted.values[metric], metric)
              : pins || focus
                ? 'Solid dots are over ' + r + ' km away. Hollow dots are within range.'
                : 'Select a county to see its schools.'}
          </div>
        </div>
        <div>
          <h3>{focus ? 'Schools in ' + county : 'Counties'}</h3>
          <p className="hint">
            {focus
              ? pts.length + ' schools, furthest first. Distances can cross county lines.'
              : '26 counties, highest first. Select a measure above to change the ranking.'}
          </p>
          <div
            className="rankings"
            tabIndex={0}
            role="region"
            aria-label="Ranked results"
            key={county + metric + r}
          >
            {focus ? (
              <SchoolTable rows={pts} all={data.points} />
            ) : (
              <table className="county-table">
                <thead>
                  <tr>
                    <th>County</th>
                    <th>Schools</th>
                    {['Typical km', 'Over ' + r + ' km', 'Pupils over', 'Share'].map((l, i) => (
                      <th key={l} className={metric === i ? 'sorted' : ''}>
                        {l}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {counties.map((c) => (
                    <tr
                      key={c.n}
                      className={hot === c.n ? 'over' : ''}
                      onMouseEnter={() => hover(c.n)}
                      onMouseLeave={() => hover('')}
                      onClick={() => choose(c.n)}
                    >
                      <td>
                        <TextButton onFocus={() => hover(c.n)} onBlur={() => hover('')}>
                          <i style={{ background: color(c.values[metric]) }} />
                          {c.n}
                        </TextButton>
                      </td>
                      <td>{c.points.length}</td>
                      {c.values.map((n, i) => (
                        <td key={i} className={i === metric ? 'sorted' : ''}>
                          {i === 0 ? dec(n) : display(n, i)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
      <figcaption className="map-key">
        <div>
          <div>
            {labels[metric]} ·{' '}
            {metric === 3
              ? 'over ' + r + ' km'
              : metric === 0
                ? 'straight-line km'
                : metric === 2
                  ? 'first-year LC pupils'
                  : 'schools'}
          </div>
          <div className="bands">
            {[...bounds, Infinity].map((n, i) => (
              <span key={n}>
                <i style={{ background: shade(i) }} />
                {i === 0 ? '≤ ' + n : i === 4 ? '> ' + bounds[3] : bounds[i - 1] + '–' + n}
              </span>
            ))}
          </div>
        </div>
        <div>
          <div className="county-dots">
            {counties.map((c) => (
              <TextButton
                key={c.n}
                data-detail={c.n + ' · ' + labels[metric] + ' · ' + display(c.values[metric], metric)}
                aria-label={c.n + ' ' + display(c.values[metric], metric)}
                aria-pressed={county === c.n}
                onClick={() => choose(c.n)}
                onMouseEnter={() => hover(c.n)}
                onMouseLeave={() => hover('')}
                style={{ background: color(c.values[metric]) }}
              />
            ))}
          </div>
          One dot per county, highest first
        </div>
      </figcaption>
    </figure>
  );
}
function SchoolTable({ rows, all }: { rows: School[]; all: School[] }) {
  return (
    <table>
      <thead>
        <tr>
          <th>School</th>
          <th>Pupils</th>
          <th>Distance</th>
        </tr>
      </thead>
      <tbody>
        {[...rows]
          .sort((a, b) => b.km - a.km)
          .map((s) => (
            <tr key={all.indexOf(s)}>
              <td>
                School {all.indexOf(s) + 1}
                <small>{s.c}</small>
              </td>
              <td>{s.size}</td>
              <td className="sorted">{dec(s.km)} km</td>
            </tr>
          ))}
      </tbody>
    </table>
  );
}
const groups = ['Under 75', '75 to 149', '150 or more'];
// Equal space per labelled interval keeps short distances legible.
const ticks = [0, 0.5, 1, 2, 5, 10, 20, 30];
function position(km: number) {
  const i = ticks.findIndex((t) => t > km) - 1;
  if (i < 0) return 700;
  return (i + (km - ticks[i]) / (ticks[i + 1] - ticks[i])) * 100;
}
function DotRow({ rows, active, all }: { all: School[]; rows: School[]; active: boolean }) {
  const stacks = Array(100).fill(0);
  const dots = rows.map((s) => {
    const bin = Math.min(99, Math.floor(position(s.km) / 7));
    return [bin, stacks[bin]++];
  });
  const height = Math.max(20, ...stacks);
  return (
    <svg
      viewBox={[-5, 0, 710, height * 7].join(' ')}
      role="group"
      aria-label={rows.length + ' schools, median ' + dec(median(rows)) + ' km'}
    >
      {ticks.map((n) => (
        <path key={n} d={'M' + position(n) + ' 0v' + height * 7} stroke="var(--line)" />
      ))}
      {dots.map(([x, i], j) => (
        <circle
          key={j}
          {...mark(schoolLabel(rows[j], all), j)}
          cx={x * 7 + 3.5}
          cy={(height - stacks[x] + 1) * 3.5 + i * 7}
          r="3"
          fill={active ? 'var(--r3)' : 'var(--dot)'}
        />
      ))}
      <path
        pointerEvents="none"
        d={'M' + position(median(rows)) + ' 3v' + (height * 7 - 6)}
        stroke="var(--ink)"
        strokeWidth="1.6"
      />
    </svg>
  );
}
export function SchoolDots({ data }: { data: SchoolData }) {
  const [group, pick] = useState(0);
  const sets = groups.map((_, i) => data.points.filter((p) => Math.min(2, Math.floor(p.size / 75)) === i));
  const count = (rows: School[]) => rows.filter((s) => s.km > 5).length;
  const rate = (rows: School[]) => dec((count(rows) * 100) / rows.length) + '%';
  return (
    <figure>
      <h3>Schools more than 5 km from a neighbour</h3>
      <Metrics
        current={group}
        onPick={pick}
        label="First-year Leaving Cert cohort size"
        items={sets.map((rows, i) => ({
          label: groups[i] + ' pupils',
          value: rate(rows),
          note: count(rows) + ' of ' + rows.length + ' schools',
        }))}
      />
      <div className="dot-body">
        <div>
          {sets.map((rows, i) => (
            <div key={i} className="swarm" onClick={() => pick(i)}>
              <b>{groups[i]} pupils</b>&emsp;{rows.length} schools · median {dec(median(rows))} km
              <DotRow all={data.points} rows={rows} active={i === group} />
            </div>
          ))}
          <div className="axis">
            {ticks.map((n) => (
              <span key={n}>
                {n}
                {n === 30 ? ' km' : ''}
              </span>
            ))}
          </div>
        </div>
        <div>
          <h3>{groups[group]} pupils</h3>
          <p className="hint">Schools ranked by distance to their nearest neighbour.</p>
          <div className="rankings" tabIndex={0} role="region" aria-label="Schools by distance" key={group}>
            <SchoolTable rows={sets[group]} all={data.points} />
          </div>
        </div>
      </div>
      <figcaption>
        Blue dots show the selected group. Each dot is one school. The scale expands short distances. Each
        labelled interval has equal width. The black or white line marks the median. Pupil counts cover the
        first year of the Leaving Cert only.
      </figcaption>
    </figure>
  );
}
