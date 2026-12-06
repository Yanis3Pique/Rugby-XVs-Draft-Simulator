# Rugby Draft — game design

Foundation v0.1 · 21 September 2026 · Confirmed scope plus explicitly labelled proposals

## Game promise

Build a recognisable rugby squad through interesting card choices, then improve its arrangement and connections. The reward is a team worth inspecting and comparing—not a claim of simulated match strength. Both XVs and Sevens share one content model and engine. Historical authenticity and transparent editorial judgments matter as much as attractive cards.

V1 contains both formats, researched historical/contemporary editions, detailed attributes, positional OVR, coach cards, multiple original families, five-card choices, captain, starters/bench, squad management, chemistry, final score, player viewer and local save/resume. Excluded: match simulation, multiplayer, accounts/cloud, packs/markets, training/fitness, evolutions, career or currency.

## Rugby formats: facts versus game presets

| Format | Confirmed game squad | Rules context |
|---|---|---|
| XVs | 15 starters, 8 replacements, one coach | World Rugby Law 3 permits up to 15 on field and eight replacements in internationals. A 23-player squad has specific six-front-row-player and replacement-cover provisions [R1] |
| Sevens | 7 starters, 5 replacements, one coach | Sevens Law 3 permits seven on field and up to five replacements; organiser provisions still matter [R2] |

These are pinned game presets. Real tournament squad registrations may differ from a matchday bench. We are not implementing live-match substitution laws in a draft builder.

XVs slot map:

| Slot IDs | Position | Rating model |
|---|---|---|
| xv-1 | Loosehead prop | XV-LH |
| xv-2 | Hooker | XV-HK |
| xv-3 | Tighthead prop | XV-TH |
| xv-4, xv-5 | Locks | XV-LOCK |
| xv-6 | Blindside flanker | XV-BF |
| xv-7 | Openside flanker | XV-OF |
| xv-8 | Number eight | XV-N8 |
| xv-9 | Scrum-half | XV-SH |
| xv-10 | Fly-half | XV-FH |
| xv-11, xv-14 | Left wing, right wing | XV-WING |
| xv-12 | Inside centre | XV-IC |
| xv-13 | Outside centre | XV-OC |
| xv-15 | Fullback | XV-FB |

**P11:** require bench cover by three distinct eligible players for LH, HK and TH, with five flexible bench places. Enforce six distinct front-row-capable people across the full 23 as well as cover; a multi-position prop cannot count as two people. Initial bench reservations simplify drafting, but final validation uses coverage matching rather than permanent shirt-number restrictions. No mandatory 5–3/6–2 split. This is our stricter/simple game preset informed by Law 3, not a complete law simulator.

**P12:** Sevens uses slot IDs vii-1/2/3/4/5/6/7 with names Prop / Hooker / Prop / Scrum-half / Fly-half / Centre / Wing and rating models VII-PROP/HK/PROP/SH/FH/C/WING. World Rugby describes three forwards/four backs and less pronounced positional differences than XVs [R3]; its Sevens scrum law requires three bound players [R4]. Treat these seven labels as our initial game preset, not immutable universal shirt numbers or equally rigid specialist roles. Broader documented Sevens role evidence can support explicit editorial eligibility mappings. Do not infer Sevens role from XVs position. Bench: five flexible Sevens-eligible players; no XVs front-row cover rule. Alternative forward/back presets can be added as data.

## Proposed draft flow (P05/P06)

1. Choose format and visible pool/preset. Show historical-only versus hypothetical-inclusive content policy, expected offer size and seed. No paid mechanics.
2. Receive five viable captain candidates spanning several positions/styles when pool permits. Captain is an opening squad anchor, not a new attribute or guaranteed highest-rated card.
3. Select a captain and choose an eligible starter slot. A candidate is offered only if at least one such placement permits completion; validate the selected placement again. Captain receives no OVR/chemistry multiplier and remains captain when moved.
4. Draft other starters. User chooses the next vacant slot; offer generation is position-aware. Show remaining specialist requirements. Auto-order may recommend scarce positions, but is not a hidden rule.
5. Draft bench reservations and then flexible replacements. Every chosen person is unique under P03.
6. Offer five format-eligible coaches (P06/P15), with an explanation of each coach's connection effects. Choose one; no numeric coach OVR.
7. Arrange players, compare actual-slot OVR and chemistry, inspect evidence/edition details, designate an optional goal kicker for information.
8. Complete only when squad, captain and coach validate. Show immutable final result and offer a separate editable copy if later desired; do not silently change a completed score.

