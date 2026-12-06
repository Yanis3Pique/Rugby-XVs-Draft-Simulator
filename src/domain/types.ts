export const groups = {
 PAC: ['acceleration','sprintSpeed','agility','evasion'],
 PAS: ['shortPassing','longPassing','ruckDelivery','offloading','ballHandling','aerialContesting'],
 KIC: ['placeKicking','dropKicking','kickingDistance','handKickAccuracy','restartKicking'],
 ATK: ['contactCarrying','finishing','runningLines','supportPlay'],
 DEF: ['tackleTechnique','tacklePower','defensivePositioning','defensiveReading'],
 PHY: ['strength','stamina','balance','repeatEffort'],
 SET: ['looseheadTechnique','tightheadTechnique','hookingTechnique','lineoutJumping','lineoutThrowing','lineoutLifting','maulTechnique','jackaling','cleanoutTechnique','ballPresentation'],
 TAC: ['decisionMaking','gameManagement','composure','discipline'],
} as const;

export type Attribute = typeof groups[keyof typeof groups][number];
export type Attributes = Record<Attribute, number>;
export type SummaryGroup = keyof typeof groups;
export type SummaryRatings = Record<SummaryGroup, number>;
export const attributeIds = Object.values(groups).flat() as Attribute[];

export type Format = 'xv' | 'vii';
export type Population = 'men' | 'women';
export type PopulationStatus = 'provisional' | 'verified' | 'unresolved';
export type EvidenceConfidence = 'high' | 'medium' | 'low';
export type Model = string;
export type RulesVersion = 'experiment-v1' | 'fc-chemistry-v1';
export type BundleVersion = 'synthetic-v1' | 'real-men-dev-v0.2' | 'real-current-v1';

export type PlayerChemistryKind =
 | 'standard'
 | 'icon'
 | 'clubHero'
 | 'internationalHero';

export interface PlayerChemistry {
 kind: PlayerChemistryKind;
 nationId: string;
 leagueId?: string;
 clubId?: string;
 displayTeamId?: string;
}

export interface CoachChemistry {
 nationId?: string;
 leagueId?: string;
}

export interface Identity {
 id: string;
 name: string;
 dataKind: 'synthetic' | 'real';
 population?: Population;
}

export interface Context {
 nationality: string;
 team: string;
 club: string;
 start: number;
 end: number;
 league?: string;
}

export interface Edition {
 id: string;
 personId: string;
 label: string;
 format: Format;
 context: Context;
 hypothetical: boolean;
 population?: Population;
}

export interface Profile {
 id: string;
 editionId: string;
 attributes: Attributes;
 provenance: string;
}

export interface Player {
 kind: 'player';
 id: string;
 editionId: string;
 profileId: string;
 positions: Model[];
 primary: Model;
 /** Frozen published OVR for real content. When present, positional ratings are anchored to this value. */
 baseOvr?: number;
 /** Reviewed eight headline card stats. Real content can preserve these instead of re-deriving them at runtime. */
 summaries?: SummaryRatings;
 family: 'standard' | 'archive';
 rarity: 'Bronze' | 'Silver' | 'Gold';
 chemistry?: PlayerChemistry;
}

export interface Coach {
 kind: 'coach';
 id: string;
 personId: string;
 format: Format;
 context: Context;
 family: 'standard' | 'archive';
 rarity: 'Bronze' | 'Silver' | 'Gold';
 population?: Population;
 chemistry?: CoachChemistry;
}

export interface Partnership {
 a: string;
 b: string;
 format: Format;
 start: number;
 end: number;
 kind: 'partner' | 'coached';
 evidence: string;
}

export interface Bundle {
 version: BundleVersion;
 rules: RulesVersion;
 identities: Identity[];
 editions: Edition[];
 profiles: Profile[];
 players: Player[];
 coaches: Coach[];
 partnerships: Partnership[];
}

/**
 * Intermediate researched/provisional real-player catalogue.
 *
 * This remains separate from Bundle until identity/chemistry metadata is
 * sufficiently reconciled for playable real content.
 */
