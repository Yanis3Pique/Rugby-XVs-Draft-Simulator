# Rugby Draft — roadmap and first implementation ticket

Foundation v0.1 · 21 September 2026 · Incremental work; no application implementation in this delivery

## Milestones

| Milestone | Concrete deliverables | Dependencies | Acceptance / exit gate |
|---|---|---|---|
| M0 — foundation (this delivery) | Eight consistent Markdown documents; source references; decisions register; scoped M1 | User brief and rules research | All requested documents present; proposals distinguished from requirements; no fabricated real-player dataset |
| M1 — domain kernel | Small TS/Vitest project; schemas, both format configs, rating/eligibility/squad functions; marked synthetic fixtures; README commands | M0; fixture policy can proceed while gameplay proposals remain open | Tests below pass; pure engine imports; no app screens or mass real content |
| M2 — deterministic draft | Phase controller, PRNG, candidate generation, completion solver, demo/strict policy handling | M1; review P03–P06, P09, P11–P12 | Full fixture draft for both formats; no unsafe accepted picks; deterministic restart; honest strict-width certification |
| M3 — first playable vertical slice | Browser Sevens draft through captain, 7+5, coach, arrangement, simple profile, provisional chemistry/results, local save/resume | M2; experimental P08/P10 named and pinned; M4 research begins independently after P01/P13/O01 review | End-to-end browser checklist below; synthetic versus researched content explicit; reduced offers explicitly demo-only |
| M4 — researched pilot | Approximately 30–50 unique people, evidence/assessment records, calibration log, positional coverage report; separately researched coach cohort | Review attribute/era/population policy; M1 validator | All published profiles complete and sourced; multiple eras/regions/formats; gaps/conflicts recorded; no release five-choice promise from count alone |
| M5 — original visual system + XVs playable | Chosen editable card direction; Standard plus special family; full XVs flow and front-row cover; detailed viewer/compare; responsive interactions | M3, pilot content sufficient for demonstration; review P02/O03 | Both formats playable; eight-stat proposal reviewed; coach distinct; no family-to-gameplay coupling; mobile/keyboard checks |
| M6 — balancing and content expansion | Offer audits, chemistry A/B comparison, score sensitivity, rarity policy, expanded specialist/coach pools | M4/M5, P07–P15 decisions | Every enabled release preset meets strict five-choice policy; no universal best coach; documented balance findings |
| M7 — V1 release candidate | Full stated V1 scope, migration fixtures, save/export handling, asset/source rights manifest, static production build, release checklist | M6; public-content rights review; concrete hosting/repository choice | No synthetic fixtures in real pool; both formats complete; five-card release drafts; no material data/eligibility bugs; user review before public release |

M3 is intentionally a small playable milestone, not a reduction of V1 to Sevens. Both formats exist in domain tests before UI completion; XVs ships in V1. Research runs alongside implementation where tasks are independent; this is scheduling advice, not a request for agent delegation.

## M1 — ready-to-implement ticket

**Goal:** prove the data → validation → positional rating → eligible squad boundary without building the entire game.

Expected review size: a small project skeleton and focused modules, split into reviewable changes. Do not use a line-count target as a reason to under-test correctness. Do not scaffold every future module just because ARCHITECTURE names it.

### Deliverables

1. Repository-ready files: package/lockfile, compatible pinned Node engine, strict TypeScript, Vitest, basic lint/import restrictions, README with install/typecheck/test commands. No remote repository creation or publication assumed.
2. Stable ID types and tagged player/coach card contracts. Boundary schemas for synthetic identities, editions, ability profiles, eligibility and format/preset definitions.
3. Proposed 41-attribute registry as an explicitly experimental config, plus versioned candidate weight profiles from ATTRIBUTE_SYSTEM. If P01 changes, change this config before bulk content.
4. Both preset definitions: XVs 15+8 and Sevens 7+5. Distinct slot IDs, rating-model references, explicit bench/eligibility policy inputs.
5. Pure evaluatePosition, checkEligibility and validateSquad functions returning explainable results. No draft controller, React component, IndexedDB adapter or chemistry engine in this ticket.
6. Minimal synthetic fixtures covering all position models, including a dual-eligible player, two editions of one person, a specialist prop, invalid refs and a separate coach. A larger synthetic full-squad fixture may be generated in tests with deterministic names/IDs; it is not published player content.
7. Test report and a short module contract explanation, with unresolved P/O choices linked to DECISIONS.

### Required acceptance cases

| Case | Expected result |
|---|---|
| Synthetic XV-LH example from ATTRIBUTE_SYSTEM | Raw 77.5; display 78 |
| Every attribute fixed at 73 | Every valid profile returns raw/display 73 |
| Attribute 0, 100, fractional or missing in published profile | Validation fails with field path |
| Weight references unknown attribute, negative weight, nonunit sum | Invalid profile rejected |
| Two records reuse an ID / reference missing edition | Graph validation rejects |
| High-strength/high-OVR winger placed at LH | Ineligible regardless of numeric suitability |
| LH-only player at TH | Rejected without verified/permitted TH eligibility |
| Valid XVs starter and replacement fixture | Fifteen starters, eight bench, six distinct front-row people and coverage pass under P11 fixture policy |
| One dual-sided bench prop counted as both LH and TH cover | Rejected if distinct coverage cannot be assigned |
| Valid Sevens fixture | Seven starters, five bench; no XVs cover rule applied |
| Two editions of one person under P03 | Duplicate-person violation |
| Same rating model for locks/wings | Correct OVR sharing with independent slot occupancy/eligibility |
| Coach in a player slot / wrong format | Rejected; schema cannot require coach OVR |
| Profile confidence/family/rarity changes | No OVR change |
| Test runtime has no browser APIs | Domain tests still run successfully |