No initial tactical identity requirement: it adds choices before there is a mechanic that earns their complexity. A future preset can define objectives; current style descriptions are informational. The captain can be redesignated during arrangement (proposal); it has no scoring effect. A captain must be a selected starter at completion.

## Offers: constraints before spectacle

**P03:** one real person per squad and per offer, even when multiple cards/editions exist. Group by playerId before sampling, then choose an eligible edition. This prevents players with many promotional cards appearing disproportionately often. Previously rejected cards may appear in later rounds; selected identities cannot. Coach identity uniqueness applies within the coach offer.

Proposed generator stages:

1. Resolve the pinned content bundle, format, pool/category, edition policy, duplicate policy and target slot/reservation.
2. Filter to published, fully assessed, eligible player cards. No family-derived eligibility. Exclude selected identities.
3. For each candidate and proposed placement, prove a valid completion remains possible using the feasibility contract below. Strict five-choice mode additionally retains only successor states certified for the remaining offer-width guarantee; ordinary completion safety is insufficient there.
4. From safe distinct identities, sample without replacement using explicit seeded RNG. Rarity weights are policy inputs; no release probabilities are asserted yet.
5. Prefer variety in role, institutional connections, edition and actual-position rating. A proposed offer mix is quality leader / connector / specialist / two varied choices. These are soft targets, not guarantees; avoid forcing obviously bad cards to fill a label.
6. Store the exact ordered offer and RNG state before exposing it. Opening profiles or reloading never consumes new randomness.

If a rarity bucket is empty, redistribute its mass over nonempty allowed buckets with a recorded reason. For soft variety, relax role diversity first, then rating band and rarity preferences. **Never relax format, publication status, person uniqueness, positional eligibility or completion viability silently.** No bounded random retry loop that can hang on a small pool. Preflight coach availability too: at least one in demo mode and five distinct format-eligible coach identities in strict mode; their chemistry desirability is not an eligibility constraint.

Proposal for later tuning: avoid strictly dominated options on actual-slot OVR, marginal chemistry and specialist fit where feasible. Do not claim these metrics capture every subjective choice. Record anonymous local debug counters during development rather than add analytics infrastructure.

## Feasibility and the five-card conflict

Thirty to fifty research subjects are enough to test a model, not enough to promise a rich full XVs draft. Five eligible LH candidates in one offer does not ensure five remain for its bench cover. Multiple editions of the same five people do not solve unique-person scarcity.

`canComplete` answers whether selected fixed placements plus remaining distinct identities can fill all slots/reservations and global coverage constraints. For simple slot rules, use bipartite matching between people and remaining slots. Collapse card alternatives per person but retain a witness card for each possible edge. Where coverage requirements extend beyond slots, use a small deterministic backtracking search with matching-based pruning; one completed assignment must satisfy all constraints together. Independent “one eligible player per slot” counts are insufficient.

Critical distinction: **a completion exists** does not mean **every future round has five safe options**. Demo mode can guarantee completion with variable-size offers. Strict release mode needs `canCompleteWithOfferWidth(5)`: for each reachable target choice, at least five safe distinct candidates whose resulting states satisfy the same property. Captain placement and arbitrary slot selection are part of this state space. Use memoised search for small fixture pools; for larger pools, publish a conservative coverage certificate or restrict a declared slot schedule when necessary, rather than pretend sampled seeds prove all paths. Exact verification is potentially expensive: establish a documented bound and fail certification if exceeded, not silently pass.

**P04:** research/demo mode shows 1–5 genuine choices with a visible reduced-offer label. Strict release mode must provide five, using a sufficiently broad curated pool and certified preset. If no valid completion exists, reject starting that configuration with concrete missing-coverage information. A corrupt/incompatible mid-draft save is a recoverable error, never an excuse to insert invented cards. No placeholder duplicates masquerading as five choices.

## Squad management

Commands: select offered candidate, place captain, choose target slot, swap two instances, move between starter/bench, assign captain, select coach, complete. The engine checks every transition. UI previews a legal swap's resulting OVR and chemistry, and explains a rejected move. No UI-written eligibility rules. Drag/drop has equivalent select-and-place buttons and keyboard controls. A player cannot occupy two slots; a coach cannot occupy a player slot. Bench rearrangements cannot circumvent specialist coverage.

