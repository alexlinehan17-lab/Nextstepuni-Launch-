import assert from 'node:assert/strict';

// Copy the complete current files, but fail closed if this Classical overlay
// would also transplant an unrelated subject's registry or heading changes.
export function assertClassicalHeadingScope(beforeRegistry, afterRegistry, beforeManifest, afterManifest) {
  const regions = [
    /const classicalStudiesLevels = [\s\S]*?(?=\/\*\*\n \* Politics & Society)/,
    /const classicalTopicsByCanonicalNode = [\s\S]*?(?=const politicsTopicsByCanonicalNode =)/,
  ];
  const withoutClassical = registry => regions.reduce((text, pattern, index) => {
    assert.equal([...text.matchAll(new RegExp(pattern.source, 'g'))].length, 1, `Classical registry region ${index}`);
    return text.replace(pattern, `/* Classical region ${index} */\n`);
  }, registry);
  assert.equal(withoutClassical(afterRegistry), withoutClassical(beforeRegistry), 'Non-Classical registry semantics must remain unchanged');
  const withoutClassicalHeadings = manifest => {
    assert.equal(manifest.subjects.filter(s => s.subjectId === 'classical-studies').length, 1);
    return { ...manifest, subjects: manifest.subjects.map(s => s.subjectId === 'classical-studies' ? { subjectId: s.subjectId } : s) };
  };
  assert.deepEqual(withoutClassicalHeadings(afterManifest), withoutClassicalHeadings(beforeManifest), 'Non-Classical headings and subject order must remain unchanged');
}