export interface RealCurrentPlayerRecord {
 id: string;
 source: string;
 sourcePlayerId: string;
 name: string;
 population: Population;
 populationStatus: PopulationStatus;
 format: Format;
 edition: {
  kind: 'current';
  label: string;
  ratingVersion: string;
  latestObservedYear: number;
 };
 position: {
  primaryModel: Model;
  eligibleModels: Model[];
  rawPosition: string;
  group: string;
  method: string;
  confidence: number;
 };
 rating: {
  ovr: number;
  summaries: SummaryRatings;
  attributes: Attributes;
  evidenceConfidence: EvidenceConfidence;
  numericMatchRows2022To2025: number;
  held2026Rows: number;
  reviewFlags: string[];
 };
 context: {
  observedCurrentTeam: string;
  teamContextLabel: string;
 };
 draftStatus: 'candidate' | 'position_review_required';
}

export interface RealPlayerCatalogue {
 schemaVersion: 'rugby-draft-player-catalogue-v0.1';
 contentVersion: string;
 population: Population;
 ratingVersion: string;
 sourceCount: number;
 importantLimitations: string[];
 players: RealCurrentPlayerRecord[];
}

export interface Slot {
 id: string;
 label: string;
 model?: Model;
 bench: boolean;
}

export interface Selection {
 instanceId: string;
 cardId: string;
 slotId: string;
}

export type Phase =
 | 'captainOffer'
 | 'captainPlacement'
 | 'starters'
 | 'bench'
 | 'coachOffer'
 | 'arranging'
 | 'completed';

export interface Offer {
 id: string;
 target: string;
 cards: string[];
}

export interface Draft {
 id: string;
 revision: number;
 format: Format;
 phase: Phase;
 seed: number;
 rng: number;
 rngVersion: 'mulberry32-v1';
 bundleHash: string;
 rules: RulesVersion;
 selections: Selection[];
 captain?: string;
 pendingCaptain?: string;
 coach?: string;
 kicker?: string;
 offer?: Offer;
 pickIndex: number;
}

export type Command = { revision: number } & (
 | { type: 'pick'; offerId: string; cardId: string }
 | { type: 'placeCaptain'; slotId: string }
 | { type: 'target'; slotId: string }
 | { type: 'swap'; a: string; b: string }
 | { type: 'captain' | 'kicker'; instanceId: string }
 | { type: 'complete' }
);

export type Result<T> =
 | { ok: true; value: T }
 | { ok: false; error: string };

export const round = (n: number, decimals = 0) =>
 Math.round((n + Number.EPSILON) * 10 ** decimals) / 10 ** decimals;

export const mean = (xs: number[]) =>
 xs.reduce((a,b) => a+b,0) / xs.length;

interface BundleIndex {
 players: Map<string,Player>;
 editions: Map<string,Edition>;
 profiles: Map<string,Profile>;
 identities: Map<string,Identity>;
 coaches: Map<string,Coach>;
}
const bundleIndexes=new WeakMap<Bundle,BundleIndex>();
function bundleIndex(b:Bundle):BundleIndex {
 let found=bundleIndexes.get(b);
 if(found)return found;
 found={
  players:new Map(b.players.map(x=>[x.id,x])),
  editions:new Map(b.editions.map(x=>[x.id,x])),
  profiles:new Map(b.profiles.map(x=>[x.id,x])),
  identities:new Map(b.identities.map(x=>[x.id,x])),
  coaches:new Map(b.coaches.map(x=>[x.id,x])),
 };
 bundleIndexes.set(b,found);
 return found;
}

export const player = (b: Bundle, id: string) => {
 const p=bundleIndex(b).players.get(id);
 if(!p) throw Error(`Unknown player ${id}`);
 return p;
};

export const edition = (b: Bundle, p: Player) => {
 const e=bundleIndex(b).editions.get(p.editionId);
 if(!e)throw Error(`Unknown edition ${p.editionId}`);
 return e;
};

export const personId = (b: Bundle, p: Player) =>
 edition(b,p).personId;

export const attributes = (b: Bundle, p: Player) => {
 const profile=bundleIndex(b).profiles.get(p.profileId);
 if(!profile)throw Error(`Unknown profile ${p.profileId}`);
 return profile.attributes;
};

export const displayName = (b: Bundle, p: Player | Coach) =>
 bundleIndex(b).identities.get(
  p.kind==='coach'?p.personId:personId(b,p)
 )!.name;
