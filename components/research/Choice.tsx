import React, { useEffect, useState } from 'react';
import series from './subjects.json';
import { ReportTips, mark, Crew, ReportOpening, Finding, Metrics } from './ReportKit';
import { SchoolDots, CountyMap, type SchoolData } from './SchoolFigures';
import './choice.css';

const assets = '/assets/research/the-choice-you-never-had';
const source =
  'https://data.gov.ie/dataset/eda86-leaving-certificate-programme-lcp-subject-provision-and-take-up';
const schools =
  'https://assets.gov.ie/static/documents/0308298d/Data_on_Individual_Schools_post_primary_to_publish_010726.xlsx';
const esri = 'https://www.esri.ie/system/files/publications/BKMNEXT194.pdf#page=125';
const wish = 'https://www.iwish.ie/wp-content/uploads/2026/10/I-Wish-Survey-26-Final.pdf';
const sections = ['Timetable', 'Subjects', 'Courses', 'Map', 'Schools', 'Action'];
const blocks = [
  ['Chemistry', 'Biology'],
  ['French', 'Music'],
  ['History', 'Physics'],
  ['Art', 'Business'],
];
function choices(groups: string[][]): string[][] {
  return groups.reduce<string[][]>((rows, g) => rows.flatMap((row) => g.map((x) => [...row, x])), [[]]);
}
const keyOf = (row: string[]) => [...row].sort().join('|');
function combinations(items: string[], n: number): string[][] {
  if (!n) return [[]];
  return items.flatMap((item, i) => combinations(items.slice(i + 1), n - 1).map((rest) => [item, ...rest]));
}
const allChoices = combinations(blocks.flat(), 4).map(keyOf);
function Timetable() {
  const [extra, set] = useState(false);
  const groups = blocks.map((b, i) => (extra && i === 1 ? [...b, 'Biology'] : b));
  const sets = new Set(
    choices(groups)
      .filter((row) => new Set(row).size === 4)
      .map(keyOf),
  );
  return (
    <figure>
      <h3>Choose one subject from each block</h3>
      <Metrics
        label="Example timetable"
        current={Number(extra)}
        onPick={(i) => set(i === 1)}
        items={[
          {
            label: 'Four blocks',
            value: '16 of 70',
            note: 'Each subject runs once',
          },
          {
            label: 'Add a Biology class',
            value: '20 of 70',
            note: 'Biology also runs in block B',
          },
        ]}
      />
      <div className="ch-split">
        <div>
          {groups.map((g, i) => (
            <div className="ch-block" key={i}>
              <small>{'ABCD'[i]}</small>
              {g.map((x) => (
                <span key={x} className={x === 'Chemistry' || x === 'Biology' ? 'chosen' : ''}>
                  {x}
                </span>
              ))}
            </div>
          ))}
        </div>
        <div aria-live="polite">
          <strong className="ch-stat">
            {sets.size} <small>of 70</small>
          </strong>
          <div className="ch-grid" role="group" aria-label="Subject combinations. Use arrow keys to explore.">
            {[...sets, ...allChoices.filter((k) => !sets.has(k))].map((k, i) => (
              <i
                key={k}
                {...mark(
                  (sets.has(k) ? 'Fits the timetable' : 'Timetable clash') + '\n' + k.split('|').join(', '),
                  i,
                )}
                className={sets.has(k) ? 'lit' : ''}
              />
            ))}
          </div>
          <b>
            {extra
              ? 'Four combinations now include Chemistry and Biology.'
              : 'Chemistry and Biology clash in block A.'}
          </b>
        </div>
      </div>
      <figcaption>
        Each dot represents one possible set of four. Blue shows the sets that fit. This illustration assumes
        one choice per block, no repeated subjects and enough seats.
      </figcaption>
    </figure>
  );
}
type Subject = keyof typeof series;
const names = Object.keys(series) as Subject[];
function Trends() {
  const [s, set] = useState<Subject>('Spanish');
  const [year, pick] = useState(15);
  const list = series[s],
    value = list[year];
  const sorted = [...names].sort((a, b) => series[b][year] - series[a][year]);
  return (
    <figure>
      <h3>Schools providing each subject</h3>
      <div className="ch-split">
        <div>
          <label className="subject-select">
            Schools providing
            <span className="report-select">
              <select value={s} onChange={(e) => set(e.target.value as Subject)}>
                {names.map((n) => (
                  <option key={n}>{n}</option>
                ))}
              </select>
            </span>
          </label>
          <div aria-live="polite">
            <strong className="ch-stat">
              {value} <small>schools</small>
            </strong>{' '}
            <b>
              {value - list[0] > 0 ? '+' : ''}
              {value - list[0]} since 2005/06
            </b>
          </div>
          <svg
            viewBox="0 0 340 187"
            role="group"
            aria-label={s + ' annual school counts from 2005/06 to 2020/21, ' + list.join(', ')}
          >
            {[0, 200, 400, 600].map((n) => (
              <g key={n}>
                <text x="0" y={165 - n / 5} fill="currentColor" fontSize="12">
                  {n}
                </text>
                <path d={'M32 ' + (161 - n / 5) + 'H332'} stroke="var(--stroke)" />
              </g>
            ))}
            <polyline
              fill="none"
              stroke="var(--r3)"
              strokeWidth="2"
              points={list.map((v, i) => [32 + i * 20, 161 - v / 5].join(',')).join(' ')}
            />
            {list.map((v, i) => (
              <circle
                key={i}
                {...mark(
                  s + ' · ' + (2005 + i) + '/' + String(2006 + i).slice(-2) + '\n' + v + ' schools',
                  i,
                )}
                onClick={() => pick(i)}
                cx={32 + i * 20}
                cy={161 - v / 5}
                r={i === year ? 6 : 2.5}
                fill={i === year ? 'var(--r5)' : 'var(--r3)'}
              />
            ))}
            <text x="32" y="183" fill="currentColor" fontSize="12">
              2005/06
            </text>
            <text x="332" y="183" textAnchor="end" fill="currentColor" fontSize="12">
              2020/21
            </text>
          </svg>
          <label>
            School year&emsp;
            <b>
              {2005 + year}/{String(2006 + year).slice(-2)}
            </b>
            <input
              type="range"
              min="0"
              max="15"
              value={year}
              aria-valuetext={String(2006 + year) + ' ending'}
              onChange={(e) => pick(+e.target.value)}
            />
          </label>
        </div>
        <div>
          {sorted.map((n) => (
            <button
              data-detail={
                n +
                ' · ' +
                (2005 + year) +
                '/' +
                String(2006 + year).slice(-2) +
                ' · ' +
                series[n][year] +
                ' schools'
              }
              className="ch-bar"
              key={n}
              aria-pressed={s === n}
              onClick={() => set(n)}
            >
              <span>{n}</span>
              <i style={{ width: series[n][year] / 7.2 + '%' }} />
              <b>{series[n][year]}</b>
            </button>
          ))}
        </div>
      </div>
      <figcaption>
        Select a subject and move the year slider. Each bar starts at zero. Counts cover 12 selected subjects
        in the Department’s <a href={source}>Leaving Certificate Programme series</a>. A school can count in
        several rows.
      </figcaption>
    </figure>
  );
}
const subjects = [
  'Chemistry',
  'Biology',
  'Physics',
  'Agricultural Science',
  'Physics/Chemistry',
  'Higher Maths',
  'Applied Maths',
  'Geography',
  'Computer Science',
  'Geology',
];
const tcd = 'https://www.tcd.ie/courses/undergraduate/courses/';
function Courses() {
  const [picked, set] = useState([1, 2]);
  const has = (n: number) => picked.includes(n);
  const ucc = has(0) && (has(1) || has(2));
  const med = [0, 1, 2, 3, 4].filter((i) => has(i) && !(i === 4 && (has(0) || has(2)))).length >= 2;
  const pharm = (has(0) || has(4)) && [1, 3, 5, 6, 7, 8, 9, ...(has(0) ? [2] : [])].some(has);
  const rows: [string, string, string, boolean][] = [
    ...['Medicine', 'Dentistry', 'Pharmacy'].map((n, i): [string, string, string, boolean] => [
      'UCC · ' + n,
      'https://www.ucc.ie/en/ck70' + (i + 1) + '/',
      'H4 in Chemistry and H4 in Biology or Physics',
      ucc,
    ]),
    [
      'Trinity · Medicine',
      tcd + 'medicine/',
      'H3 and H4 across two of Biology, Chemistry, Physics, Agricultural Science or Physics/Chemistry¹',
      med,
    ],
    [
      'Trinity · Pharmacy',
      tcd + 'pharmacy/',
      'H4 in Chemistry or Physics/Chemistry¹ and H4 in one of Biology, Physics, Maths, Applied Maths, Geography, Geology, Computer Science or Agricultural Science',
      pharm,
    ],
    ['Trinity · Engineering', tcd + 'engineering/', 'H4 in Maths', has(5)],
    ['Trinity · Computer Science', tcd + 'computer-science/', 'H4 in Maths', has(5)],
  ];
  return (
    <figure>
      <h3>Check seven courses at UCC and Trinity</h3>
      <p>
        Choose the subjects you could take together at Higher Level. Start with Biology and Physics, then add
        Chemistry.
      </p>
      <div className="ch-tabs">
        {subjects.map((s, i) => (
          <button
            key={s}
            aria-pressed={has(i)}
            onClick={() => set(has(i) ? picked.filter((j) => j !== i) : [...picked, i])}
          >
            {s}
          </button>
        ))}
      </div>
      <div aria-live="polite">
        <strong className="ch-stat">
          {rows.filter((r) => r[3]).length} <small>of 7 subject tests met</small>
        </strong>
        {rows.map(([n, url, rule, ok]) => (
          <div key={n} className="ch-course">
            <a href={url}>{n} ↗</a>
            <span>{rule}</span>
            <b>{ok ? '✓ Match' : 'Missing subject'}</b>
          </div>
        ))}
      </div>
      <figcaption>
        ¹ Physics/Chemistry is one combined subject. Trinity excludes pairing it with Physics or Chemistry for
        these tests. This comparison checks subject names assuming the grades shown. It omits general entry
        rules, language requirements, points, HPAT, exemptions and other conditions, including Trinity
        Pharmacy’s O4/H6 Maths and Trinity Medicine’s O4/H6 Maths without Physics. Follow each course link for
        the full rules for your entry year.
      </figcaption>
    </figure>
  );
}
function Survey() {
  return (
    <figure>
      <h3>What girls said their schools offered</h3>
      <div className="ch-key">
        <i className="lit" />
        Girls’ schools&emsp;
        <i />
        Mixed schools
      </div>
      {(
        [
          ['Biology', 98, 98],
          ['Physics', 93, 89],
          ['Computer Science', 27, 60],
          ['Engineering', 8, 70],
          ['Construction Studies', 6, 81],
        ] as const
      ).map(([name, a, b]) => (
        <div
          className="ch-dumb"
          key={name}
          {...mark(
            name + ' · Girls reporting provision\nGirls’ schools ' + a + '% · Mixed schools ' + b + '%',
          )}
        >
          <b>{name}</b>
          <div aria-hidden="true">
            <i
              style={{
                left: Math.min(a, b) + '%',
                width: Math.abs(b - a) + '%',
              }}
            />
            <em style={{ left: b + '%' }} />
            <em className="lit" style={{ left: a + '%' }} />
          </div>
          <span>
            {a}% / {b}%
          </span>
        </div>
      ))}
      <figcaption>
        Percentage of girls reporting each subject, by school setting. The scale runs from 0 to 100%.
        Respondents can attend the same school. <a href={wish}>I Wish 2026 survey, pp. 10–11</a>.
      </figcaption>
    </figure>
  );
}

