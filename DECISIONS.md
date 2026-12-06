# Rugby Draft — decision register

Foundation v0.1 · 21 September 2026 · Owner: Yanis

This is a reviewed foundation, not approval of every recommendation. **C** = confirmed by the brief; **I** = reversible implementation decision; **P** = proposed gameplay/content decision; **A** = working assumption; **O** = unresolved. Only Yanis can promote P/O to confirmed. No application has been implemented in this milestone.

## Confirmed requirements

| ID | Decision | Authority / consequence |
|---|---|---|
| C01 | One browser game, XVs and Sevens, shared identities | Separate format rules, eligibility and positional weights; no duplicated databases |
| C02 | XVs 15+8, Sevens 7+5, one coach each | These are initial game presets, not universal tournament regulations |
| C03 | Identity, edition, card definition and draft instance are distinct | Biography is never copied into each card |
| C04 | Historical and contemporary content; hypothetical adaptations labelled | No invented Sevens appearances, records or positional experience |
| C05 | Detailed 1–99 attributes; position/format OVR | No headline-average OVR; no chemistry changes to intrinsic ability |
| C06 | Research + performance evidence + editorial assessment | Missing evidence is not zero or a rating penalty |
| C07 | Coaches have Bronze/Silver/Gold rarity, no OVR or attributes | Chemistry only; rarity never multiplies chemistry |
| C08 | Curated original card families, reusable visual templates | Appearance, rarity and gameplay remain separate |
| C09 | Five-card selections, captain, starters, bench, coach, arrangement, results | Small-pool exceptions still need a decision |
| C10 | Pure, deterministic, independently testable game engine | No React, browser, storage, time or ambient randomness in rules |
| C11 | Local save/resume, versioned state and migrations | Preserve in-progress offers and rules needed to resume |
| C12 | No V1 matches, economy, accounts, cloud, multiplayer, progression or fitness | Future extensibility is not permission to implement these now |
| C13 | Initial research pilot approximately 30–50 people | Validation sample, not an assurance of release-ready draft coverage |
| C14 | GitHub eventually owns code and documentation | Repository creation/publication is a later concrete task |

## Reversible implementation decisions

| ID | Decision | Trade-off |
|---|---|---|
| I01 | Single TypeScript project, React + Vite UI, pure engine folders | Simpler than packages/microservices; enforce imports to prevent erosion |
| I02 | Zod at JSON/save boundaries; plain validated domain values within engine | Cross-record integrity still needs separate validators |
| I03 | Vitest for domain and adapter contracts | Add browser integration tooling only with first UI/persistence slice |
| I04 | React local state plus a draft controller/context | No global store until measured needs justify it |
| I05 | CSS Modules + CSS custom properties; SVG/HTML card templates | No design-system dependency needed initially |
| I06 | Reviewed JSON content in source control; IndexedDB via a Dexie adapter for saves | No backend; adapter isolates dependency and migration mechanics |
| I07 | Immutable content/rules bundle versions plus hashes | Reproducibility costs storage and backward-support work |
| I08 | IDs are opaque stable strings; separate namespaces and validated references | Names, nationality, shirt number and card artwork are not identifiers |

## Proposals requiring review

| ID | Recommendation | Alternative and consequence | Decide before |
|---|---|---|---|
| P01 | Adopt the 41-attribute candidate in ATTRIBUTE_SYSTEM.md | Preserve original 42: less specialist detail, more overlap; expand further: heavier research burden | Bulk real-player rating |
| P02 | Eight fixed summary stats PAC/PAS/KIC/ATK/DEF/PHY/SET/TAC | Six plus specialist strip: smaller but weaker comparison; adaptive labels: compact but inconsistent | Card implementation |
| P03 | One identity per squad and per offer; rejected cards may return later | Card-only duplicates permit multiple versions of one person; permanently discarding rejected cards greatly expands pool needs | Draft generator |
| P04 | Up to five safe choices in clearly labelled research/demo mode; exactly five for release | Force exactly five immediately: acquire substantially more verified specialists first | First playable |
| P05 | Captain first, chosen from varied viable positions; assign a starter slot immediately | Captain after squad: simpler but loses opening anchor; captain receives no ability/chemistry boost either way | Draft controller |
| P06 | Coach last; no mandatory tactical identity at start | Coach first anchors links but narrows discovery; early tactics risks unused constraints | First playable |
| P07 | Edition-scoped affiliations; Prime uses one declared chemistry context | Whole-career affiliations create universal connectors and era ambiguity | Chemistry data |
| P08 | Capped strongest-connection chemistry, starter-only, no positional bonus | Threshold chemistry easier to explain; unit graph more rugby-specific but harder to balance | Chemistry milestone |
| P09 | Valid positions required; positional suitability contributes through actual-slot OVR | Permit out-of-position completion: requires explicit penalty/safety rules and can reward implausible lineups | Squad module |
| P10 | Score = 90% quality + 10% chemistry; quality 85% starters + 15% bench | Separate scores only avoids arbitrary scalar; 80/20 increases link dominance | Results milestone |
| P11 | Default XVs bench: three distinct front-row covers + five flexible replacements | Fixed 5–3/6–2 splits impose additional constraints; fully open bench sacrifices realistic coverage | XVs playable |
| P12 | Sevens named seven-slot preset with explicit, evidence-backed broader role compatibility | Three forwards/four backs only reduces false precision but loses named-slot draft choices | Sevens content |
| P13 | Era-relative excellence anchored to a common game scale | Literal cross-era physical comparison disadvantages early eras and demands missing data | Calibration |
| P14 | Player rarity is editorial scarcity, independent of OVR and family | OVR-based Bronze/Silver/Gold is immediately familiar but constrains variants | Release content |
| P15 | Separate coach identity and coach card with declared coaching context | One all-career coach card is simpler but creates excessive historical links | Coach content |
| P16 | Roles/abilities are descriptive tags in V1 | Defined draft effects possible later; none assumed in scores or offers now | Player viewer |

