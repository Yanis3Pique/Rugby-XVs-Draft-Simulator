# Rugby Draft — player database

Foundation v0.1 · 21 September 2026 · Entity boundaries confirmed; field contracts are reversible architecture decisions; gameplay policies retain P/O status in [DECISIONS.md](DECISIONS.md).

## Storage model and authority

Author reviewed JSON documents grouped by entity type. Build validation produces one immutable, indexed content bundle. This is a logical data model, not a requirement for SQL, a backend or one giant handwritten JSON file. Use opaque stable IDs and explicit foreign keys. Records have schemaVersion, revision and editorialStatus (`research`, `reviewed`, `published`, `retired`). Retiring content prevents new offers but preserves old saves.

| Entity | Key fields | Responsibility / cardinality |
|---|---|---|
| PlayerIdentity | playerId, displayName, fullName?, aliases[], birth/death facts?, nationalities[], measurements[], biographyClaimIds[] | One real person; many editions. No OVR, family or chemistry totals |
| CareerAffiliation | affiliationId, playerId, teamId, formatId, categoryId, period, role/level, sourceIds | Dated representation, including club/franchise/provincial/national distinctions |
| PlayerEdition | editionId, playerId, scope, label, assessmentPeriod, context, historicalStatus, basisEditionId? | One defined historical or hypothetical interpretation, many card definitions |
| AbilityProfile | profileId, editionId, formatId, attributeSchemaVersion, assessmentVersion, attributes, review | Reusable immutable complete attribute assessments for one format |
| PositionEligibility | eligibilityId, editionId, formatId, positionId, status, period, evidence | Verified experience or explicitly editorial/hypothetical allowance; not OVR |
| PlayerCardDefinition | cardId, editionId, formatProfiles[], primaryPositionByFormat, eligibilityIds[], rarityId, familyId, presentationId, roles[], abilities[], chemistryContextId | Draftable, immutable versioned card definition; links profiles rather than copying biography |
| PlayerDraftInstance | instanceId, cardId, definitionRevision, selectedAtPick, slotId? | Mutable placement in exactly one draft; instance ID deterministic from draft/pick |
| CoachIdentity | coachId, displayName, aliases[], nationalities[], biographyClaimIds[] | Separate role/entity, no player attributes; optional samePersonAsPlayerId for a verified dual career |
| CoachingAppointment | appointmentId, coachId, teamId, formatId, categoryId, role, period, sourceIds | Head coach/assistant/etc explicitly recorded; achievements attributed appropriately |
| CoachCardDefinition | coachCardId, coachId, appointmentContextIds[], formatEligibility[], rarity, rarityAssessment, familyId, presentationId | Rarity explanation and declared context, no OVR; one selected coach card per draft |
| CoachDraftInstance | instanceId, coachCardId, definitionRevision, selectedAtPick | Separate tagged variant from player instance; cannot occupy player slots |
| TeamIdentity | teamId, names over time, organisationType, categoryId, predecessor/successor refs? | Representation unit, not merely a nation; no automatic merger chemistry |
| Competition / Season | competitionId, formatId, categoryId; seasonId, date span | World Cup XVs/Sevens and editions remain distinguishable |
| Source / EvidenceClaim | sourceId, bibliographic metadata; claimId, subject, assertion, source refs, assessment | Traceability independent of portrait rights |
| PerformanceRecord | recordId, subject, scope, metricVersion, observations[], sourceIds | Observed historical performance, never intrinsic ability |
| PartnershipEvidence | partnershipId, playerIds, formatId, teamId, period, kind, matchRefs/sourceIds | Explicit shared appearances or documented partnership; not guessed from club overlap |
| ChemistryContext | contextId, edition/card/coach owner, affiliationRefs[], representationRefs[], period policy | Frozen editorial selection of applicable connections |
| AssetRecord | assetId, creator, sourceUrl?, licence, permittedUses, attribution, reviewStatus | Artwork provenance and release permission, independent of factual sources |

`formatProfiles` contains explicit `(formatId, abilityProfileId)` entries; none are inferred from a Sevens-looking frame. A gameplay variant refers to a different reviewed profile with `basisProfileId` and a documented delta assessment. Do not layer unlimited runtime bonuses. Identical gameplay with a different design may share the same profile and eligibility references.

