import { type Bundle,type Draft,type Command,type Result,player,personId } from './types';
import { slots } from './formats';
import { canComplete, eligible, validateSquad } from './squad';
import { random, sample } from './random';

export function captainSlots(s:Draft,b:Bundle,cardId:string):string[] {
 return slots(s.format)
  .filter(slot=>!slot.bench&&eligible(b,player(b,cardId),slot,s.format)&&canComplete(b,s.format,[{instanceId:'candidate',cardId,slotId:slot.id}]))
  .map(s=>s.id);
}

function candidatePool(s:Draft,b:Bundle,target:string):string[] {
 if(target==='coach')return b.coaches.filter(c=>c.format===s.format).map(c=>c.id).sort();
 const used=new Set(s.selections.map(x=>personId(b,player(b,x.cardId))));
 const people=new Map<string,string>();
 const targetSlot=target==='captain'?undefined:slots(s.format).find(x=>x.id===target);
 for(const p of [...b.players].sort((a,c)=>a.id<c.id?-1:a.id>c.id?1:0)) {
  const id=personId(b,p);
  if(used.has(id)||people.has(id))continue;
  if(target==='captain') {
   if(!slots(s.format).some(slot=>!slot.bench&&eligible(b,p,slot,s.format)))continue;
  } else {
   if(!targetSlot||!eligible(b,p,targetSlot,s.format))continue;
  }
  people.set(id,p.id);
 }
 return [...people.values()];
}

export function isSafeCandidate(s:Draft,b:Bundle,target:string,cardId:string):boolean {
 if(target==='coach')return b.coaches.some(c=>c.id===cardId&&c.format===s.format);
 let p;
 try { p=player(b,cardId); } catch { return false; }
 const used=new Set(s.selections.map(x=>personId(b,player(b,x.cardId))));
 if(used.has(personId(b,p)))return false;
 if(target==='captain')return captainSlots(s,b,cardId).length>0;
 const targetSlot=slots(s.format).find(x=>x.id===target);
 if(!targetSlot||!eligible(b,p,targetSlot,s.format))return false;
 return !!canComplete(b,s.format,[...s.selections,{instanceId:'candidate',cardId,slotId:target}]);
}

/**
 * Exhaustive helper retained for tests/debugging. Runtime offers do not call it:
 * scanning thousands of real players and running a completion proof for every
 * card would be needlessly quadratic.
 */
export function safeCandidates(s:Draft,b:Bundle,target:string):string[] {
 return candidatePool(s,b,target).filter(id=>isSafeCandidate(s,b,target,id));
}

function drawSafeCandidates(s:Draft,b:Bundle,target:string,count=5):{ids:string[];state:number} {
 const pool=candidatePool(s,b,target);
 const ids:string[]=[];
 let state=s.rng;
 while(pool.length&&ids.length<count) {
  const [r,next]=random(state);state=next;
  const [candidate]=pool.splice(Math.floor(r*pool.length),1);
  if(isSafeCandidate(s,b,target,candidate))ids.push(candidate);
 }
 return {ids,state};
}

function offer(s:Draft,b:Bundle,target:string):Draft {
 // Preserve the exact legacy offer/RNG algorithm for existing synthetic and
 // real-men-dev saves. The canonical 9k-player bundle uses the scalable path.
 const draw=b.version==='real-current-v1'
  ?drawSafeCandidates(s,b,target)
  :sample(safeCandidates(s,b,target),s.rng);
 if(!draw.ids.length)throw Error(`No safe choices for ${target}. Content cannot complete this draft.`);
 return {...s,rng:draw.state,offer:{id:`${s.id}:${s.revision}:${s.pickIndex}:${target}`,target,cards:draw.ids}};
}

