import { type Bundle, type Format, type Player, type Slot, type Selection, player, edition, personId } from './types';
import { slots } from './formats';
export function eligible(b: Bundle,p: Player,s: Slot,f: Format,reservation=true) { return edition(b,p).format===f && !edition(b,p).hypothetical && ((!s.model || (s.bench&&!reservation)) || p.positions.includes(s.model)); }
// Augmenting-path bipartite matching collapses editions to distinct people.
export function match(requirements: Slot[], candidates: Player[], b: Bundle, f: Format): Record<string,string> | null {
 const assigned = new Map<string,{slot:Slot;card:Player}>();
 function visit(s:Slot,seen:Set<string>):boolean {
  for(const p of candidates) {
   const id=personId(b,p);
   if(seen.has(id)||!eligible(b,p,s,f)) continue;
   seen.add(id); const old=assigned.get(id);
   if(!old||visit(old.slot,seen)) {assigned.set(id,{slot:s,card:p});return true;}
  }
  return false;
 }
 for(const s of [...requirements].sort((a,c)=>Number(!!c.model)-Number(!!a.model))) if(!visit(s,new Set()))return null;
 return Object.fromEntries([...assigned.values()].map(v=>[v.slot.id,v.card.id]));
}
export function canComplete(b:Bundle,f:Format,selections:Selection[]) {
 const all=slots(f), used=new Set<string>(), occupied=new Set<string>();
 for(const sel of selections) {
  const p=player(b,sel.cardId),s=all.find(s=>s.id===sel.slotId),id=personId(b,p);
  if(!s||occupied.has(s.id)||used.has(id)||!eligible(b,p,s,f)) return null;
  used.add(id);occupied.add(s.id);
 }
 return match(all.filter(s=>!occupied.has(s.id)),b.players.filter(p=>!used.has(personId(b,p))),b,f);
}
export function validateSquad(b:Bundle,f:Format,selections:Selection[],captain?:string,coach?:string):string[] {
 const errors:string[]=[],all=slots(f),seen=new Set<string>(),occupied=new Set<string>();
 if(selections.length!==all.length) errors.push(`Requires ${f==='xv'?'15 starters and 8':'7 starters and 5'} replacements.`);
 for(const sel of selections) {
  const p=b.players.find(p=>p.id===sel.cardId),s=all.find(s=>s.id===sel.slotId);
  if(!p||!s){errors.push('Unknown player or slot.');continue;}
  const id=personId(b,p);
  if(seen.has(id))errors.push('One identity may appear only once.');
  if(occupied.has(s.id))errors.push('A slot may contain only one player.');
  if(!eligible(b,p,s,f,false))errors.push(`${s.label}: player is not eligible.`);
  seen.add(id);occupied.add(s.id);
 }
 if(f==='xv') {
  const bench=selections.filter(s=>s.slotId.startsWith('bench')).map(s=>player(b,s.cardId));
  if(!match(all.filter(s=>s.bench&&s.model),bench,b,f))errors.push('Bench needs three distinct people covering LH, HK and TH.');
  const front=selections.map(s=>player(b,s.cardId)).filter(p=>p.positions.some(x=>['XV-LH','XV-HK','XV-TH'].includes(x)));
  if(new Set(front.map(p=>personId(b,p))).size<6)errors.push('XVs requires six distinct front-row-capable people.');
 }
 if(!selections.some(s=>s.instanceId===captain&&!s.slotId.startsWith('bench'))) errors.push('Captain must be a starter.');
 if(!b.coaches.some(c=>c.id===coach&&c.format===f))errors.push('Select a format-eligible coach.');
 return errors;
}
