import assert from 'node:assert/strict';

// Carry the release behavior through the pinned approved frame, using its
// existing in-place link and classes. No style, crop or scoring replacement.
export function applyOwnQuestionPractice(component, release) {
  const marker = '/** The parts of a printed question filed under one heading';
  const linkPattern = / {6}<a \{\.\.\.inPlaceLinkProps\(markBankLinkForCards\(here\.map\(a => a\.cardId\)\), openInPlace\)\}[\s\S]*? {6}<\/a>/;
  const link = component.match(linkPattern)?.[0];
  assert.ok(link && component.match(new RegExp(linkPattern.source, 'g')).length === 1);
  const hook = '  // In the app the practice opens in place, and Back returns to this topic (openInPlace.ts).\n  const openInPlace = useOpenInPlace();\n';
  assert.equal(component.split(hook).length, 2);
  const helper = `const PracticeLink: React.FC<{ cardIds: string[] }> = ({ cardIds }) => {\n${hook}  return (\n${link.replace('here.map(a => a.cardId)', 'cardIds').replaceAll('here.length', 'cardIds.length')}\n  );\n};\n\n`;
  component = component.replace(hook, '').replace(link, '      <PracticeLink cardIds={here.map(a => a.cardId)} />').replace(marker, helper + marker);
  const oldPattern = / {2}const splitParts = useMemo\(\(\) => \{[\s\S]*? {2}\}, \[sibling, topicId\]\);/;
  const newPattern = / {2}const practice = useMemo\(\(\) => \{[\s\S]*? {2}const \{ splitParts \} = practice;/;
  const replacement = release.match(newPattern)?.[0];
  assert.ok(component.match(oldPattern) && replacement);
  component = component.replace(oldPattern, replacement);
  assert.equal(component.split('        {parts}').length, 2);
  assert.equal(component.split('      {parts}\n      {splitParts').length, 2);
  const ownLink = '{!splitParts && practice.cardIds.length > 0 && <div className="ta-parts"><PracticeLink cardIds={practice.cardIds} /></div>}';
  component = component.replace('        {parts}', '        {parts}\n        ' + ownLink)
    .replace('      {parts}\n      {splitParts', '      {parts}\n      ' + ownLink + '\n      {splitParts');
  return component;
}
