import React, { useState } from 'react';
import { ReportTips, ReportOpening, Finding, Metrics, Crew, mark } from './ReportKit';
import { drawStardust } from './stardust.js';
import data from './dropout-data.json';
import src from './dropout-sources.json';
import './dropout.css';
const fmt = (n) => n.toLocaleString('en-IE'),
  pct = (v, n) => ((v * 100) / n).toFixed(1) + '%',
  blue = (i) => 'var(--r' + i + ')',
  years = Object.keys(data.years),
  cohort = (y) => y - 1 + '/' + String(y).slice(-2);
const chapters = ['Routes', 'DEIS', 'Pressures', 'Costs', 'Evidence', 'Action'];
const Ref = ({ to, path = '', children }) => (
  <a target="_blank" rel="noopener noreferrer" href={(src[to] || to) + path}>
    {children}
  </a>
);
const cso = (n) => <Ref to={'https://data.cso.ie/table/NPO' + n}>NPO{n}</Ref>;
const pop = (n, r) => [170 + Math.sin(2 * Math.PI * n) * r, 170 - Math.cos(2 * Math.PI * n) * r];
function arc(a, b, r, s) {
  const large = b - a > 0.5 ? 1 : 0;
  return (
    'M' +
    pop(a, s) +
    ' A' +
    s +
    ' ' +
    s +
    ' 0 ' +
    large +
    ' 1 ' +
    pop(b, s) +
    ' L' +
    pop(b, r) +
    ' A' +
    r +
    ' ' +
    r +
    ' 0 ' +
    large +
    ' 0 ' +
    pop(a, r) +
    'Z'
  );
}
const List = ({ rows }) => (
  <div className="legend">
    {rows.map(([name, count, color, tip]) => (
      <div className="key" key={name} {...mark(tip)}>
        <i style={{ background: color }} />
        {name}
        <b>{fmt(count)}</b>
      </div>
    ))}
  </div>
);
function Routes() {
  const [y, set] = useState(2023);
  const [work, both, learn, neither, unknown, total, he, dual, fe, edu] = data.years[y];
  const base = work + neither + unknown + edu;
  let pos = 0;
  const part = (name, n, c, den = total) => [
    name,
    n,
    c,
    cohort(y) +
      ' entrants · ' +
      name +
      ' · ' +
      fmt(n) +
      '\n' +
      pct(n, den) +
      ' of ' +
      fmt(den) +
      (den === total ? ' people' : ' in education'),
  ];
  const inner = [
    part('In education', edu, blue(4)),
    part('Work only', work, 'var(--dot)'),
    part('Neither recorded', neither, 'var(--line)'),
    part('No record', unknown, 'var(--ink2)'),
  ];
  const outer = [
    part('Higher education only', he, blue(5), edu),
    part('Both sectors', dual, blue(3), edu),
    part('Further education only', fe, blue(1), edu),
  ];
  let start = 0;
  const fet = (fe + dual) / edu;
  return (
    <figure>
      <div className="barhead">
        <h3>One year on · {Number(y) + 1}</h3>
        <label>
          Entry year{' '}
          <span className="report-select">
            <select value={y} onChange={(e) => set(+e.target.value)}>
              {years
                .slice()
                .reverse()
                .map((v) => (
                  <option key={v} value={v}>
                    {cohort(v)}
                  </option>
                ))}
            </select>
          </span>
        </label>
      </div>
      <div className="tri route">
        <svg
          viewBox="0 0 340 340"
          role="group"
          aria-label="Inner ring shows outcomes. Outer arcs split education by sector."
        >
          {inner.map(([name, n, c, tip]) => {
            let a = pos;
            pos += n / base;
            return <path key={name} {...mark(tip)} d={arc(a, pos, 89, 132)} fill={c} />;
          })}
          {outer.map(([name, n, c, tip]) => {
            let a = start;
            start += ((n / (he + dual + fe)) * edu) / base;
            return <path key={name} {...mark(tip)} d={arc(a, start, 136, 164)} fill={c} />;
          })}
          <text x="170" y="175" fontSize="44" letterSpacing="-2" textAnchor="middle">
            {fmt(total)}
          </text>
          <text x="170" y="198" fontSize="15" textAnchor="middle">
            students
          </text>
        </svg>
        <div>
          <small>Inner ring · All {fmt(total)}</small>
          <List rows={inner} />
          <small>Outer arc · {fmt(edu)} in education</small>
          <List rows={outer} />
        </div>
        <div aria-live="polite" className="reading">
          <small>Among those back in education</small>
          <strong>{pct(fe + dual, edu)}</strong>
          <p>
            had a further education or training record. That includes {fmt(dual)} with activity in both
            sectors.
          </p>
          <p>
            Work also features heavily. The CSO recorded substantial work for {fmt(both)} people in education
            that year.
          </p>
        </div>
      </div>
      <div className="cohorts">
        <div>
          <h3>Further education featured in over half of returns in every cohort</h3>
          <p>Share of people back in education with further education or training activity, by entry year.</p>
        </div>
        <div className="years">
          {years.map((v) => {
            const a = data.years[v],
              n = a[7] + a[8],
              p = n / a[9];
            return (
              <button
                key={v}
                aria-pressed={y == v}
                onClick={() => set(+v)}
                {...mark(
                  cohort(v) +
                    ' · ' +
                    fmt(n) +
                    ' of ' +
                    fmt(a[9]) +
                    ' in further education, including both sectors',
                )}
              >
                <small>{cohort(v)}</small>
                <div>
                  <i style={{ width: p * 100 + '%' }} />
                </div>
                {pct(n, a[9])}
              </button>
            );
          })}
        </div>
      </div>
      <figcaption>
        CSO · {cso('09')} and {cso(15)}. Select an entry year to compare outcomes. Work includes substantial
        self-employment. “Neither” means another administrative record exists. Missing records can include
        people abroad. Counts rounded to five.
      </figcaption>
    </figure>
  );
}
const focus = [
  {
    label: 'DEIS schools',
    value: '1.20×',
    note: 'Adjusted odds · 2021/22',
    title: 'Odds of leaving the original college',
    sub: 'Each row adds another set of factors. Equal odds sit at 1.00.',
    line: 'A gap survives adjustment',
    body: 'The HEA found higher odds of leaving the original college for entrants from DEIS schools in each model. Even with Leaving Cert results included, the odds were 20% higher than for entrants from other non-fee, non-grind schools.',
    action:
      'A college can act on that evidence by funding school partnerships. A student’s school tells an adviser very little about what to offer that individual.',
    min: 1,
    max: 1.6,
    units: (x) => x.toFixed(2) + '×',
  },
  {
    label: 'Home area',
    value: '9 pts',
    note: 'Rate gap · 2023/24',
    title: 'No enrolment the following year',
    sub: 'Percentage of entrants, including transfers as progress. Scale runs from 0 to 20%.',
    line: '90 more in every 1,000',
    body: 'At these rates, two equally sized groups of 1,000 would have 154 and 64 students missing the next year. The national rate sits between them.',
    action:
      'The HEA uses local deprivation around the family home. The comparison cannot tell us a family’s income or whether a student went to a DEIS school.',
    min: 0,
    max: 20,
    units: (x) => x.toFixed(1) + '%',
  },
  {
    label: 'First generation',
    value: '1 of 17',
    note: 'Colleges tracking it · 2025',
    title: 'Who examines progression by group?',
    sub: 'Each dot is one responding institution. Blue shows how many examine each group.',
    line: 'A question colleges rarely ask',
    body: 'Only one of 17 institutions in the HEA survey examined progression by first-generation status. A student can be first in the family at college and come from any school or area.',
    action:
      'Ask privately who knows how college works. Give students a person to practise asking for an extension or reading feedback with. Families can be strong allies without knowing those procedures.',
    min: 0,
    max: 17,
    units: (x) => x + '/17',
  },
  {
    label: 'Completion',
    value: '69%',
    note: 'Disadvantaged entrants · 2018/19',
    title: 'Who gained an award?',
    sub: '2018/19 entrants in the National Access Plan review. Full scale from 0 to 100%.',
    line: 'Follow students to the award',
    body: 'The review reports a 69% completion rate for socioeconomically disadvantaged entrants against 78% for all entrants. That benchmark includes disadvantaged students.',
    action:
      'Check progress again when placements begin and when repeat costs fall due. A student who returned for year two can still need help to finish.',
    min: 0,
    max: 100,
    units: (x) => x + '%',
  },
];
function Gaps() {
  const [i, set] = useState(0),
    f = focus[i];
  return (
    <figure>
      <h3>Four ways to look at the gap</h3>
      <Metrics items={focus} current={i} onPick={set} label="Choose a comparison" />
      <div className="split change" aria-live="polite">
        <div>
          <h3>{f.title}</h3>
          <p className="muted">{f.sub}</p>
          <div className="plot">
            {data.lenses[i].map(([n, x]) => (
              <div className="lolli" key={n} {...mark(n + ' · ' + f.units(x) + '\n' + f.note)}>
                <span>{n}</span>
                {i === 2 ? (
                  <div className="dots">
                    {Array.from({ length: 17 }, (_, j) => (
                      <i key={j} style={{ background: j < x ? blue(4) : 'var(--line)' }} />
                    ))}
                  </div>
                ) : (
                  <div className="stick">
                    <i style={{ width: ((x - f.min) * 100) / (f.max - f.min) + '%' }} />
                  </div>
                )}
                <b>{f.units(x)}</b>
              </div>
            ))}
          </div>
        </div>
        <div className="reading">
          <h3>{f.line}</h3>
          <p>{f.body}</p>
          <p>{f.action}</p>
        </div>
      </div>
      <figcaption>
        HEA ·{' '}
        {i === 0 ? (
          <>
            Table 5.1, 2021/22. Transfers count as leaving here. An odds ratio of 1.20 does <em>not</em> mean
            20 extra students per 100.
          </>
        ) : i === 1 ? (
          '2026 progression report. The 9.0 percentage point gap is unadjusted.'
        ) : i === 2 ? (
          'Institutional survey, Table 4. HEAR is the Higher Education Access Route. The four groups overlap.'
        ) : (
          'National Access Plan mid-term review, Table 12. This earlier cohort has its own follow-up period.'
        )}{' '}
        Select a measure above to change the comparison.
      </figcaption>
    </figure>
  );
}

