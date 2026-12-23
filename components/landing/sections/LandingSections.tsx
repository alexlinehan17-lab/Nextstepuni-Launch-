import React, { useState } from 'react';
import { Plus } from 'lucide-react';
import { HIGHER_POINTS } from '../../subjectData';
import { MarkBankExample } from './MarkBankExample';
import { ResearchExample } from './ResearchExample';
import '../landing-sections.css';
import '../landing-practice.css';

function Crew({ drawing }: { drawing: string }) {
  return <img loading="lazy" alt="" width="182" height="182" src={`/assets/dark/star-crew/${drawing}.png`} />;
}

// Examples use the first two O*NET interest codes. Future Finder uses the full profile.
const careers = [
  {
    traits: [
      ['Realistic', 'Working with equipment', 'subjects/engineering'],
      ['Artistic', 'Creating something original', 'subjects/art'],
    ],
    title: 'Sound engineering',
    description: 'Why does the same band sound different in two rooms? A sound engineer positions the microphones and mixes the tracks to give each instrument its place.',
    activity: 'Record the same piece of music in two rooms. Listen back with headphones. Which room would you pick for the recording, and why?',
  },
  {
    traits: [
      ['Social', 'Helping people', 'personal/09-hugger'],
      ['Investigative', 'Looking for patterns', 'companions/thinker'],
    ],
    title: 'Speech and language therapy',
    description: 'Why might a child find some sounds easier than others? A speech and language therapist listens for patterns, then works with the child to practise those sounds.',
    activity: 'Say “tea” and “key” slowly. Where does your tongue touch the roof of your mouth? How would you describe the difference to someone else?',
  },
  {
    traits: [
      ['Enterprising', 'Leading a team', 'subjects/business'],
      ['Conventional', 'Organising details', 'subjects/accounting'],
    ],
    title: 'Event planning',
    description: 'The school concert starts at seven. Who needs to be there at four? An event planner gets people on board and works out the timings, costs and jobs for the day.',
    activity: 'Work backwards from the first song. Write down three things that have to happen before the doors open. Who would you ask to help with each one?',
  },
];

export function CareerInterests() {
  const [index, selectPair] = useState(0);
  const career = careers[index];
  return (
    <section className="nsuExample nsuCareers" aria-labelledby="career-heading">
      <h2 id="career-heading">Where could your interests take you?</h2>
      <p className="nsuText">Future Finder looks at six types of interests, known as RIASEC. Pick a pair to see how they can come together in a job.</p>
      <div className="nsuSwitch" role="group" aria-label="RIASEC interest pairs">
        {careers.map(({ traits, title }, i) => (
          <button key={title} type="button" aria-pressed={i === index} onClick={() => selectPair(i)}>
            {traits[0][0]} + {traits[1][0]}
          </button>
        ))}
      </div>
      <div className="nsuColumns nsuPair" aria-live="polite">
        <div className="nsuTraits">
          {career.traits.map(([name, activity, drawing], i) => (
            <React.Fragment key={name}>
              {i === 1 && <Plus size={27} aria-hidden="true" />}
              <figure>
                <Crew drawing={drawing} />
                <figcaption>{name}<small>{activity}</small></figcaption>
              </figure>
            </React.Fragment>
          ))}
        </div>
        <div>
          <h3>{career.title}</h3>
          <p className="nsuText">{career.description}</p>
          <details key={career.title}>
            <summary>Try it yourself <Plus size={18} aria-hidden="true" /></summary>
            <p>{career.activity}</p>
          </details>
        </div>
      </div>
    </section>
  );
}

const grades = [7, 6, 5, 4, 3, 2, 1];

export function PointsExample() {
  const [biology, setBiology] = useState(6);
  const results = { Maths: 4, English: 2, Music: 3, Irish: 4, Geography: 4, French: 5, Biology: biology };
  const rows = Object.entries(results).map(([name, grade]) => ({
    name, grade, score: HIGHER_POINTS['H' + grade] + (name === 'Maths' ? 25 : 0),
  }));
  const lowest = rows.reduce((a, b) => a.score < b.score ? a : b);
  const total = rows.reduce((sum, row) => sum + row.score, 0) - lowest.score;
  const caption = biology === results.French
    ? 'Biology and French are tied. Only one counts.'
    : lowest.name === 'Biology'
      ? 'French still scores more than Biology.'
      : `Biology replaces French. That’s ${total - 444} more points than at H6.`;

  return (
    <section className="nsuExample nsuColumns" aria-labelledby="points-heading">
      <div>
        <h2 id="points-heading">What if my grade goes up?</h2>
        <p className="nsuText">Try changing one student’s Higher Level Biology grade. Watch which six results count towards their CAO points.</p>
        <div className="nsuSwitch nsuGrades" role="group" aria-label="Biology grade">
          {grades.map(grade => (
            <button type="button" key={grade} onClick={() => setBiology(grade)} aria-pressed={grade === biology}>H{grade}</button>
          ))}
        </div>
        <div className="nsuTotal" aria-live="polite" aria-atomic="true">
          <strong>{total} <span>points</span></strong>
          <p>{caption}</p>
        </div>
      </div>
      <div className="nsuResults">
        <table aria-label="Example Higher Level results">
          <thead><tr><th>Higher Level</th><th>Grade</th><th>Points</th></tr></thead>
          <tbody>
            {rows.map(row => (
              <tr key={row.name} className={row === lowest ? 'nsuDropped' : undefined}>
                <th scope="row">{row.name}{row === lowest && <small>Left out</small>}</th>
                <td>H{row.grade}</td><td>{row.score}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p>Maths includes 25 bonus points.<br />Example using the <a href="https://www.cao.ie/index.php?page=scoring&s=lcepointsgrid">CAO</a> points table.</p>
      </div>
    </section>
  );
}

// Keep each hands-on example with the tool it demonstrates.
export function ToolExample({ id, full }: { id: string; full: boolean }) {
  const example = id === 'markbank' ? <MarkBankExample /> : id === 'passport' ? <PointsExample />
    : id === 'futurefinder' ? <CareerInterests /> : id === 'planner' ? <ResearchExample startAt={1} /> : null;
  return example ? <div className="nsuExamples" inert={full}>{example}</div> : null;
}
