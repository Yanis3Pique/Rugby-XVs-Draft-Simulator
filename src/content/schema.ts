import { z } from 'zod';
import {
 attributeIds,
 groups,
 type Bundle,
 type Draft,
 type RealPlayerCatalogue,
 personId,
 player,
} from '../domain/types';
import { weights } from '../domain/ratings';
import { slots } from '../domain/formats';
import { canComplete, validateSquad } from '../domain/squad';
import { captainSlots, isSafeCandidate } from '../domain/draft';

const id=z.string().min(1).max(160);
const format=z.enum(['xv','vii']);
const population=z.enum(['men','women']);
const rules=z.enum(['experiment-v1','fc-chemistry-v1']);
const bundleVersion=z.enum(['synthetic-v1','real-men-dev-v0.2','real-current-v1']);

const context=z.object({
 nationality:z.string(),
 team:z.string(),
 club:z.string(),
 start:z.number().int(),
 end:z.number().int(),
 league:z.string().optional(),
}).strict().refine(c=>c.start<=c.end,'Invalid context period');

const family=z.enum(['standard','archive']);
const rarity=z.enum(['Bronze','Silver','Gold']);

const playerChemistrySchema=z.object({
 kind:z.enum(['standard','icon','clubHero','internationalHero']),
 nationId:z.string(),
 leagueId:z.string().optional(),
 clubId:z.string().optional(),
 displayTeamId:z.string().optional(),
}).strict();

const coachChemistrySchema=z.object({
 nationId:z.string().optional(),
 leagueId:z.string().optional(),
}).strict();

export const attributesSchema=z.object(
 Object.fromEntries(
  attributeIds.map(a=>[a,z.number().int().min(1).max(99)])
 )
).strict();

const summariesSchema=z.object(
 Object.fromEntries(
  Object.keys(groups).map(g=>[g,z.number().int().min(1).max(99)])
 )
).strict();

export const realCurrentPlayerRecordSchema=z.object({
 id,
 source:z.string().min(1),
 sourcePlayerId:z.string().min(1),
 name:z.string().min(1),
 population,
 populationStatus:z.enum(['provisional','verified','unresolved']),
 format,
 edition:z.object({
  kind:z.literal('current'),
  label:z.string().min(1),
  ratingVersion:z.string().min(1),
  latestObservedYear:z.number().int().min(1800).max(2200),
 }).strict(),
 position:z.object({
  primaryModel:z.string().min(1),
  eligibleModels:z.array(z.string().min(1)),
  rawPosition:z.string(),
  group:z.string(),
  method:z.string().min(1),
  confidence:z.number().min(0).max(1),
 }).strict(),
 rating:z.object({
  ovr:z.number().int().min(1).max(99),
  summaries:summariesSchema,
  attributes:attributesSchema,
  evidenceConfidence:z.enum(['high','medium','low']),
  numericMatchRows2022To2025:z.number().int().nonnegative(),
  held2026Rows:z.number().int().nonnegative(),
  reviewFlags:z.array(z.string()),
 }).strict(),
 context:z.object({
  observedCurrentTeam:z.string(),
  teamContextLabel:z.string(),
 }).strict(),
 draftStatus:z.enum(['candidate','position_review_required']),
}).strict();

export const realPlayerCatalogueSchema=z.object({
 schemaVersion:z.literal('rugby-draft-player-catalogue-v0.1'),
 contentVersion:z.string().min(1),
 population,
 ratingVersion:z.string().min(1),
 sourceCount:z.number().int().nonnegative(),
 importantLimitations:z.array(z.string()),
 players:z.array(realCurrentPlayerRecordSchema),
}).strict();

export function decodeRealPlayerCatalogue(raw:unknown):RealPlayerCatalogue {
 const catalogue=realPlayerCatalogueSchema.parse(raw) as RealPlayerCatalogue;

 if(catalogue.sourceCount!==catalogue.players.length)
  throw Error('Real catalogue sourceCount does not match player count.');

 const ids=catalogue.players.map(p=>p.id);
 if(new Set(ids).size!==ids.length)
  throw Error('Duplicate real catalogue record ID.');

 const sourceIds=catalogue.players.map(p=>p.sourcePlayerId);
 if(new Set(sourceIds).size!==sourceIds.length)
  throw Error('Duplicate real catalogue sourcePlayerId.');

 for(const p of catalogue.players) {
  if(p.population!==catalogue.population)
   throw Error(`Population mismatch for ${p.id}.`);

  if(!p.id.startsWith('real:'))
   throw Error(`Real catalogue ID must use real: namespace: ${p.id}`);

  if(p.draftStatus==='candidate') {
   if(!weights[p.position.primaryModel])
    throw Error(`Unknown candidate primary model for ${p.id}.`);

   if(!p.position.eligibleModels.includes(p.position.primaryModel))
    throw Error(`Candidate primary model not present in eligibility for ${p.id}.`);

   if(p.position.eligibleModels.some(model=>!weights[model]))
    throw Error(`Candidate has unknown eligible model for ${p.id}.`);

   const prefix=p.format==='xv'?'XV-':'VII-';

   if(!p.position.primaryModel.startsWith(prefix))
    throw Error(`Candidate primary model does not match format for ${p.id}.`);

   if(p.position.eligibleModels.some(model=>!model.startsWith(prefix)))
    throw Error(`Candidate eligibility crosses formats for ${p.id}.`);
  }
 }

 return catalogue;
}

