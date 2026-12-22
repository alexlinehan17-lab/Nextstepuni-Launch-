import React from 'react';
import { ArrowLeft, Plus } from 'lucide-react';
import Waitlist, { betaMonth } from '../Waitlist';

const questions = [
  [
    'Who is Nextstepuni for?',
    'Nextstepuni is for second-level students in Ireland. You can plan your study, practise exam questions and explore courses and careers after school.',
  ],
  [
    'Can I try the tools without an account?',
    'Yes. You can try all seven tools on the homepage without signing in. Some previews use a sample student so you can explore a study plan or a set of results.',
  ],
  [
    'When can I start using the app?',
    `The public beta opens in ${betaMonth}. You can try the tools on the homepage in the meantime.`,
  ],
  [
    'What happens when I join the waitlist?',
    'We’ll email you when the public beta opens. All you need to give us is your email address. We won’t ask for your school, grades or subject choices.',
  ],
];

export default function FrequentlyAskedQuestions({ home }: { home: string }) {
  return (
    <main className="layout faqPage">
      <a className="faqBack" href={home}>
        <ArrowLeft size={17} aria-hidden="true" /> Back to Nextstepuni
      </a>
      <div className="faqContent">
        <h1>Frequently asked questions</h1>
        <div className="faqAnswers">
          {questions.map(([question, answer]) => (
            <details key={question}>
              <summary>{question}<Plus size={19} aria-hidden="true" /></summary>
              <p>{answer}</p>
            </details>
          ))}
        </div>
        <div className="introActions">
          <Waitlist />
        </div>
      </div>
    </main>
  );
}