M1 completion report must say what was implemented, commands actually run, pass/fail results and remaining limitations. Documentation-only interfaces in this foundation are not completed code.

## M2 — candidate solver risk spike

Before polishing offers, build a tiny pool where a versatile early pick can starve an obscure slot. Compare solver results against exhaustive brute force. Prove the difference between basic completion and five-wide future choice. Evaluate arbitrary target ordering versus fixed schedules; record runtime and choose a bounded supported policy. An indeterminate certification blocks strict-release enablement, but need not block labelled demo mode.

M2 exits only when every offered fixture candidate preserves the configured guarantee; random retries are not an acceptable solution. Rarity/style variety comes after hard correctness.

## First playable vertical slice — M3

**Player experience:** choose the Sevens demonstration preset → select captain and slot → draft other starters → draft five bench players → choose a coach → inspect/swap legally → see provisional quality/chemistry/result → reload and resume at the identical offer or completed result.

It uses one readable original temporary card layout and generic artwork, not final premium art. UI displays all candidate profile attributes; research fixtures are explicitly labelled. Prefer the first reviewed real mini-cohort if ready, but do not block engine validation by fabricating evidence. Five choices where safe; smaller offers only under approved P04 demo policy. Strict release mode remains disabled unless certified.

**Acceptance checklist:**

- One complete 7+5+coach flow in a real browser, including captain placement and legal bench swap.
- Same seed/bundle/actions reproduces offer order and final components.
- Reload midway preserves current five-or-fewer demo offer, selected players, phase and RNG continuation.
- Complete result independently recomputes from saved state; no family/rarity attribute boosts.
- Invalid move explains eligibility; stale/double selection does not duplicate a pick.
- Saving failure is visible and retains the last committed valid state; JSON export path available.
- Keyboard-only operation and a narrow mobile layout work; no drag-only controls.
- All fixture identities visibly synthetic unless replaced by reviewed records; no uncleared third-party photographs/logos.

This slice answers “is drafting enjoyable?” before expensive card art and hundreds of player profiles. Review offer diversity, connection explanations and time-to-complete in a short playtest with Yanis. Record findings, not just preference-driven rewrites.

## V1 release gate

| Scope requirement | Evidence required |
|---|---|
| Both formats and benches | Browser full-flow checks + domain composition tests |
| Research-backed full statistics | Reviewed complete ability profiles; historical performance unknowns explicit; sources available in viewer |
| Historic/current and format accuracy | Pilot/launch coverage matrix; hypothetical cards labelled and pool policy explicit |
| Coaches | Distinct entities/cards, format evidence, rarity rubric, chemistry only |
| Original multiple card families | Editable reusable templates; same data consistent under re-skin |
| Captain/five-choice draft | Deterministic offers and safe placements; enabled presets satisfy declared width guarantee |
| Squad management/chemistry/score | Explained legal swaps, tested calculations and versioned policies |
| Save/resume | Browser transaction checks, migration fixtures, unsupported-version recovery |
| Public assets/content | Permission/status manifest; no rights-unknown release assets |
| Maintainability | Import-boundary checks; README; decisions/docs updated; Git repository is source of truth once created |

## Main risks and responses

| Risk | Response / stop condition |
|---|---|
| Research burden dominates development | Validate nine representative records before scaling; revise weak rubrics rather than mass-impute |
| Pool cannot sustain five choices | Separate pilot/demo/release policies; expand verified specialists or revise preset with approval |
| Chemistry favours documented modern dynasties | Compare alternative policies and achievable ranges by era; no invented partnerships |
| Original art consumes months before gameplay works | Approve three card studies; build a complete small loop first |
| Save upgrades change old drafts | Pin bundle and algorithm contracts; explicit migrations/rebase choices |
| Future-proofing becomes speculative framework work | Add boundaries for real needs; no simulation/economy infrastructure in V1 |

No fixed completion date is promised: research completeness, five-choice certification and visual iteration are the critical uncertainties. Estimate milestone duration only after M1/M2 and the nine-record research sample provide actual effort data.

## Implementation progress — 21 September 2026

The user subsequently authorized a progressive implementation across both formats. Domain kernel, deterministic draft, local-save vertical slice, and playable XVs/Sevens UI are now implemented as a synthetic experimental demo. See IMPLEMENTATION_REPORT.md for actual test evidence. This does not mark M4 researched pilot, M6 balancing/strict-release certification or M7 researched public release complete. The original milestone descriptions above remain the release roadmap.
