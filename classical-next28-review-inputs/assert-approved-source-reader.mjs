/* global document, getComputedStyle */
import assert from 'node:assert/strict';

// CSS serializes declared weight ranges, not the glyph's selected weight.
export const includesRegularWeight = weight => {
  if (weight === 'normal') return true;
  const numbers = weight.trim().split(/\s+/).map(Number);
  return numbers.every(Number.isFinite) && (numbers.length === 1
    ? numbers[0] === 400 : numbers.length === 2 && numbers[0] <= 400 && numbers[1] >= 400);
};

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
  assert.ok(actual.loadedFaces.some(face => face.family === 'ABC Diatype' && face.style === 'normal' && includesRegularWeight(face.weight)), `${name}: actual Regular font loaded: ${JSON.stringify(actual.loadedFaces)}`);
  assert.equal(actual.headingSize, '17px', `${name}: approved reader heading`);
  assert.equal(actual.closeFirst, true, `${name}: one leave control first`);
  assert.ok(actual.closeLeft < actual.headingLeft, `${name}: close at top left`);
  assert.ok(actual.closeWidth >= 44 && actual.closeHeight >= 44, `${name}: touch target`);
  return actual;
}
