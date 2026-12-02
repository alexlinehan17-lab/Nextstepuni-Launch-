import { sourceBindingRegions } from './sourceBindingRegions.mjs';

/** Card crops may contain several panels on one page. Paper Trail combines
 * all those panels with the other tasks when opening the whole question. */
export function appliedPaperSources(task, cardId) {
  if (task.paperRegions?.length && !Array.isArray(task.paperRegions[0])) {
    const { regions } = sourceBindingRegions({ pages: task.paperPages, regions: task.paperRegions }, cardId);
    return task.paperPages.flatMap(page => regions.filter(region => region.p === page)
      .map(region => ({ page, region: region.r })));
  }
  return task.paperPages.map((page, index) => ({ page,
    region: task.paperRegions?.[index] ?? [0.05, 0.065, 0.96, 0.92] }));
}
