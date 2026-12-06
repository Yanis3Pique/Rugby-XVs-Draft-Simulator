import { describe,expect,it } from 'vitest';
import { createSyntheticBundle } from '../src/content/synthetic';
import { attributesSchema,decodeBundle,decodeDraft } from '../src/content/schema';
import { attributeIds,type Attributes,type Bundle,type Draft,type Format,type Selection,attributes,player } from '../src/domain/types';
import { weights,evaluatePosition,evaluatePlayerPosition,validateWeights } from '../src/domain/ratings';
import { slots } from '../src/domain/formats';
import { eligible,match,canComplete,validateSquad } from '../src/domain/squad';
import { captainSlots,startDraft,transition } from '../src/domain/draft';
import { random,sample } from '../src/domain/random';
import { evaluateChemistry } from '../src/domain/chemistry';
import { evaluateDraft } from '../src/domain/evaluation';
export const bundle=decodeBundle(createSyntheticBundle());
export function play(format:Format,seed=2026,b=bundle):Draft {
 let s=startDraft('test-draft',format,seed,'fixture-hash',b);
 for(let i=0;i<60;i++) {
  if(s.phase==='arranging')return s;
  const cmd=s.offer?{type:'pick' as const,cardId:s.offer.cards[0],offerId:s.offer.id,revision:s.revision}:s.phase==='captainPlacement'?{type:'placeCaptain' as const,slotId:captainSlots(s,b,s.pendingCaptain!)[0],revision:s.revision}:{type:'target' as const,slotId:slots(format).find(x=>!x.bench&&!s.selections.some(y=>y.slotId===x.id))!.id,revision:s.revision};
  const r=transition(s,cmd,b);if(!r.ok)throw Error(r.error);s=r.value;
 }
 throw Error('Draft did not finish');
}
describe('M1 · ratings, content and squad kernel',()=>{
 it('has 41 unique attributes and 19 valid profiles',()=>{expect(new Set(attributeIds).size).toBe(41);expect(Object.keys(weights)).toHaveLength(19);Object.values(weights).forEach(validateWeights);});
 it('reproduces the independent loosehead example',()=>{
  const a=Object.fromEntries(attributeIds.map(x=>[x,50])) as Attributes;
  Object.assign(a,{looseheadTechnique:90,strength:80,cleanoutTechnique:70,contactCarrying:80,lineoutLifting:70,tackleTechnique:60,ballPresentation:90,stamina:60,discipline:80,maulTechnique:70});
  const r=evaluatePosition(a,weights['XV-LH']);expect(r.raw).toBeCloseTo(77.5,10);expect(r.display).toBe(78);
 });
 it('constant vectors retain their value and positive weights are monotonic',()=>{
  const a=Object.fromEntries(attributeIds.map(x=>[x,73])) as Attributes;
  for(const w of Object.values(weights)){expect(evaluatePosition(a,w).raw).toBeCloseTo(73,10);expect(evaluatePosition(a,w).display).toBe(73);const key=Object.keys(w)[0] as keyof Attributes;expect(evaluatePosition({...a,[key]:74},w).raw).toBeGreaterThan(evaluatePosition(a,w).raw);}
 });
 it('anchors real current primary OVR while preserving attribute-driven positional differences',()=>{
  const b=structuredClone(bundle),p=b.players.find(x=>x.primary==='XV-FH')!;
  p.baseOvr=85;
  expect(evaluatePlayerPosition(b,p,p.primary).raw).toBeCloseTo(85,10);
  const target='XV-FB';
  const rawDelta=evaluatePosition(attributes(b,p),weights[target]).raw-evaluatePosition(attributes(b,p),weights[p.primary]).raw;
  expect(evaluatePlayerPosition(b,p,target).raw).toBeCloseTo(Math.max(1,Math.min(99,85+rawDelta)),10);
 });
 it.each([0,100,NaN,73.5,undefined])('rejects invalid attribute %s',v=>{expect(attributesSchema.safeParse({...bundle.profiles[0].attributes,acceleration:v}).success).toBe(false);});
 it('rejects malformed weights and broken graphs',()=>{
  for(const w of [{strength:-1},{strength:0},{strength:NaN},{unknown:1},{strength:.9}])expect(()=>validateWeights(w)).toThrow();
  const duplicate=structuredClone(bundle);duplicate.identities.push(duplicate.identities[0]);expect(()=>decodeBundle(duplicate)).toThrow('Duplicate');
  const broken=structuredClone(bundle);broken.players[0].editionId='missing';expect(()=>decodeBundle(broken)).toThrow('reference');
 });
 it('separates eligibility from ability and format',()=>{
  const lh=slots('xv')[0],th=slots('xv')[2];const wing=bundle.players.find(x=>x.primary==='XV-WING')!,prop=bundle.players.find(x=>x.primary==='XV-LH')!;
  expect(eligible(bundle,wing,lh,'xv')).toBe(false);expect(eligible(bundle,prop,th,'xv')).toBe(false);expect(eligible(bundle,prop,slots('vii')[0],'vii')).toBe(false);
  const b=structuredClone(bundle);b.editions[0].hypothetical=true;expect(eligible(b,b.players[0],lh,'xv')).toBe(false);
 });
 it('shares lock and wing models with distinct slots',()=>{expect(slots('xv')[3].model).toBe(slots('xv')[4].model);expect(slots('xv')[10].model).toBe(slots('xv')[13].model);expect(new Set(slots('xv').map(x=>x.id)).size).toBe(23);expect(slots('vii')).toHaveLength(12);});
 it('a dual-sided prop cannot cover two bench places alone',()=>{
  const dual=bundle.players.find(x=>x.primary==='XV-LH'&&x.positions.length===2)!,hk=bundle.players.find(x=>x.primary==='XV-HK')!;
  expect(match(slots('xv').filter(x=>x.bench&&x.model),[dual,hk],bundle,'xv')).toBeNull();
 });
});
describe('M2 · deterministic, safe draft',()=>{
 it('pins mulberry32 vectors and stable sampling order',()=>{const [a,state]=random(1);expect(a).toBe(0.6270739405881613);expect(state).toBe(1831565814);expect(sample(['c','a','b'],22)).toEqual(sample(['b','c','a'],22));});
 it.each(['xv','vii'] as const)('finishes %s with unique identities and deterministic replay',f=>{
  const a=play(f),b=play(f);expect(a).toEqual(b);expect(validateSquad(bundle,f,a.selections,a.captain,a.coach)).toEqual([]);expect(decodeDraft(a,bundle)).toEqual(a);
  const completed=transition(a,{type:'complete',revision:a.revision},bundle);expect(completed.ok).toBe(true);
  if(completed.ok){expect(transition(completed.value,{type:'complete',revision:completed.value.revision},bundle).ok).toBe(false);expect(evaluateDraft(completed.value,bundle).score).toBeGreaterThan(0);}
 });
 it('rejects stale, double and invalid commands without consuming RNG',()=>{
  const s=startDraft('d','vii',2,'hash',bundle),before=structuredClone(s),cmd={type:'pick' as const,revision:0,offerId:s.offer!.id,cardId:s.offer!.cards[0]};
  const r=transition(s,cmd,bundle);expect(r.ok).toBe(true);if(r.ok)expect(transition(r.value,cmd,bundle).ok).toBe(false);
  expect(transition(s,{...cmd,offerId:'stale'},bundle).ok).toBe(false);expect(s).toEqual(before);
 });
 it('rejects duplicate editions and invalid swaps',()=>{
  const s=play('xv');s.selections[1].cardId=s.selections[0].cardId;expect(validateSquad(bundle,'xv',s.selections,s.captain,s.coach).join()).toContain('identity');
  const good=play('xv');const a=good.selections.find(x=>x.slotId==='xv-1')!,b=good.selections.find(x=>x.slotId==='xv-11')!;expect(transition(good,{type:'swap',a:a.instanceId,b:b.instanceId,revision:good.revision},bundle).ok).toBe(false);
 });
 it('matches exhaustive tiny pools, including versatile dead ends',()=>{
  const base=bundle.players.filter(x=>x.primary==='XV-LH').slice(0,3),req=slots('xv').slice(0,3);
  function brute(i:number,used:Set<number>,c:typeof base):boolean {if(i===req.length)return true;return c.some((p,j)=>!used.has(j)&&eligible(bundle,p,req[i],'xv')&&brute(i+1,new Set([...used,j]),c));}
  for(let mask=0;mask<512;mask++) {const c=base.map((p,i)=>({...p,positions:req.filter((_,j)=>mask&(1<<(i*3+j))).map(s=>s.model!)}));expect(!!match(req,c,bundle,'xv')).toBe(brute(0,new Set(),c));}
 });
 it('all candidates on a full path preserve completion and at most five unique choices',()=>{
  let s=startDraft('safe','xv',9,'hash',bundle);
  while(s.phase!=='arranging') {
   if(s.offer&&s.offer.target!=='coach'&&s.offer.target!=='captain')for(const id of s.offer.cards)expect(canComplete(bundle,'xv',[...s.selections,{instanceId:'candidate',cardId:id,slotId:s.offer.target}])).not.toBeNull();
   if(s.offer)expect(new Set(s.offer.cards).size).toBe(s.offer.cards.length);
   const cmd=s.offer?{type:'pick' as const,cardId:s.offer.cards.at(-1)!,offerId:s.offer.id,revision:s.revision}:s.phase==='captainPlacement'?{type:'placeCaptain' as const,slotId:captainSlots(s,bundle,s.pendingCaptain!)[0],revision:s.revision}:{type:'target' as const,slotId:slots('xv').find(x=>!x.bench&&!s.selections.some(y=>y.slotId===x.id))!.id,revision:s.revision};
   const r=transition(s,cmd,bundle);if(!r.ok)throw Error(r.error);s=r.value;
  }
 });
});
describe('FC-style XV and Sevens chemistry',()=>{
 const standard=(id:string,nationId:string,leagueId:string,clubId:string)=>({id,inPosition:true,affiliation:{kind:'standard' as const,nationId,leagueId,clubId}});
 const icon=(id:string,nationId:string)=>({id,inPosition:true,affiliation:{kind:'icon' as const,nationId}});
 const clubHero=(id:string,nationId:string,leagueId:string)=>({id,inPosition:true,affiliation:{kind:'clubHero' as const,nationId,leagueId}});
 const internationalHero=(id:string,nationId:string)=>({id,inPosition:true,affiliation:{kind:'internationalHero' as const,nationId}});
 it('XVs counts squad-wide nation / league / club thresholds without pairwise links',()=>{
  const r=evaluateChemistry([standard('a','NZ','Super','Blues'),standard('b','FR','Super','Blues')],undefined,'xv');
  expect(r.players.map(p=>p.points)).toEqual([1,1]); // club 2 -> tier 1; league 2 < 3; both nations 1
  expect(r.total).toBe(2);expect(r.max).toBe(45);
 });
 it('Icons are full chemistry and add TWO nation counts plus ONE to every represented league',()=>{
  const r=evaluateChemistry([icon('icon','NZ'),standard('a','NZ','Super','Blues'),standard('b','FR','Top14','Racing')],undefined,'xv');
  expect(r.players[0].points).toBe(3);
  expect(r.counts.nations.NZ).toBe(3);expect(r.counts.leagues.Super).toBe(2);expect(r.counts.leagues.Top14).toBe(2);
  expect(r.counts.clubs.Blues).toBe(1);
  expect(r.players[1].nation).toBe(1);expect(r.players[2].nation).toBe(0);
 });
 it('club Heroes strengthen league twice and nation once, never club counts',()=>{
  const r=evaluateChemistry([clubHero('hero','NZ','Super'),standard('a','FR','Super','Blues')],undefined,'xv');
  expect(r.players[0].points).toBe(3);expect(r.counts.leagues.Super).toBe(3);
  expect(r.counts.nations.NZ).toBe(1);expect(r.counts.clubs.Blues).toBe(1);
  expect(r.players[1].points).toBe(1);
 });
 it('international Heroes strengthen only their nation, no invented league',()=>{
  const r=evaluateChemistry([internationalHero('hero','NZ'),standard('a','NZ','Super','Blues')],undefined,'xv');
  expect(r.players[0].points).toBe(3);expect(r.counts.nations.NZ).toBe(3);
  expect(r.counts.leagues.Super).toBe(1);expect(r.players[1].nation).toBe(1);
 });
 it('coaches grant at most one even if both league and nation match',()=>{
  const coach={affiliation:{nationId:'NZ',leagueId:'Super'}};
  const r=evaluateChemistry([standard('a','NZ','Super','Blues')],coach,'xv');
  expect(r.players[0].points).toBe(1);expect(r.players[0].coach).toBe(1);
 });
 it('wrong-position players neither gain chemistry nor contribute their counts',()=>{
  const r=evaluateChemistry([standard('a','NZ','Super','Blues'),{...icon('icon','NZ'),inPosition:false}],undefined,'xv');
  expect(r.players[1].points).toBe(0);expect(r.counts.nations.NZ).toBe(1);
 });
 it('Sevens scaled thresholds allow club links with two teammates',()=>{
  const r=evaluateChemistry([standard('a','NZ','Super','Blues'),standard('b','FR','Super','Blues')],undefined,'vii');
  expect(r.players.map(p=>p.points)).toEqual([2,2]);expect(r.max).toBe(21);
 });
 it('bench and coach rarity cannot alter squad chemistry',()=>{
  const s=play('vii'),baseline=evaluateDraft(s,bundle),b=structuredClone(bundle);
  b.coaches.forEach(c=>c.rarity='Bronze');b.players.forEach(p=>p.family='archive');
  expect(evaluateDraft(s,b)).toEqual(baseline);
  const sel=s.selections.find(x=>x.slotId.startsWith('bench'))!,p=player(b,sel.cardId);
  p.chemistry={kind:'icon',nationId:'EXTRA'};
  expect(evaluateDraft(s,b).chemistry).toEqual(baseline.chemistry);
 });
 it('keeps quality separate from chemistry, with normalized 0–100 score',()=>{
  const s=play('vii'),b=structuredClone(bundle);
  b.profiles.forEach(p=>p.attributes=Object.fromEntries(attributeIds.map(x=>[x,73])) as Attributes);
  b.players.forEach((p,i)=>p.chemistry={kind:'standard',nationId:`nation-${i}`,leagueId:`league-${i}`,clubId:`club-${i}`});
  b.coaches.forEach(c=>c.chemistry={nationId:'unmatched'});
  const r=evaluateDraft(s,b);
  expect(r.squadRating).toBeCloseTo(73);expect(r.quality).toBeCloseTo(100*72/98);
  expect(r.chemistry.total).toBe(0);expect(r.score).toBe(66.1);
 });
 it('legacy saved bundles with no card chemistry use real stored nation/club, no invented league',()=>{
  const old=structuredClone(bundle);old.rules='experiment-v1';old.players.forEach(p=>delete p.chemistry);
  const s=play('vii',2026,old),r=evaluateDraft(s,old);
  expect(r.chemistry.counts.leagues).toEqual({});expect(r.chemistry.total).toBeGreaterThanOrEqual(0);
  expect(decodeDraft({...s,rules:old.rules},old)).toEqual(s);
 });
});