export const bundleSchema=z.object({
 version:bundleVersion,
 rules,
 identities:z.array(
  z.object({
   id,
   name:z.string().min(1),
   dataKind:z.enum(['synthetic','real']),
   population:population.optional(),
  }).strict()
 ).max(12000),
 editions:z.array(
  z.object({
   id,
   personId:id,
   label:z.string(),
   format,
   context,
   hypothetical:z.boolean(),
   population:population.optional(),
  }).strict()
 ).max(12000),
 profiles:z.array(
  z.object({
   id,
   editionId:id,
   attributes:attributesSchema,
   provenance:z.string().min(1),
  }).strict()
 ).max(12000),
 players:z.array(
  z.object({
   kind:z.literal('player'),
   id,
   editionId:id,
   profileId:id,
   positions:z.array(id).min(1),
   primary:id,
   baseOvr:z.number().int().min(1).max(99).optional(),
   summaries:summariesSchema.optional(),
   family,
   rarity,
   chemistry:playerChemistrySchema.optional(),
  }).strict()
 ).max(12000),
 coaches:z.array(
  z.object({
   kind:z.literal('coach'),
   id,
   personId:id,
   format,
   context,
   family,
   rarity,
   population:population.optional(),
   chemistry:coachChemistrySchema.optional(),
  }).strict()
 ).max(1000),
 partnerships:z.array(
  z.object({
   a:id,
   b:id,
   format,
   start:z.number().int(),
   end:z.number().int(),
   kind:z.enum(['partner','coached']),
   evidence:z.string().min(1),
  }).strict()
 ).max(20000),
}).strict();

export function decodeBundle(raw:unknown):Bundle {
 const b=bundleSchema.parse(raw) as Bundle;

 const ids=[
  ...b.identities,
  ...b.editions,
  ...b.profiles,
  ...b.players,
  ...b.coaches,
 ].map(x=>x.id);

 if(new Set(ids).size!==ids.length)
  throw Error('Duplicate content ID.');

 if(b.version==='synthetic-v1') {
  if(ids.some(x=>!x.startsWith('synthetic:')))
   throw Error('Synthetic bundle requires reserved identity namespace.');

  if(b.identities.some(i=>i.dataKind!=='synthetic'))
   throw Error('Synthetic bundle cannot contain real identities.');
 }

 if(b.version==='real-men-dev-v0.2') {
  const identityById=new Map(b.identities.map(i=>[i.id,i]));

  for(const p of b.players) {
   const e=b.editions.find(e=>e.id===p.editionId);
   const identity=e?identityById.get(e.personId):undefined;

   if(!identity || identity.dataKind!=='real' || identity.population!=='men')
    throw Error('Real men development bundle contains a non-men real player identity.');
  }
 }

 if(b.version==='real-current-v1') {
  const identityById=new Map(b.identities.map(i=>[i.id,i]));
  for(const p of b.players) {
   const e=b.editions.find(e=>e.id===p.editionId);
   const identity=e?identityById.get(e.personId):undefined;
   if(!identity || identity.dataKind!=='real')
    throw Error('Real current bundle contains a non-real player identity.');
   if(p.baseOvr===undefined)
    throw Error(`Real current player is missing frozen base OVR: ${p.id}`);
  }
 }

 for(const e of b.editions)
  if(!b.identities.some(p=>p.id===e.personId))
   throw Error('Missing edition identity.');

 for(const p of b.profiles)
  if(!b.editions.some(e=>e.id===p.editionId))
   throw Error('Missing profile edition.');

 for(const p of b.players){
  const e=b.editions.find(e=>e.id===p.editionId);
  const a=b.profiles.find(a=>a.id===p.profileId);

  if(!e||!a||a.editionId!==e.id)
   throw Error('Invalid player profile/edition reference.');

  if(
   !p.positions.includes(p.primary) ||
   new Set(p.positions).size!==p.positions.length ||
   p.positions.some(
    m=>!weights[m]||!m.startsWith(e.format==='xv'?'XV-':'VII-')
   )
  )
   throw Error('Invalid primary position or format eligibility.');
 }

 for(const c of b.coaches)
  if(!b.identities.some(i=>i.id===c.personId))
   throw Error('Missing coach identity.');

 for(const e of b.partnerships)
  if(
   e.start>e.end ||
   e.a===e.b ||
   ![e.a,e.b].every(id=>b.identities.some(i=>i.id===id))
  )
   throw Error('Invalid relationship evidence.');

 return b;
}

