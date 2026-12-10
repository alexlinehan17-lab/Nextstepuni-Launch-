/* global document, getComputedStyle */
import assert from 'node:assert/strict';

// Check the actual rendered reader, including CSS import and navigation order.
export async function assertApprovedSourceReader(page, name) {
  await page.evaluate(() => document.fonts.ready);
  const actual = await page.evaluate(() => {
    const header = document.querySelector('.mb-source-reader-header');
    const heading = header.querySelector('h2');
    const close = header.querySelector('.mb-source-reader-close');
    const text = header.querySelector('.mb-source-reader-heading');
    return {
      family: getComputedStyle(heading).fontFamily,
      loadedFaces: [...document.fonts].filter(face => face.status === 'loaded')
        .map(face => ({ family: face.family.replace(/["']/g, ''), weight: face.weight, style: face.style })),
      headingSize: getComputedStyle(heading).fontSize,
      closeFirst: header.firstElementChild === close,
      closeLeft: close.getBoundingClientRect().left,
      headingLeft: text.getBoundingClientRect().left,
      closeWidth: close.getBoundingClientRect().width,
      closeHeight: close.getBoundingClientRect().height,
    };
  });
  assert.match(actual.family, /ABC Diatype/, `${name}: approved reader typeface`);
  assert.ok(actual.loadedFaces.some(face => {
    const weights = face.weight === 'normal' ? [400] : face.weight.split(/\s+/).map(Number);
    return face.family === 'ABC Diatype' && face.style === 'normal'
      && weights.every(Number.isFinite) && weights.length >= 1 && weights.length <= 2
      && Math.min(...weights) <= 400 && Math.max(...weights) >= 400;
  }),
    `${name}: real Regular face loaded, not merely named before a fallback`);
  assert.equal(actual.headingSize, '17px', `${name}: approved reader heading`);
  assert.equal(actual.closeFirst, true, `${name}: one leave control first`);
  assert.ok(actual.closeLeft < actual.headingLeft, `${name}: close at top left`);
  assert.ok(actual.closeWidth >= 44 && actual.closeHeight >= 44, `${name}: touch target`);
  return actual;
}
