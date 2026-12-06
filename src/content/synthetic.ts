import { attributeIds, type Bundle, type Attributes, type Format } from '../domain/types';
import { weights } from '../domain/ratings';
// Entire catalogue is fictional test data, including all relationship evidence.
export function createSyntheticBundle():Bundle {
 const b:Bundle={version:'synthetic-v1',rules:'fc-chemistry-v1',identities:[],editions:[],profiles:[],players:[],coaches:[],partnerships:[]};
 const surnames=['Vale','Rowan','Marlow','Reed','Ash','Wren','Cove','Finch','Stone','Alder'];
 const clubs=['Harbour','Forest','Summit','Valley','Coast','River','Lake','Stone','Bay','Hill','Port','Grove'];
 const leagues=['Fictional Atlantic League','Fictional Highland League','Fictional Pacific League','Fictional Central League'];
 Object.keys(weights).forEach((model,mi)=> {
  const format:Format=model.startsWith('XV-')?'xv':'vii';
  for(let i=0;i<10;i++) {
   const root=`synthetic:${model}:${i}`,personId=`${root}:person`,editionId=`${root}:edition`,profileId=`${root}:profile`;
   b.identities.push({id:personId,name:`${surnames[i]} ${model.replace(/.*-/,'')} ${mi+1}`,dataKind:'synthetic'});
   b.editions.push({id:editionId,personId,label:'2026 · fictional season',format,hypothetical:false,context:{nationality:`Region ${(mi+i)%9+1}`,team:`Union ${i%5+1}`,club:`${clubs[(mi*5+i)%clubs.length]} RFC`,start:2026,end:2026}});
   const a=Object.fromEntries(attributeIds.map((id,ai)=>[id,45+((mi*13+i*7+ai*11)%40)])) as Attributes;
   Object.keys(weights[model]).forEach((id,ai)=>a[id as keyof Attributes]=65+((i*3+mi+ai*5)%30));
   b.profiles.push({id:profileId,editionId,attributes:a,provenance:'synthetic fixture; not researched'});
   const positions=[model];
   if(model==='XV-LH'&&i===9)positions.push('XV-TH');
   if(model==='VII-C'&&i>=7)positions.push('VII-WING');
   const nationId=`Region ${(mi+i)%9+1}`;
   const leagueId=leagues[(mi+i)%leagues.length];
   const clubId=`${clubs[(mi*5+i)%clubs.length]} RFC`;
   const chemistry=i===0?{kind:'icon' as const,nationId,displayTeamId:'Rugby Icons'}
     :i===1?{kind:'clubHero' as const,nationId,leagueId,clubId}
     :i===2?{kind:'internationalHero' as const,nationId,displayTeamId:`Union ${i%5+1}`}
     :{kind:'standard' as const,nationId,leagueId,clubId};
   b.players.push({kind:'player',id:`${root}:card`,editionId,profileId,positions,primary:model,
     family:i===0||i===1||i===2?'archive':'standard',rarity:i%3===0?'Gold':i%3===1?'Silver':'Bronze',chemistry});
  }
 });
 for(const format of ['xv','vii'] as const)for(let i=0;i<5;i++) {
  const id=`synthetic:coach:${format}:${i}`;
  b.identities.push({id,name:`Coach ${['Linden','Birch','Cedar','Aspen','Hazel'][i]}`,dataKind:'synthetic'});
  b.coaches.push({kind:'coach',id:`${id}:card`,personId:id,format,context:{nationality:`Region ${i%4+1}`,team:`Union ${i+1}`,club:`${['Harbour','Forest','Summit','Valley','Coast'][i]} RFC`,start:2026,end:2026},family:'standard',rarity:i%3===0?'Gold':i%3===1?'Silver':'Bronze',chemistry:{nationId:`Region ${i%4+1}`,leagueId:leagues[i%leagues.length]}});
 }
 // Legacy partnership data belongs to an earlier chemistry prototype; no new links are generated.
 return b;
}
