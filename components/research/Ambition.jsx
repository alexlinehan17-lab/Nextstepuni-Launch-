import React, { useState } from 'react';
import { ReportTips, ReportOpening, Finding, Metrics, Crew, mark } from './ReportKit';
import data from './ambition-data.json';
import bounds from './ambition-boundaries.json';
import './choice.css';
import './ambition.css';
const years = [2011, 2016, 2022],
  sections = ['Choices', 'At 13', 'Counties', 'Dublin', 'Evidence', 'Action'];
const rate = (a, t, known = false) => {
  let [k, n, m] = a.rows[t];
  return (100 * k) / (known ? n - m : n);
};
const fmt = (x) => x.toFixed(1),
  pct = (x) => fmt(x) + '%',
  num = (x) => x.toLocaleString('en-IE');
const counties = data.filter((d) => d.level === 'County'),
  areas = data.filter((d) => d.level === 'Area'),
  state = data.at(-1);
const dub = ['Dún Laoghaire-Rathdown', 'Fingal', 'Dublin City', 'South Dublin'];
const range = (xs) => Math.max(...xs) - Math.min(...xs);
const blue = (i) => 'var(--r' + i + ')';
function Chapter({ i, ...props }) {
  return <Finding index={i} name={sections[i]} {...props} />;
}
function Bar({ label, n, max = 100, unit = '%', info, accent = true }) {
  return (
    <div className="barline" {...mark(label + ' · ' + n + unit + '\n' + info)}>
      <span>{label}</span>
      <div>
        <i style={{ width: (100 * n) / max + '%', background: accent ? blue(3) : 'var(--dot)' }} />
      </div>
      <b>
        {n}
        {unit}
      </b>
    </div>
  );
}
function Plans() {
  const [who, pick] = useState(0);
  const vals = [
      [50, 70, 82],
      [37, 48, 79],
    ][who],
    errors = [
      [3, 3, 1],
      [7, 5, 1],
    ][who];
  return (
    <figure>
      <h3>Who went on to higher education by age 20?</h3>
      <Metrics
        label="Whose forecast at age 13"
        current={who}
        onPick={pick}
        items={['Young person', 'Parent or caregiver'].map((label, i) => ({
          label,
          value: (i ? 42 : 32) + ' points',
          note: 'Gap between the two outer groups',
        }))}
      />
      <div className="hundreds">
        {['Leaving Cert or less', 'Non-degree qualification', 'Degree or higher'].map((n, i) => (
          <div
            key={n}
            {...mark(n + ' expected at 13\n' + vals[i] + '% took part by 20 · ±' + errors[i] + ' points')}
          >
            <span>{n}</span>
            <strong>{vals[i]}%</strong>
            <div>
              {Array.from({ length: 100 }, (_, j) => (
                <i key={j} className={j < vals[i] ? 'lit' : ''} />
              ))}
            </div>
          </div>
        ))}
      </div>
      <figcaption>
        Each dot represents one percentage point within a group defined by the qualification expected at 13.
        Blue shows participation by 20, including courses left early. These are separate groups, not stages of
        a journey. Growing Up in Ireland, figure 3.5.
      </figcaption>
    </figure>
  );
}
function Atlas() {
  const [t, set] = useState(2),
    [selected, select] = useState('Leitrim');
  const value = (d) => (t === 3 ? rate(d, 2) - rate(d, 0) : rate(d, t));
  const unit = t === 3 ? ' pp' : '%',
    label = (d) => fmt(value(d)) + unit;
  const scale = t === 3 ? [8.5, 9.5, 10, 10.5] : [30, 35, 40, 45];
  const paint = (d) => blue(1 + scale.filter((x) => value(d) >= x).length);
  const rows = [...counties].sort((a, b) => value(b) - value(a)),
    focus = rows.find((d) => d.name === selected);
  const tip = (d) =>
    d.name +
    ' · ' +
    label(d) +
    '\n' +
    (t === 3 ? 'Change, 2011–22' : num(d.rows[t][0]) + ' of ' + num(d.rows[t][1]) + ' residents in scope');
  return (
    <figure>
      <h3>Third-level attainment among residents who finished full-time education</h3>
      <Metrics
        label="Census year or change"
        current={t}
        onPick={set}
        items={[...years, '2011–22'].map((y, i) => ({
          label: String(y),
          value: i === 3 ? '+' + fmt(rate(state, 2) - rate(state, 0)) + ' pp' : pct(rate(state, i)),
          note: i === 3 ? 'National change' : 'State · age 15+',
        }))}
      />
      <div className="map-body">
        <div>
          <svg
            viewBox="-12 -10 1024 1300"
            aria-label="Ireland, 26 counties. Select a county in the table for exact figures."
            role="img"
          >
            {bounds.map((b) => {
              let d = rows.find((d) => d.name === b.n);
              return (
                <path
                  d={b.d}
                  key={b.n}
                  fill={d ? paint(d) : 'var(--ni)'}
                  stroke="var(--page)"
                  strokeWidth={2}
                  data-detail={d ? tip(d) : 'Northern Ireland · outside coverage'}
                  onClick={() => d && select(b.n)}
                  style={{ cursor: d ? 'pointer' : 'default' }}
                />
              );
            })}
            {[7, 3].map((w) => (
              <path
                key={w}
                d={bounds.find((b) => b.n === selected).d}
                strokeWidth={w}
                stroke={w === 7 ? 'var(--page)' : 'var(--ink)'}
                fill="none"
                pointerEvents="none"
              />
            ))}
          </svg>
          <div className="scale">
            {['<' + scale[0], ...scale.map((n) => '≥' + n)].map((s, i) => (
              <span key={s}>
                <i style={{ background: blue(i + 1) }} />
                {s}
                {unit}
              </span>
            ))}
          </div>
        </div>
        <div>
          <div className="readout" aria-live="polite">
            <h3>
              {selected} · {label(focus)}
            </h3>
            <span>
              {t === 3
                ? pct(rate(focus, 0)) + ' in 2011 to ' + pct(rate(focus, 2)) + ' in 2022'
                : num(focus.rows[t][0]) + ' of ' + num(focus.rows[t][1]) + ' residents in scope'}{' '}
              · rank {rows.indexOf(focus) + 1} of 26
            </span>
          </div>
          <div className="rankings" tabIndex={0} role="region" aria-label="All counties by selected measure">
            <table>
              <thead>
                <tr>
                  <th>County</th>
                  {[...years, 'Δ pp'].map((y, i) => (
                    <th key={y} className={i === t ? 'sorted' : ''}>
                      {y}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map((d) => (
                  <tr key={d.name} className={d === focus ? 'over' : ''} onClick={() => select(d.name)}>
                    <td>
                      <button data-detail={tip(d)} onFocus={() => select(d.name)}>
                        <i style={{ background: paint(d) }} />
                        {d.name}
                      </button>
                    </td>
                    {years.map((y, i) => (
                      <td key={y} className={i === t ? 'sorted' : ''}>
                        {pct(rate(d, i))}
                      </td>
                    ))}
                    <td className={t === 3 ? 'sorted' : ''}>+{fmt(rate(d, 2) - rate(d, 0))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
      <figcaption>
        Select a census or the change in percentage points (pp), then choose a county. Darker blue in light
        mode and lighter blue in dark mode indicate higher values. Northern Ireland is outside the census.
        Source · CSO F8038, NextStepUni calculations.
      </figcaption>
    </figure>
  );
}
function Zoom() {
  const [known, change] = useState(false);
  const series = [counties, areas.filter((a) => dub.includes(a.name)), areas];
  return (
    <figure>
      <div className="toolrow">
        <h3>How much does the boundary matter?</h3>
        <label className="switch">
          <input type="checkbox" checked={known} onChange={() => change(!known)} />
          Exclude unstated levels
        </label>
      </div>
      {series.map((list, i) => {
        const sorted = [...list].sort((a, b) => rate(a, 2, known) - rate(b, 2, known)),
          vs = sorted.map((a) => rate(a, 2, known)),
          tracks = [];
        return (
          <div className="strip" key={i}>
            <div>
              <b>{['26 counties', 'Dublin’s four local authorities', 'All 30 CSO areas'][i]}</b>
              <span>{fmt(range(vs))} points</span>
            </div>
            <svg
              viewBox="0 0 640 74"
              role="group"
              aria-label="2022 third-level share. Use arrow keys for each area."
            >
              {[30, 40, 50, 60, 70].map((x) => (
                <g key={x}>
                  <path d={'M' + (20 + (x - 30) * 15) + ' 0v48'} stroke="var(--line)" />
                  <text x={20 + (x - 30) * 15} y="67" textAnchor="middle" fill="var(--ink2)" fontSize="14">
                    {x}%
                  </text>
                </g>
              ))}
              {vs.map((v, j) => {
                let x = 20 + (v - 30) * 15;
                let lane = tracks.findIndex((prev) => x - prev > 9);
                if (lane < 0) lane = tracks.length;
                tracks[lane] = x;
                return (
                  <circle
                    key={sorted[j].name}
                    {...mark(
                      sorted[j].name +
                        ' · ' +
                        pct(v) +
                        '\n2022 · ' +
                        (known ? 'Known levels only' : 'All who finished education'),
                      j,
                    )}
                    cx={x}
                    cy={23 + [0, -9, 9, -18, 18][lane]}
                    r="4.3"
                    fill={
                      i === 1 || dub.includes(sorted[j].name) || sorted[j].name === 'Dublin'
                        ? blue(4)
                        : blue(2)
                    }
                  />
                );
              })}
            </svg>
            <small>
              {sorted[0].name} {pct(vs[0])} &nbsp; → &nbsp; {sorted.at(-1).name} {pct(vs.at(-1))}
            </small>
          </div>
        );
      })}
      <figcaption>
        One dot per area. Dublin is highlighted. The 30-area view splits Dublin into four and Galway into city
        and county. Switch off unstated responses to see how much the result depends on the denominator.
      </figcaption>
    </figure>
  );
}
const gui = 'https://www.esri.ie/system/files/publications/BKMNEXT420_0.pdf#page=72';
const census = (
  <>
    <p>
      <a href="https://data.cso.ie/table/F8038">CSO Census, F8038</a> · Both sexes, age 15+, all ages at which
      education ceased. We divide the third-level count by the sum of the five completed-education columns,
      including level not stated, following the{' '}
      <a href="https://www.cso.ie/en/releasesandpublications/ep/p-cpp8/censusofpopulation2022profile8-theirishlanguageandeducation/levelofeducation/">
        CSO’s published percentages
      </a>
      . Third level is a broad census category.
    </p>
    <p>
      We added counts across the four Dublin areas and the two Galway areas before dividing. Each of the 30
      areas contributes once. We checked all three years against the State totals and the published
      percentages. Changes use unrounded shares. County ranks ignore population size, while the national
      figure counts every resident in scope equally.{' '}
      <a href="/assets/research/the-geography-of-ambition/census.csv" download="Census comparisons.csv">
        Download all 171 rows, including the original areas and national totals
      </a>
      .
    </p>
  </>
);
export default function Report() {
  return (
    <article className="report-kit ch ambition">
      <ReportTips />
      <ReportOpening
        topic="Irish education  ·  December 2026"
        title={
          <>
            The geography
            <br />
            of ambition
          </>
        }
        deck="Two students can earn the same points and put different courses first. In Ireland, one clue lies in the distance from the school gate."
        art="/assets/research/the-geography-of-ambition/flight.png"
        chapters={sections}
      />
      <Chapter
        i={0}
        title="What never makes the list?"
        answer="Picture a student with a place in mind. Then the family checks the last bus home. By the time the CAO records a first preference, the course that started the conversation may have disappeared."
        notes={
          <>
            <p>
              Our opening example is illustrative. Judith Delaney and Paul Devereux,{' '}
              <a href="https://doi.org/10.1080/13504851.2024.2407996">Applied Economics Letters</a>, figures
              1–3. The <a href="https://docs.iza.org/dp17300.pdf#page=6">open paper</a> details the 124,703
              applicants aged 16–20 applying in the year they first sat the Leaving Cert, 2015–17. The
              researchers used road distance from school, without home addresses. They used the first Level 8
              choice when both lists were submitted.
            </p>
            <p>
              The model accounts for proximity to the other type of college, points, subjects, grades, common
              course requirements, school characteristics and area circumstances. It cannot fully account for
              household finances, tastes or the reasons families live where they do. University was a proxy
              for selectivity, including RCSI and two teacher training colleges. The{' '}
              <a href="https://hea.ie/policy/he-reform/technological-universities/">
                technological university reforms
              </a>{' '}
              changed that landscape from 2019. These estimates describe an earlier system.
            </p>
            <p>
              See also Delaney and Devereux,{' '}
              <a href="https://www.sciencedirect.com/science/article/pii/S0272775719308465">
                Economics of Education Review
              </a>
              . Even with similar grades and options, applicants from more advantaged schools were more likely
              to aim for selective programmes. The two papers address related questions and should not be
              counted as independent replications.
            </p>
          </>
        }
      >
        <figure>
          <h3>How the nearest university relates to a student’s first choice</h3>
          <p>
            Compare applicants whose schools were at least 95 km from a university with those within 6 km.
            After accounting for grades and other differences, the more distant group was less likely to
            choose a university.
          </p>
          <Bar
            label="University ranked first"
            n={14}
            unit=" pp lower"
            max={16}
            info="Among applicants · first preference"
          />
          <Bar
            label="University attended"
            n={6}
            unit=" pp lower"
            max={16}
            info="Among college entrants · institution attended"
            accent={false}
          />
          <figcaption>
            Adjusted differences in percentage points (pp), Ireland, 2015–17, before the first technological
            university. These are associations, and cannot establish cause. The second comparison only
            includes students who entered college. Subtracting these bars would give a misleading estimate of
            how many changed their minds. Source · Delaney and Devereux.
          </figcaption>
        </figure>
        <div className="essay">
          <p>
            The striking finding is what barely moved. Among applicants, distance had little relationship with
            going to college at all. It mattered which college they chose. A school could send the same
            proportion of students on to higher education every year and still miss this difference.
          </p>
          <p>
            The link between distance and the selectivity of the course students eventually entered was
            concentrated in the middle of the points distribution. That gives guidance teams a reason to look
            beyond the students chasing the highest points and those worried about getting an offer.
          </p>
        </div>
        <p className="take">
          A student who prefers a local course has made a choice. A student who never checked the alternative
          because they assumed the bus would leave too early has an unanswered question.
        </p>
      </Chapter>
      <Chapter
        i={1}
        title="How much can change after 13?"
        answer="Half of the young people who expected to finish with a Leaving Cert or less at 13 had taken part in higher education by 20. A guidance system that took their first answer as final would have missed them."
        notes={
          <>
            <p>
              O’Mahony and colleagues,{' '}
              <a href={gui}>Growing Up in Ireland, Cohort ’98, The Lives of 20-Year-Olds</a>, pp. 67–71.
              Figure 3.5 links earlier expectations to any subsequent higher education participation,
              including overseas study. Hover or focus for the reported margins of error. The groups differ in
              size. The percentages do not tell us how many of all college entrants changed direction.
            </p>
            <p>
              Emer Smyth, <a href="https://doi.org/10.1080/00131911.2018.1492518">Educational Review</a>,
              links expectations to family background, performance and settling into secondary school. The{' '}
              <a href="https://www.esri.ie/news/teenagers-and-parents-disagree-about-college-plans">
                ESRI summary
              </a>{' '}
              discusses teacher relationships. The chart and this paper draw on the same longitudinal study.
            </p>
            <p>
              McNamara and colleagues,{' '}
              <a href="https://www.esri.ie/system/files/publications/BKMNEXT397_0.pdf#page=93">
                The Lives of 17/18-Year-Olds
              </a>
              , figure 4.13. Ratings of help with career decisions measure perceived importance, not the
              effect of getting help.
            </p>
          </>
        }
      >
        <Plans />
        <div className="essay">
          <p>
            Switch to the adult’s forecast. Where a parent or caregiver expected a degree or more, 79% entered
            higher education. Where they expected a Leaving Cert or less, 37% did. Parents may know a great
            deal about their child’s strengths. They may also know which choices the household can afford.
          </p>
          <p>
            At 17 or 18, 57% rated their mother very important in career decisions. The corresponding figure
            for individual guidance sessions was 32%. A useful question for a school is what happens on the
            evening after the appointment, when a family sits down to work out whether the plan will hold.
          </p>
        </div>
      </Chapter>
      <Chapter
        i={2}
        title="Which places are changing fastest?"
        answer="Leitrim recorded the largest increase across the 26 counties, up 11.3 percentage points between 2011 and 2022. It still finished below the national share. A map of the latest year alone would miss that story."
        notes={
          <>
            {census}
            <p>
              © Central Statistics Office, Ireland, Census 2011, 2016 and 2022. Geography adapted from
              NextStepUni’s Around the Corner. Boundaries ©{' '}
              <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, ODbL. These
              are repeated cross-sections. No individual records have been linked.
            </p>
          </>
        }
      >
        <Atlas />
        <div className="essay">
          <p>
            All 26 counties gained ground. Yet only six exceeded the State figure in 2022. That is possible
            because Dublin, Cork and other populous counties have more influence on the national average than
            smaller counties do.
          </p>
          <p>
            Think of a young person who grows up in Donegal, studies in Galway and settles in Dublin. A census
            taken after the move records a third-level qualification in Dublin. Donegal’s teachers and family
            could have made the whole journey possible. This is why we cannot rank schools, or teenagers’
            ambition, using this map.
          </p>
        </div>
      </Chapter>
      <Chapter
        i={3}
        title="What does one colour hide?"
        answer="The gap inside Dublin was wider than the gap across all 26 counties. In 2022, South Dublin and Dún Laoghaire–Rathdown were 20.9 percentage points apart. The entire county map spanned 16.1."
        notes={
          <>
            {census}
            <p>
              The range is the highest share minus the lowest. It is sensitive to boundaries and extreme
              observations. The same Dublin residents appear in each view. These comparisons do not control
              for age structure, migration, housing markets or labour demand.
            </p>
            <p>
              In the alternative calculation we remove unstated education levels from the denominator. This
              assumes nothing about their actual qualifications. It is a sensitivity test. Within Dublin the
              range becomes 20.4 points, compared with 16.3 across counties.
            </p>
          </>
        }
      >
        <Zoom />
        <div className="essay">
          <p>
            Even the name at the bottom of the county table changes. In Longford, 3,645 of the 30,330
            residents in scope had no education level recorded. Exclude unstated levels and Longford moves
            above Monaghan. The larger Dublin gap survives the same test.
          </p>
          <p>
            Our recommendation is to use local patterns to decide where to ask better questions. Before
            allocating support, ask students directly what they wanted to do, what they ruled out and why. A
            county average is too blunt to make that decision for them.
          </p>
        </div>
      </Chapter>
      <Chapter
        i={4}
        title="Would more encouragement help?"
        answer="In three Irish communities, most of the young people interviewed wanted higher education. Some were unsure they could afford it or would feel at home there. A talk about aiming higher could miss the problem entirely."
        notes={
          <>
            <p>
              Scanlon and colleagues,{' '}
              <a href="https://doi.org/10.1080/03323315.2019.1611467">Irish Educational Studies</a>, 2019.
              Interviews and focus groups involved 70 students and 25 parents. Their accounts identify
              possible barriers and cannot estimate national prevalence.
            </p>
            <p>
              Cullinan, Flannery, Walsh and McCoy,{' '}
              <a href="https://www.esri.ie/system/files?file=media%2Ffile-uploads%2F2015-07%2FJACB201317.pdf#page=25">
                The Economic and Social Review
              </a>
              , 2013, table 5. Their adjusted professional versus semi-skilled or unskilled manual comparison
              uses father’s occupation and the 2007 School Leavers’ Survey. At 10 km the estimate meets the
              10% significance threshold only. At 30 and 50 km it meets the 5% threshold. These historic
              estimates are illustrative, with no test here of the difference between estimates.
            </p>
            <p>
              International sources ·{' '}
              <a href="https://pubmed.ncbi.nlm.nih.gov/26573863/">
                Australia, longitudinal study of 11,999 young people
              </a>{' '}
              · <a href="https://eric.ed.gov/?id=EJ729057">Frenette on distance and income in Canada</a> ·{' '}
              <a href="https://academic.oup.com/ej/article-abstract/133/653/1773/7055938">
                Breda and colleagues, The Economic Journal, France
              </a>{' '}
              ·{' '}
              <a href="https://doi.org/10.1002/pam.22115">
                Oreopoulos and Ford, Journal of Policy Analysis and Management
              </a>{' '}
              and{' '}
              <a href="https://www.povertyactionlab.org/evaluation/impact-school-application-support-college-application-and-enrollment-rates-canada">
                J-PAL’s Ontario trial summary
              </a>
              .
            </p>
          </>
        }
      >
        <figure>
          <h3>Does distance matter equally for every family?</h3>
          <p>
            An earlier Irish study compared young people from two occupational backgrounds. The estimated gap
            in higher education participation was larger further from the nearest higher education
            institution.
          </p>
          {[5.8, 10.1, 12.5].map((n, i) => (
            <Bar
              key={n}
              n={n}
              label={[10, 30, 50][i] + ' km away'}
              max={14}
              unit=" pp"
              info="Estimated participation gap by father’s occupational group"
            />
          ))}
          <figcaption>
            Professional minus semi-skilled or unskilled manual backgrounds, percentage points. Model
            estimates, 2007 school leavers. The 10 km estimate is less precise. This study includes school
            leavers outside the applicant pool in chapter one.
          </figcaption>
        </figure>
        <div className="essay">
          <p>
            <b>Australia and Canada.</b> Australian researchers following nearly 12,000 young people found
            that distance was associated with both expectations and entry, particularly for less advantaged
            students. Canadian research also found that living beyond commuting distance mattered more for
            families on lower incomes. Neither study tells us what an Irish bus pass would achieve.
          </p>
          <p>
            <b>France.</b> A field experiment brought women working in science into schools. One group that
            responded was high-achieving girls in their final year, who became more likely to enter selective,
            male-dominated STEM programmes. A carefully chosen visitor can help when a student is unsure who
            belongs on a course.
          </p>
        </div>
        <figure>
          <h3>Ontario put the application form on the classroom desk</h3>
          <p>
            In the first phase of a randomised trial across 86 schools, pupils received three workshops, help
            finding suitable programmes and completing applications, and fee waivers. Among all Grade 12
            pupils, applications moved far more than enrolment.
          </p>
          <Bar label="Applied" n={13.9} unit=" pp" max={16} info="Increase from 39.5% to 53.4%" />
          <Bar label="Enrolled" n={2.9} unit=" pp" max={16} info="Increase from 30.1% to 33.0%" />
          <figcaption>
            Phase I improvements over the comparison group. A shorter second phase with less tailored advice
            did not produce a detectable enrolment gain. Several features changed together, so we cannot
            isolate the contribution of any one component.
          </figcaption>
        </figure>
      </Chapter>
      <Chapter
        i={5}
        title="Give every student a second look."
        answer="Before the final application, give students one appointment devoted to a route they wanted and quietly dropped. If the obstacle is real, the school should know what it was. If it was a misunderstanding, there is still time to act."
        notes={
          <p>
            This is a proposal for evaluation. The{' '}
            <a href="https://hea.ie/policy/access-policy/path/">HEA’s PATH 3</a> provides a precedent for
            regional partnerships. We have no agreement with the HEA or participating schools. All proposed
            measures and the exercise below are NextStepUni’s own.
          </p>
        }
      >
        <div className="closing">
          <div>
            <h3>In third year</h3>
            <p>
              Ask what the student would like to try and what they expect to do. Keep both answers. Check
              subject requirements before the timetable closes.
            </p>
            <h3>In fifth year</h3>
            <p>
              Take one discarded option and test it together. Find a real Monday start time, the last return
              service and the weekly cost. Ask a current student about placements and late finishes.
            </p>
            <h3>In sixth year</h3>
            <p>
              Invite a parent or trusted adult. Compare the preferred route with one credible alternative,
              including a local apprenticeship or further education pathway. Give the student the final word.
            </p>
          </div>
          <Crew src="/assets/research/the-geography-of-ambition/plane.png" />
        </div>
        <figure>
          <h3>Which question would you bring to guidance?</h3>
          <Advice />
        </figure>
        <div className="essay">
          <p>
            <b>How to test it in Ireland.</b> Recruit schools through regional access partnerships. Pair
            similar schools by DEIS status, size and travel options, then randomly assign one per pair to
            start early. The others continue usual guidance before a later rollout. Use baseline data to
            decide how many schools are needed.
          </p>
          <p>
            <b>What would count as success?</b> Before the pilot, agree a primary measure. Six months after
            school, what share of all participating leavers have started a route they identified as acceptable
            before applications closed? Include work, training and further education. Publish follow-up rates,
            costs, unresolved barriers and uncertainty alongside the result.
          </p>
        </div>
        <p className="take">
          If the student checks the bus, talks to someone on the course and still chooses the local option,
          the appointment has done its job.
        </p>
      </Chapter>
      <details>
        <summary>Research method and downloads</summary>
        <p>
          NextStepUni Research · December 2026. A targeted review of Irish journal articles, official cohort
          reports, census data and selected international studies. We prioritised studies that distinguish
          intentions, applications and participation, plus trials that tested a practical response. This is a
          narrative review, with no pooled effect estimate. Each exhibit links to its evidence under Sources
          and context.
        </p>
        <p>
          Chapters 3 and 4 are our calculations. The other exhibits redraw published statistics. There is no
          linked national dataset in this analysis following the same child from their address through their
          CAO choices. We cannot quantify the share of ambition explained by place.
        </p>
        {census}
      </details>
    </article>
  );
}
function Advice() {
  const [i, set] = useState(0);
  return (
    <>
      <div className="options">
        {['Travel', 'Money', 'Belonging', 'Entry routes'].map((l, j) => (
          <button key={l} aria-pressed={i === j} onClick={() => set(j)}>
            {l}
          </button>
        ))}
      </div>
      <p aria-live="polite">
        {
          [
            '“Could we check the first and last bus against a real first-year timetable, including a lab or placement day?”',
            '“What would I have to pay before the first week, and when would any support actually arrive?”',
            '“Can I speak to somebody who came from a school like mine about their first month there?”',
            '“If I miss a subject requirement, what other route leads to the work I want, and what would I need to progress?”',
          ][i]
        }
      </p>
    </>
  );
}
