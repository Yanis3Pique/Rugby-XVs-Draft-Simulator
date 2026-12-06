# Rugby Draft — attribute system

Foundation v0.1 · 21 September 2026 · **Candidate for approval (P01/P02/P13), not final game balance**

The original catalogue has **42** attributes: 5+6+5+6+5+5+6+4. The proposed catalogue below has **41**: 4+6+5+4+4+4+10+4. The objective is distinct, researchable abilities. Adding more numbers is not automatically more realism.

## Audit of the original 42

| Original concept(s) | Treatment | Reason |
|---|---|---|
| Acceleration / Explosiveness | Keep acceleration; remove generic explosiveness | Acceleration, tackle power and contact carrying already describe the relevant outcomes |
| Sprint Speed / Agility / Evasion | Keep all three | Top speed, mechanical change of direction and beating a defender with deception differ |
| Short / Long Passing | Keep | Accuracy and usable delivery over different distances; no arbitrary hard metre boundary |
| Passing Under Pressure | Derive from pass skill + composure + decision-making | A separate stat risks counting the same execution twice |
| Offloading / Ball Handling | Keep separate | Releasing through contact versus receiving/control; passing does not measure secure reception |
| Aerial Handling | Rename Aerial Contesting | Secure reception and competitive timing/positioning in aerial duels, not just uncontested catching |
| Goal / Drop Kicking | Split explicitly into Place Kicking and Drop Kicking | Technique-specific; a Sevens conversion must not inherit place-kick skill |
| Tactical Kicking / Kicking From Hand | Replace with Hand-Kick Accuracy; decisions live in TAC | Execution, choice and distance are distinct |
| Kicking Distance | Keep | Effective usable range, not a claim that every long kick is good |
| Ball Carrying / Contact Power | Keep Contact Carrying; remove generic Contact Power | Carry technique through contact separated from physical strength |
| Line Breaking | Derive | Outcome of carrying/evasion/pace/running line and opposition, not an independent ability |
| Finishing / Running Lines / Support Play | Keep | Conversion of chances, off-ball route, supporting timing/availability |
| Attacking Creativity | Descriptive style/derived assessment | Difficult to rate independently from choices, deception and distribution |
| Tackle Technique / Power / Reliability | Keep technique and power; reliability is an outcome | Tackle completion depends on technique, coverage, fatigue and context |
| Defensive Positioning / Reading | Keep with narrow definitions | Where/how to maintain shape versus anticipating an unfolding attack |
| Strength / Balance / Stamina | Keep | Force, stability and sustained capacity |
| Durability | Remove from V1 abilities | Injury history is not a reliable intrinsic game skill; no V1 injury mechanic |
| Scrummaging | Replace by LH, TH and Hooking Technique | Distinguishes critical front-row specialisms without implying automatic eligibility |
| Lineout Jumping / Throwing | Keep; add Lifting | Lifting is a meaningful specialist contribution, not just height or strength |
| Mauling | Narrow to Maul Technique | Binding, body position and coordinated drive/defence; not an entire unit result |
| Jackaling / Rucking | Keep jackaling; replace rucking with Cleanout Technique and Ball Presentation | Winning opposition ball, removing threats and securing one's own ball differ |
| Decision-Making / Game Awareness / Game Management / Composure | Keep three; remove general Game Awareness | Reading, positioning and support already express awareness; management concerns match-scale choices |
| Missing abilities | Add Ruck Delivery, Restart Kicking, Repeat Effort, Discipline | Specialist distribution, contestable restarts, repeated high-intensity work and legal execution |

## Candidate catalogue: 41 attributes

All are integer 1–99 assessments. High is favourable. IDs are stable keys; labels may change. Low does not mean morally poor, medically unfit or historically worthless. Every published assessment needs provenance; low-confidence manual estimates remain visibly estimates.

