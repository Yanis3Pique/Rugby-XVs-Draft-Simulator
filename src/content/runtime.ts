import { z } from 'zod';
import type {
  Attributes,
  Bundle,
  Coach,
  Edition,
  Format,
  Identity,
  Player,
  Population,
  Profile,
} from '../domain/types';
import { weights } from '../domain/ratings';
import { attributesSchema, decodeBundle } from './schema';

const nullableString = z.string().nullable();
const formatSchema = z.enum(['xv', 'vii']);
const populationSchema = z.enum(['men', 'women']);

const runtimeManifestSchema = z.object({
  schemaVersion: z.literal('rugby-draft-runtime-manifest-v1'),
  contentVersion: z.string().min(1),
  rulesVersion: z.literal('fc-chemistry-v1'),
  files: z.object({
    teams: z.string().min(1),
    players: z.object({
      xv: z.object({ men: z.string(), women: z.string() }).strict(),
      vii: z.object({ men: z.string(), women: z.string() }).strict(),
    }).strict(),
    coaches: z.object({
      xv: z.object({ men: z.string(), women: z.string() }).strict(),
      vii: z.object({ men: z.string(), women: z.string() }).strict(),
    }).strict(),
  }).strict(),
  counts: z.object({ players: z.record(z.string(), z.unknown()), coaches: z.record(z.string(), z.unknown()) }).strict(),
  sourceHashes: z.object({ players: nullableString, coaches: nullableString }).strict(),
}).strict();

const teamSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  type: nullableString,
  leagueId: nullableString,
  leagueName: nullableString,
  formatHint: formatSchema.nullable(),
}).strict();

const teamsShardSchema = z.object({
  schemaVersion: z.literal('rugby-draft-runtime-teams-v1'),
  contentVersion: z.string().min(1),
  teams: z.array(teamSchema),
}).strict();

const summariesSchema = z.object({
  PAC: z.number().int().min(1).max(99),
  PAS: z.number().int().min(1).max(99),
  KIC: z.number().int().min(1).max(99),
  ATK: z.number().int().min(1).max(99),
  DEF: z.number().int().min(1).max(99),
  PHY: z.number().int().min(1).max(99),
  SET: z.number().int().min(1).max(99),
  TAC: z.number().int().min(1).max(99),
}).strict();

const runtimePlayerSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  population: populationSchema,
  populationBasis: z.string(),
  format: formatSchema,
  baseOvr: z.number().int().min(1).max(99),
  ratingVersion: z.string().min(1),
  primaryPosition: z.string().min(1),
  primaryModel: nullableString,
  positions: z.array(z.string().min(1)),
  models: z.array(z.string().min(1)),
  draftEligible: z.boolean(),
  nationality: z.object({ name: z.string(), id: z.string() }).strict(),
  team: z.object({
    id: z.string(),
    name: z.string(),
    type: z.string(),
    leagueId: z.string(),
    leagueName: z.string(),
  }).strict(),
  summaries: summariesSchema,
  attributes: attributesSchema,
  confidence: nullableString,
  positionConfidence: z.number().min(0).max(1),
  reviewRequired: z.string(),
  asOfDate: z.string().min(1),
}).strict();

const playersShardSchema = z.object({
  schemaVersion: z.literal('rugby-draft-runtime-players-v1'),
  contentVersion: z.string().min(1),
  format: formatSchema,
  population: populationSchema,
  players: z.array(runtimePlayerSchema),
}).strict();

const runtimeCoachSchema = z.object({
  id: z.string().min(1),
  personId: z.string().min(1),
  name: z.string().min(1),
  population: populationSchema,
  populationBasis: z.string(),
  format: formatSchema,
  teamId: z.string().min(1),
  teamName: z.string().min(1),
  teamType: z.string(),
  competition: z.string(),
  role: z.string(),
  status: z.string(),
  confidence: z.string(),
  sourceUrl: z.string(),
  notes: nullableString,
  asOfDate: z.string().min(1),
  draftEligible: z.boolean(),
}).strict();

const coachesShardSchema = z.object({
  schemaVersion: z.literal('rugby-draft-runtime-coaches-v1'),
  contentVersion: z.string().min(1),
  format: formatSchema,
  population: populationSchema,
  coaches: z.array(runtimeCoachSchema),
}).strict();

export type RuntimeManifest = z.infer<typeof runtimeManifestSchema>;
export type RuntimePlayerRecord = z.infer<typeof runtimePlayerSchema>;
export type RuntimeCoachRecord = z.infer<typeof runtimeCoachSchema>;
export type RuntimeTeamRecord = z.infer<typeof teamSchema>;

function normalizedName(value:string) {
  return value.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
}

function rarityForOvr(ovr:number):Player['rarity'] {
  return ovr >= 75 ? 'Gold' : ovr >= 65 ? 'Silver' : 'Bronze';
}

function formatPrefix(format:Format) {
  return format === 'xv' ? 'XV-' : 'VII-';
}

