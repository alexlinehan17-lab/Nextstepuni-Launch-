import React, { useState } from 'react';
import { ArrowLeft, ArrowRight, ArrowUpRight, Plus } from 'lucide-react';
import { CAO_COURSES } from '../../futureFinderData';
import { ATLAS_TOPICS_LIVE } from '../glass/AtlasGlass';
import Waitlist from '../Waitlist';
import '../school-preview.css';

const topics = [
  { label: 'Ecology', ask: 'Could you draw a food web and explain what the arrows mean?' },
  { label: 'Genetics', ask: 'Where did you get stuck when you tried the genetic cross?' },
  { label: 'Enzymes', ask: 'What would happen to the enzyme if we raised the temperature?' },
].map(topic => ({ ...topic, mode: ATLAS_TOPICS_LIVE.find(t => t.label === topic.label)!.id }));

const courses = [
  { code: 'GY350', ask: 'Which appeals to you more, writing a program or finding out how computers work?' },
  { code: 'DN200', ask: 'Which two areas of science would you most like to try in first year?' },
  { code: 'CK600', ask: 'What kind of problem would you like to solve as an engineer?' },
].map(({ code, ask }) => {
  const { title, institution } = CAO_COURSES.find(c => c.code === code)!;
  return { label: title, meta: institution + ' · ' + code, ask };
});

export function PreviewNav({ guidance, select, exploring = false, children }: {
  guidance: boolean;
  select: (next: boolean) => void;
  exploring?: boolean;
  children?: React.ReactNode;
}) {
  return (
    <div className="productNav">
      <div role="group" aria-label="See how it works">
        <button aria-pressed={!exploring && !guidance} onClick={() => select(false)}>Study</button>
        <button aria-pressed={!exploring && guidance} onClick={() => select(true)}>Guidance</button>
      </div>
      {children}
    </div>
  );
}

// These choices belong only to this illustration. They never enter a student record.
export function SchoolPreview({ guidance, suffix }: { guidance: boolean; suffix: string }) {
  const [topic, pickTopic] = useState(topics[0]);
  const [course, pickCourse] = useState(courses[0]);
  const example = guidance ? course : topic;
  const link = guidance ? '/tools/future-finder' + suffix
    : '/tools/topic-atlas' + (suffix ? suffix + '&' : '?') + 'mode=' + topic.mode;
  return (
    <div className="schoolPreview">
      <div className="studentSide">
        <div className="previewRole">Student view <span>· {guidance ? 'Future Finder' : 'Biology'}</span></div>
        <h2>{guidance ? 'Which course would you save?' : 'What felt hardest today?'}</h2>
        <p>{guidance
          ? 'Future Finder suggests courses based on your interests and values. Pick one to bring to a guidance meeting.'
          : 'At the end of a study session, pick the topic you found toughest. You can practise it again with real exam questions.'}</p>
        <div className="previewPicks" role="group" aria-label={guidance ? 'Sample course to save' : 'Hardest topic'}>
          {guidance
            ? courses.map(c => (
              <button key={c.label} aria-pressed={course === c} onClick={() => pickCourse(c)}>
                {c.label}
              </button>
            ))
            : topics.map(t => (
              <button key={t.label} aria-pressed={topic === t} onClick={() => pickTopic(t)}>
                {t.label}
              </button>
            ))}
        </div>
        <a className="previewLink" href={link}>
          {guidance ? 'Compare courses in Future Finder' : 'Practise ' + topic.label + ' in Topic Atlas'}
          <ArrowUpRight size={17} aria-hidden="true" />
        </a>
      </div>
      <div className="schoolSide">
        <ArrowRight className="previewArrow" size={23} aria-hidden="true" />
        <div className="previewRole">{guidance ? 'Guidance counsellor' : 'Teacher'} dashboard</div>
        <div className="previewRecord" aria-live="polite" aria-atomic="true">
          <div className="recordHeader">
            <img key={guidance ? 'finder' : 'study'} width="88" height="88" alt=""
              src={'/assets/dark/star-crew/' + (guidance ? 'companions/wayfinder' : 'subjects/biology') + '.png'} />
            <div>
              <span>{guidance ? 'Courses they saved' : 'Struggle areas'}</span>
              <h3 key={example.label}>{example.label}</h3>
              <small>{guidance ? course.meta : 'Biology · Higher Level'}</small>
            </div>
          </div>
          <div className="conversation">
            <span>{guidance ? 'What your counsellor might ask' : 'What your teacher might ask'}</span>
            <p key={example.label}>“{example.ask}”</p>
          </div>
        </div>
        <small>Example only · Nothing is shared with a school.</small>
      </div>
    </div>
  );
}

export function SchoolGuide({ home, suffix }: { home: string; suffix: string }) {
  const [guidance, select] = useState(false);
  return (
    <main className="layout">
      <div className="opening">
        <section className="guideIntro">
          <a href={home}><ArrowLeft size={16} />Back to Nextstepuni</a>
          <div>
            <h1>School dashboards</h1>
            <p>Teachers can see what students found difficult. Guidance counsellors can see courses students saved.
              Try a student choice below to see how it could shape the next conversation.</p>
          </div>
        </section>
      </div>
      <section className="product" aria-label="An example from the school dashboard">
        <PreviewNav guidance={guidance} select={select} />
        <SchoolPreview guidance={guidance} suffix={suffix} />
      </section>
      <div className="schoolDetails">
        <h2>What can staff see?</h2>
        <div>
          {[
            ['Practice', 'See who has been active this week and check each student’s progress. A quiet week might be a reason to check in before the next test.'],
            ['Subject health', 'Compare mock results by subject and level. Open a subject to see the spread of grades across the group.'],
            ['Student profiles', 'Read the topics a student found hardest alongside their recent results. For guidance meetings, start with their saved courses and discuss why they chose them.'],
          ].map(([label, text]) => <details key={label}>
            <summary>{label}<Plus size={18} aria-hidden="true" /></summary>
            <p>{text}</p>
          </details>)}
          <div className="introActions"><Waitlist /></div>
        </div>
      </div>
    </main>
  );
}