const actions = [
  'Bridge a funding gap',
  'Try the course first',
  'Make the week workable',
  'Agree a transfer plan',
  'Find a regular contact',
  'Arrange learning support',
];
const responses = [
  [
    [0, 2],
    'Access officer · This week',
    'Can you afford the next fortnight?',
    'Map the next rent, travel and grant dates together. Help with a Student Assistance Fund application where eligible. Agree a follow-up before rent falls due.',
    'Ask what an extra shift would displace. If it is a compulsory lab, involve the programme office while a timetable change is still possible.',
  ],
  [
    [1, 3, 5],
    'Guidance counsellor and course lead · Before and after entry',
    'What did you expect to spend Tuesday doing?',
    'Show a real first-year timetable and a marked assignment before CAO choices close. Revisit both after the first piece of feedback.',
    'If the work feels unfamiliar, try a supported assignment. If the subject itself feels wrong, compare an internal move with a local further education course.',
  ],
  [
    [2, 0, 4],
    'Programme office · Before the next absence',
    'Which commitment is hardest to move?',
    'Work around a caring shift, a bus home or a housing move. Check alternative lab groups, agreed flexibility and the requirements for a formal pause.',
    'Ask if a named person may check in. A student should be able to request practical help without disclosing a family history to every lecturer.',
  ],
  [
    [2, 0, 3],
    'Tutor and careers adviser · Before accepting a new rota',
    'Is the job the destination or the way to pay rent?',
    'Put the rota beside the timetable, including placement travel. Compare likely take-home pay, lost study time and the first bill the job would cover.',
    'If work is the preferred path, record completed credits and agree how to ask about returning later. Support a deliberate exit.',
  ],
  [
    [3, 1, 0],
    'Registry and receiving course · Before withdrawal',
    'What will carry across?',
    'Check the next start date, credit recognition, any offer conditions and fees with the receiving provider. Ask SUSI separately how earlier attendance affects support.',
    'Send a written summary. Include a contact in further education as well as a higher education option. A referral is useful once someone answers.',
  ],
  [
    [4, 5, 2],
    'Personal tutor · At the first check-in',
    'What is making this week difficult?',
    'Free-text responses included isolation, distress, inaccessible teaching and exhaustion. Let the student choose a peer introduction, counselling contact, disability service or academic appointment. Check whether a device or internet access is the immediate obstacle.',
    'A mentor cannot fix an inaccessible lab. Agree who will change the teaching arrangement and when, then check whether the student could actually use it.',
  ],
];
function Pressures() {
  const [i, set] = useState(0),
    reasons = data.reasons,
    total = reasons.reduce((s, r) => s + r[1], 0);
  const [links, who, ask, act, then] = responses[i],
    [label, n, rec] = reasons[i];
  return (
    <figure>
      <div className="barhead">
        <h3>Why students considered leaving</h3>
        <span>{fmt(total)} responses in six groups</span>
      </div>
      <div className="network">
        <div>
          <small>Main reason · Share of these responses</small>
          <div className="nodes">
            {reasons.map(([a, num, rate], j) => (
              <button
                key={a}
                aria-pressed={i === j}
                onClick={() => set(j)}
                {...mark(
                  a +
                    ' · ' +
                    fmt(num) +
                    ' of ' +
                    fmt(total) +
                    '\n' +
                    rate +
                    '% would recommend their college' +
                    '\n' +
                    responses[j][0].map((k) => actions[k]).join(' · '),
                )}
              >
                <span>{a}</span>
                <b>{pct(num, total)}</b>
                <div>
                  <i style={{ width: (400 * num) / total + '%' }} />
                </div>
              </button>
            ))}
          </div>
        </div>
        <div className="wires" aria-hidden="true">
          <svg viewBox="0 0 300 360" preserveAspectRatio="none">
            {[false, true].map((on) =>
              responses.map(
                ([to], j) =>
                  on === (j === i) &&
                  to.map((k) => (
                    <path
                      key={j + '-' + k}
                      data-detail={
                        reasons[j][0] + ' → ' + actions[k] + '\nSuggested response · No measured effect'
                      }
                      d={
                        'M0 ' +
                        (30 + j * 60) +
                        ' C154 ' +
                        (30 + j * 60) +
                        ' 146 ' +
                        (30 + k * 60) +
                        ' 300 ' +
                        (30 + k * 60)
                      }
                      fill="none"
                      stroke={on ? blue(4) : 'var(--line)'}
                      strokeWidth={on ? 2.7 : 1.15}
                      vectorEffect="non-scaling-stroke"
                    />
                  )),
              ),
            )}
          </svg>
        </div>
        <div className="targets">
          <small>Our proposed responses</small>
          <div className="nodes">
            {actions.map((a, j) => (
              <div
                key={a}
                className={links.includes(j) ? 'lit' : ''}
                {...mark(
                  a +
                    '\nSuggested for ' +
                    reasons
                      .filter((_, k) => responses[k][0].includes(j))
                      .map((r) => r[0].toLowerCase())
                      .join(', '),
                )}
              >
                <i />
                {a}
              </div>
            ))}
          </div>
        </div>
      </div>
      <div className="solution" aria-live="polite">
        <div>
          <small>
            {label} · {fmt(n)} responses
          </small>
          <strong>{rec}%</strong>
          <p>would recommend their college to family and friends.</p>
        </div>
        <div>
          <small>{who}</small>
          <h3>{ask}</h3>
          <p>{act}</p>
          <p>{then}</p>
        </div>
      </div>
      <figcaption>
        StudentSurvey.ie 2026 · Figure 13. Choose a reason. Bars run from 0 to 25% of the six published
        counts. Each person chose one main reason. Lines show our suggestions and carry no statistical weight.
        The survey asked about thoughts of leaving. It did not track who left.
      </figcaption>
    </figure>
  );
}
function Pay() {
  const [j, set] = useState(5),
    [amount, change] = useState(350);
  const [a, b, c, n] = data.timeline[j].slice(4);
  return (
    <>
      <figure>
        <div className="barhead">
          <h3>Weekly pay after leaving first year</h3>
          <span>2017/18 entrants · Gross pay in the main job</span>
        </div>
        <div className="split change">
          <div>
            <div className="quant">
              {data.timeline.map((r, i) => {
                const [lo, mid, hi, count] = r.slice(4);
                return (
                  <button
                    key={i}
                    onClick={() => set(i)}
                    aria-pressed={i === j}
                    {...mark(
                      i +
                        2019 +
                        ' · ' +
                        fmt(count) +
                        ' employees\nMiddle half €' +
                        lo +
                        ' to €' +
                        hi +
                        '\nMedian €' +
                        mid,
                    )}
                  >
                    {i + 2019}
                    <div>
                      <i style={{ left: lo / 9 + '%', width: (hi - lo) / 9 + '%' }} />
                      <b style={{ left: mid / 9 + '%' }} />
                    </div>
                    <span>€{mid}</span>
                  </button>
                );
              })}
              <div className="scale">
                <span>€0</span>
                <span>€300</span>
                <span>€600</span>
                <span>€900</span>
              </div>
            </div>
          </div>
          <div className="reading" aria-live="polite">
            <small>
              Year {j + 1} · {fmt(n)} PAYE employees
            </small>
            <strong>€{b}</strong>
            <p>
              Median weekly earnings in {2019 + j}. The middle half earned between €{a} and €{c} a week.
            </p>
            <p>
              Some were also studying. The mix of people in work changed each year. These figures cannot tell
              us what the same people would have earned with a degree.
            </p>
          </div>
        </div>
        <figcaption>
          CSO · {cso(13)}. Select a year. A dot marks the median. Each band covers the 25th to 75th
          percentiles. Amounts are in the euros of that year. Hours worked are unknown. Self-employed earnings
          are excluded.
        </figcaption>
      </figure>
      <figure className="bridge">
        <div className="split">
          <div>
            <h3>The cost of starting again</h3>
            <p>
              In <Ref to="susiGrant">SUSI’s example</Ref>, a student leaves after three months of a full-time
              Level 7 course. Starting a different full-time Level 7 course, they must cover three months
              before the first maintenance payment, with six payments available instead of nine if otherwise
              eligible.
            </p>
          </div>
          <div>
            <label htmlFor="need">
              Monthly shortfall after other income <b>€{amount}</b>
            </label>
            <input
              id="need"
              type="range"
              min="0"
              max="1200"
              step="25"
              value={amount}
              aria-valuetext={'€' + amount + ' per month'}
              onChange={(e) => change(+e.target.value)}
            />
            <output htmlFor="need">€{fmt(amount * 3)}</output>
            <small>needed across the first three months in this illustration</small>
          </div>
        </div>
        <figcaption>
          Illustration only · Adjust the monthly gap. This is a household budget, independent of SUSI grant
          rates. Confirm your own eligibility, exceptions and tuition costs with SUSI and your college before
          deciding.
        </figcaption>
      </figure>
    </>
  );
}
const studies = [
  [
    'Ireland',
    'Access programme',
    'Money, mentoring and academic help',
    'An Irish university extended an access programme to different schools at different times. Denny and colleagues used that rollout to estimate its effects. Participants were more likely to graduate. The gains in second-year progression differed by entry route.',
    'Fund the relationship from school through college. The study cannot isolate the value of a mentoring session or rule out every difference between schools.',
    'ment',
    'Economics of Education Review · Natural experiment',
  ],
  [
    'Ohio',
    'Eight-year trial',
    'A degree and a later pay-off',
    'Three community colleges offered intensive advising, tutoring and financial support over three years to eligible students on low incomes. At eight years, 46% of the programme group had a degree against 31% of controls. Average earnings in year eight were $3,337 higher.',
    'The offer of the package changed outcomes. The study cannot tell us which part mattered most. Ireland should test a local version before budgeting for an American effect.',
    'ohio',
    'MDRC · Randomised trial',
  ],
  [
    'Texas',
    'Financial help',
    'When is emergency cash enough?',
    'In Fort Worth, a randomised study of community college students found no detectable difference in the measured academic outcomes between emergency financial assistance alone and usual support.',
    'Keep emergency relief available because immediate hardship matters. Test whether a named adviser can also resolve the timetable or childcare problem that will resurface next month.',
    'texas',
    'Journal of Policy Analysis and Management · Randomised trial',
  ],
  [
    'US',
    'Belonging',
    'A welcome needs somewhere to go',
    'An experiment with 26,911 students at 22 institutions tested a short online exercise about belonging. It helped full-time first-year completion where students in the group had real opportunities to belong.',
    'Pay peer mentors and give them a slot inside the teaching day. An evening social can be impossible for the very commuter a college hopes to reach.',
    'belong',
    'Science · Multi-campus randomised trial',
  ],
  [
    'UK',
    'Early contact',
    'The first message should offer help',
    'At the Open University, researchers randomly allocated 630 distance learners with low predicted completion chances. Personal outreach by support teams improved retention.',
    'Try an invitation after a missed assignment, with a specific appointment on offer. The test was in distance learning. It gives no licence for a general surveillance system.',
    'uk',
    'Journal of Learning Analytics · Randomised trial',
  ],
  [
    'Australia',
    'Timetabling',
    'Change the teaching week',
    'Victoria University in Melbourne replaced four concurrent units with short blocks taken in sequence. Early results compared a new cohort with matched students from the year before and found better semester retention and results.',
    'Try a predictable first term. Test the downside too. If a carer misses four days of an intensive block, what is the plan for catching up? Cohort differences could explain some gains.',
    'australia',
    'HERDSA · Historical comparison',
  ],
];
function Trials() {
  const [i, set] = useState(1),
    [country, name, title, result, test, link, design] = studies[i];
  return (
    <figure>
      <div className="barhead">
        <h3>What should Ireland try?</h3>
        <span>Six studies · Choose one to explore</span>
      </div>
      <div className="study">
        <div className="places">
          {studies.map(([loc, n], j) => (
            <button key={n} aria-pressed={j === i} onClick={() => set(j)}>
              <small>{loc}</small>
              {n}
            </button>
          ))}
        </div>
        <div aria-live="polite" className="reading">
          <small>
            {country} · {name}
          </small>
          <h3>{title}</h3>
          <p>{result}</p>
          {i === 1 && (
            <div className="trialbars">
              {[46, 31].map((x, k) => (
                <div
                  key={x}
                  {...mark(
                    (k ? 'Usual services' : 'Programme offer') +
                      ' · ' +
                      x +
                      '% earned a degree within eight years',
                  )}
                >
                  <span>{k ? 'Usual services' : 'Programme offer'}</span>
                  <div>
                    <i style={{ width: x + '%', background: blue(k ? 2 : 5) }} />
                  </div>
                  {x}%
                </div>
              ))}
            </div>
          )}
          <p>
            <b>For Ireland</b> &nbsp;{test}
          </p>
          <Ref to={link}>{design} ↗</Ref>
        </div>
      </div>
      <figcaption>
        These studies measure different outcomes. A programme can improve grades, return or completion.
        Success on one measure gives no guarantee on the others.
      </figcaption>
    </figure>
  );
}

