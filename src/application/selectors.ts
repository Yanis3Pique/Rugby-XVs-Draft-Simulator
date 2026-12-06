import { attributes, displayName, edition, type Bundle, type Coach, type Player } from '../domain/types';
import { evaluatePlayerPosition, summaries } from '../domain/ratings';
import { playerChemistryIdentity, coachChemistryIdentity } from '../domain/chemistry';

export function cardView(b:Bundle,c:Player|Coach,model?:string){
 const context=c.kind==='player'?edition(b,c).context:c.context;
 const playerChem=c.kind==='player'?playerChemistryIdentity(b,c):undefined;
 const coachChem=c.kind==='coach'?coachChemistryIdentity(c):undefined;
 const chem=playerChem??coachChem!;
 const isPlayer=c.kind==='player';
 const club=playerChem?.kind==='icon' ? playerChem.displayTeamId??'Rugby Icons'
  :playerChem?.kind==='internationalHero' ?playerChem.displayTeamId??context.team
  :playerChem ? context.club||playerChem.clubId||'' : ''; // IDs drive chemistry; context drives human-readable labels.
 return {id:c.id,name:displayName(b,c),kind:c.kind,family:c.family,rarity:c.rarity,
  nationality:context.nationality||chem.nationId||'',team:context.team,club,
  league:context.league||chem.leagueId,chemistryKind:playerChem?.kind??'coach',
  position:isPlayer?(model||c.primary):'COACH',
  ovr:isPlayer?evaluatePlayerPosition(b,c,model||c.primary).display:undefined,
  stats:isPlayer?(c.summaries??summaries(attributes(b,c))):undefined};
}
