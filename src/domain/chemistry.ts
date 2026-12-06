import type { Bundle, Coach, Format, Player, PlayerChemistry, CoachChemistry } from './types';
import { edition } from './types';

export type ChemistryRole = PlayerChemistry['kind'];
export interface StarterChemistry { id:string; affiliation:PlayerChemistry; inPosition:boolean }
export interface CoachChemistryFact { affiliation: CoachChemistry }
export interface ChemistryThresholds {club:readonly [number,number,number];league:readonly [number,number,number];nation:readonly [number,number,number]}
// XVs use the familiar FC-style counts; Sevens needs its own attainable tiers.
export const chemistryThresholds:Record<Format,ChemistryThresholds>={
 xv:{club:[2,4,7],league:[3,5,8],nation:[2,5,8]},
 vii:{club:[2,3,5],league:[2,4,6],nation:[2,4,6]},
};
export function playerChemistryIdentity(bundle:Bundle,card:Player):PlayerChemistry {
 // Old fixture saves have no explicit chemistry or league. Do not invent a league.
 return card.chemistry??{kind:'standard',nationId:edition(bundle,card).context.nationality,
  clubId:edition(bundle,card).context.club||undefined};
}
export function coachChemistryIdentity(card:Coach):CoachChemistry {
 return card.chemistry??{nationId:card.context.nationality||undefined};
}
export function chemistryStarters(bundle:Bundle, cards:{id:string;card:Player;inPosition:boolean}[]):StarterChemistry[] {
 return cards.map(({id,card,inPosition})=>({id,affiliation:playerChemistryIdentity(bundle,card),inPosition}));
}
function increment(map:Map<string,number>,key:string|undefined,amount:number) {
 if(key)map.set(key,(map.get(key)??0)+amount);
}
const points=(n:number,t:readonly [number,number,number])=>n>=t[2]?3:n>=t[1]?2:n>=t[0]?1:0;
export function evaluateChemistry(starters:StarterChemistry[],coach:CoachChemistryFact|undefined,format:Format){
 const nations=new Map<string,number>(),leagues=new Map<string,number>(),clubs=new Map<string,number>();
 const active=starters.filter(p=>p.inPosition);
 const icons=active.filter(p=>p.affiliation.kind==='icon').length;
 for(const {affiliation:a} of active){
  switch(a.kind){
   case 'icon': increment(nations,a.nationId,2);break;
   case 'clubHero':increment(nations,a.nationId,1);increment(leagues,a.leagueId,2);break;
   case 'internationalHero':increment(nations,a.nationId,2);break;
   case 'standard':increment(nations,a.nationId,1);increment(leagues,a.leagueId,1);increment(clubs,a.clubId,1);break;
  }
 }
 // Icons have NO league, but add one threshold count to every *represented* league.
 for(const league of leagues.keys())leagues.set(league,leagues.get(league)!+icons);
 const thresholds=chemistryThresholds[format];
 const players=starters.map(p=>{
  const a=p.affiliation;
  if(!p.inPosition) return {id:p.id,kind:a.kind,points:0,base:0,
    nation:0,league:0,club:0,coach:0,reason:'Out of position',inPosition:false};
  if(a.kind!=='standard'){
   return {id:p.id,kind:a.kind,points:3,base:3,nation:0,league:0,club:0,coach:0,
    reason:`${a.kind} · automatic full chemistry`,inPosition:true};
  }
  const nation=points(nations.get(a.nationId)??0,thresholds.nation);
  const league=points(leagues.get(a.leagueId??'')??0,thresholds.league);
  const club=points(clubs.get(a.clubId??'')??0,thresholds.club);
  const coachMatch=!!coach?.affiliation&&(
   !!a.nationId && a.nationId===coach.affiliation.nationId ||
   !!a.leagueId && a.leagueId===coach.affiliation.leagueId
  );
  const coachBonus=coachMatch?1:0;
  const base=nation+league+club;
  const total=Math.min(3,base+coachBonus);
  return {id:p.id,kind:a.kind,points:total,base,nation,league,club,
   coach:coachBonus,reason:`Nation ${nation} + league ${league} + club ${club}${coachBonus?' + coach 1':''} (cap 3)`,inPosition:true};
 });
 const total=players.reduce((sum,p)=>sum+p.points,0),max=(format==='xv'?15:7)*3;
 return {players,total,max,raw:100*total/max,counts:{nations:Object.fromEntries(nations),leagues:Object.fromEntries(leagues),clubs:Object.fromEntries(clubs),icons}};
}