The player viewer shows identity, edition scope, format, all 41 proposed attributes, eight group summaries, eligible positions and their provenance, role tags, positional OVR and weight version, relevant records and source references, confidence and hypothetical labels. Unknown statistics remain visibly unknown.

## Roles and ability labels (P16)

Roles are editorial descriptions with evidence and applicable formats/positions; they are not exclusive classes or free stat bonuses. Multiple may apply, but show at most two prominently. A new role definition is content; its label never creates a rule implicitly.

| Role | Typical context / identifying emphasis |
|---|---|
| Complete Playmaker | Distribution, running threat and game control; usually halfbacks or a distributing back |
| Running Playmaker | Evasion, running lines and passing threat; halfback/centre/fullback contexts |
| Territorial Controller | Hand-kick execution and match management; often SH/FH/FB |
| Scrum Specialist | Evidence-backed specialist scrum technique at an eligible front-row position |
| Mobile Prop | Verified prop with strong open-play movement, support and repeated work |
| Ball Carrier | Effective contact carrying, presentation and continuity across eligible positions |
| Breakdown Specialist | Legal contest and/or cleanout excellence, explicitly described |
| Defensive Organiser | Documented coordination plus positioning/reading; no inference from tackles alone |
| Lineout General | Documented calling/organisation of the lineout; jumping alone is insufficient |
| Aerial Specialist | Competitive high-ball or restart reception excellence |
| Finisher | Strong chance conversion, lines and evasive execution |
| Counterattacker | Transition decisions, evasion, support and running threat |

Suggested original ability-label vocabulary for later visual trials: Precision Boot, Turnover Craft, Cutting Step, High-Ball Authority, Hold the Line. These are **descriptive only in V1** and have no execution triggers, OVR effects or draft-score bonuses. Keep one canonical Lineout General role rather than duplicate the same phrase as both role and ability. Any future mechanical ability needs a defined trigger, effect, limits, tests and a decision entry before implementation.

## Chemistry alternatives

EA's historical 2015 FUT explanation documents position, club/league/nationality and manager links [R5]. It is a historical comparison, **not a claim about FC 26/27 mechanics**. The useful lesson is a visible trade-off between individual quality and connections; we do not copy branding, exact thresholds, loyalty mechanics or attribute boosts.

| Alternative | Mechanic | Benefit | Cost |
|---|---|---|---|
| A: squad thresholds | Several players sharing one identity/team category unlock capped tiers | Easy counting and clear targets | Encourages national/club stacks, abrupt jumps |
| B: capped strongest connections — recommended P08 | Each starter uses their strongest two peer links plus a capped coach link | Mixed squads remain viable; history has explicit meaning | Needs detailed reason display; weakly linked eras can suffer |
| C: rugby unit graph | Defined front row, lineout, halfback, midfield and back-three links | More positional arrangement decisions | Overlapping units and Sevens topology complicate balance and data |

All are design proposals. Only B is specified below for prototype comparison; A/C are alternatives, not simultaneous mechanics.

### Proposed B formula, chemistry-v0-experiment

Inputs: starter instances, assigned positions, frozen chemistry contexts, coach context, explicit partnership evidence and configuration. Base attributes/OVR do not enter.

For distinct starters i,j, let L(i,j) be the **maximum**, not sum, of applicable evidence classes:

| Link | Strength | Required evidence |
|---|---:|---|
| Shared nationality | 0.5 | Sourced identity facts applicable to context; no inference from birthplace |
| Same represented national team | 1 | Same team ID in applicable edition context |
| Same club/franchise institution | 1 | Applicable affiliation refs; may be different eras, labelled institutional |
| Documented on-field partnership | 3 | Explicit shared-match/partnership evidence compatible with the editions and format |
| None / unknown | 0 | No invented relationship |

Use max to avoid nationality+national-team+club double counting. Mere concurrent contracts do not establish a partnership. A Prime composite uses one declared context (P07), not the union of every past team. No Icons wildcard. Any partnership outside the edition context can be shown as biography but does not score under this proposal.

For starter i, take the two largest peer link strengths, padding missing links with zero: `peer_i=(top1+top2)/6`. This is in [0,1]. Use two in both XVs and Sevens initially; format config can change the count and denominator together.