function Window() {
  const [j, set] = useState(2);
  const sets = [
    ['Higher education', (r) => r[0] + r[1], blue(5)],
    ['Further education', (r) => r[1] + r[2], blue(2)],
  ];
  const rows = data.timeline;
  return (
    <figure>
      <div className="barhead">
        <h3>Six years after the first gap</h3>
        <span>4,495 people · 2017/18 entrants</span>
      </div>
      <div className="split change">
        <div>
          <div className="traj">
            {[0, 400, 800, 1200].map((v) => (
              <div key={v} className="hline" style={{ bottom: v / 12 + '%' }}>
                <small>{fmt(v)}</small>
              </div>
            ))}
            <svg viewBox="0 0 500 240" preserveAspectRatio="none" aria-hidden="true">
              {sets.map(([label, fn, color]) => (
                <polyline
                  key={label}
                  vectorEffect="non-scaling-stroke"
                  points={rows.map((r, i) => [100 * i, 240 - fn(r) / 5].join(',')).join(' ')}
                  stroke={color}
                  fill="none"
                  strokeWidth="2.4"
                />
              ))}
            </svg>
            {rows.map((r, i) => (
              <div key={i} style={{ left: i * 20 + '%' }} className="yearline">
                <button
                  onClick={() => set(i)}
                  aria-pressed={i === j}
                  {...mark(
                    i +
                      2019 +
                      ' · ' +
                      fmt(r[3]) +
                      ' in education\n' +
                      fmt(r[0] + r[1]) +
                      ' in higher · ' +
                      fmt(r[1] + r[2]) +
                      ' in further\nIncludes ' +
                      r[1] +
                      ' in both',
                  )}
                >
                  {2019 + i}
                </button>
                {sets.map(([label, fn, color], k) => (
                  <i
                    key={label}
                    style={{ bottom: fn(r) / 12 + '%', background: color, pointerEvents: 'none' }}
                  />
                ))}
              </div>
            ))}
          </div>
          <div className="labels">
            {sets.map(([label, fn, color]) => (
              <span key={label}>
                <i style={{ background: color }} />
                {label}
              </span>
            ))}
          </div>
        </div>
        <div className="reading" aria-live="polite">
          <small>
            {2019 + j} · Year {j + 1}
          </small>
          <strong>{fmt(rows[j][3])}</strong>
          <p>people with an education record, including {rows[j][1]} active in both sectors.</p>
          <List
            rows={sets.map(([label, fn, color]) => [
              label,
              fn(rows[j]),
              color,
              label + ' · ' + fmt(fn(rows[j])) + ' people in ' + (2019 + j),
            ])}
          />
        </div>
      </div>
      <figcaption>
        CSO · {cso(15)}. Choose a year. Someone in both sectors counts on both lines. These are annual
        snapshots, so a person may appear in several years. The peak measures participation and tells us
        little about when someone first returned.
      </figcaption>
    </figure>
  );
}
const plan = [
  [
    'Before the CAO deadline',
    'School guidance team',
    'Give every pupil a real assignment, a sample timetable and a way home after the last lab. Pay former students from partner DEIS schools to talk through a week that went wrong.',
  ],
  [
    'First six weeks',
    'Lecturer and access adviser',
    'Set a low-stakes task early. Offer a specific time to discuss the first missed submission or difficult mark within two working days. Make one person responsible for checking whether help arrived.',
  ],
  [
    'Year two and beyond',
    'Programme lead',
    'Before a placement or resit, price the travel, unpaid time and equipment. Ask students privately which cost or commitment could stop them taking part. Give them a reply before payment falls due.',
  ],
  [
    'If a student leaves',
    'Registry and local ETB',
    'Offer a record of credits, a fee and grant check, a named contact and an agreed date to reconnect. With permission, introduce an Education and Training Board adviser. Keep a way back open for three years.',
  ],
];
function Stardust({ dark }) {
  const ring = React.useRef(null);
  React.useEffect(() => {
    drawStardust(ring.current, dark);
  }, [dark]);
  return <div ref={ring} className="orbit-art" />;
}

