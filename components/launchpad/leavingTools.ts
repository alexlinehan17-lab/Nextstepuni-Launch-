/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Three tools are leaving the app for now (Alex, 24 and 25 November 2026: "We are going to remove the
 * catch up lane"; Your Possible Life: "we are removing this from the app for now"; "let's archive academic
 * journey simulator for now"). "Remove their doors, keep their code and data."
 *
 * War Room was on this list (the same message: "I think war room is redundant with my progress") and came
 * back on 4 December 2026, before the new design went live: "let's keep war room for now - Let's not get rid
 * in case students have stuff uploaded there." So War Room, and its Subject Coverage under the old name
 * `syllabus-xray`, keep every door they have today: the Launchpad's list, Meet the tools and Help me choose,
 * the command palette, a module's tool card, Home's "Pick up where you left off", and the counsellor's list
 * of tools to recommend. Do not put either id back here without Alex's word.
 *
 * Every door in the interface asks this list:
 * the Launchpad's list and its categories, Meet the tools and Help me choose, the command palette,
 * Home's "Pick up where you left off", a module's tool card, Future Finder's "Explore career paths".
 * Each tool's own address still opens it (`?view=innovation-zone&tool=catch-up-lane` and the like), its
 * code and tests are untouched, and nothing a student saved in it is touched. To bring a tool back,
 * take its id out of this list.
 *
 * The Workshop's six tools left on 29 November 2026 (Alex: "These are just not going to be a part of the new
 * app"): Diagram Vault, Answer Architect, Definition Drill, the Irish Oral Trainer, The Examiner's Chair and
 * the Junior Cycle Subject Explorer (the tool `future-finder`, which only a Junior Cycle student saw, as their
 * Future Finder on the Launchpad: "The junior cycle thing isn't too important right now - JC students are not
 * currently using the app"). Same rule: doors gone, code, data and addresses kept.
 */
export const LEAVING_TOOL_IDS: ReadonlySet<string> = new Set([
  'catch-up-lane',
  'your-possible-life',
  // Your Possible Life's old name (it redirects there).
  'career-paths',
  // The Academic Journey Simulator.
  'journey',
  // The Workshop's tools (29 Nov 2026).
  'diagram-vault',
  'answer-architect',
  'definition-drill',
  'oral-trainer',
  'examiners-chair',
  // The Junior Cycle Subject Explorer (Future Finder's Junior Cycle face).
  'future-finder',
]);

/** True for a tool whose doors are gone (it still opens from its own address). */
export function isLeavingTool(toolId: string | null | undefined): boolean {
  return Boolean(toolId && LEAVING_TOOL_IDS.has(toolId));
}
