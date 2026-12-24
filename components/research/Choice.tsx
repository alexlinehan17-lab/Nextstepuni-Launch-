import React, { useEffect, useState } from 'react';
import series from './subjects.json';
import { ReportCover } from './ReportCover';
import { RESEARCH_ENTRIES } from './entries';
import './choice.css';

const assets = '/assets/research/the-choice-you-never-had';
const source = 'https://data.gov.ie/dataset/eda86-leaving-certificate-programme-lcp-subject-provision-and-take-up';
const schools =
  'https://assets.gov.ie/static/documents/0308298d/Data_on_Individual_Schools_post_primary_to_publish_010726.xlsx';
const esri = 'https://www.esri.ie/system/files/publications/BKMNEXT194.pdf#page=125';
const wish = 'https://www.iwish.ie/wp-content/uploads/2026/10/I-Wish-Survey-26-Final.pdf';
const sections = ['Timetable', 'Subjects', 'Courses', 'Map', 'Action'];
const fmt = (n: number) => n.toLocaleString('en-IE');
const pct = (n: number, total: number) => Math.round((n * 100) / total) + '%';
function Tabs<T extends string | number>({
  items,
  current,
  onPick,
  label,
}: {
  items: T[];
  current: T;
  onPick: (x: T) => void;
  label: string;
}) {
  return (
    <div className="ch-tabs" role="group" aria-label={label}>
      {items.map((x) => (
        <button key={x} aria-pressed={x === current} onClick={() => onPick(x)}>
          {x}
          {typeof x === 'number' ? ' km' : ''}
        </button>
      ))}
    </div>
  );
}
function Chapter({ i, title, children }: { i: number; title: string; children: React.ReactNode }) {
  return (
    <section id={sections[i].toLowerCase()}>
      <div className="ch-tag">
        0{i + 1}&emsp;{sections[i]}
      </div>
      <h2>{title}</h2>
      {children}
    </section>
  );
}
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
      <h3>How many ways can you choose four subjects?</h3>
      <Tabs
        items={['Four blocks', 'Add a Biology class']}
        current={extra ? 'Add a Biology class' : 'Four blocks'}
        onPick={(x) => set(x === 'Add a Biology class')}
        label="Example timetable"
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
          <div className="ch-grid" aria-hidden="true">
            {Array.from({ length: 70 }, (_, i) => (
              <i key={i} className={i < sets.size ? 'lit' : ''} />
            ))}
          </div>
          <b>
            {extra ? 'Four new combinations include both sciences.' : 'No combination includes both sciences.'}
          </b>
        </div>
      </div>
      <figcaption>
        Each dot represents one possible set of four. Orange shows the sets that fit. This illustration assumes one
        choice per block, no repeated subjects and enough seats.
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
      <h3>Which subjects gained ground?</h3>
      <div className="ch-split">
        <div>
          <label>
            Schools providing{' '}
            <select value={s} onChange={(e) => set(e.target.value as Subject)}>
              {names.map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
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
            role="img"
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
              stroke="currentColor"
              strokeWidth="2"
              points={list.map((v, i) => [32 + i * 20, 161 - v / 5].join(',')).join(' ')}
            />
            {list.map((v, i) => (
              <circle
                key={i}
                cx={32 + i * 20}
                cy={161 - v / 5}
                r={i === year ? 6 : 2.5}
                fill={i === year ? 'var(--accent)' : 'currentColor'}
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
            <button className="ch-bar" key={n} aria-pressed={s === n} onClick={() => set(n)}>
              <span>{n}</span>
              <i style={{ width: series[n][year] / 7.2 + '%' }} />
              <b>{series[n][year]}</b>
            </button>
          ))}
        </div>
      </div>
      <figcaption>
        Select a subject and move the year slider. Each bar starts at zero. Counts cover 12 selected subjects in
        the Department’s <a href={source}>Leaving Certificate Programme series</a>. A school can count in several
        rows.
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
      <h3>Which subject requirements could you meet?</h3>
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
            {has(i) ? '✓ ' : ''}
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
        these tests. This comparison checks subject names assuming the grades shown. It omits general entry rules,
        language requirements, points, HPAT, exemptions and other conditions, including Trinity Pharmacy’s O4/H6
        Maths and Trinity Medicine’s O4/H6 Maths without Physics. Follow each course link for the full rules for
        your entry year.
      </figcaption>
    </figure>
  );
}
type MapData = {
  pairs: Record<number, [number, number][]>;
  points: { c: string; x: number; y: number; km: number; size: number }[];
  counties: { n: string; b: number[]; d: string }[];
};
const pctExact = (n: number) => (n / 719) * 100 + '%';
function Neighbours() {
  const [data, set] = useState<MapData>();
  const [error, failed] = useState(false);
  const [radius, choose] = useState(5);
  const [county, select] = useState('Ireland');
  useEffect(() => {
    fetch(assets + '/map.json')
      .then((r) => r.json())
      .then(set)
      .catch(() => failed(true));
  }, []);
  if (!data)
    return (
      <figure>
        {error ? (
          <a href={assets + '/counties.csv'}>Map unavailable. Download the county results.</a>
        ) : (
          'Loading school locations…'
        )}
      </figure>
    );
  const counties = data.counties.filter((c) => c.n !== 'Northern Ireland');
  const focus = counties.find((c) => c.n === county);
  const pts = data.points.filter((p) => !focus || p.c === county),
    near = pts.filter((p) => p.km <= radius);
  const sum = (rows: typeof pts) => rows.reduce((n, p) => n + p.size, 0);
  const [x, y, x2, y2] = focus?.b ?? [0, 0, 1000, 1280];
  const w = x2 - x + 50,
    h = y2 - y + 50,
    unit = Math.max(w, h) / 1280;
  const outside = pts.length - near.length;
  return (
    <>
      {' '}
      <figure className="ch-map">
        <h3>How close is the next school?</h3>
        <div className="ch-split">
          <div>
            <label>
              Explore{' '}
              <select value={county} onChange={(e) => select(e.target.value)}>
                <option>Ireland</option>
                {counties.map((c) => (
                  <option key={c.n}>{c.n}</option>
                ))}
              </select>
            </label>
            <Tabs<number> items={[2, 5, 10, 15]} current={radius} onPick={choose} label="Straight-line distance" />
            <div aria-live="polite">
              <strong className="ch-stat">
                {near.length} <small>of {pts.length} schools</small>
              </strong>
              <p>
                In {county}, {pct(near.length, pts.length)} have another school within {radius} km. They enrol{' '}
                {fmt(sum(near))} of the {fmt(sum(pts))} first-year Leaving Cert pupils in this area.
              </p>
              <div className="ch-key">
                <i />
                {near.length} within {radius} km
              </div>
              <div className="ch-key">
                <i className="lit" />
                {outside} further away
              </div>
              <p className="ch-small">{fmt(sum(pts) - sum(near))} pupils attend the schools further away.</p>
            </div>
            {focus && (
              <button className="ch-reset" onClick={() => select('Ireland')}>
                Show all Ireland
              </button>
            )}
          </div>
          <svg
            viewBox={[x - 25, y - 25, w, h].join(' ')}
            role="img"
            aria-label={
              county + ', ' + outside + ' schools further than ' + radius + ' km from another school in the study'
            }
          >
            {data.counties.map((c) => (
              <path
                key={c.n}
                d={c.d}
                fill="currentColor"
                fillOpacity={focus === c ? 0.065 : 0.018}
                stroke="currentColor"
                strokeOpacity={focus && focus !== c ? 0.12 : 0.45}
                strokeWidth={unit * 1.6}
                style={{ cursor: !focus && c.n !== 'Northern Ireland' ? 'pointer' : 'default' }}
                onClick={() => {
                  if (!focus && c.n !== 'Northern Ireland') select(c.n);
                }}
              />
            ))}
            {pts.map((p, i) => (
              <circle
                key={i}
                cx={p.x}
                cy={p.y}
                r={(p.km > radius ? 8 : 5) * unit}
                fill={p.km > radius ? 'var(--accent)' : 'currentColor'}
                pointerEvents="none"
              />
            ))}
          </svg>
        </div>
        <figcaption>
          Each dot represents one school. Nearby dots can overlap. Select a county to zoom in. Distances cross
          county lines within the Republic. <a href={schools}>Department of Education and Youth, 2025/26</a> ·
          Boundaries © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>.
        </figcaption>
      </figure>
      <h3>What if every school could have just one partner?</h3>
      <p>
        Imagine three schools in a town. Each has a neighbour, but once two pair up the third is on its own. We
        tested how much this matters across the country by finding the largest possible number of separate pairs at
        each distance.
      </p>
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
              <div aria-hidden="true">
                <i style={{ width: pctExact(matched) }} />
                <i className="lit" style={{ width: pctExact(left) }} />
              </div>
              <span>
                {matched} / {left}
              </span>
            </div>
          );
        })}
        <figcaption>
          All 719 schools. The pale remainder of each bar represents schools with no neighbour in range. Counts are
          schools, two per pair.{' '}
          <a href={assets + '/pairs.csv'} download>
            Download the modelled pairs
          </a>
          .
        </figcaption>
      </figure>
      <p>
        At 5 km, up to 248 pairs could form. That covers 496 schools, leaving 38 with a neighbour but no partner,
        alongside the 185 with nobody in range. For those 38, a third seat at the planning table could matter more
        than a longer bus route. A cluster of three can do something a pair cannot.
      </p>
    </>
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
        <div className="ch-dumb" key={name}>
          <b>{name}</b>
          <div aria-hidden="true">
            <i style={{ left: Math.min(a, b) + '%', width: Math.abs(b - a) + '%' }} />
            <em style={{ left: b + '%' }} />
            <em className="lit" style={{ left: a + '%' }} />
          </div>
          <span>
            {a}% / {b}%
          </span>
        </div>
      ))}
      <figcaption>
        Percentage of girls reporting each subject, by school setting. The scale runs from 0 to 100%. Respondents
        can attend the same school. <a href={wish}>I Wish 2026 survey, pp. 10–11</a>.
      </figcaption>
    </figure>
  );
}
export default function Choice() {
  useEffect(() => {
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }, []);
  return (
    <article className="ch">
      <header>
        <div>
          <div className="ch-tag">
            <a href="/research">Research</a>&emsp;/&emsp;December 2026
          </div>
          <h1>
            The Choice
            <br />
            You Never Had<span>.</span>
          </h1>
          <p>
            A school can offer every subject you want and still leave you one short. Who gets to choose what fits?
          </p>
          <a className="ch-jump" href="#timetable">
            Explore the findings ↓
          </a>
        </div>
        <a href="#map" className="ch-cover">
          <ReportCover cover={RESEARCH_ENTRIES.find((x) => x.href.endsWith('the-choice-you-never-had'))!.cover} />
          <span>
            Orange marks 185 schools more than 5 km from the next school in our study. <u>Explore the map</u>
          </span>
        </a>
      </header>
      <nav aria-label="Report chapters">
        {sections.map((s, i) => (
          <a key={s} href={'#' + s.toLowerCase()}>
            <small>0{i + 1}</small>
            {s}
          </a>
        ))}
      </nav>
      <div className="ch-intro">
        <p>
          A boy in an Irish secondary school wanted to be an engineer. He picked Physics. He wanted Technical
          Graphics too. His school taught both.
        </p>
        <p>It taught them at the same time.</p>
      </div>
      <p>
        He told researchers from the <a href={esri}>Economic and Social Research Institute</a> how the decision was
        made for him. On a list of subjects his school would have looked like a good fit. In a count of who took
        Technical Graphics, he would disappear.
      </p>
      <p>
        That missing preference matters. If next year’s timetable is based on this year’s enrolment, a clash can
        start to look like a lack of interest.
      </p>
      <p>
        We examined 16 years of Irish subject data, compared seven degree courses and measured the distance between
        schools across the Republic. Our conclusion is that schools should ask students twice. First, what would
        you choose if everything fitted? Then, once the timetable is ready, what can you actually take?
      </p>
      <Chapter i={0} title="Eight subjects. How much choice?">
        <p>
          Imagine a school asking fifth years to pick four options from eight. With a free choice there are 70 ways
          to fill in the form. Now put those eight classes into four pairs. Each pair runs at the same time.
          Suddenly just 16 combinations work.
        </p>
        <Timetable />
        <p>
          Run Biology a second time and four more combinations become possible. Every one of them pairs Biology
          with Chemistry. The school still lists eight subjects. For someone hoping to study Pharmacy in Cork, the
          second class could change their plans.
        </p>
        <p>
          There is a cost. A second Biology class needs another teaching period for every lesson, lab space and
          someone to teach it. Before spending that money a principal needs to know whether four students want the
          new combinations or forty.
        </p>
        <p>
          In the ESRI’s <a href={esri}>2011 case studies</a>, some schools collected preferences before building
          their timetable. Others gave students fixed groups. In the first group most students got what they
          wanted. The study also found that students who skipped Transition Year relied more heavily on guidance
          counsellors. A subject meeting held only in TY will miss precisely those students.
        </p>
      </Chapter>
      <Chapter i={1} title="The menu can change. It already has.">
        <p>
          In 2005/06, almost three times as many schools provided German as Spanish. Fifteen years later the gap
          had narrowed from 298 schools to 77. Spanish gained 152 schools while German lost 69. The national
          figures cannot tell us whether any individual school swapped one for the other.
        </p>
        <Trends />
        <p>
          Music gained 145 schools, nearly matching Spanish. Physics gained two. That last number hides a dip and a
          recovery. From 554 schools in 2005/06, Physics fell to 535 five years later and reached 556 in 2020/21.
        </p>
        <p>
          By then, 705 schools provided Biology and 610 provided Chemistry. Even if every Chemistry school also
          provided Biology, at least <strong>95 schools provided Biology without Chemistry</strong>. That is a
          lower bound. We cannot identify the schools from this table, or count the pupils who wanted both.
        </p>
        <h3>Which subjects are missing?</h3>
        <p>
          A more recent snapshot comes from girls themselves. In the 2026 I Wish survey, girls in both settings
          reported almost universal access to Biology. Ask about Construction Studies and the gap was 75 percentage
          points.
        </p>
        <Survey />
        <p>
          These are girls’ accounts of what was available. A national school census would answer a different
          question. Yet the older administrative data also show how unevenly practical subjects were distributed.
          Of 492 schools providing Construction Studies in 2020/21, just five were girls’ schools. Of the 610
          providing Chemistry, 132 were girls’ schools.
        </p>
        <p>
          Asking whether a school offers science or technology can hide the difference between learning to titrate
          a solution and learning to build a roof. Students have good reason to care which one they get.
        </p>
      </Chapter>
      <Chapter i={2} title="Same ambition. Different entry rules.">
        <p>
          Take a student with strong grades in Biology and Physics. That pair can satisfy the science requirement
          for Medicine at Trinity. At UCC the student needs Chemistry. No number of extra points in another subject
          will fill that particular gap on the standard Leaving Cert route.
        </p>
        <Courses />
        <p>
          Now take Engineering. The school subject of the same name can be a valuable way to discover a talent.
          Trinity’s Engineering degree asks for Higher Level Maths. A student whose school has no Engineering
          workshop could easily rule themselves out for the wrong reason.
        </p>
        <p>
          Our seven examples deliberately include three Cork courses with the same science rule. That makes the
          effect of Chemistry particularly visible. The count says nothing about the share of all CAO courses open
          to a student.
        </p>
        <p>
          <strong>Before you hand in the form,</strong> look up two courses you might enjoy at two different
          colleges. Write down the exact subjects and grades each requires. Ask your school which combinations ran
          last year, what happens if a class fills up and when you can change your mind.
        </p>
      </Chapter>
      <Chapter i={3} title="Could the school down the road help?">
        <p>
          Suppose two principals agree to hold the same slot open on Wednesday afternoon. One school has a Physics
          teacher and six spare seats. The other has six pupils who want Physics. How often is there even a second
          school close enough to ask?
        </p>
        <p>
          We started with 721 Department-aided post-primary schools in 2025/26. Of these, 719 recorded pupils in
          the first year of the Leaving Cert. We measured the straight-line distance from each to its closest
          neighbour in that group.
        </p>
        <Neighbours />
        <p>
          At 5 km, every one of Dublin’s 182 schools has a neighbour. None of Leitrim’s seven does. Move the
          threshold to 10 km and just one in Leitrim does. Its neighbour is across the county line.
        </p>
        <p>
          Most of those neighbours are close even by the tighter measure. Of the 534 schools within 5 km of
          another, 488 are within 2 km. Extending the radius from 2 to 5 km brings in 46 more schools. Going from 5
          to 10 km brings in another 59.
        </p>
        <p>
          The 185 schools beyond 5 km enrol 17,251 first-year Leaving Cert pupils. A bus journey could be much
          longer. A nearby building may have no spare seats, no specialist teacher or exactly the same gap in its
          timetable. This map can start a conversation between principals. It cannot promise anyone a class.
        </p>
      </Chapter>
      <Chapter i={4} title="Give every student a second answer.">
        <p>
          When a subject won’t run, the student is often the person left to find an alternative. We think the
          school should come back with a second answer before asking that student to settle for another subject.
        </p>
        <h3>Start with the timetable</h3>
        <p>
          Ask every third year and TY student to rank their preferred subjects before publishing blocks. Include an
          option to request a subject the school doesn’t currently teach. Keep a record of the first list. When a
          clash affects a course requirement, offer a guidance appointment before the deadline.
        </p>
        <h3>Pool the requests</h3>
        <p>
          Where schools are close, try a shared double period with funded transport. There is a model just across
          the border. Northern Ireland’s{' '}
          <a href="https://www.education-ni.gov.uk/articles/entitlement-framework">Entitlement Framework</a> helps
          pay for courses delivered jointly by schools, further education colleges and other providers. A shared
          timetable needs a budget for the journey as well as the lesson.
        </p>
        <h3>Bring the teacher to the class</h3>
        <p>
          Ireland already has a starting point for more isolated schools. The Department’s{' '}
          <a href="https://assets.gov.ie/static/documents/17be75a1-00092025-.pdf#page=5">Gaeltacht e-Hub</a>{' '}
          included Physics and Chemistry in its 2025/26 plans. A wider trial should fund a local supervisor,
          protect a lesson slot and book practical sessions in a lab before enrolment opens.
        </p>
        <figure>
          <h3>Can an extra class change what students do next?</h3>
          <p>
            In Maine and Vermont, researchers randomly assigned 68 schools to offer online Algebra I or continue as
            usual. They followed pupils ready for algebra to see who went on to an advanced maths sequence by tenth
            grade.
          </p>
          {['Online class offered', 'Usual provision'].map((l, i) => (
            <div className="ch-trial" key={l}>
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
          The American trial concerned younger students and a subject without laboratory work. Its 25-point
          difference gives us a reason to test shared teaching here. It cannot tell us the size of any Irish
          benefit.
        </p>
        <h3>How we would judge an Irish trial</h3>
        <p>
          Start with willing groups of schools, including groups where travel is impractical. Where funding is
          limited, draw lots for which groups start first. Collect preferences in both groups before the draw.
          Compare the share who get their full first choice, then check who is still taking those subjects after
          Christmas and who sits the exam.
        </p>
        <p>
          Publish the cost per additional student who gets their preferred combination. Include transport,
          supervision and lab time. Check separately for pupils in DEIS schools, for girls and boys, and for
          students who went straight into fifth year. Record any classes lost to make room.
        </p>
        <p>
          Above all, keep the first form. It is the only one on which the boy who wanted to be an engineer gets to
          pick both subjects.
        </p>
      </Chapter>
      <details id="method">
        <summary>Methods, sources and downloads</summary>
        <h3>Provision and preference</h3>
        <p>
          NextStepUni analysis of <a href={source}>Department of Education EDA86, hosted by the CSO</a>, all aided
          second-level institutions, 2005/06–2020/21. We use the schools providing each subject, not exam entries.
          The series ends in 2021. It cannot describe a school’s current offer or show unmet demand. Blank cells
          remain blank in the extract. The minimum gap is 705 minus the largest possible overlap of 610.
        </p>
        <p>
          <a href={assets + '/subjects.csv'} download>
            Download the 192 subject and year records (CSV)
          </a>
        </p>
        <p>
          Student experiences come from Smyth and Calvert, <a href={esri}>Choices and Challenges</a>, chapter 4,
          pp. 103–104 and conclusions. The opening retells one student’s account. The timetable is our own example.
          There are 8 × 7 × 6 × 5 ÷ 24 unordered sets. Four independent pairs give 2 × 2 × 2 × 2. A second Biology
          class creates four extra sets after excluding duplicates.
        </p>
        <p>
          The <a href={wish}>I Wish survey</a> is a separate snapshot of respondents’ perceptions. We do not use it
          to estimate change since 2021. The seven standard undergraduate examples link directly to university
          requirements as consulted in December 2026. Other entry routes can differ.
        </p>
        <h3>Geography</h3>
        <p>
          We joined School Lists to Programme &amp; Year in the <a href={schools}>2025/26 Department workbook</a>{' '}
          by roll number, kept schools reporting LC 1 above zero and used the listed coordinates. Each school
          counts once, including separate roll numbers sharing a site. We used the haversine formula with Earth
          radius 6,371 km and included distances equal to each threshold. Pupil totals sum LC 1 at the schools in
          each group. They do not measure pupils’ home locations, demand or access to any specific subject.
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
          to maximise the number of separate pairs, then minimise total distance rounded per link to the nearest
          metre. Results are hypothetical upper limits. Ties can change which schools pair up. Indices in the pairs
          file refer to the zero-based points array in the <a href={assets + '/map.json'}>map data</a>.
        </p>
        <p>
          County outlines © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, ODbL.
          The map uses the same boundaries as{' '}
          <a href="/research/around-the-corner">Around the corner, out of reach</a>.
        </p>
      </details>
      <a href="/research" className="ch-jump">
        ← All research
      </a>
    </article>
  );
}
