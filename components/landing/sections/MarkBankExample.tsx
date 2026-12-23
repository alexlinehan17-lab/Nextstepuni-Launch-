import React, { useEffect, useRef, useState } from 'react';
import { Checkbox } from '../../approved-ui-runtime';

// SEC, Leaving Certificate Biology 2024, Higher Level, Section C.
// Each of these short parts has a single three-mark point.
const questions = [
  { ref: '11 (a) (i)', prompt: 'What is meant by the term pollination?', point: 'Transfer of pollen from anther to stigma' },
  { ref: '12 (c) (ii)', prompt: 'What is meant by the term producer?', point: 'Organism that makes its own food.' },
  { ref: '14 (b) (iv)', prompt: 'Some bacteria are pathogenic. Explain the term pathogenic.', point: 'Disease causing' },
];
const ratings = ['Missed it', 'Shaky', 'Got it'] as const;
type Question = typeof questions[number];
type Result = { question: Question; score: number; rating: typeof ratings[number] };

function PracticeQuestion({ question, last, onFinish }: {
  question: Question;
  last: boolean;
  onFinish: (result: Result) => void;
}) {
  const [revealed, reveal] = useState(false);
  const [checked, setChecked] = useState(false);
  const [rating, rate] = useState<Result['rating']>();
  const heading = useRef<HTMLHeadingElement>(null);
  const scheme = useRef<HTMLDivElement>(null);
  const score = checked ? 3 : 0;

  useEffect(() => {
    if (!revealed) return;
    heading.current?.focus({ preventScroll: true });
    const panel = scheme.current;
    if (!panel) return;
    // Keep the answer still unless the marking controls would open below the fold.
    const bottom = panel.getBoundingClientRect().top + panel.scrollHeight;
    if (bottom > window.innerHeight - 16) {
      panel.scrollIntoView({
        block: 'nearest',
        behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
      });
    }
  }, [revealed]);

  return (
    <>
      <div className="nsuQuestionRef"><span>2024 · Q{question.ref}</span><span>3 marks</span></div>
      <h3 id="practice-prompt" tabIndex={-1}>{question.prompt}</h3>
      <label className="nsuAnswer">Your answer
        <textarea readOnly={revealed} aria-describedby="practice-prompt" rows={3} placeholder="You can also work on paper." />
      </label>
      <div className="nsuReveal" data-open={revealed}>
        <button type="button" className="nsuAction nsuShow" inert={revealed}
          onClick={() => reveal(true)}>Reveal the marking scheme</button>
        <div className="nsuUnfold" inert={!revealed}>
          <div className="nsuClip">
            {revealed && (
              <div ref={scheme} className="nsuScheme">
                <h4 ref={heading} tabIndex={-1}>Marking scheme <span aria-live="polite">{score} / 3</span></h4>
                <p>Tick the point if you included it in your answer.</p>
                <div className="nsu-kobra">
                  <label className="nsuMarkPoint" data-claimed={checked}>
                    <Checkbox checked={checked} onCheckedChange={setChecked} aria-label={question.point} />
                    <span>{question.point}</span><small>3 marks</small>
                  </label>
                </div>
                <p className="nsuSource">© State Examinations Commission, Biology 2024</p>
                <h4 id="practice-rating">How did that feel?</h4>
                <div role="group" aria-labelledby="practice-rating" className="nsuRating">
                  {ratings.map(option => (
                    <button key={option} type="button" className="nsuAction" aria-pressed={option === rating}
                      onClick={() => rate(option)}>{option}</button>
                  ))}
                </div>
                <button type="button" className="nsuAction nsuAdvance" disabled={!rating}
                  onClick={() => rating && onFinish({ question, score, rating })}>
                  {last ? 'See my results' : 'Next question'}
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}

export function MarkBankExample() {
  const [round, setRound] = useState(questions);
  const [results, setResults] = useState<Result[]>([]);
  const card = useRef<HTMLDivElement>(null);
  const moveFocus = useRef(false);
  const current = round[results.length];
  const retry = results.filter(r => !r.score || r.rating !== 'Got it').map(r => r.question);

  useEffect(() => {
    if (moveFocus.current) {
      card.current?.querySelector('h3')?.focus();
      moveFocus.current = false;
    }
  }, [results]);

  function restart(next: Question[]) {
    moveFocus.current = true;
    setRound(next);
    setResults([]);
  }

  return (
    <section className="nsuExample nsuColumns nsuPractice" aria-labelledby="practice-heading">
      <div>
        <div className="nsuPracticeLabel">
          <img width="58" height="58" loading="lazy" src="/assets/dark/star-crew/subjects/biology.png" alt="" />
          Mark Bank
        </div>
        <h2 id="practice-heading">Would you get the marks?</h2>
        <p className="nsuText">Try a question from the Leaving Cert. Compare your answer with the marking scheme, then decide what you’d like to practise again.</p>
      </div>
      <div className="nsuQuestion" ref={card}>
        <div className="nsuSession">Biology · Higher Level
          {current && <span>{results.length + 1} of {round.length}</span>}
        </div>
        {current ? (
          <>
            <div className="nsuSteps" aria-hidden="true">
              {round.map((q, i) => <i key={q.ref} data-filled={i <= results.length} />)}
            </div>
            <PracticeQuestion key={current.ref} question={current} last={results.length === round.length - 1}
              onFinish={result => { moveFocus.current = true; setResults([...results, result]); }} />
          </>
        ) : (
          <>
            <h3 tabIndex={-1}>{results.reduce((sum, r) => sum + r.score, 0)} out of {results.length * 3} marks</h3>
            <p>{retry.length ? 'Try the questions you missed or felt unsure about again.' : 'You included every marking point and felt confident on each one.'}</p>
            <ul>
              {results.map(({ question, rating, score }) => (
                <li key={question.ref}>Q{question.ref} <span>{rating}</span><b>{score} / 3</b></li>
              ))}
            </ul>
            {retry.length > 0 && (
              <button type="button" className="nsuAction nsuAdvance" onClick={() => restart(retry)}>Practise again ({retry.length})</button>
            )}
            <button type="button" className="nsuAction" onClick={() => restart(questions)}>Start over</button>
          </>
        )}
      </div>
    </section>
  );
}
