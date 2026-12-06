# Rugby Draft — architecture

Foundation v0.1 · 21 September 2026 · Pragmatic modular monolith; no application code created yet

## Architectural position

One TypeScript project with explicit module boundaries is sufficient. Use pure functions and tagged data types for the engine, a thin application layer for orchestration, React for presentation, and adapters for content/persistence. SOLID is served by narrow responsibilities and replaceable boundaries—not an interface for every helper or a class hierarchy of card types.

Changing every gameplay rule without touching code is not a realistic goal. New configuration values should be data-only; genuinely new mechanics require code in their owning module and targeted tests. Adding an attribute necessarily affects its schema/rubric/content and possibly weights: localisation is achievable, zero impact is not.

## Stack assessment

| Choice | Use / reason | Cost / boundary |
|---|---|---|
| TypeScript strict | Domain IDs, tagged variants, exhaustive command/error handling | Static types do not validate imported JSON |
| React + Vite | Browser SPA; local UI state and static deployment fit current scope | No server features; real frontend still needs accessibility testing |
| Zod | Content/save decoding and precise validation errors | Graph references and semantic checks need domain validators |
| Vitest | Fast pure-domain tests and adapter contracts | Real IndexedDB/resume behavior still needs browser integration |
| IndexedDB + Dexie adapter | Transactional local save/bundle storage with versioned DB schema | Quota/eviction/browser failures; no promise of cloud durability |
| CSS Modules + CSS variables | Local component styles plus shared tokens and family themes | Requires disciplined accessible components, not a free design system |
| npm + lockfile | Familiar single-project dependency management | Pin compatible versions and Node engine in M1, do not invent version numbers now |

Do not add Next.js, Redux, Zustand, XState, ECS, an event bus or microservices. A small explicit phase union and command reducer solve current transitions. Reconsider a store only when measured cross-screen state needs exceed context/controller ergonomics. No backend need exists yet; a future trusted online leaderboard would be a new requirement because local scores can be edited.

