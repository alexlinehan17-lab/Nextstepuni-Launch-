/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Four tools are leaving the app for now (Alex, 24 and 25 November 2026: "We are going to remove the
 * catch up lane and I think war room is redundant with my progress"; Your Possible Life: "we are
 * removing this from the app for now"; "let's archive academic journey simulator for now").
 * "Remove their doors, keep their code and data." So every door in the interface asks this list:
 * the Launchpad's list and its categories, Meet the tools and Help me choose, the command palette,
 * Home's "Pick up where you left off", a module's tool card, Future Finder's "Explore career paths".
 * Each tool's own address still opens it (`?view=innovation-zone&tool=war-room` and the like), its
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
  'war-room',
  // War Room's Subject Coverage under its old name.
  'syllabus-xray',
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
