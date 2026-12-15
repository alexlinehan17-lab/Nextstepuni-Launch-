import {readFileSync,writeFileSync,statfsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const lane=dirname(fileURLToPath(import.meta.url));
const preview=join(lane,'remaining-reviewed-preview');
const disk=statfsSync('/');
const battery=execFileSync('pmset',['-g','batt'],{encoding:'utf8'});
const percent=battery.match(/(\d+)%;/);
assert(disk.bavail*disk.bsize>=8*1024**3 && (battery.includes('AC Power') || !percent || Number(percent[1])>=30),'Resource hold at acquisition');
assert(JSON.parse(readFileSync(join(preview,'2014-glyph-reextraction-proof.json'),'utf8')).every(p=>p.applied),'2014 source repair must complete first');
const ts=(await import(pathToFileURL(resolve('node_modules/typescript/lib/typescript.js')))).default;
async function sourceModule(path){
  const filename=resolve(path);
  const compiled=ts.transpileModule(readFileSync(filename,'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}}).outputText
    .replace(/from (['"])(\.[^'"]+)\1/g,(_,quote,specifier)=>'from '+JSON.stringify(pathToFileURL(resolve(dirname(filename),specifier)).href));
  return import('data:text/javascript;base64,'+Buffer.from(compiled).toString('base64'));
}
const {tariffReconciles}=await sourceModule('types/markBank.ts');
const {languageMarks,languageGroupId,languageScoreId,languageRowId}=await sourceModule('components/MarkBank/languageScoring.ts');
const {comparableScheme,claimMatches}=await import(pathToFileURL(resolve('scripts/markbank/schemeText.mjs')));
const named=JSON.parse(readFileSync(join(preview,'named-criteria-candidates.json'),'utf8'));
const choices=JSON.parse(readFileSync(join(preview,'choice-candidates.json'),'utf8'));
const capped=[...JSON.parse(readFileSync(join(preview,'published-cap-candidates.json'),'utf8')),
  ...JSON.parse(readFileSync(join(lane,'modern-cap-candidates.json'),'utf8'))];
const mixedOnly=process.argv.includes('--mixed');
const all=mixedOnly?JSON.parse(readFileSync(join(preview,'mixed-contract-candidates.json'),'utf8')):[...named,...choices,...capped];
assert.equal(all.length,mixedOnly?8:110);
const failures=[];
const schemes=new Map();
for(const card of all){
  assert(tariffReconciles(card),`Tariff does not reconcile: ${card.id}`);
  const tag=card.year+'-'+(card.level==='higher'?'hl':'ol');
  if(!schemes.has(tag))schemes.set(tag,comparableScheme(readFileSync(`examiner-reports/classical-studies/schemes/${tag}.md`,'utf8')));
  for(const [index,text] of card.rubric.taskRequirements.entries()){
    if(!claimMatches(schemes.get(tag),text))failures.push({id:card.id,requirement:index,text});
  }
}
for(const card of mixedOnly?[]:choices){
  assert.equal(languageMarks(card,{}),0);
  assert.equal(card.rubric.count,2);
  assert.equal(card.rubric.groups.length,3);
  const allPlaced={};
  for(const group of card.rubric.groups)for(const criterion of group.criteria)allPlaced[languageScoreId(criterion.id)]=criterion.maxMarks;
  assert.equal(languageMarks(card,allPlaced),0,'unselected responses never count');
  for(const [a,b] of [[0,1],[0,2],[1,2]]){
    const first=card.rubric.groups[a],second=card.rubric.groups[b];
    const state={...allPlaced,[languageGroupId(first.id)]:1,[languageGroupId(second.id)]:1};
    assert.equal(languageMarks(card,state),50);
    assert.equal(languageMarks(card,{...allPlaced,[languageGroupId(first.id)]:1}),25);
    const criterion=first.criteria[0];
    assert.equal(languageMarks(card,{...state,[languageScoreId(criterion.id)]:0}),50-criterion.maxMarks);
  }
  const stale={...allPlaced};
  for(const group of card.rubric.groups)stale[languageGroupId(group.id)]=1;
  assert.equal(languageMarks(card,stale),50,'stale selection cannot count a third response');
}
if(mixedOnly)for(const card of all){
  assert.equal(languageMarks(card,{}),0);
  const scores={};
  if(card.rubric.system==='language-writing'){
    for(const c of card.rubric.criteria)scores[languageScoreId(c.id)]=c.maxMarks;
    assert.equal(languageMarks(card,scores),card.totalMarks);
    const first=card.rubric.criteria[0];
    assert.equal(languageMarks(card,{...scores,[languageScoreId(first.id)]:0}),card.totalMarks-first.maxMarks);
  }else{
    const group=card.rubric.groups[0];
    scores[languageGroupId(group.id)]=1;
    for(const c of group.criteria)scores[languageScoreId(c.id)]=c.maxMarks;
    for(const row of group.rows){
      assert(claimMatches(schemes.get(card.year+'-hl'),row.text));
      scores[languageRowId(group.id,row.id)]=1;
    }
    assert.equal(languageMarks(card,scores),15);
    assert.equal(languageMarks(card,{...scores,[languageRowId('response','era')]:0}),10);
    assert.equal(languageMarks(card,{[languageGroupId('response')]:1,[languageRowId('response','era')]:1}),5);
    assert.equal(languageMarks(card,{...scores,[languageGroupId('response')]:0}),0);
  }
}
const proof={candidates:all.length,tariffsReconcile:all.length,choiceContractsChecked:mixedOnly?0:15,mixedContractsChecked:mixedOnly?8:0,
  questionSpecificGuidanceTraced:failures.length===0,sourceFailures:failures,
  namedAppendixCells:'Separate exact PDF-cell evidence; anchor-table representation remains pending.',
  sourceGateAccepted:false,authoredWritten:false,visualAccepted:false,releaseReady:false};
writeFileSync(join(preview,mixedOnly?'mixed-rubric-check.json':'prepared-rubric-check.json'),JSON.stringify(proof,null,2)+'\n');
assert.equal(failures.length,0,`${failures.length} source requirements failed; see saved proof`);
console.log(mixedOnly?'PASS: eight mixed/named tariffs, source passages and scoring behaviours checked.':'PASS: 110 rubric tariffs reconcile, all question-specific guidance traces, and all 15 choose-two contracts score correctly.');