export default function Choice() {
  const [data, set] = useState<SchoolData>();
  const [error, fail] = useState(false);
  useEffect(() => {
    fetch(assets + '/map.json')
      .then((r) => r.json())
      .then(set)
      .catch(() => fail(true));
  }, []);
  useEffect(() => {
    const target = document.getElementById(location.hash.slice(1));
    if (target instanceof HTMLDetailsElement) target.open = true;
    target?.scrollIntoView();
  }, [data]);
  const waiting = error ? (
    <a href={assets + '/counties.csv'}>Map unavailable. Download county data.</a>
  ) : (
    'Loading school data…'
  );
  return (
    <article className="report-kit ch">
      <ReportTips />
      <ReportOpening
        topic="Leaving Cert subjects  ·  December 2026"
        title={
          <>
            The Choice
            <br />
            You Never Had
          </>
        }
        deck="Eight subjects. Four choices. A single timetable can turn 70 possible combinations into 16."
        art={assets + '/timetable.png'}
        chapters={sections}
      />
      <Finding
        index={0}
        name={sections[0]}
        title="What fits on the timetable?"
        answer="A student who wanted to be an engineer told Irish researchers he had to choose between Physics and Technical Graphics. His school taught both at the same time."
        notes={
          <>
            <p>
              The boy chose Physics. A record of who took Technical Graphics would miss him entirely. That is
              why we think schools should collect students’ preferences before putting classes into blocks.
            </p>
            <p>
              In <a href={esri}>Smyth and Calvert’s Irish case studies</a>, most students got their preferred
              subjects where schools built blocks around demand. The researchers also found that students who
              skipped TY relied more on guidance counsellors. A meeting held only in TY misses those students.
            </p>
            <p>
              Our timetable is illustrative. A second Biology class would need a teacher, lab time and enough
              demand to justify it.
            </p>
          </>
        }
      >
        <Timetable />
      </Finding>
      <Finding
        index={1}
        name={sections[1]}
        title="Which subjects gained ground?"
        answer="In 2005/06, 298 more schools taught German than Spanish. By 2020/21 the gap was 77. Spanish gained 152 schools while German lost 69."
        notes={
          <>
            <p>
              Music gained 145 schools. Physics gained two. These totals cannot tell us whether any school
              swapped one subject for another. <a href={source}>The Department series</a> ends in 2020/21.
            </p>
            <p>
              In that year, 705 schools provided Biology and 610 provided Chemistry. Even if every Chemistry
              school taught Biology, at least 95 Biology schools went without Chemistry.
            </p>
            <p>
              The 2026 survey above asks girls what their school offers. Several respondents can attend one
              school, so it cannot measure national change since 2021.
            </p>
          </>
        }
      >
        <Trends />
        <div className="finding-head subhead">
          <h2>Whose school offers it?</h2>
          <p className="report-lede">
            Girls in both settings reported similar access to Biology. For Construction Studies, the gap was
            75 percentage points.
          </p>
        </div>
        <Survey />
      </Finding>
      <Finding
        index={2}
        name={sections[2]}
        title="Same ambition. Different rules."
        answer="Biology and Physics can meet Trinity’s science requirement for Medicine. UCC requires Chemistry. Extra points in another subject can’t make up the difference."
        notes={
          <>
            <p>
              The seven examples include three Cork courses with the same science rule. They illustrate how a
              subject choice affects specific pathways. The count cannot tell you what proportion of all CAO
              courses you could enter.
            </p>
            <p>
              Engineering illustrates the opposite risk. The subject can help you discover a talent, but
              Trinity’s Engineering degree asks for Higher Level Maths. You can apply without a school
              workshop.
            </p>
          </>
        }
      >
        <Courses />
      </Finding>
      <Finding
        index={3}
        name={sections[3]}
        title="Could schools share a class?"
        answer="Every one of Dublin’s 182 schools in our study has another within 5 km. None of Leitrim’s seven does. Change the distance to see where a shared class might be possible."
        notes={
          <>
            <p>
              We used the <a href={schools}>Department’s 2025/26 school list</a>. Of 721 aided schools, 719
              had first-year Leaving Cert pupils. Distances cross county boundaries within the Republic.
              Shared sites count separately. Dots can overlap.
            </p>
            <p>
              Of 534 schools within 5 km of a neighbour, 488 are within 2 km. The 185 schools further than 5
              km away enrolled 17,251 first-year Leaving Cert pupils.
            </p>
            <p>
              County outlines ©{' '}
              <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>.{' '}
              <a href={assets + '/counties.csv'} download>
                Download the county results
              </a>
              .
            </p>
          </>
        }
      >
        {data ? <CountyMap data={data} /> : waiting}
        <p className="caveat">
          Straight-line distances between schools, 2025/26. A nearby school may have no spare seats or the
          same gap in its timetable. Pupil counts cover first-year Leaving Cert students.
        </p>
      </Finding>
      <Finding
        index={4}
        name={sections[4]}
        title="Who is furthest away?"
        answer="Among schools with fewer than 75 first-year Leaving Cert pupils, 31% are more than 5 km from a neighbour. For those with 150 or more, it’s 17%."
        notes={
          <>
            <p>
              We grouped schools by the number of pupils starting the Leaving Cert. The thresholds are ours.
              Small cohorts and long distances may both reflect where schools are located. We cannot infer
              what subjects they teach.
            </p>
            <p>
              School numbers correspond to the order in our map data, starting at one. The{' '}
              <a href={assets + '/pairs.csv'} download>
                modelled pairs file
              </a>{' '}
              uses indices starting at zero. Each pair uses two schools. No school appears twice at a given
              distance.
            </p>
          </>
        }
      >
        {data ? <SchoolDots data={data} /> : waiting}
        <div className="finding-head subhead">
          <h2>Who gets left out?</h2>
          <p className="report-lede">
            At 5 km, 534 schools have a neighbour. If each takes just one partner, at most 248 pairs can form.
            That leaves 38 schools with a neighbour but no partner.
          </p>
        </div>
        {data && <Pairs data={data} />}
      </Finding>
      <Finding
        index={5}
        name={sections[5]}
        title="Ask students twice."
        answer="First ask what they want to study. Then ask what fits. Keep both answers. Otherwise, a timetable clash can look like a lack of interest."
        notes={
          <>
            <p>
              <a href="https://www.education-ni.gov.uk/articles/entitlement-framework">
                Northern Ireland’s Entitlement Framework
              </a>{' '}
              helps pay for joint courses. Ireland’s{' '}
              <a href="https://assets.gov.ie/static/documents/17be75a1-00092025-.pdf#page=5">
                Gaeltacht e-Hub
              </a>{' '}
              included Physics and Chemistry in its 2025/26 plans.
            </p>
            <p>
              The US trial below involved younger pupils and a subject without laboratory work. It gives us a
              reason to run an Irish trial. It cannot tell us the size of any benefit here.
            </p>
            <figure>
              <h3>Can an extra class change what students do next?</h3>
              <p>
                In Maine and Vermont, researchers randomly assigned 68 schools to offer online Algebra I or
                continue as usual. They followed pupils ready for algebra to see who went on to an advanced
                maths sequence by tenth grade.
              </p>
              {['Online class offered', 'Usual provision'].map((l, i) => (
                <div
                  className="ch-trial"
                  key={l}
                  {...mark(l + ' · ' + (i ? 26 : 51) + '% continued to advanced maths')}
                >
                  <b>{l}</b>
                  <div className="ch-grid" aria-hidden="true">
                    {Array.from({ length: 100 }, (_, j) => (
                      <i key={j} className={j < (i ? 26 : 51) ? 'lit' : ''} />
                    ))}
                  </div>
                  <strong>{i ? 26 : 51}%</strong>
                </div>
              ))}
              <figcaption>
                Each dot represents one percentage point of eligible students.{' '}
                <a href="https://www.air.org/project/access-algebra-i-effects-online-mathematics-grade-8-students">
                  Study design
                </a>{' '}
                and{' '}
                <a href="https://ies.ed.gov/ncee/WWC/Docs/QuickReview/algebra_032712.pdf">
                  What Works Clearinghouse review
                </a>
                .
              </figcaption>
            </figure>
            <p>
              Where funding is limited, draw lots among willing groups for who starts first. Compare how many
              students get all their choices, stay after Christmas and sit the exam. Count supervision, lab
              and travel costs and any classes lost to make room.
            </p>
          </>
        }
      >
        <div className="closing">
          <div>
            <h3>For students</h3>
            <p>
              Check two courses at two colleges. Write down the subjects and grades you need, then ask which
              combinations ran last year.
            </p>
            <h3>For schools</h3>
            <p>
              Collect preferences in third year and TY. When a clash blocks a route to college, offer a
              guidance appointment before choices close.
            </p>
            <h3>For the Department</h3>
            <p>
              Fund a shared double period and transport between nearby schools. Where travel is impractical,
              trial live teaching with local supervision and booked lab sessions.
            </p>
          </div>
          <Crew src={assets + '/pencil.png'} />
        </div>
      </Finding>
      <details id="method">
        <summary>Methods, sources and downloads</summary>
        <h3>Provision and preference</h3>
        <p>
          NextStepUni analysis of <a href={source}>Department of Education EDA86, hosted by the CSO</a>, all
          aided second-level institutions, 2005/06–2020/21. We use the schools providing each subject, not
          exam entries. The series ends in 2021. It cannot describe a school’s current offer or show unmet
          demand. Blank cells remain blank in the extract. The minimum gap is 705 minus the largest possible
          overlap of 610.
        </p>
        <p>
          <a href={assets + '/subjects.csv'} download>
            Download the 192 subject and year records (CSV)
          </a>
        </p>
        <p>
          Student experiences come from Smyth and Calvert, <a href={esri}>Choices and Challenges</a>, chapter
          4, pp. 103–104 and conclusions. The first section retells one student’s account. The timetable is
          our own example. There are 8 × 7 × 6 × 5 ÷ 24 unordered sets. Four independent pairs give 2 × 2 × 2
          × 2. A second Biology class creates four extra sets after excluding duplicates.
        </p>
        <p>
          The <a href={wish}>I Wish survey</a> is a separate snapshot of respondents’ perceptions. We do not
          use it to estimate change since 2021. The seven standard undergraduate examples link directly to
          university requirements as consulted in December 2026. Other entry routes can differ.
        </p>
        <h3>Geography</h3>
        <p>
          We joined School Lists to Programme &amp; Year in the{' '}
          <a href={schools}>2025/26 Department workbook</a> by roll number, kept schools reporting LC 1 above
          zero and used the listed coordinates. Each school counts once, including separate roll numbers
          sharing a site. We used the haversine formula with Earth radius 6,371 km and included distances
          equal to each threshold. Pupil totals sum LC 1 at the schools in each group. They do not measure
          pupils’ home locations, demand or access to any specific subject.
        </p>
        <p>
          <a href={assets + '/counties.csv'} download>
            Download all 26 counties at four distances (CSV)
          </a>
        </p>
        <p>
          For each radius we connected every pair of schools within range. We used{' '}
          <a href="https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.matching.max_weight_matching.html">
            maximum cardinality matching
          </a>{' '}
          to maximise the number of separate pairs, then minimise total distance rounded per link to the
          nearest metre. Results are hypothetical upper limits. Ties can change which schools pair up. Indices
          in the pairs file refer to the zero-based points array in the{' '}
          <a href={assets + '/map.json'}>map data</a>.
        </p>
        <p>
          County outlines © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>,
          ODbL. The map uses the same boundaries as{' '}
          <a href="/research/around-the-corner">Around the corner, out of reach</a>.
        </p>
      </details>

      <a className="back" href="/research">
        ← All research
      </a>
    </article>
  );
}
function Pairs({ data }: { data: SchoolData }) {
  const pctExact = (n: number) => (n / data.points.length) * 100 + '%';
  return (
    <figure>
      <h3>How many schools could pair up?</h3>
      <div className="ch-key">
        <i />
        Paired <i className="lit" />
        Nearby but unpaired
      </div>
      {[2, 5, 10, 15].map((r) => {
        const matched = data.pairs[r].length * 2;
        const left = data.points.filter((p) => p.km <= r).length - matched;
        return (
          <div key={r} className="ch-pair">
            <b>{r} km</b>
            <div>
              <i
                {...mark(
                  r +
                    ' km · ' +
                    matched +
                    ' paired schools\n' +
                    matched / 2 +
                    ' pairs can share a class in this model.',
                )}
                style={{ width: pctExact(matched) }}
              />
              <i
                {...mark(
                  r +
                    ' km · ' +
                    left +
                    ' nearby but unpaired\nA neighbour is in range but already paired with another school.',
                )}
                className="lit"
                style={{ width: pctExact(left) }}
              />
              <i
                {...mark(
                  r +
                    ' km · ' +
                    (data.points.length - matched - left) +
                    ' schools out of range\nNo other school is within this straight-line distance.',
                )}
                style={{ flex: 1 }}
              />
            </div>
            <span>
              {matched} / {left}
            </span>
          </div>
        );
      })}
      <figcaption>
        All 719 schools. The grey remainder of each bar represents schools with no neighbour in range. Counts
        are schools, two per pair.{' '}
        <a href={assets + '/pairs.csv'} download>
          Download the modelled pairs
        </a>
        .
      </figcaption>
    </figure>
  );
}
