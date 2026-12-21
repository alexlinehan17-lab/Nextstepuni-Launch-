import type { ToolIconKey } from '../../ToolIconBlob';
import type { PhoneLaunchpadTool } from '../../launchpad/PhoneLaunchpad';

type DemoTool = PhoneLaunchpadTool & { id: ToolIconKey; slug: string };

// The sample sixth year's Launchpad. Only an explicit preview can mount a
// tool, including when a visitor follows an old bookmark or a link in a tool.
function entry(id: ToolIconKey, title: string, description: string, tag: string, preview?: string): DemoTool {
  return {
    id, title, description, tag, slug: preview ?? id, pending: false,
    locked: !preview, lockedReason: preview ? undefined : 'Locked in demo',
  };
}

export const catalogue = [
  entry('planner', 'Planner & Study', 'Your day, in manageable blocks.', 'plan', 'planner'),
  entry('paper-trail', 'Paper Trail', 'Every SEC past paper and marking scheme, three taps away.', 'understand', 'paper-trail'),
  entry('future-finder-revamped', 'Future Finder', 'Start with your interests. Explore possible routes.', 'understand', 'future-finder'),
  entry('mark-bank', 'Mark Bank', 'Practise real exam questions, check each marking point and revisit tricky questions.', 'practice', 'mark-bank'),
  entry('listening-studio', 'Listening Studio', 'Play the exam recording beside the questions, then check each part against the marking scheme.', 'practice'),
  entry('war-room', 'War Room', 'See which topics need attention and decide where to spend your study time.', 'plan'),
  entry('comeback', 'Comeback Engine', 'Make a seven-day plan to catch up using your recent study pattern.', 'plan'),
  entry('points-passport', 'Points Passport', 'Your grades, points and possible next moves.', 'track', 'points-passport'),
  entry('college-compass', 'College Compass', 'Keep track of CAO, HEAR, DARE and scholarship deadlines as you apply for college.', 'plan'),
  entry('topic-atlas', 'Topic Atlas', 'Every question ever asked, mapped by topic. Drill any topic across every year.', 'understand', 'topic-atlas'),
  entry('command-word-reflex', 'Command-Word Reflex', 'Spot the command word in a real question and work out what the examiner wants.', 'understand'),
  entry('how-they-did-it', 'How They Did It', 'Meet people who started where you are and see the steps they took after school.', 'understand'),
  entry('coursework-companion', 'Coursework Studio', 'Keep your evidence together and plan the next step in your project.', 'understand'),
];

export const demoTool = (slug: string) => catalogue.find(tool => tool.slug === slug && !tool.locked);