| Group | Stable ID | Label | Operational definition and exclusion |
|---|---|---|---|
| PAC | acceleration | Acceleration | Build useful running speed over initial strides; excludes maximum speed |
| PAC | sprintSpeed | Sprint Speed | Sustained peak running speed in rugby movement; exclude acceleration |
| PAC | agility | Agility | Brake, turn and reaccelerate efficiently; excludes deception quality |
| PAC | evasion | Evasion | Use steps, feints and body shape to evade a defender; excludes brute contact |
| PAS | shortPassing | Short Passing | Accurate, well-timed close/medium distribution to a receiver; excludes tactical option choice |
| PAS | longPassing | Long Passing | Accurate, usable long distribution to width; excludes kicking |
| PAS | ruckDelivery | Ruck Delivery | Extract and release promptly and cleanly from the base, both directions; pass accuracy rated separately |
| PAS | offloading | Offloading | Maintain control and release to support during/after contact; excludes generic pass volume |
| PAS | ballHandling | Ball Handling | Receive, collect and control the ball in ordinary play; excludes aerial specialist contests |
| PAS | aerialContesting | Aerial Contesting | Track, time, challenge for and secure airborne ball under competition; includes reception skill |
| KIC | placeKicking | Place Kicking | Place-kick execution across relevant distances/angles; not raw career percentage |
| KIC | dropKicking | Drop Kicking | Drop-kick execution for goals/conversions; not restart targeting |
| KIC | kickingDistance | Kicking Distance | Usable range attainable with controlled kicking; not every recorded kicking metre |
| KIC | handKickAccuracy | Hand-Kick Accuracy | Execute aimed punts, chips, grubbers and box kicks; selection belongs to decision-making |
| KIC | restartKicking | Restart Kicking | Deliver contestable, targeted restarts with effective height/flight; distinct applied skill |
| ATK | contactCarrying | Contact Carrying | Body height, footwork and ball security to make progress through contact; strength is an input, not the same rating |
| ATK | finishing | Finishing | Convert near-scoring opportunities: grounding, body control and boundary awareness; not try count alone |
| ATK | runningLines | Running Lines | Choose and time effective attacking routes and decoys without the ball |
| ATK | supportPlay | Support Play | Remain available for continuity, breaks and recovery passes; excludes running fitness itself |
| DEF | tackleTechnique | Tackle Technique | Safe, effective tackle execution and wrapping across situations; not a tackle percentage copied to 1–99 |
| DEF | tacklePower | Tackle Power | Arrest momentum and produce dominant contact through execution; distinct from tackle frequency |
| DEF | defensivePositioning | Defensive Positioning | Maintain spacing, alignment, cover and connection within defensive shape |
| DEF | defensiveReading | Defensive Reading | Anticipate options, deception and developing threats; excludes baseline physical coverage speed |
| PHY | strength | Strength | Functional force production in rugby contests; do not invent gym measurements |
| PHY | stamina | Stamina | Sustain useful output throughout relevant playing time; not injury resistance |
| PHY | balance | Balance | Remain stable/recover posture under perturbation and contact |
| PHY | repeatEffort | Repeat Effort | Recover between repeated high-intensity actions; distinguish from sustained stamina |
| SET | looseheadTechnique | Loosehead Technique | Binding, body position and force application on the loosehead side |
| SET | tightheadTechnique | Tighthead Technique | Binding, body position and force application on the tighthead side |
| SET | hookingTechnique | Hooking Technique | Strike/timing/body coordination for ball acquisition in scrum; no automatic throwing skill |
| SET | lineoutJumping | Lineout Jumping | Timing, coordination and control in the lineout; physical height stored separately |
| SET | lineoutThrowing | Lineout Throwing | Accurate, repeatable lineout delivery across calls and distances |
| SET | lineoutLifting | Lineout Lifting | Timing, coordination and controlled support of a jumper; not raw strength alone |
| SET | maulTechnique | Maul Technique | Effective binding, body shape, coordinated drive and resistance in mauls |
| SET | jackaling | Jackaling | Legal technique to challenge for opposition possession at the breakdown |
| SET | cleanoutTechnique | Cleanout Technique | Legal entry, targeting and removal of a breakdown threat to secure usable ball |
| SET | ballPresentation | Ball Presentation | Protect and place the ball effectively after contact for own-team continuity |
| TAC | decisionMaking | Decision-Making | Choose an appropriate option under immediate constraints; technical execution excluded |
| TAC | gameManagement | Game Management | Manage territory, tempo, score/time and broader match priorities |
| TAC | composure | Composure | Retain execution/attention under pressure; not an automatic bonus added to every skill |
| TAC | discipline | Discipline | Execute within laws and manage avoidable infringement risk, adjusted for role/opportunity |

Attribute grouping is for navigation, not a claim of statistical independence. Correlations are expected; broad outcome attributes are excluded specifically to limit double counting. Restart Kicking and Drop Kicking need distinct rubrics because related technique does not make every goal kicker an elite restart specialist.