export default function Dropout({ dark }) {
  return (
    <article className="report-kit drop">
      <ReportTips />
      <ReportOpening
        topic="Irish higher education　 ·　 December 2026"
        title={
          <>
            The dropout
            <br />
            equation
          </>
        }
        art="/assets/research/the-dropout-equation/reach.png"
        orbit={<Stardust dark={dark} />}
        deck="In an Irish survey, 63% of students who considered leaving mainly because of money would still recommend their college. What would help them stay?"
        chapters={chapters}
      />
      <Finding
        index={0}
        name={chapters[0]}
        title="Where did they go?"
        answer="Of those who started college in Ireland in 2022/23, 4,465 were missing from higher education rolls in March 2024. In that same calendar year, 1,770 had a record of education or training. Where should a student looking for a way back start?"
        notes={
          <>
            <p>
              The{' '}
              <Ref to="cso" path="outcomes/">
                Central Statistics Office
              </Ref>{' '}
              followed first-time, full-time undergraduate entrants at National Framework of Qualifications
              levels 6–8 with a valid PPS number. The 2022/23 group had a March record and no enrolment at any
              covered higher education institution the following March. Repeats and direct transfers count as
              progress. Students who left before the first census can be missed. The outcome year here is
              calendar 2024.
            </p>
            <p>
              <Ref to="cso" path="education/">
                Education activity
              </Ref>{' '}
              draws on HEA enrolments, SOLAS learner records and QQI awards. Sectors can overlap within a
              year. The inner ring combines the published education total in {cso(15)} with the three
              non-study categories in {cso('09')}. Arc lengths use the sum of rounded parts at each level.
              Displayed counts retain CSO rounding. In 2024, 1,465 had work and education records and 305 had
              education alone.
            </p>
            <p>
              Our calculation adds further education only to activity in both sectors and divides by all
              education activity. For the latest year, (770 + 180) ÷ 1,770 gives 53.7%. Published counts can
              differ by five between tables. Work and study can occur at different times in one year. See the{' '}
              <Ref to="cso" path="backgroundnotes/">
                CSO definitions
              </Ref>
              .
            </p>
          </>
        }
      >
        <Routes />
        <p className="take">
          A college that offers only a way back to the same degree misses half the picture. Bring the local
          Education and Training Board into the conversation from day one.
        </p>
      </Finding>
      <Finding
        index={1}
        name={chapters[1]}
        title="What can a school tell us?"
        answer="Students from DEIS schools had the highest rate of leaving their original college in all six years the HEA examined. The evidence on students who are first in their family to go is much thinner."
        notes={
          <>
            <p>
              DEIS stands for Delivering Equality of Opportunity in Schools. It describes a school. A
              home-area measure describes a neighbourhood. First-generation status depends on family education
              and the question asked. These groups overlap. Each comparison above has its own population and
              date.
            </p>
            <p>
              <Ref to="deis">HEA school study</Ref>, Figure 5.2 and Table 5.1. The six cohorts run from
              2016/17 to 2021/22. The 2021/22 models add college, sociodemographic and Leaving Certificate
              variables to school type and gender mix. All four DEIS odds ratios have p &lt; .001. Odds are
              the probability divided by one minus the probability. Movement between models cannot assign
              shares of the gap to causes. These data count a transfer as an exit from the original
              institution.
            </p>
            <p>
              The{' '}
              <Ref to="hea" path="hea-non-progression-by-student-characteristics-2026/">
                2026 HEA report on student characteristics
              </Ref>{' '}
              and{' '}
              <Ref to="hea" path="hea-non-progression-course-characteristics-2026/">
                national rate
              </Ref>{' '}
              count transfers as progress. Compare the <Ref to="nap">National Access Plan review</Ref>, Table
              12, for earlier completion data. The{' '}
              <Ref to="hea" path="hea-progression-completion-2026/">
                HEA completion series
              </Ref>{' '}
              counts awards at the starting institution and depends on time available to finish. The remaining
              share cannot be read as permanent exits.
            </p>
            <p>
              The <Ref to="survey">HEA’s 2025 institutional survey</Ref>, Table 4, measures institutional
              practice. It supplies no national first-generation exit rate.{' '}
              <Ref to="first">Ten interviews with first-generation migrant students in Ireland</Ref> highlight
              family support as well as pressure. This small, self-selected group cannot represent all
              first-generation students.
            </p>
          </>
        }
      >
        <Gaps />
        <p className="take">
          Only one of 17 institutions surveyed examined how first-generation students progressed. Ask a new
          student who they would call after a difficult first mark. If they cannot name anyone, make that
          introduction today.
        </p>
      </Finding>
      <Finding
        index={2}
        name={chapters[2]}
        title="What would have helped?"
        answer="In Ireland’s 2026 student survey, 40% of those answering had seriously considered leaving. One student described combining night shifts with looking after children. The form only let them pick one main reason."
        notes={
          <>
            <p>
              <Ref to="stud">StudentSurvey.ie 2026 national report</Ref>, pp. 7, 43–45 and 104. First- and
              final-year undergraduates and taught postgraduates were invited. There were 37,860 responses
              across 20 institutions, a 23.5% response rate. Of respondents, 15% left the withdrawal item
              blank. Current students cannot speak for everyone who has left.
            </p>
            <p>
              For a clear denominator, we summed the six N values in Figure 13 and divided each by 13,036.
              This distribution describes the respondents in those rows. The report’s headline 40% uses
              everyone answering the withdrawal question. Recommendation rates use each row separately.
              “Other” includes very different experiences. The connections in our graphic are editorial
              proposals. The survey measured neither take-up nor effectiveness.
            </p>
            <p>
              What about people who actually left? The <Ref to="forum">National Forum’s 2015 study</Ref> drew
              on 4,036 responses from 16 Irish institutions. Course choice came up most often. Reading the
              accounts together shows how travel, money, family and health could make the same course hard to
              sustain. The commuter quoted above appears in section 3.7, response IT 736. Institutions
              gathered the accounts in different ways.
            </p>
            <p>
              In <Ref to="left">Blaney Doyle’s UCD study</Ref>, 46.5% and 55.3% of responding leavers from the
              2005 and 2006 groups respectively cited a wrong course choice as a major factor. Just over a
              fifth responded. They could rate several reasons. This older campus study helps explain how
              family and location can combine with course fit.
            </p>
            <p>
              <Ref to="survey">HEA survey</Ref>, Table 7, ranks course choice and personal circumstances
              highest in institutional accounts. The evidence varies in quality.{' '}
              <Ref to="irish">An Ireland–Scotland study in Higher Education</Ref> found a stronger association
              between subject matching and leaving in Ireland than in Scotland. The comparison gives schools a
              reason to test course previews. It cannot prove they will prevent withdrawals.
            </p>
          </>
        }
      >
        <Pressures />
        <p className="take">
          “Constantly getting up at 5 am and finishing at 7.30pm. Had no other time.” One commuter told the{' '}
          <Ref to="forum">National Forum</Ref> what the journey cost them. Would a mentoring session at six
          have helped?
        </p>
      </Finding>
      <Finding
        index={3}
        name={chapters[3]}
        title="What can leaving cost?"
        answer="A job can solve this month’s rent. Years later, a student may still face a bill to restart, lost time towards a qualification or a narrower choice of work. Ireland can measure some of that trade-off."
        notes={
          <>
            <p>
              <Ref to="cso" path="employment/">
                CSO, employment, Table 2.5
              </Ref>
              . Weekly pay divides main-job gross pay by insurable weeks worked. The sample changes with
              employment and may include people who returned to study or gained an award. Inflation, the
              pandemic, hours and experience all complicate comparisons. Earnings are rounded to €5.
              Multiplying an unrelated graduate pay gap by 40 years would give a misleading personal loss.
            </p>
            <p>
              <Ref to="ost">Ost, Pan and Webber, Journal of Labor Economics</Ref>, with{' '}
              <Ref to="ostOpen">open working paper</Ref>. The authors compared students close to academic
              dismissal thresholds at Ohio public universities and followed weekly earnings seven to twelve
              years after entry. The working paper’s Table 4 gives a weekly earnings difference of −0.0485 log
              points with controls, a 0.50 bandwidth and observations at the cut-off excluded. Converting to a
              percentage gives about 4.7% lower pay. Estimates vary by specification. This estimate concerns
              students near those thresholds. It does not price voluntary transfers in Ireland.
            </p>
            <p>
              Previous attendance can affect <Ref to="susiGrant">maintenance grant eligibility</Ref> and{' '}
              <Ref to="fees">tuition support</Ref> separately. The scenario holds the three months in SUSI’s
              example fixed. Its adjustable monthly shortfall is an assumption. The{' '}
              <Ref to="saf">Student Assistance Fund</Ref> can help eligible students with some living costs
              including rent and childcare. It excludes tuition and registration fees.
            </p>
          </>
        }
      >
        <Pay />
        <p className="take">
          In Ohio, students just below an academic dismissal threshold earned roughly 5% less per week than
          peers just above it, seven to twelve years after entry. That is a reason to offer academic help
          early. An Irish student’s personal loss remains unknown.
        </p>
      </Finding>
      <Finding
        index={4}
        name={chapters[4]}
        title="Which supports work?"
        answer="The strongest case for investing comes from programmes that solve several problems together. A bursary can pay for a bus. It takes a course team to move the lab that ends after the last one leaves."
        notes={
          <>
            <p>
              <Ref to="ment">Denny et al.</Ref> used the staggered introduction of an access programme in
              Irish schools. The <Ref to="access">working paper</Ref> separates entrants admitted on reduced
              points from participants who met standard points. School rollout was not random. Ireland already
              has models for peer support, including Trinity’s Student2Student and SETU’s Transition+ in the{' '}
              <Ref to="cases">HEA case studies</Ref>. Local examples show feasibility. They are weaker
              evidence of impact.
            </p>
            <p>
              <Ref to="ohio">MDRC’s eight-year follow-up</Ref> compared random assignment to a programme offer
              or usual services. The rounded 15 percentage point gap is about 15 more graduates per 100
              offered support in that setting. The trial involved three US community colleges and students
              willing to study full time. The earnings measure is an annual mean difference in US dollars. The{' '}
              <Ref to="texas">Fort Worth trial</Ref> helps distinguish the offer of emergency aid alone from
              intensive case management.
            </p>
            <p>
              In a separate <Ref to="fg">randomised study of 168 US students</Ref>, peers who explained how
              family background shaped the way they sought help improved first-generation students’ use of
              resources and grades. Grades were the endpoint. The larger{' '}
              <Ref to="belong">belonging experiment</Ref> measured full-time first-year completion. See also
              its <Ref to="correction">published correction</Ref>.
            </p>
            <p>
              <Ref to="uk">Herodotou et al.</Ref> tested support-team outreach in UK distance learning.{' '}
              <Ref to="australia">McCluskey et al.</Ref> compared the Australian block model with a previous
              cohort. Actual timetables, places on services and staff capacity will determine what can
              transfer to Irish campuses.
            </p>
          </>
        }
      >
        <Trials />
      </Finding>
      <Finding
        index={5}
        name={chapters[5]}
        title="Keep the door open for three years."
        answer="Further education activity peaked in year one for the earliest CSO cohort. Higher education peaked in year three. An exit interview in June gives us just one chance to help."
        notes={
          <>
            <p>
              <Ref to="cso" path="education/">
                CSO, education, Figure 3.4 and Table 3.4
              </Ref>
              . Of the six cohorts, only 2017/18 has six observed years here. We add people recorded in both
              sectors to each exclusive series. The combined total uses the published all-education count. The
              pandemic overlaps the follow-up. This pattern justifies testing a three-year offer. It cannot
              establish the best interval.
            </p>
            <p>
              <Ref to="left">UCD leavers, p. 34</Ref>, described difficulty finding advice. In 2025 the{' '}
              <Ref to="survey">HEA survey report, pp. 55–56</Ref>, repeated the National Forum’s 2015
              recommendation for a common exit form. We would put the adviser’s name and contact details on
              the student’s copy and offer a first conversation well before withdrawal. The same survey (pp.
              18–19) found that pressure points varied by college, from fee deadlines to exam results. Each
              campus should time its offers around its own calendar.
            </p>
            <p>
              <b>How to test it.</b> Recruit a university, a technological university, partner schools and
              ETBs. Co-design the offer with paid students, including commuters and people who left. Randomly
              phase in the additional adviser service by programme, keeping usual supports everywhere.
              Pre-register the primary outcome as verified participation in higher or further education, or an
              award, at twelve months for all eligible starters. Count early departures from registration.
              Compare groups as assigned, allow for clustering and report uncertainty and missing outcomes.
            </p>
            <p>
              Repeat at 36 months and follow completion to year six. Report same-course retention, switches,
              FET routes, chosen work and unresolved exits separately. Track student-defined fit, debt, wait
              times and unwanted contact. Calculate incremental cost per additional participant or award
              holder against usual support. Scale only if outcomes improve without widening gaps or pressuring
              students to stay. Publish separate DEIS, area and voluntarily reported first-generation results
              where groups are large enough to protect privacy.
            </p>
          </>
        }
      >
        <Window />
        <div className="agenda">
          {plan.map(([when, owner, body], i) => (
            <div key={when}>
              <small>
                0{i + 1}　{owner}
              </small>
              <h3>{when}</h3>
              <p>{body}</p>
            </div>
          ))}
        </div>
        <div className="closing">
          <div>
            <small>Our proposal for Ireland</small>
            <h2>
              Put a name on the withdrawal form<span>.</span>
            </h2>
            <p>
              Former UCD students described being passed from office to office. Give each student one adviser
              who can arrange the next appointment and check it happened. The student decides when, or
              whether, to hear from them again.
            </p>
            <p>
              Fund extra adviser time where demand is greatest. Keep support open to everyone. No school-based
              risk score, no attendance sanctions and no sharing personal details with a former school without
              permission.
            </p>
          </div>
          <Crew src="/assets/research/the-dropout-equation/high-five.png" orbit={<Stardust dark={dark} />} />
        </div>
      </Finding>
      <details>
        <summary>Thinking of leaving? Three questions to ask</summary>
        <p>
          <strong>What can I do about the next bill?</strong> Tell student services the amount and when you
          need it. Ask whether the <Ref to="saf">Student Assistance Fund</Ref> could cover the expense and
          what help is available while you wait.
        </p>
        <p>
          <strong>What would I keep if I paused or switched?</strong> Ask your course office which credits
          would count, when you could return and which fee deadlines matter. Check the effect of your
          attendance dates with <Ref to="susiGrant">SUSI</Ref> before you withdraw.
        </p>
        <p>
          <strong>Who can I come back to?</strong> Ask for a name, a contact address and a date to check in.
          If the best route is elsewhere, ask for an introduction to someone there.
        </p>
      </details>
      <details>
        <summary>Download the evidence and read our method</summary>
        <p>
          <a download="The Dropout Equation - data.csv" href="/assets/research/the-dropout-equation/evidence.csv">
            Download 140 data rows as CSV ↓
          </a>{' '}
          Each row includes its source, population, unit and date.
        </p>
        <p>
          This is a targeted review of Irish administrative records, surveys, programme evaluations and
          international research, prepared in December 2026. We prioritised Irish sources for scale, accounts
          from students for possible mechanisms and controlled studies for intervention effects. The evidence
          does not support a pooled effect or an Irish lifetime income penalty. Our recommendations are
          proposals for testing.
        </p>
      </details>
    </article>
  );
}
