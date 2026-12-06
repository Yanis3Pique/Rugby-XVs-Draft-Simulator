import { type Bundle,type Draft,player,mean,round } from './types';
import { slots } from './formats';
import { evaluatePlayerPosition } from './ratings';
import { evaluateChemistry,chemistryStarters,coachChemistryIdentity } from './chemistry';
import { validateSquad } from './squad';
export function evaluateDraft(s:Draft,b:Bundle) {
 const errors=validateSquad(b,s.format,s.selections,s.captain,s.coach);if(errors.length)throw Error(errors.join(' '));
 const all=slots(s.format),starters=s.selections.filter(s=>!s.slotId.startsWith('bench')),bench=s.selections.filter(s=>s.slotId.startsWith('bench'));
 const rating=(id:string,model:string)=>evaluatePlayerPosition(b,player(b,id),model).raw;
 const rs=mean(starters.map(p=>rating(p.cardId,all.find(x=>x.id===p.slotId)!.model!)));
 const rb=mean(bench.map(p=>Math.max(...player(b,p.cardId).positions.map(m=>rating(p.cardId,m)))));
 const coach=b.coaches.find(c=>c.id===s.coach)!;
 const chemistry=evaluateChemistry(chemistryStarters(b,starters.map(x=>({
  id:x.instanceId,card:player(b,x.cardId),inPosition:true,
 }))),{affiliation:coachChemistryIdentity(coach)},s.format);
 const squadRating=.85*rs+.15*rb,quality=100*(squadRating-1)/98;
 return {starters:rs,bench:rb,squadRating,quality,chemistry,score:round(.9*quality+.1*chemistry.raw,1)};
}