Official technical sources checked 21 September 2026: [Vite guide](https://vite.dev/guide/), [React reducer/context guidance](https://react.dev/learn/scaling-up-with-reducer-and-context), [Zod](https://zod.dev/), [Vitest](https://vitest.dev/guide/), [Dexie design](https://dexie.org/docs/Tutorial/Design). These verify relevant capabilities, not mandate the architecture. Dependency versions and browser support must be checked again at installation.

## Modules, contracts and tests

| Module / proposed folder | Owns | Allowed dependencies | Independent test boundary |
|---|---|---|---|
| domain/types | IDs, records, tagged commands/errors, readonly values | TypeScript only | Compile-time exhaustiveness; schema contract fixtures |
| domain/formats | Slot/preset definitions and configuration invariants | types | Counts, distinct slots, rating-model mapping, bench requirements |
| domain/eligibility | Card/coach permission by format, position and pool policy | types, format contracts | Unknown/hypothetical/front-row/category cases |
| domain/ratings | Detailed-weight OVR and headline summaries | types | Bounds, exact arithmetic examples, monotonicity; no content loading |
| domain/squad | Placements, swaps, completeness, duplicate and coverage constraints | types, formats, eligibility | Invalid swaps, distinct-person front-row cover, captain validity |
| domain/feasibility | Completion witnesses and strict-offer-width certification | types, squad/eligibility constraints | Dead-end fixtures and exhaustive tiny-pool comparison |
| domain/chemistry | Connection evidence reduction and explanation breakdown | types | Rarity independence, no stacking, context dates, caps |
| domain/draft | Phase transitions, target selection, offers, picks | types, formats, eligibility, squad, feasibility, random | Deterministic selection, stale command rejection, terminal states |
| domain/random | Pure seeded PRNG and weighted sampling | types | Known vectors, range, stable ordering, state continuation |
| domain/evaluation | Q/C/score composition and component explanation | types, ratings, chemistry, squad | Formula fixtures, invalid squad rejection, rounding |
| content | Zod schemas, loaders, graph checks, compilation/indexes | domain contracts, Zod | Duplicate refs, schema versions, incomplete publication |
| application | Use-case/controller orchestration, ports, autosave sequencing, view selectors | domain APIs, repository interfaces | Fake repository/RNG inputs, effects once per command |
| adapters/persistence | Dexie database, save decode/migrations, transactions | application ports, content/save schemas | In-memory contract then real browser adapter integration |
| ui | React screens, card rendering, accessible inputs | application view models/commands, presentation registry | Interaction, keyboard, responsive and visual checks |
| presentation | Card themes/templates/tokens and asset manifests | presentation types only | All families, long names, fallback art and no gameplay changes |

`domain/draft` receives candidate-quality annotations from a selector when the experimental offer policy needs ratings/chemistry; it does not import UI selectors. Application composes the selector from ratings/chemistry. Feasibility must not import the draft controller—its input is constraints plus assignments. This avoids the most likely circular dependency.

```mermaid
flowchart TD
  UI["React UI"] --> App["Application controller"]
  UI --> Art["Presentation registry"]
  App --> Engine["Pure domain modules"]
  App --> Ports["Repository ports"]
  Storage["IndexedDB adapter"] -. "implements" .-> Ports
  Content["Validated content bundle"] --> App
```

Composition root wires adapters to ports. Domain never imports React, Zod, Dexie, localStorage, IndexedDB, fetch, Date, performance or Math.random. Runtime validation lives at boundaries; already validated content is not reparsed on every click. Enforce import rules with ESLint restrictions and a CI dependency check when modules exist. Avoid a giant public barrel that accidentally re-exports browser adapters into engine tests.

## Domain interfaces to establish in M1

These are interface sketches, not an instruction to generate a codebase:

| Function / port | Contract |
|---|---|
| evaluatePosition(attributes, weightProfile) | Returns raw OVR, displayed OVR and attribute contributions; no eligibility claim |
| checkEligibility(card, slot, rules) | Returns allowed/status/reasons; never calls OVR |
| validateSquad(assignments, definitions, rules) | Structured errors and coverage witness; no mutation |
| canComplete(partial, remainingPeople, constraints) | Result with a witness or specific impossible-coverage reason |
| certifyOfferWidth(stateSpace, width, budget) | certified / impossible / indeterminate; never converts budget exhaustion to success |
| createOffer(request, candidateIndex, policy, rngState) | Ordered safe candidates, relaxation reasons and nextRngState |
| transition(state, command, gameContext) | Result<nextState, domainError>; deterministic and free of I/O |
| evaluateChemistry(squadFacts, coachFacts, policy) | Per-player links/reasons and aggregate; accepts no rarity/ability fields |
| evaluateDraft(squad, definitions, evaluationPolicy) | Raw components, display values, rule/version refs or validation errors |
| DraftRepository.load/save/list/remove | Async application port; save includes expected revision for conflicts |

Use plain discriminated unions such as `CardDefinition = PlayerCardDefinition | CoachCardDefinition` with `kind` tags. Shared visual props do not imply shared gameplay inheritance. Role tags have a definition registry but no ability execution engine. State references immutable definitions instead of copying them into each slot.

## State and commands

Phases: `captainOffer`, `captainPlacement`, `starters`, `bench`, `coachOffer`, `arranging`, `completed`. Setup validates a configuration before creating the first phase. Errors are return values, not implicit phase changes. UI-only state (open profile, selected tab, hover, animation) remains outside the domain draft.

DraftState contains draftId, stateRevision, phase, presetId, bundleHash, rule-version refs, ordered selections, slot assignments, captainInstanceId, coachInstanceId, currentOffer (offerId, target, ordered card refs), RNG algorithm/version/state and pickIndex. The application's metadata envelope adds creation/update timestamps using an injected clock; timestamps do not affect game choices.

Commands carry expectedStateRevision; a pick additionally carries offerId and offered cardId. Double clicks, stale offers and out-of-phase commands reject cleanly. Accepted picks consume precisely the documented RNG transitions; rejected commands, rendering and profile inspection consume none. Instance IDs derive from draft ID plus accepted pick index and kind. The application creates the initial draft ID/seed at the boundary, then passes them in.

A React effect must not generate a new offer on mount. Controller actions own offer generation and persistence. React development rerenders must not duplicate picks or PRNG calls. No massive global store containing the complete content database, portrait blobs and UI state.

## Determinism

Implement a small explicitly versioned 32-bit PRNG, for example `mulberry32-v1`, with fixed test vectors once approved in M1. It is for reproducibility, not security. Encode seed/state as unsigned integers; define UTF-8 seed-string hashing if text seeds are supported. Candidate ordering is stable by ID before sampling. Weighted random selection handles zero/empty buckets explicitly and uses one documented arithmetic/order policy.

Reproducibility key = seed + RNG version + engine/rules version + preset + content bundle hash + chosen actions. Same seed with changed content does not mean same draft. Persist the current offer and RNG state; do not reconstruct already displayed offers from a newer catalogue. Keep rule numbers as integers/rationals where practical, with specified rounding only at output boundaries.

## Persistence and migrations

Proposed Dexie stores: `drafts` (key draftId, revision, updatedAt), `bundles` (key content/rules hash), and `settings` (small preferences). An immutable bundle contains all draftable definitions needed for **future** offers, assessments, eligibility, chemistry facts, policies and config. Saving only selected cards is insufficient. Assets stay outside the bundle, addressed by stable manifests; missing portraits fall back without changing mechanics.

Save envelope includes saveSchemaVersion, database-independent state, content/rules bundle refs, algorithm versions and app metadata. Persist bundle and draft atomically when first referenced. Existing bundles are shared between drafts, not duplicated per slot. Garbage-collect only unreferenced bundles with explicit retention logic; never delete one still used by a resumable draft.

Autosave after each accepted action in order. Maintain saved versus pending revision; UI reports save failures and offers retry/export. Do not announce success until the transaction commits. Optimistic UI may continue in memory with a visible unsaved state; the last committed valid draft remains recoverable. Cross-tab writes use expected revision checks inside a transaction; reject a stale writer and offer reload/copy. No silent last-write-wins.

Migration flow: read raw envelope → identify version → validate that old version → pure one-step migrations → validate current state and references → commit atomically with backup/recovery data. Test each supported path. Database schema upgrades (Dexie) and save document migrations are separate. Unknown newer save versions are preserved and reported unsupported, not reset. Invalid JSON, missing bundle, unknown engine version and quota failures receive specific errors. Never replace a damaged save with a fresh draft without user action.

Pinning data/config cannot execute an unsupported old algorithm. For V1, support its engine version explicitly; later upgrades must retain an adapter for supported old versions or offer an explicit copy/rebase flow showing changed scores. Do not silently reinterpret existing drafts. Optional JSON export/import belongs with persistence because local browser storage can be lost; it is a backup, not cloud save. Validate import sizes/structures and references.

## Verification strategy

| Required area | Concrete checks |
|---|---|
| Data | Invalid 0/100/NaN/fraction attributes; unique IDs; missing refs; inconsistent period/format; missing assessments |
| OVR | Independent hand-calculated fixture; all-identical vector; zero/negative/invalid weights; monotonicity; shared slot models |
| Eligibility | LH vs TH; unknown role; hypothetical disabled; coach format; card primary position; wing role mapping |
| Squads | XVs 15+8, Sevens 7+5; coach count; duplicates across editions; front-row matching; invalid captain/placements |
| Chemistry | Nationality != representation; same club different era; evidence-free overlap; capped nonstacking links; bench exclusion; rarity irrelevant |
| Offers | Stable sorted inputs; one identity per offer; rejected cards reusable; safe picks; empty rarity buckets; small pool; strict width certification |
| Transitions | Stale offer/revision; double pick; phase errors; valid completion; no edits to completed state |
| Persistence | Roundtrip current offer/RNG; old migration fixtures; future versions; missing bundle; quota error; conflict; transaction rollback |
| UI integration | Complete Sevens draft/resume; XVs front-row arrangement; keyboard choose/place; visual family does not change ability |

For feasibility, exhaustively compare tiny artificial pools against brute force. For random selection, fixed seeds prove reproducibility, not distribution fairness; add a bounded distribution sanity test only once rarity policy exists. For larger pools run simulation to identify offer-quality issues, but do not claim simulation proves strict five-wide reachability. Test semantic invariants and important invalid cases, not snapshots mirroring every line of implementation.

## Extensibility impact map

| Change | Expected edits | Must remain untouched |
|---|---|---|
| Add researched player/edition | Content records and validation/research review | Engine/UI rules |
| Add visual family | Presentation config/assets; maybe a new template if structure genuinely differs | Ratings, chemistry, person records |
| Add attribute | Attribute registry/schema, rubric, affected profiles/content, explicit migration | Draft flow and persistence adapter logic |
| Change OVR weights | Versioned weight configs + calibration tests | Player biography, UI components |
| Change chemistry | Chemistry policy/module + tests; new rule version | Squad placement implementation, attributes |
| Add format preset | Slots/eligibility/model/rules configs and coverage tests | Shared identity schema; no cloned engine |
| Add genuinely new sport mechanic | Owning domain module and narrow composition contract | Unrelated card artwork/data |
| Add match simulation later | New simulation module consuming resolved squads/attributes, separate event/stat records | Existing historical records; save migrations may still be needed |

Keep the initial implementation small: establish contracts using fixtures before constructing every listed directory. See [ROADMAP.md](ROADMAP.md) for the actual first ticket and [DECISIONS.md](DECISIONS.md) for unapproved gameplay choices.