const uint=z.number().int().min(0).max(0xffffffff);

export const draftSchema=z.object({
 id,
 revision:z.number().int().nonnegative(),
 format,
 phase:z.enum([
  'captainOffer',
  'captainPlacement',
  'starters',
  'bench',
  'coachOffer',
  'arranging',
  'completed',
 ]),
 seed:uint,
 rng:uint,
 rngVersion:z.literal('mulberry32-v1'),
 bundleHash:id,
 rules,
 selections:z.array(
  z.object({
   instanceId:id,
   cardId:id,
   slotId:id,
  }).strict()
 ).max(23),
 captain:id.optional(),
 pendingCaptain:id.optional(),
 coach:id.optional(),
 kicker:id.optional(),
 offer:z.object({
  id,
  target:id,
  cards:z.array(id).min(1).max(5),
 }).strict().optional(),
 pickIndex:z.number().int().nonnegative(),
}).strict();

export function decodeDraft(raw:unknown,b:Bundle):Draft {
 const s=draftSchema.parse(raw) as Draft;

 const ids=s.selections.map(x=>x.instanceId);
 if(new Set(ids).size!==ids.length)
  throw Error('Duplicate instance.');

 if(s.selections.some(x=>!b.players.some(p=>p.id===x.cardId)))
  throw Error('Missing selected card.');

 const all=slots(s.format);
 const full=s.phase==='arranging'||s.phase==='completed';

 if(full) {
  const errors=validateSquad(
   b,
   s.format,
   s.selections,
   s.captain,
   s.coach
  );
  if(errors.length) throw Error(errors.join(' '));
  if(s.offer||s.pendingCaptain)
   throw Error('Finished selection contains an active offer.');
 } else {
  if(!canComplete(b,s.format,s.selections))
   throw Error('Saved squad cannot be completed.');

  if(s.coach)
   throw Error('Coach selected before coach phase.');

  if(
   s.phase==='captainOffer' &&
   (s.selections.length||s.captain||s.pendingCaptain)
  )
   throw Error('Invalid captain offer phase.');

  if(
   s.phase==='captainPlacement' &&
   (
    !s.pendingCaptain ||
    s.selections.length ||
    s.offer ||
    !captainSlots(s,b,s.pendingCaptain).length
   )
  )
   throw Error('Invalid captain placement.');

  if(
   !['captainOffer','captainPlacement'].includes(s.phase) &&
   !s.selections.some(
    x=>x.instanceId===s.captain&&!x.slotId.startsWith('bench')
   )
  )
   throw Error('Missing starter captain.');

  const remaining=all.filter(
   x=>!s.selections.some(y=>y.slotId===x.id)
  );

  if(
   s.phase==='starters' &&
   (
    !remaining.some(x=>!x.bench) ||
    s.selections.some(x=>x.slotId.startsWith('bench'))
   )
  )
   throw Error('Invalid starters phase.');

  if(
   s.phase==='bench' &&
   (!remaining.length||remaining.some(x=>!x.bench))
  )
   throw Error('Invalid bench phase.');

  if(s.phase==='coachOffer'&&remaining.length)
   throw Error('Incomplete squad before coach offer.');

  if(s.phase!=='captainPlacement') {
   if(!s.offer&&s.phase!=='starters')
    throw Error('Missing saved offer.');

   if(s.offer){
    const target=s.offer.target;

    if(
     (s.phase==='captainOffer'&&target!=='captain') ||
     (s.phase==='coachOffer'&&target!=='coach') ||
     (s.phase==='bench'&&target!==remaining[0]?.id) ||
     (
      s.phase==='starters' &&
      !remaining.some(x=>!x.bench&&x.id===target)
     )
    )
     throw Error('Offer target does not match phase.');

    if(s.offer.cards.some(x=>!isSafeCandidate(s,b,target,x)))
     throw Error('Unsafe or unknown saved offer.');

    const people=s.offer.cards.map(
     x=>target==='coach'
      ? b.coaches.find(c=>c.id===x)!.personId
      : personId(b,player(b,x))
    );

    if(new Set(people).size!==people.length)
     throw Error('Duplicate offer identity.');
   }
  }
 }

 if(s.pickIndex!==s.selections.length+(s.coach?1:0))
  throw Error('Invalid pick counter.');

 if(
  s.kicker &&
  !s.selections.some(
   x=>x.instanceId===s.kicker&&!x.slotId.startsWith('bench')
  )
 )
  throw Error('Invalid goal kicker.');

 return s;
}
