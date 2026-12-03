/** Validate the endpoint coordinates consumed by SourceMaterialReader/CropView.
 * Empty regions retain the reader's existing full-page behaviour. Page-tagged
 * crops may deliberately select only some of the source's listed pages. */
export function sourceMaterialRegionsFault(source, field = 'sourceMaterial') {
  const regions = source?.regions;
  if (regions === undefined) return null;
  if (!Array.isArray(regions)) return `${field}.regions must be an array`;
  if (!regions.length) return null;
  const pages = source.pages;
  if (!Array.isArray(pages) || !pages.length
      || pages.some(page => !Number.isInteger(page) || page < 1)) {
    return `${field}.pages must contain one-based page numbers for its regions`;
  }
  const positional = Array.isArray(regions[0]);
  if (positional && regions.length > pages.length) {
    return `${field}.regions has more positional crops than pages`;
  }
  for (const [index, region] of regions.entries()) {
    const name = `${field}.regions[${index}]`;
    if (Array.isArray(region) !== positional) {
      return `${name} mixes positional and page-tagged regions`;
    }
    if (!positional && (!region || typeof region !== 'object'
        || !Number.isInteger(region.p) || !pages.includes(region.p))) {
      return `${name}.p must name a page in ${field}.pages`;
    }
    const rect = positional ? region : region.r;
    if (!Array.isArray(rect) || rect.length !== 4
        || rect.some(value => !Number.isFinite(value) || value < 0 || value > 1)) {
      return `${name} must contain four finite endpoint coordinates between 0 and 1`;
    }
    if (rect[0] >= rect[2] || rect[1] >= rect[3]) {
      return `${name} must use [x0, y0, x1, y1] with positive width and height`;
    }
    if (!positional && region.rotate !== undefined && ![0, 90, 180, 270].includes(region.rotate)) {
      return `${name}.rotate must be 0, 90, 180 or 270`;
    }
  }
  return null;
}
