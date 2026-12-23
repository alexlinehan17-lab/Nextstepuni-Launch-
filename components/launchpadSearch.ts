export const PRACTICE_TOOL_IDS = new Set(['mark-bank', 'listening-studio', 'paper-trail', 'topic-atlas', 'command-word-reflex']);
const aliases: Record<string, string> = {
  'paper-trail': 'past papers exam questions marking schemes SEC',
  'topic-atlas': 'past papers topics exam questions',
  'mark-bank': 'exam practice questions flashcards spaced repetition revise revision',
  'listening-studio': 'aural listening comprehension recording cluastuiscint tape music excerpts',
  planner: 'weekly study plan schedule calendar timetable',
  'war-room': 'priorities prioritise',
  comeback: 'fallen behind restart catch up',
  'coursework-companion': 'coursework projects portfolio evidence research sources feedback teacher brief investigation',
  'college-compass': 'college applications CAO deadlines',
  'points-passport': 'CAO',
  'future-finder-revamped': 'careers jobs college courses',
};
export function matchesToolSearch(tool: { id: string; title: string; description: string; tag: string }, query: string): boolean {
  const searchable = `${tool.title} ${tool.description} ${tool.tag} ${aliases[tool.id] ?? ''}`.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  return query.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim().split(/\s+/).every(word => searchable.includes(word));
}
