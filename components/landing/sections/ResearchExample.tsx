import React, { useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { RESEARCH_ENTRIES } from '../../research/entries';
import { ReportCover } from '../../research/ReportCover';

const tools = [
  {
    title: 'Mark Bank',
    question: 'Why do you answer first?',
    body: 'In a study, university students read a passage and then either read it again or tried to recall it. A week later, the recall group remembered more.',
    check: 'Mark Bank lets you try the question before you see the scheme. We check the marking points and marks available against the official exam scheme.',
    trial: 'Give students equal time with Mark Bank or their notes. A week later, compare their scores on new questions and ask how sure they felt about each answer.',
  },
  {
    title: 'Planner',
    question: 'Why come back to a topic?',
    body: 'A review of 317 experiments found that the best gap between study sessions depends on how long you need to remember the material.',
    check: 'The Planner lets you spread work across the week. We test that it saves your study times and days off, including changes you make midweek.',
    trial: 'Compare the Planner with students’ usual timetables. Track which sessions they finish and what they can recall at the end of the month.',
  },
  {
    title: 'Future Finder',
    question: 'Why start with interests?',
    body: 'Holland’s RIASEC model describes six kinds of work people enjoy. Future Finder uses the full pattern of your interests to suggest courses to explore.',
    check: 'We test the matching calculation with known interest profiles. We check course entry requirements separately from interest fit.',
    trial: 'Ask students to explain their shortlist before and after using Future Finder. Have guidance counsellors review the matches and flag missing options.',
  },
] as const;

function RecallStudy() {
  const [delayed, setDelayed] = useState(true);
  const values = delayed ? [40, 61] : [83, 71];
  return (
    <>
      <div className="nsuSwitch nsuDelay" role="group" aria-label="Time until the memory test">
        <button type="button" aria-pressed={!delayed} onClick={() => setDelayed(false)}>After 5 minutes</button>
        <button type="button" aria-pressed={delayed} onClick={() => setDelayed(true)}>After a week</button>
      </div>
      <div className="nsuScores" aria-live="polite" aria-atomic="true">
        {['Read four times', 'Read once, recalled three times'].map((group, i) => (
          <div key={group}>
            <div>{group}<b>{values[i]}%</b></div>
            <div className="nsuScoreBar"><i style={{ width: values[i] + '%' }} /></div>
          </div>
        ))}
      </div>
      <p className="nsuSource">Share of ideas recalled · <a href="https://doi.org/10.1111/j.1467-9280.2006.01693.x" target="_blank" rel="noopener noreferrer">Roediger &amp; Karpicke, 2006</a>, experiment 2</p>
    </>
  );
}

function SpacingStudy() {
  return (
    <>
      <div className="nsuSpacing" role="group" aria-label="Example plan for Biology">
        {[['Mon','Recall'], ['Tue','–'], ['Wed','–'], ['Thu','Retry'], ['Fri','Test']].map(([day, task]) => (
          <div key={day}><span>{day}</span><b>{task}</b></div>
        ))}
      </div>
      <p className="nsuSource">A sample week · Spacing research by <a href="https://pubmed.ncbi.nlm.nih.gov/16719566/" target="_blank" rel="noopener noreferrer">Cepeda et al., 2006</a></p>
    </>
  );
}

function InterestsStudy() {
  return (
    <>
      <div className="nsuInterestKey">
        {['Realistic', 'Investigative', 'Artistic', 'Social', 'Enterprising', 'Conventional'].map(name => (
          <div key={name}><b aria-hidden="true">{name[0]}</b>{name}</div>
        ))}
      </div>
      <p className="nsuSource"><a href="https://www.onetcenter.org/IP.html" target="_blank" rel="noopener noreferrer">The research behind the O*NET Interest Profiler</a></p>
    </>
  );
}

export function ResearchExample({ researchUrl = '/research', startAt = 0 }: { researchUrl?: string; startAt?: 0 | 1 | 2 }) {
  const [tool, selectTool] = useState<typeof tools[number]>(tools[startAt]);
  return (
    <section className="nsuExample nsuColumns nsuInquiry" aria-labelledby="research-heading">
      <div>
        <h2 id="research-heading">What’s the evidence?</h2>
        <p className="nsuText">Can you remember more a week later? Can you explain why a course suits you? See the research behind each tool, what we check before launch and how we propose to test it with students.</p>
        <a className="nsuAction nsuLibrary" href={researchUrl}>Explore our research <ArrowUpRight size={18} aria-hidden="true" /></a>
      </div>
      <div className="nsuEvidence">
        <div className="nsuSwitch nsuTools" role="group" aria-label="Research by tool">
          {tools.map(t => (
            <button type="button" key={t.title} aria-pressed={tool === t} onClick={() => selectTool(t)}>{t.title}</button>
          ))}
        </div>
        <h3 aria-live="polite">{tool.question}</h3>
        <p>{tool.body}</p>
        {tool.title === 'Mark Bank' && <RecallStudy />}
        {tool.title === 'Planner' && <SpacingStudy />}
        {tool.title === 'Future Finder' && <InterestsStudy />}
        <div className="nsuCheck"><h4>What we check</h4><p>{tool.check}</p></div>
        <div className="nsuCheck"><h4>Proposed student trial</h4><p>{tool.trial}</p></div>
      </div>
      <a className="nsuReport" href={researchUrl + '/around-the-corner'}>
        <ReportCover cover={RESEARCH_ENTRIES.find(entry => entry.href === '/research/around-the-corner')!.cover} alt="" width={90} height={113} />
        <span><small>Our research in Ireland</small><strong>Around the corner, out of reach</strong>
          <span>How far are Irish secondary schools from the nearest grind school?</span>
        </span>
        <ArrowUpRight size={18} aria-hidden="true" />
      </a>
    </section>
  );
}
