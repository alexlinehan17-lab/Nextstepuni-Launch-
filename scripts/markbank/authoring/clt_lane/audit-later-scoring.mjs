import {readFileSync, writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {join, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const lane = dirname(fileURLToPath(import.meta.url));
const preview = join(lane, 'remaining-reviewed-preview');
const {isPublishedAllocationRow} = await import(pathToFileURL(join(process.cwd(), 'utils/markBankPublishedAllocations.mjs')));
const reports = JSON.parse(readFileSync(join(preview, 'report.json'), 'utf8'));
const sourceCases = JSON.parse(readFileSync(join(preview, 'published-scoring-cases.json'), 'utf8'));
const sourceClarifications = new Map(JSON.parse(readFileSync(join(preview, 'source-clarification-candidates.json'), 'utf8')).map(c => [c.id, c]));
const cards = new Map(reports.flatMap(({sitting}) => JSON.parse(readFileSync(join(preview, `${sitting}-cards.json`), 'utf8'))).map(c => [c.id, c]));
const decisions = [];
const ledgers = new Map();
for (const source of sourceCases) {
  const card = cards.get(source.id);
  const rows = card.rows.filter(row => row.id !== 'other-valid-points');
  const steps = source.allocationsRead;
  const text = rows.map(row => row.verbatim).join('\n\n');
  let status;
  if (rows.some(row => row.contextNote?.startsWith('Unscored practice:')) || sourceClarifications.get(card.id)?.kind === 'source-conflict') status = 'source-conflict';
  else if (steps.reduce((a,b) => a+b, 0) !== card.totalMarks) status = 'mixed-or-nested-allocation';
  else if (steps.length < 2 || steps.length > 5) status = 'outside-two-to-five';
  // This source's "maximum of 5,000" describes government membership,
  // not marking. Its complete source entry was checked individually.
  else if (card.id !== 'clas-2015-hl-t1iva' && /\b(?:max(?:imum)?(?:\s+of)?\s+\d+|deduct\s+\d+)/i.test(text)) status = 'published-cap-or-deduction';
  else if (rows.length !== 1) status = 'disjoint-source-passages';
  const row = {id:'guidance', kind:'criterion', verbatim:text, marks:card.totalMarks,
    permittedMarks:Array.from({length:card.totalMarks+1},(_,i)=>i), publishedAllocations:true,
    parts:steps.map((marks,i)=>({id:`allocation-${i+1}`,verbatim:String(marks),marks,
      permittedMarks:Array.from({length:marks+1},(_,j)=>j)}))};
  if (!status) status = isPublishedAllocationRow(row) ? 'existing-contract-candidate' : 'source-form-unsupported';
  const decision = {id:source.id,status,total:card.totalMarks,allocations:steps,sourceGuide:source.sourceGuide,sourcePages:source.sourcePages};
  decisions.push(decision);
  if (status === 'existing-contract-candidate') {
    const tag = source.id.match(/^clas-(\d+-[ho]l)-/)[1];
    if (!ledgers.has(tag)) ledgers.set(tag, JSON.parse(readFileSync(join(preview, `${tag}-ledger.json`),'utf8')));
    const ledger = ledgers.get(tag);
    const part = card.questionRef.match(/ Q\((.)\)$/)?.[1];
    const label = card.section + (part ? ` (${part})` : '');
    const previous = ledger.units?.[label] ?? {};
    ledger.units ??= {};
    ledger.units[label] = {...previous,publishedAllocations:steps,
      why:[previous.why, `The original complete-response guidance prints ${source.sourceGuide}; the existing shared predicate accepts its unchanged source order and allocation.`].filter(Boolean).join(' ')};
  }
}
const counts = {};
for (const d of decisions) counts[d.status] = (counts[d.status] ?? 0) + 1;
for (const [tag,ledger] of ledgers) writeFileSync(join(preview, `${tag}-published-candidate-ledger.json`), JSON.stringify(ledger,null,2)+'\n');
writeFileSync(join(preview,'scoring-route-inventory.json'),JSON.stringify({counts,authoredWritten:false,releaseReady:false,decisions},null,2)+'\n');
console.log(JSON.stringify(counts));