Coach link H(i) = max(shared nationality 0.5, applicable shared institution/national-team appointment 1, documented directly coached relationship 2), else 0. Require verified format eligibility; format experience is a gate rather than an automatic bonus to everyone. Matching appointments must meet the chosen context period. Coach rarity is never an input.

`C_i = 100 × (0.8 × peer_i + 0.2 × H(i)/2)`; team chemistry `C = mean(C_i)` across starters. Keep raw precision; display one decimal. No separate position bonus: valid position is already required and measured by actual-slot OVR. Invalid arrangements get a validation message, not a misleading final chemistry score.

Example: two direct partners give peer=1; a directly connected coach gives C_i=100. Two same-nationality peers with a same-nationality coach give 100×(0.8/6+0.2/4)=18.333…, not perfect chemistry. A Silver coach with H=2 gives that starter 15 more chemistry points than an unrelated Gold with H=0.5. These are synthetic policy examples, not historical claims.

Bench contributes neither outgoing nor incoming chemistry links in this experiment, preventing a token bench choice from boosting the whole starting team. Bench quality still counts in the result. Cost: bench draft decisions become less connection-driven; test this. No style compatibility bonus in V1 until complementary styles have a concrete rubric. Chemistry is a game concept, not an assertion about personal friendships or nationality determining real teamwork.

Risks to test: repeated partnerships becoming dominant, poorly documented eras having fewer strong links, mono-nation squads, journeyman context accumulation, differences in attainable C across formats. Missing partnership evidence earns no fabricated link; compensate through transparent game-policy tuning or broader institutional options, not falsified history. Compare A/B before finalising release.

## Proposed final evaluation (P09/P10)

Validate full composition first. Let R_s be mean **raw actual-slot OVR** of starters; R_b mean raw maximum OVR over each bench card's permitted positions in that format. Bench coverage is a separate gate; no pretend universal bench position.

`Q = 100 × ((0.85 R_s + 0.15 R_b) − 1)/98`

`DraftScore = roundHalfUp(0.90 Q + 0.10 C, 1 decimal)`

Both components range 0–100. Example Q=85, C=60 gives 82.5. A one-point improvement in Q trades against nine points in C. Thus chemistry matters without drowning quality. Position suitability is already inside R_s; adding a third position score would double count. These weights are hypotheses for playtesting, not approved balance.

Show squad rating (85/15 raw OVR, rounded only for display), Q, C, final score, lineup/bench, captain, coach, eligibility, nations/represented teams/eras, specialist coverage and hypothetical count. Display separate “kicking option” and “lineout option” information with no invented simulation claims. Compare only identical preset/pool/rules/weights versions; XVs versus Sevens scores are not inherently equivalent. Keep the component breakdown even if the scalar formula changes.

## Acceptance and scope boundaries

No impossible accepted picks; no duplicate people under P03; deterministic offers; reload preserves offer; every rejection has a reason; no hidden chemistry stat boost; rarity-independent coach links; both format presets tested; score reproducible from pinned definitions. Offer quality and replay appeal need actual playtests, not just green unit tests. Development may use marked synthetic fixtures; research-backed V1 may not substitute them for players.

## Research references

Checked 21 September 2026. Our algorithms, ratings and numbers above are editorial design proposals.

- **R1:** [World Rugby, Law 3 — Team](https://passport.world.rugby/laws-of-the-game/laws-by-number/3-team/), especially 3.1, 3.4 and 3.8–3.12.
- **R2:** [World Rugby, Sevens Law 3](https://passport.world.rugby/laws-of-the-game/variations-7s-10s-u19-game-on/sevens/3-team/), 3.1, 3.4–3.5; XVs 3.8–3.13 deleted.
- **R3:** [World Rugby, Sevens FAQ](https://www.world.rugby/tournaments/olympics/faq), composition and less pronounced positional differences. Its historical results/calendar text is not used as current fact.
- **R4:** [World Rugby, Sevens Law 19](https://passport.world.rugby/laws-of-the-game/variations-7s-10s-u19-game-on/sevens/19-scrum/), 19.5.
- **R5:** [EA SPORTS, How Team Chemistry works](https://www.easports.com/fifa/ultimate-team/tips-and-tricks/understanding-team-chemistry), 16 September 2015. Used only for historical design comparison.