export function compileRuntimeBundle(
  rawPlayers:unknown,
  rawCoaches:unknown,
  rawTeams:unknown,
):Bundle {
  const playersShard=playersShardSchema.parse(rawPlayers);
  const coachesShard=coachesShardSchema.parse(rawCoaches);
  const teamsShard=teamsShardSchema.parse(rawTeams);

  if(playersShard.contentVersion!==coachesShard.contentVersion || playersShard.contentVersion!==teamsShard.contentVersion)
    throw Error('Runtime content version mismatch. Re-run the content exporter.');
  if(playersShard.format!==coachesShard.format || playersShard.population!==coachesShard.population)
    throw Error('Runtime player/coach shard mismatch.');

  const format=playersShard.format;
  const population=playersShard.population;
  const prefix=formatPrefix(format);
  const records=playersShard.players.filter(p=>p.draftEligible && p.primaryModel?.startsWith(prefix));
  if(!records.length)throw Error(`No draft-eligible ${population} ${format} players in runtime content.`);

  const teamById=new Map(teamsShard.teams.map(t=>[t.id,t]));
  const nationIdByName=new Map<string,string>();
  for(const p of records)if(p.nationality.id)nationIdByName.set(normalizedName(p.nationality.name),p.nationality.id);
  // Common display-name aliases where the national-team label and nationality label differ.
  const aliasPairs:[string,string][]=[
    ['usa','united states'],['united states of america','united states'],['hong kong china','hong kong'],
    ['korea','south korea'],['chinese taipei','taiwan'],['cote d ivoire','ivory coast'],
  ];
  for(const [alias,canonical] of aliasPairs){
    const id=nationIdByName.get(normalizedName(canonical));if(id)nationIdByName.set(normalizedName(alias),id);
  }

  const identities:Identity[]=[];
  const editions:Edition[]=[];
  const profiles:Profile[]=[];
  const players:Player[]=[];
  const coaches:Coach[]=[];
  const identityIds=new Set<string>();

  function addIdentity(identity:Identity){
    if(identityIds.has(identity.id))return;
    identityIds.add(identity.id);identities.push(identity);
  }

  for(const record of records){
    const primary=record.primaryModel!;
    const models=[...new Set(record.models.filter(m=>m.startsWith(prefix)&&!!weights[m]))];
    if(!models.includes(primary))models.unshift(primary);
    if(!weights[primary])continue;

    const personId=`real:player:${record.id}:person`;
    const editionId=`real:player:${record.id}:edition:current`;
    const profileId=`real:player:${record.id}:profile:current`;
    const cardId=`real:player:${record.id}:card:standard`;

    addIdentity({id:personId,name:record.name,dataKind:'real',population});
    editions.push({
      id:editionId,personId,label:`2026 current · ${record.ratingVersion}`,format,hypothetical:false,population,
      context:{
        nationality:record.nationality.name,
        team:record.nationality.name,
        club:record.team.name,
        league:record.team.leagueName||undefined,
        start:2026,end:2026,
      },
    });
    profiles.push({
      id:profileId,editionId,attributes:record.attributes as Attributes,
      provenance:`canonical runtime ${playersShard.contentVersion}; ${record.ratingVersion}; confidence ${record.confidence??'unknown'}; as of ${record.asOfDate}`,
    });
    players.push({
      kind:'player',id:cardId,editionId,profileId,positions:models,primary,baseOvr:record.baseOvr,
      summaries:record.summaries,
      family:'standard',rarity:rarityForOvr(record.baseOvr),
      chemistry:{
        kind:'standard',
        nationId:record.nationality.id||normalizedName(record.nationality.name),
        ...(record.team.leagueId?{leagueId:record.team.leagueId}:{}),
        ...(record.team.id?{clubId:record.team.id}:{}),
      },
    });
  }

  for(const record of coachesShard.coaches.filter(c=>c.draftEligible)){
    const personId=`real:${record.personId}`;
    const cardId=`real:coach:${record.id}`;
    addIdentity({id:personId,name:record.name,dataKind:'real',population});
    const team=teamById.get(record.teamId);
    const national=record.teamType==='national';
    const nationId=national?nationIdByName.get(normalizedName(record.teamName)):undefined;
    const leagueId=!national?team?.leagueId??undefined:undefined;
    coaches.push({
      kind:'coach',id:cardId,personId,format,population,family:'standard',rarity:'Silver',
      context:{
        nationality:national?record.teamName:'',
        team:record.teamName,
        club:national?'':record.teamName,
        league:team?.leagueName??undefined,
        start:2026,end:2026,
      },
      chemistry:{...(nationId?{nationId}:{}),...(leagueId?{leagueId}:{})},
    });
  }

  if(!coaches.length)throw Error(`No draft-eligible ${population} ${format} coaches in runtime content.`);

  return decodeBundle({
    version:'real-current-v1',
    rules:'fc-chemistry-v1',
    identities,editions,profiles,players,coaches,partnerships:[],
  });
}

async function fetchJson(url:string):Promise<unknown>{
  const response=await fetch(url,{headers:{Accept:'application/json'}});
  if(!response.ok)throw Error(`Could not load runtime content ${url} (${response.status} ${response.statusText}).`);
  return response.json() as Promise<unknown>;
}

const RUNTIME_BASE='/data/runtime/';
export async function loadRuntimeManifest():Promise<RuntimeManifest>{
  return runtimeManifestSchema.parse(await fetchJson(`${RUNTIME_BASE}manifest.json`));
}

export async function loadRuntimeBundle(format:Format,population:Population='men'):Promise<Bundle>{
  const manifest=await loadRuntimeManifest();
  const playerFile=manifest.files.players[format][population];
  const coachFile=manifest.files.coaches[format][population];
  const [players,coaches,teams]=await Promise.all([
    fetchJson(`${RUNTIME_BASE}${playerFile}`),
    fetchJson(`${RUNTIME_BASE}${coachFile}`),
    fetchJson(`${RUNTIME_BASE}${manifest.files.teams}`),
  ]);
  return compileRuntimeBundle(players,coaches,teams);
}
