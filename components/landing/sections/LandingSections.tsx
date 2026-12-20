import React, { useState } from 'react';
import { CalendarDays, Plus } from 'lucide-react';
import { HIGHER_POINTS } from '../../subjectData';
import '../landing-sections.css';

const week = [
  ['Mon', 'Get started', '15 min', 'A Biology test on Friday.',
    'You have training on Wednesday. What can you do tonight? Start with a blank page and draw what you remember about photosynthesis.'],
  ['Tue', 'Check the gaps', '10 min', 'What did you leave out?',
    'Compare your drawing with your notes. Add the missing labels in a second colour, then cover them and try again.'],
  ['Wed', 'Football training', 'Day off', 'Wednesday is for training.',
    'Leave the books in your bag. You’ve already got a short session on Thursday to check what stuck.'],
  ['Thu', 'Try a question', '20 min', 'Can you explain it?',
    'Put the notes away. Explain where the oxygen in photosynthesis comes from. Check your answer against the marking scheme.'],
  ['Fri', 'Biology test', 'In class', 'Keep one thing from the test.',
    'After class, jot down the question you found hardest. That’s somewhere useful to start next week.'],
];

function Crew({ drawing }: { drawing: string }) {
  return <img loading="lazy" alt="" width="182" height="182" src={`/assets/dark/star-crew/${drawing}.png`} />;
}

export function SampleWeek() {
  const [day, selectDay] = useState(0);
  return (
    <section className="nsuExample nsuColumns" aria-label="A sample week in fifth year">
      <div>
        <p className="nsuLabel"><CalendarDays size={18} aria-hidden="true" /> Fifth year · A sample week</p>
        <div aria-live="polite" aria-atomic="true">
          <h2>{week[day][3]}</h2>
          <p className="nsuText">{week[day][4]}</p>
        </div>
        <p className="nsuHint">Pick a day to see the plan.</p>
      </div>
      <div className="nsuDiary" role="group" aria-label="Choose a day">
        <h3>This week <Crew drawing="subjects/biology" /></h3>
        {week.map(([name, task, duration], i) => (
          <button key={name} type="button" aria-pressed={i === day} onClick={() => selectDay(i)}>
            <small>{name}</small><span>{task}</span><small>{duration}</small>
          </button>
        ))}
      </div>
    </section>
  );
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

export default function LandingSections({ full }: { full: boolean }) {
  return (
    <div className="nsuExamples" inert={full}>
      <SampleWeek />
      <CareerInterests />
      <PointsExample />
    </div>
  );
}
