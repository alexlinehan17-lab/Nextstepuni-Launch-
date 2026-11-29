import React from 'react';
import { createRoot } from 'react-dom/client';
import SessionScreen from '../../../../../../components/MarkBank/SessionScreen';
import VaultQuestionCard from '../../../../../../components/PaperTrail/VaultQuestionCard';
import { REVIEWED_CARDS } from '../../../../../../components/MarkBank/cards/russian/reviewed';
import { loadAtlasModel, asksForQuestion, atlasLinkForCard } from '../../../../../../components/PaperTrail/atlasModel';
import { questionsForTopics } from '../../../../../../components/PaperTrail/topics';
import '../../../../../../index.css';
const p=new URLSearchParams(location.search); document.documentElement.classList.toggle('dark',p.get('theme')==='dark');
await loadAtlasModel('russian');
if(p.get('mode')==='card') {
 const card=REVIEWED_CARDS.find(c=>c.id==='ru-2019-hl-l1');
 window.proof={cardId:card.id,atlasLink:atlasLinkForCard(card.id)};
 createRoot(document.getElementById('root')).render(<SessionScreen paperLayout cards={[card]} subjectLabel="Russian" onGrade={()=>{}} onFinish={()=>{}} onExit={()=>{}}/>);
} else {
 const q=questionsForTopics('russian',null).find(q=>q.year===2018&&q.level==='ordinary'&&q.fileid==='LC099GLP000EV.pdf'&&q.n==='1');
 if(!q)throw Error('Source Atlas row missing');
 window.proof={year:q.year,level:q.level,fileid:q.fileid,n:q.n,asks:asksForQuestion('russian',q.year,q.level,q.fileid,q.n).map(a=>a.cardId)};
 createRoot(document.getElementById('root')).render(<main style={{maxWidth:1000,margin:'24px auto',padding:16}}><h1 style={{fontSize:24,fontWeight:700,marginBottom:16}}>Russian 2018 Ordinary — Text 1</h1><VaultQuestionCard sibling={q} saved={false} onToggleReview={()=>{}} onOpenInPaper={()=>{}} topicId="russian-3-4"/></main>);
}