## Dates, nationality and history

- Model uncertain dates with precision (`day`, `month`, `year`, `unknown`) and earliest/latest bounds when supported. Do not turn “2010” into an invented exact date. Overlap may be `confirmed`, `possible`, or `none`.
- Nationality/citizenship is a sourced identity fact, not birthplace, ethnicity or international eligibility. Allow multiple values and dated changes.
- National-team representation belongs to affiliation records. Different senior/age-grade, Sevens/XVs, combined or invitational teams get explicit identities. No assumption that one nation equals one team.
- Height/weight have units, observation date/period and source; editions may refer to measurements from their period. Do not use current weight for a teenage edition without evidence.
- Career history records are immutable revisions with provenance. A shared institution decades apart can support only an institutional link under the chosen policy.

## Edition scope: discriminated alternatives

| scope.kind | Required detail | Prohibited inference |
|---|---|---|
| season | competition/season references or a defined calendar season span | A season label alone does not identify one team |
| period | bounded start/end, rationale | Do not select unrelated best-ever values without declaring composite treatment |
| tournament | competitionEditionId, participation evidence, performance span | “World Cup” does not mean champion |
| prime | declared window or explicitly `careerComposite`, selection method, chemistry context | Prime is not a factual season; careerComposite is an editorial construction |
| hypothetical | basisEditionId, targetFormatId, adaptation method, visible disclaimer | No invented format appearances, achievements or verified positions |

For the brief's Carter examples, “2005”, “2015”, “Prime” and “World Cup” are **design examples only** until their exact periods and evidence are researched. A 2015 tournament edition differs from a full-year 2015 edition. An Icon family can style either; it does not automatically convert either into Prime.

An edition can have multiple format profiles only where its scope supports them. A hypothetical conversion normally gets a separate edition referencing its historical basis. Every card declares its primary display position per available format; placing it elsewhere shows actual-slot OVR alongside that base display value.

## Attribute assessment and publication contract

An attribute assessment contains:

| Field | Meaning |
|---|---|
| value | Integer 1–99; absent only in unpublished research records |
| method | `measuredMapping`, `statisticalEstimate`, `footageReview`, `editorialAssessment`, `hypotheticalAdaptation`; may list contributing methods |
| evidenceConfidence | `high`, `medium`, `low`, with reason; concerns evidence, not ability |
| sourceRefs | Claim/source IDs plus relevant page, match, timestamp or table locator |
| rationale | Why evidence supports this value and which context limitations apply |
| assessmentVersion / rubricVersion | Reproducible assessment and scale identity |
| assessor / reviewedBy / assessedAt | Editorial audit, not engine time inputs |
| basisAssessmentId? / adjustment? | Original estimate, signed adjustment and rationale; final value still explicit |
| plausibleRange? | Editorial sensitivity interval; not a statistical confidence interval unless a method supports that claim |

Profile publication requires all catalogue attributes, at least one eligible position, format consistency and review. Synthetic fixtures have `dataKind: synthetic`, reserved IDs and a build exclusion from real release bundles. They are never labelled researched players.

## Positional evidence and eligibility

Separate the research record from the game permission. A record can report `documentedPrimary`, `documentedSecondary`, `editorialRoleMapping`, or `hypothetical`. Store sources, frequency if actually known, scope and explanatory note. The configured pool decides which statuses it accepts. Absence is unknown, not “never played there.”

The slot has an ID (e.g. xv-4) and a position requirement; that requirement maps to a rating model (e.g. XV-LOCK). Generic evidence of “wing” may be explicitly mapped to both left/right game slots with `editorialRoleMapping`; do not claim specific left/right appearances. No analogous casual conversion between LH and TH. Sevens evidence often needs broader forward/back role mapping; this is visible editorial mapping, never XVs eligibility inheritance.

## Performance statistics: scope before value

Record scope includes subject kind (`player`, `team`, `unit`), subject ID, format, competition/season/phase, date range, representation team, category, inclusion policy (e.g. internationals versus all appearances), provider and coverage. Use metric definitions with unit, semantics and version. Prevent duplicate records for an identical provider/scope/metric; retain conflicting providers as separate observations pending editorial choice.