## Abilities represented by combinations

| Rugby action | Inputs / treatment |
|---|---|
| Scrum-half distribution | Ruck Delivery + relevant passing + decision-making/composure |
| Kick chase | Acceleration, Sprint Speed, Stamina/Repeat Effort, Defensive Reading, Aerial Contesting |
| Defensive coverage | Defensive Positioning/Reading + pace + Repeat Effort + tackle technique |
| Breakdown defence/slowing ball | Jackaling + tackle/positioning + strength + discipline; opponent and legality matter |
| Ball retention | Ball Handling + Contact Carrying + Ball Presentation + support Cleanout Technique |
| Lineout unit | Thrower + jumper + lifters + coordination; never equate a team win percentage with one person's skill |
| Goal kicking in Sevens | Drop Kicking + Composure; do not use Place Kicking; Sevens conversions must use a drop kick under [World Rugby Sevens Law 8](https://passport.world.rugby/laws-of-the-game/variations-7s-10s-u19-game-on/sevens/8-scoring/) |
| Box kick | Hand-Kick Accuracy + Ruck Delivery/context + Decision-Making; no new rating initially |
| Front-row eligibility | Verified position record; never derived from strength, size or a high scrum number |
| Leadership / Lineout General | Evidence-backed role tags; not inferred from age or captaincy counts |

These are conceptual decompositions, not V1 simulation formulas. Do not build an unused action engine.

## Headline summaries

**P02:** display all eight group summaries in a fixed two-column, four-row stat panel. This exposes SET and TAC and keeps comparisons stable. Compact squad tiles can show OVR + position + name; opening the card exposes all eight. A prop must not appear deficient simply because the UI hides scrummaging.

Proposed summaries are the arithmetic mean of attributes within each group, rounded half-up. SET is a broad set-piece/breakdown summary, so show the card's two relevant specialist attributes immediately in the inspection panel. A prop's SET may be lower than their scrum skill: say so clearly. Do not change the meaning of SET depending on the card. These summaries are **not inputs to OVR**.

## Positional OVR candidate

Define one versioned sparse weight profile for each format/position model. All weights non-negative; sum exactly 1; attribute IDs must exist. OVR is the unrounded weighted sum of detailed attributes, rounded half-up once for display. Keep the unrounded value for evaluation. No family, rarity, chemistry, confidence multiplier or nationality appears in this formula.

To make initial profiles reviewable, the table specifies three equally weighted-within-tier sets: **Primary 60%, Secondary 30%, Context 10%**. Thus an attribute in a four-item primary set receives 0.15. Compile these to direct attribute weights; runtime has no tier logic. This is an explicit starting hypothesis, not validated rugby science. Calibration may replace equal tier weights with individually tuned weights while retaining the same interface.

| Model | Primary 60% | Secondary 30% | Context 10% |
|---|---|---|---|
| XV-LH | looseheadTechnique, strength, cleanoutTechnique | contactCarrying, lineoutLifting, tackleTechnique, ballPresentation | stamina, discipline, maulTechnique |
| XV-HK | hookingTechnique, lineoutThrowing, tackleTechnique | strength, cleanoutTechnique, contactCarrying, ballPresentation | stamina, discipline, maulTechnique |
| XV-TH | tightheadTechnique, strength, cleanoutTechnique | contactCarrying, lineoutLifting, tackleTechnique, ballPresentation | stamina, discipline, maulTechnique |
| XV-LOCK | lineoutJumping, strength, tackleTechnique | lineoutLifting, maulTechnique, cleanoutTechnique, contactCarrying | stamina, discipline, defensiveReading |
| XV-BF | tackleTechnique, contactCarrying, cleanoutTechnique | strength, lineoutJumping, defensivePositioning, jackaling | repeatEffort, discipline, supportPlay |
| XV-OF | jackaling, tackleTechnique, defensiveReading | cleanoutTechnique, repeatEffort, supportPlay, ballPresentation | discipline, acceleration, decisionMaking |
| XV-N8 | contactCarrying, ballHandling, tackleTechnique | strength, offloading, supportPlay, cleanoutTechnique | stamina, decisionMaking, ballPresentation |
| XV-SH | ruckDelivery, shortPassing, decisionMaking | longPassing, handKickAccuracy, supportPlay, defensiveReading | acceleration, composure, repeatEffort |
| XV-FH | longPassing, decisionMaking, handKickAccuracy, gameManagement | shortPassing, runningLines, evasion, composure | tackleTechnique, kickingDistance, defensiveReading |
| XV-IC | contactCarrying, shortPassing, tackleTechnique | longPassing, offloading, defensivePositioning, decisionMaking | acceleration, runningLines, composure |
| XV-OC | runningLines, defensiveReading, evasion | acceleration, sprintSpeed, tackleTechnique, shortPassing | defensivePositioning, finishing, decisionMaking |
| XV-WING | sprintSpeed, evasion, finishing | acceleration, runningLines, aerialContesting, supportPlay | tackleTechnique, defensivePositioning, ballHandling |
| XV-FB | aerialContesting, defensivePositioning, handKickAccuracy | sprintSpeed, evasion, defensiveReading, ballHandling | decisionMaking, tackleTechnique, kickingDistance |
| VII-PROP | repeatEffort, contactCarrying, tackleTechnique | sprintSpeed, ballHandling, aerialContesting, cleanoutTechnique | looseheadTechnique, tightheadTechnique, supportPlay |
| VII-HK | repeatEffort, ballHandling, tackleTechnique | contactCarrying, shortPassing, aerialContesting, cleanoutTechnique | hookingTechnique, supportPlay, discipline |
| VII-SH | shortPassing, ruckDelivery, decisionMaking | acceleration, repeatEffort, evasion, defensivePositioning | restartKicking, tackleTechnique, supportPlay |
| VII-FH | longPassing, decisionMaking, evasion | shortPassing, sprintSpeed, repeatEffort, defensiveReading | restartKicking, dropKicking, handKickAccuracy |
| VII-C | contactCarrying, evasion, tackleTechnique | sprintSpeed, offloading, runningLines, defensivePositioning | repeatEffort, shortPassing, supportPlay |
| VII-WING | sprintSpeed, evasion, finishing | acceleration, supportPlay, tackleTechnique, repeatEffort | ballHandling, defensivePositioning, aerialContesting |

XVs locks and wings share models but retain separate slot IDs and explicit eligibility. Sevens props share a model in the initial preset; specialist scrum technique has modest influence, not XVs prop dominance. Sevens stamina is visible but Repeat Effort carries the stronger initial positional weight; test whether this understates sustained work. These are examples of calibration questions, not hidden truths.

Place Kicking is deliberately not a universal fly-half tax: a side can use another kicker. The result screen reports designated-kicker capability separately; it does not currently award score points. All 41 ratings remain visible even if some have no positive OVR weight in the first profiles. A role-specific rating need not consume every recorded attribute.

Worked synthetic example: XV-LH primary values 90/80/70 average 80; secondary 80/70/60/90 average 75; context 60/80/70 average 70. Raw OVR = 0.6×80 + 0.3×75 + 0.1×70 = **77.5**, displayed **78**. This is a calculation fixture, not any real player's rating.

## Evidence and uncertainty

Full draftable profiles contain all 41 explicit assessments. Unresearched catalogue records can be incomplete but are not draftable. Unsupported specialist skills use justified low-confidence estimates, not silent zeroes, 50s or copied positional means. If no defensible estimate exists, keep the edition in research status.

Use the same ability definition across formats when genuinely transferable; allow separately sourced format assessments where context differs. An edition's format assessment is not created by blindly copying XVs and changing weights. Preserve per-assessment provenance. Cross-era treatment and calibration live in [RATING_METHODOLOGY.md](RATING_METHODOLOGY.md).

## Acceptance checks

Exactly 41 unique IDs; correct group membership; all values integer 1–99; complete published profiles; each weight profile references valid attributes and sums to 1; monotonic OVR under positive weights; constant attribute vector returns that constant; no duplicate attribute across tiers; eligibility cannot change by increasing an attribute. Test both formats and shared-model/distinct-slot behavior.

Real-world context: World Rugby describes position-specific physical/technical demands and different XVs/Sevens team composition in its [positions guide](https://www.world.rugby/the-game/beginners-guide/positions). Its [Sevens guide](https://www.world.rugby/tournaments/olympics/faq) describes less pronounced position differences. These support separate profiles; they do **not** validate our attribute taxonomy or numerical weights. Sources checked 21 September 2026.