export function startDraft(id:string,format:Draft['format'],seed:number,bundleHash:string,b:Bundle):Draft {
 if(!Number.isInteger(seed)||seed<0||seed>0xffffffff)throw Error('Seed must be an unsigned 32-bit integer.');
 if(!canComplete(b,format,[])||!b.coaches.some(c=>c.format===format))throw Error('Pool cannot fill this format and coach.');
 return offer({id,revision:0,format,phase:'captainOffer',seed,rng:seed,rngVersion:'mulberry32-v1',bundleHash,rules:b.rules,selections:[],pickIndex:0},b,'captain');
}
function advance(s:Draft,b:Bundle):Draft {
 const vacant=slots(s.format).filter(slot=>!s.selections.some(p=>p.slotId===slot.id));
 if(vacant.some(s=>!s.bench))return {...s,phase:'starters',offer:undefined};
 if(vacant.length)return offer({...s,phase:'bench'},b,vacant[0].id);
 return offer({...s,phase:'coachOffer'},b,'coach');
}
export function transition(state:Draft,cmd:Command,b:Bundle):Result<Draft> {
 try {
  if(cmd.revision!==state.revision)throw Error('Stale action: reload the latest draft.');
  if(state.phase==='completed')throw Error('Completed drafts are immutable. Start a new draft.');
  let s:Draft=structuredClone(state);s.revision++;
  if(cmd.type==='target') {
   if(s.phase!=='starters'||s.offer)throw Error('Finish the current offer before choosing a position.');
   const slot=slots(s.format).find(x=>x.id===cmd.slotId&&!x.bench);
   if(!slot||s.selections.some(x=>x.slotId===slot.id))throw Error('Choose a vacant starter position.');
   s=offer(s,b,slot.id);
  } else if(cmd.type==='pick') {
   if(!['captainOffer','starters','bench','coachOffer'].includes(s.phase)||!s.offer||cmd.offerId!==s.offer.id||!s.offer.cards.includes(cmd.cardId))throw Error('This card is not in the current offer.');
   if(!isSafeCandidate(s,b,s.offer.target,cmd.cardId))throw Error('This pick cannot safely complete the squad.');
   const target=s.offer.target;s.offer=undefined;
   if(s.phase==='captainOffer'){s.pendingCaptain=cmd.cardId;s.phase='captainPlacement';}
   else if(s.phase==='coachOffer'){s.coach=cmd.cardId;s.phase='arranging';s.pickIndex++;}
   else {s.selections.push({instanceId:`${s.id}:player:${s.pickIndex++}`,cardId:cmd.cardId,slotId:target});s=advance(s,b);}
  } else if(cmd.type==='placeCaptain') {
   if(s.phase!=='captainPlacement'||!s.pendingCaptain||!captainSlots(s,b,s.pendingCaptain).includes(cmd.slotId))throw Error('Captain cannot fill that position safely.');
   const instanceId=`${s.id}:player:${s.pickIndex++}`;
   s.selections.push({instanceId,cardId:s.pendingCaptain,slotId:cmd.slotId});s.captain=instanceId;s.pendingCaptain=undefined;s=advance(s,b);
  } else {
   if(s.phase!=='arranging')throw Error('Squad changes are available after coach selection.');
   if(cmd.type==='swap') {
    const a=s.selections.find(x=>x.instanceId===cmd.a),c=s.selections.find(x=>x.instanceId===cmd.b);
    if(!a||!c||a===c)throw Error('Select two different squad players.');
    [a.slotId,c.slotId]=[c.slotId,a.slotId];
   } else if(cmd.type==='captain')s.captain=cmd.instanceId;
   else if(cmd.type==='kicker') {
    if(!s.selections.some(x=>x.instanceId===cmd.instanceId&&!x.slotId.startsWith('bench')))throw Error('Kicker must be a starter.');
    s.kicker=cmd.instanceId;
   } else if(cmd.type==='complete')s.phase='completed';
   const errors=validateSquad(b,s.format,s.selections,s.captain,s.coach);
   if(errors.length)throw Error(errors.join(' '));
   if(s.kicker&&!s.selections.some(x=>x.instanceId===s.kicker&&!x.slotId.startsWith('bench')))s.kicker=undefined;
  }
  return {ok:true,value:s};
 } catch(e){return {ok:false,error:e instanceof Error?e.message:'Invalid command'};}
}