## Unresolved decisions and assumptions

- **O01 — Player population:** men's, women's, separate selectable pools, or mixed fantasy squads? The brief does not decide this. Keep competition category in the data and pool policies; do not infer gender from names. Separate pools need more research coverage; mixed pools need an explicit calibration policy. Blocks real release pool curation, not schemas or synthetic tests.
- **O02 — Hypothetical adaptations:** permitted conceptually, but default-enabled versus opt-in is undecided. Recommend opt-in, clearly labelled; never fill a real-content shortage silently with adaptations.
- **O03 — Default card catalogue:** support Standard/Icon/Prime/World Cup/Sevens/Event, but which ship first and how many? Recommend Standard plus one collaboratively designed special family in the first visual slice; V1 remains multiple families.
- **O04 — Historical breadth:** all eras is the long-term eligibility policy, not a claim of exhaustive V1 coverage. Choose a balanced finite launch roster after the pilot.
- **O05 — Release rights and territory:** intended public distribution, artwork permissions, player likeness/name treatment, source terms and hosting need review before public release. Original frames do not clear third-party portraits or marks.
- **O06 — Difficulty/rarity distribution:** no justified release percentages yet. Use an explicit uniform fixture policy in M1; tune weighted rarity only after pool audits.
- **A01:** first user-facing language English, locale-ready labels; no translation framework yet.
- **A02:** desktop and mobile modern browsers; concrete support matrix checked at implementation.
- **A03:** no claim that subjective OVR or chemistry predicts actual match outcomes.

## Internal inconsistencies resolved in this foundation

| Problem | Resolution |
|---|---|
| 40 versus 42 original attributes | Original list is 42. Proposed replacement is 41; neither old count is binding |
| “Prime” is both an edition and family | Edition identifies time/assessment scope; visual family merely references its own design |
| “Sevens” is both a format and family | Format eligibility is independent of artwork; a World Cup-style card can represent Sevens |
| World Cup card implies achievements | Competition reference and sourced participation are required; no implied winner badge |
| Real player has one nationality/team/height | Multiple dated nationalities/representations and sourced dated measurements |
| Historical teammates inferred from same club | Institutional link differs from explicitly evidenced partnership; period overlap alone is not proof |
| Position appears in suitability, chemistry and final score | Eligibility is a gate; actual-slot OVR measures suitability; proposed chemistry adds no second position reward |
| Five choices with a tiny pool | Feasibility before sampling; distinct-person coverage audit; proposed demo exception, release gate |
| A seed supposedly guarantees replay | Seed + algorithm + sorted candidate order + content/rule versions + action history/state are required |
| Save stores only card IDs | Retain immutable referenced definitions/rules; otherwise catalogue updates change a saved draft |
| Future match simulation must be effortless | IDs and separation help; no honest architecture can guarantee zero future migrations |

## Ownership and change control

GAME_DESIGN owns mechanics; PLAYER_DATABASE owns entity contracts; ATTRIBUTE_SYSTEM owns the catalogue and weight structure; RATING_METHODOLOGY owns evidence/calibration; ARCHITECTURE owns dependency and persistence contracts; CARD_DESIGN_SYSTEM owns presentation; ROADMAP owns acceptance gates. This register owns status.

Each accepted change records ID, date, reason, affected documents/modules, content migration, save compatibility and tests. Old draft bundles stay immutable. No proposal becomes approved merely because a prototype used it. Source-backed facts are dated; game rules do not silently change when real rugby laws change.

## Suggested next review

Approve or amend P01 (attributes), P03/P04 (duplicates/small-pool policy), and O01 (player population) first. The architecture can proceed to synthetic fixtures without them; bulk content and final gameplay cannot. See [ROADMAP.md](ROADMAP.md) for M1's bounded implementation ticket.

## Implementation approval — 21 September 2026

The user explicitly requested building the application in this project and approved the documented proposals as **experimental defaults**, specifically the 41 attributes, eight card stats, one identity per squad, captain first, coach last and proposed chemistry/scoring formulas. The playable synthetic prototype now applies P01–P12 where relevant, uses uniform fixture sampling, keeps roles informational and excludes hypothetical adaptations by default. This supersedes the foundation's "not yet approved" status for those experimental implementation choices; it is not a claim of final balance approval.

Real-player population, historical calibration, source/licence review, release rarity distribution and public launch remain separate work. No real-player research was fabricated. See README.md and IMPLEMENTATION_REPORT.md for implemented scope and verification.
