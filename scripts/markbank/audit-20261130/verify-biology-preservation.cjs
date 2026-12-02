const fs=require('node:fs'),vm=require('node:vm'),cp=require('node:child_process'),crypto=require('node:crypto'),ts=require(process.cwd()+'/node_modules/typescript');
const base=process.argv[2] || 'bfd8946d966e1f60a3bb69834627ac694a457726';
const read=(src)=>{const exports={};vm.runInNewContext(ts.transpileModule(src,{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022}}).outputText,{exports});return JSON.parse(JSON.stringify(exports.CARDS));};
const levels=['higher','ordinary'];const old=levels.flatMap(level=>read(cp.execFileSync('git',['show',`${base}:components/MarkBank/cards/biology/${level}.ts`],{encoding:'utf8',maxBuffer:30e6})));
const now=levels.flatMap(level=>read(fs.readFileSync(`components/MarkBank/cards/biology/${level}.ts`,'utf8')));
const e=JSON.parse(fs.readFileSync('scripts/markbank/audit-20261130/biology-original-issues.json','utf8')),allowed=new Set(e.cards.map(x=>x.cardId));
if(JSON.stringify(old.map(x=>x.id))!==JSON.stringify(now.map(x=>x.id)))throw Error('Card IDs/order changed');
const differences=[];for(let i=0;i<old.length;i++){const a=old[i],b=now[i];if(JSON.stringify(a)===JSON.stringify(b))continue;if(!allowed.has(a.id))throw Error('Unexpected change '+a.id);const fields=[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>JSON.stringify(a[k])!==JSON.stringify(b[k]));
const permits=a.id==='bio-2012-ol-q1'?['stem','rows','sourceMaterial','additionalSourceMaterials','answerPresentation']:a.id==='bio-2017-hl-q12-b-ii'?['rows','sourceMaterial','additionalSourceMaterials']:['stem','questionFigure','sourceMaterial'];
if(fields.some(k=>!permits.includes(k)))throw Error('Unexpected fields '+a.id+' '+fields);differences.push({cardId:a.id,fields,beforeSha256:crypto.createHash('sha256').update(JSON.stringify(a)).digest('hex'),afterSha256:crypto.createHash('sha256').update(JSON.stringify(b)).digest('hex')});}
if(differences.length!==allowed.size)throw Error('Expected every reviewed card');
const proof={base,cards:now.length,changed: differences.length,fullObjectsUnchanged:now.length-differences.length,cardIdsAndOrder:'unchanged',identitiesQuestionTextMarksAndAtlas:'unchanged; duplicate typed stem removed only where complete printed stem now appears inline; answer grouping and dash repair separately recorded',differences};
fs.writeFileSync('scripts/markbank/audit-20261130/biology-preservation.json',JSON.stringify(proof,null,2)+'\n');console.log(JSON.stringify(proof));
