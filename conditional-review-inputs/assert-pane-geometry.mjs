/* global getComputedStyle, document, NodeFilter */
import assert from 'node:assert/strict';

// Executed in the browser. The approved mark buttons have a transparent ::after
// hit target inset by -4px; its 3px overhang beyond the 1px border is not ink.
export const inspectPaneGeometry = el => {
  const bounds = el.getBoundingClientRect();
  const overflow = [];
  const ellipsizedSourceLabels = [];
  for (const child of el.querySelectorAll('*')) {
    const r = child.getBoundingClientRect();
    if (r.width && r.height && (r.left < bounds.left - 1 || r.right > bounds.right + 1))
      overflow.push({ kind: 'element', tag: child.tagName, className: child.className, left: r.left, right: r.right });
  }
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const range = document.createRange(); range.selectNodeContents(walker.currentNode);
    for (const r of range.getClientRects()) if (r.width && r.height && (r.left < bounds.left - 1 || r.right > bounds.right + 1)) {
      const label = walker.currentNode.parentElement;
      const css = getComputedStyle(label), box = label.getBoundingClientRect();
      // Only this existing reader-button title is intentionally ellipsized.
      // Questions, original guidance and assessment instructions must fit in full.
      if (label.matches('.mb-source-material-copy > strong') && css.textOverflow === 'ellipsis'
        && css.overflowX === 'hidden' && css.whiteSpace === 'nowrap'
        && box.left >= bounds.left - 1 && box.right <= bounds.right + 1) {
        ellipsizedSourceLabels.push({ text: label.textContent, left: box.left, right: box.right });
      } else overflow.push({ kind: 'text', text: walker.currentNode.textContent, left: r.left, right: r.right });
    }
  }
  let transparentHitOverhang = 0;
  for (const button of el.querySelectorAll('.mb-mark-btn')) {
    const after = getComputedStyle(button, '::after');
    if (after.content === '""' && after.position === 'absolute' && after.right === '-4px'
      && after.backgroundColor === 'rgba(0, 0, 0, 0)' && after.borderRightWidth === '0px'
      && after.boxShadow === 'none') {
      const r = button.getBoundingClientRect();
      transparentHitOverhang = Math.max(transparentHitOverhang,
        r.right - parseFloat(getComputedStyle(button).borderRightWidth) + 4 - bounds.right);
    }
  }
  return { h: el.clientHeight, total: el.scrollHeight, w: el.clientWidth, sw: el.scrollWidth,
    overflowX: getComputedStyle(el).overflowX, overflow, transparentHitOverhang, ellipsizedSourceLabels };
};

export const assertPaneGeometry = (dim, selector, name) => {
  assert.deepEqual(dim.overflow, [], name + ': all visible controls and text stay within the pane');
  if (dim.sw > dim.w + 2) {
    assert.equal(selector, '.mb-scheme-pane', name + ': only the scheme has extended mark-button targets');
    assert.equal(dim.overflowX, 'visible', name + ': targets are not clipped');
    assert.ok(dim.transparentHitOverhang > 0 && dim.transparentHitOverhang <= 3,
      name + ': exact approved transparent target overhang');
    assert.ok(dim.sw - dim.w <= Math.ceil(dim.transparentHitOverhang), name + ': no unexplained overflow');
  }
};