Each observation is one of:

| status | Fields / display |
|---|---|
| known | Numeric value, including genuine 0; source and scope required |
| unknown | Not established yet; display “Unknown” |
| unavailable | Sought but not available in the cited coverage; explain reason |
| notApplicable | Metric does not apply to that scope; display “N/A” |

Omitted fields are schema errors where a metric is required, not implicit zeroes. A source with no field does not prove the event never occurred. Use a nonnegative integer for counts, decimal values and explicit units for time/distance.

Supported initial metric registry: appearances, starts, minutes, tries, conversions, penaltyGoals, dropGoals, points, carries, metresGained, lineBreaks, defendersBeaten, passes, offloads, handlingErrors, tacklesMade, tacklesMissed, dominantTackles, turnoversWon, kicksFromHand, kickingMetres, goalKickAttempts, goalKickSuccesses, scrumsWon, scrumsLost, lineoutsWon, lineoutsLost, penaltiesConceded, yellowCards, redCards. Each entry declares allowed subject kinds. Scrum/lineout wins usually require team/unit context; do not blindly attach team totals to every starter. Provider definitions can differ for metres, turnovers and dominant tackles.

Derived rates require compatible scope, definitions and complete denominators. Tackle success = made/(made+missed); goal-kick success = successes/attempts. Zero attempts returns undefined with reason `noAttempts`, not 0%. Unknown input propagates unknown. Do not average percentages across seasons; combine valid numerators and denominators. Do not sum overlapping career and season totals. Per-80 is an XVs analysis convention, not a default for Sevens. Store provider-reported points if useful, but mark whether reported or derived; historical point calculation requires a period-specific scoring rule. Do not apply today's try value to all historical careers.

Future simulated matches use a separate namespace/store and match IDs. They can refer to player/card IDs but must never overwrite real records or feed the research database as evidence.

## Coach classification model

Bronze/Silver/Gold is an editorial career assessment with `rubricVersion`, `asOf`, scoped achievements, evidence confidence and rationale. It is not a numeric field disguised as OVR. The rubric is in [RATING_METHODOLOGY.md](RATING_METHODOLOGY.md). Coach appointments retain historical details; a card's context prevents unlimited whole-career connection stacking (P15).

Format eligibility needs verified coaching experience, or an expressly allowed editorial policy—not player fame. Assistant appointments are not head-coaching titles. Unknown evidence is research status, not Bronze by default. No coach profile may contain player attributes, positional OVR, stat boosts or rarity-derived chemistry.

## Validation and revisions

Validate local shapes then graph integrity: globally unique namespaced IDs; all references resolve; exact attribute schema; date bounds valid; format/category consistency; published profiles complete; primary position in game-eligible set; competition scope valid; coach format and context valid; rights-reviewed assets only in public manifest. Chemistry context references must belong to the relevant identity and be compatible with declared period policy.

Separate `schemaVersion` (shape), `contentVersion` (records), `attributeSchemaVersion` (catalogue), `assessmentVersion` (values), `ratingWeightsVersion` (OVR), `rulesVersion` (mechanics) and `presentationVersion` (art). Editing a source URL is not a game rebalance; changing an ability is. Saves pin the specific compiled bundle, described in [ARCHITECTURE.md](ARCHITECTURE.md).

## First research pilot

Target 40 unique identities within the requested 30–50 range: approximately 28 primarily XVs and 12 primarily Sevens; documented crossover editions are additional records, not extra identities. Allocation is provisional until O01. Cover all 13 XVs rating models, both prop sides, throwing hookers, varied back-row roles and all six Sevens models. Include several eras, regions, famous and less-famous players, and credible non-elite comparators. This sample evaluates ratings; it does not promise exactly five choices per release slot.

First ingestion batch: one LH, one hooker, one TH, one lock, one SH, one FH, one outside back and two Sevens specialists; at least one historical edition and one evidence-backed crossover comparison. Research people and seasons before naming the final cohort. No real player facts or ratings are fabricated in these documents.
