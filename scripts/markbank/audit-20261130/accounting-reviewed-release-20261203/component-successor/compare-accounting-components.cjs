const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const cp = require('node:child_process');
const assert = require('node:assert/strict');
const W = '/Users/alexlinehan/Nextstepuni-MarkBank-Accounting-Release-20261203';
const ts = require(path.join(W, 'node_modules/typescript'));
const base = 'db678e832810f2e8ba4e488feb3af84127b40e0b';
const qa = 'bb8d877ef417919c3df6e5ab04ef98e21f34b12c';
const sha = data => crypto.createHash('sha256').update(data).digest('hex');
const printer = ts.createPrinter({ removeComments: true });
const read = (head, file) => cp.execFileSync('git', ['show', `${head}:${file}`], { cwd: W });
const parse = data => ts.createSourceFile('component.tsx', data.toString(), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
const print = node => printer.printNode(ts.EmitHint.Unspecified, node, node.getSourceFile());
function find(root, predicate) {
  if (predicate(root)) return root;
  return ts.forEachChild(root, child => find(child, predicate));
}
const facts = [], pins = [];
for (const file of ['components/MarkBank/AccountingAssessment.tsx', 'components/MarkBank/SessionScreen.tsx', 'components/MarkBank/ClaimRows.tsx']) {
  const b = read(base, file), q = read(qa, file);
  assert.deepEqual(fs.readFileSync(path.join(W, file)), b);
  pins.push({ path: file, productionHead: base, productionSha256: sha(b), qaHead: qa, qaSha256: sha(q) });
  fs.writeFileSync(path.join(__dirname, path.basename(file) + '.reviewed-diff'), cp.execFileSync('git', ['diff', base, qa, '--', file], { cwd: W }));
  const B = parse(b), Q = parse(q);
  if (file.endsWith('AccountingAssessment.tsx')) {
    for (const name of ['accountingMark', 'accountingMarks']) {
      const before = find(B, n => ts.isFunctionDeclaration(n) && n.name?.text === name);
      const after = find(Q, n => ts.isFunctionDeclaration(n) && n.name?.text === name);
      assert(before && after);
      const statements = [...after.body.statements];
      if (name === 'accountingMarks') {
        assert.equal(print(statements[0].expression), 'card.rubric.sourceOnlyAssessment');
        statements.shift();
      }
      assert.deepEqual(before.body.statements.map(print), statements.map(print));
      facts.push(`${name}: exact statement equivalence for all24 fixtures without sourceOnlyAssessment`);
    }
    const rowBranch = root => find(root, n => ts.isIfStatement(n) && print(n.expression).startsWith('rows?.length && onClaim'));
    const before = rowBranch(B), after = rowBranch(Q);
    assert.equal(print(before.expression), 'rows?.length && onClaim');
    assert.equal(print(after.expression), 'rows?.length && onClaim && !card.rubric.sourceOnlyAssessment');
    const claimRow = root => find(root, n => ts.isJsxSelfClosingElement(n) && print(n.tagName) === 'ClaimRow');
    assert.equal(print(claimRow(before)), print(claimRow(after)));
    facts.push('Priced-row branch reaches the same ClaimRow text, price, tag, checked value and toggle callback for all24');
  } else if (file.endsWith('SessionScreen.tsx')) {
    for (const condition of ["props.card.rubric.system === 'accounting'", "card.rubric.system === 'accounting'"]) {
      const match = root => find(root, n => ts.isIfStatement(n) && print(n.expression) === condition);
      assert.equal(print(match(B)), print(match(Q)));
      facts.push(`SessionScreen exact Accounting branch: ${condition}`);
    }
  } else {
    const claim = root => find(root, n => ts.isVariableDeclaration(n) && n.name.getText() === 'ClaimRow');
    const before = claim(B), after = claim(Q);
    assert.equal(print(before.initializer.parameters[0]), print(after.initializer.parameters[0]));
    const button = root => find(root, n => ts.isJsxOpeningElement(n) && print(n.tagName) === 'button');
    const attrs = node => Object.fromEntries(button(node).attributes.properties.map(a => [a.name.getText(), print(a.initializer)]));
    const battrs = attrs(before), qattrs = attrs(after);
    for (const key of ['type', 'data-claimed', 'data-tone', 'aria-pressed', 'aria-label', 'disabled', 'onClick']) assert.equal(battrs[key], qattrs[key]);
    facts.push('ClaimRow props/defaults, accessible name, pressed/disabled state and click behavior are exact; visual children/classes differ by approved design');
  }
}
const fixture = JSON.parse(fs.readFileSync(path.join(__dirname, 'reviewed-qa-manifest.json')));
assert.equal(fixture.cards.length, 24);
for (const card of fixture.cards) {
  assert(!card.rubric.sourceOnlyAssessment && !card.rubric.unprintedAnswer && card.rubric.rows.length > 0);
}
const result = {
  at: new Date().toISOString(), status: 'PASS_SCOPED_ACCOUNTING_COMPONENT_SEMANTICS_NOT_VISUAL_ACCEPTANCE',
  productHead: cp.execFileSync('git', ['rev-parse', 'HEAD'], { cwd: W }).toString().trim(),
  fixtureSha256: sha(fs.readFileSync(path.join(__dirname, 'reviewed-qa-manifest.json'))),
  pins, facts, ownComponentTests: 49,
  limits: '49 tests passed on exact production components and24 runtime fixtures: hidden/reveal, all row labels, untouched/partial/clear/full, grade callback, serialized claim values and retired row rejection. This does not claim saved Study UI, authenticated persistence, identical whole shared components, source reader visuals or complete visual acceptance. Shared UI remains production main; approved-frame appearance reviewed separately.',
};
fs.writeFileSync(path.join(__dirname, 'component-semantics.json'), JSON.stringify(result, null, 2) + '\n');
console.log(result.status, facts.length, 'scoped comparisons');
