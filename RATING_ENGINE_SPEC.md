# Rugby Draft — Rating Engine Specification

**Version:** v0.1  
**Date:** 25 September 2026  
**Status:** Proposed specification for review; **not** the final rating generator  
**Purpose:** Define how Rugby Draft should convert researched performance evidence into 41 attribute assessments and position-specific OVRs without equating raw statistics with ability.

---

## 1. Core principle

**Statistics are evidence for ratings. They are not the ratings.**

Two players can produce similar raw numbers while having different underlying ability because the numbers were produced:

- in different competitions,
- against different opposition,
- in different tactical roles,
- with different team strength and possession context,
- over different sample sizes,
- with different multi-season histories,
- at different stages of their careers,
- and with different evidence quality.

The engine therefore estimates an edition's **underlying rugby ability**, not a simple statistical score.

A player's OVR is never calculated directly from tries, tackles, carries, metres, trophies, age, fame, card family, or legacy status.

The intended chain is:

```text
raw observations
    ↓
validated scope + role + competition context
    ↓
context-adjusted performance evidence
    ↓
multi-season / edition-specific ability evidence
    ↓
41 explicit attribute assessments
    ↓
position-specific OVR using pinned positional weights
    ↓
card edition
```

A separate system later determines **Icon / Hero / other legacy classification**. Legacy classification must not be back-propagated into the ability ratings.

---

## 2. What the engine outputs

The rating engine operates on a **PlayerEdition**, not directly on a person.

For each edition and format, it produces:

### 2.1 AttributeAssessment

For every one of the 41 Rugby Draft attributes:

```text
attributeId
value: 1–99
method(s)
evidenceConfidence: high | medium | low
plausibleRange
statisticalBaseline?
editorialAdjustment?
sourceRefs
rationale
rubricVersion
assessmentVersion
```

Missing evidence is never encoded as `0`, `50`, or a positional average.

If no defensible assessment can be made, the profile remains in research status and is not draftable.

### 2.2 AbilityProfile

A complete immutable set of 41 AttributeAssessments for one edition and one format.

### 2.3 PositionOVR

OVRs are compiled **after** the 41 attributes exist.

```text
profileId
positionModel
rawOVR
displayOVR
ratingWeightsVersion
contributions[]
```

OVR is never hand-edited.

### 2.4 RatingAuditTrail

Every published rating must be reproducible from:

- evidence cutoff,
- edition scope,
- comparison population,
- context model version,
- competition-strength version,
- temporal model version,
- attribute rubric version,
- assessment version,
- positional weight version,
- and any editorial adjustments.

---

## 3. Things the rating engine does NOT decide

The following are separate concerns:

### Identity resolution

Whether `Abby Dow` and `Abigail Dow`, for example, are one real person is a canonical identity problem, not a rating decision.

### Position eligibility

Observed position evidence determines what positions an edition may legally occupy. A high rating at a hypothetical position does not create eligibility.

### Icon / Hero classification

A player's historical importance or legacy does not make his or her current technical attributes higher.

### Card rarity

Bronze / Silver / Gold or any later player-card scarcity system is independent from intrinsic ability.

### Chemistry

Chemistry does not alter the 41 attributes or OVR.

### Presentation

Card frame, artwork and family do not alter intrinsic ability unless a special gameplay edition explicitly has a separate reviewed AbilityProfile.

---

# 4. Comparison population

A 1–99 scale is meaningless without stating **who is being compared**.

The engine must never silently mix incompatible calibration populations.

## 4.1 Default proposed policy

Use **category-aware calibration populations**.

At minimum, calibration must preserve any competition/category distinction present in the research data. The system must not infer a category from names.

If Rugby Draft later allows mixed fantasy squads across separately calibrated populations, that requires an explicit cross-population normalization policy. Until that policy is approved, ratings should not claim direct absolute comparability where the calibration evidence does not support it.

## 4.2 Era policy

Use **era-relative excellence mapped onto a common Rugby Draft scale**.

A historical player should not be punished because modern GPS, training, strength conditioning or statistical coverage did not exist.

Likewise, pure within-era percentiles are insufficient because a tiny or weak historical comparison pool can exaggerate ratings.

Historical ratings therefore use:

- era-relative dominance,
- role-relative excellence,
- documented technical evidence,
- cross-era anchor cases,
- and explicit uncertainty.

No fabricated modern sprint speed or gym measurement is permitted.

---

# 5. The 1–99 scale

Use the existing Rugby Draft anchors:

| Range | Meaning |
|---|---|
| 1–19 | Extremely limited execution of this ability |
| 20–39 | Weak or very limited specialist proficiency |
| 40–59 | Functional but clearly below strong specialist standard |
| 60–74 | Competent to strong senior-level execution |
| 75–84 | High-level international / elite specialist execution |
| 85–92 | Outstanding sustained ability |
| 93–97 | Exceptional historical reference level |
| 98–99 | Reserved ceiling assessment requiring unusually strong evidence |

These are calibration anchors, not quotas.

The engine must **not** force a bell curve or predetermined number of 90+ players.

---

# 6. Edition types and evidence windows

Different card editions answer different questions.

## 6.1 Standard / Current edition

Question:

> How good is this player now, at the declared evidence cutoff?

Uses:

- recent complete season evidence,
- prior seasons with decreasing influence,
- current role,
- current competition context,
- sustained career baseline,
- trajectory,
- qualitative/current research.

A bad month does not destroy a proven world-class player. A brilliant month does not automatically create one.

## 6.2 Season edition

Question:

> What level did this player demonstrate across this declared season?

The target season dominates, but reasonable career priors may still be used to avoid absurd small-sample estimates.

## 6.3 Tournament edition

Question:

> What profile did the player demonstrate in this tournament?

Tournament evidence dominates. Pre-tournament evidence may provide shrinkage when the sample is small.

A tournament card is not automatically a career-high card.

## 6.4 Prime edition

Question:

> What was the player's best sustained ability over one coherent bounded window?

Prime must use a declared window, normally multiple contiguous seasons or a clearly justified period.

Do not quietly select each attribute from a different year.

## 6.5 Career Composite

Allowed only when explicitly labelled.

A career composite may combine evidence across a career using a declared policy. It is not a factual season.

## 6.6 Event / fantasy / promotional edition

A gameplay variant may intentionally modify a reviewed basis profile.

It must store:

- basisProfileId,
- explicit deltas,
- rationale,
- gameplay/non-historical status.

It must never be presented as a historical claim.

---

# 7. Evidence channels

Every attribute can draw from one or more channels.

## E1 — Structured match statistics

Examples:

- carries,
- metres,
- defenders beaten,
- line breaks,
- passes,
- offloads,
- handling errors,
- tackles made/missed,
- turnovers,
- kicks,
- goal kicking,
- penalties.

Strong for performance outcomes when scope and definitions are comparable.

Weak for abilities that the stat only indirectly represents.

## E2 — Structured contextual facts

Examples:

- competition,
- opposition,
- position,
- starts,
- minutes,
- team,
- match date,
- tournament stage,
- role frequency.

These modify interpretation of E1. They do not themselves equal ability.

## E3 — Direct measurements / tracking

Examples where legitimately available:

- sprint measurements,
- kicking distance,
- movement tracking,
- measured physical outputs.

Potentially strong evidence but must have comparable measurement conditions.

## E4 — Full-match / representative footage review

Used for:

- technique,
- decision-making,
- positioning,
- running lines,
- game management,
- set piece,
- actions that aggregate statistics cannot isolate.

Highlights alone are insufficient for high-confidence assessment because they systematically omit routine play and mistakes.

## E5 — Contemporary expert / scouting / historical descriptions

Useful especially for:

- historical players,
- tactical skills,
- set-piece reputation with detailed explanation,
- eras with poor structured data.

Source quality and specificity must be recorded.

## E6 — Career and achievement evidence

Used primarily for:

- choosing editions,
- historical significance,
- later Icon / Hero classification.

It is **not** an automatic attribute bonus.

---

# 8. Context model

Raw output must be interpreted in context.

The engine should create **ContextAdjustedFeatures** rather than treating raw values as directly comparable.

Conceptually:

```text
Observed performance
    ↓ role normalization
    ↓ opportunity normalization
    ↓ competition-strength adjustment
    ↓ opposition-strength adjustment
    ↓ team/system context
    ↓ data-definition / provider correction
Context-adjusted evidence
```

No single multiplier is permanently hard-coded into the conceptual model.

---

# 9. Role and position normalization

The same raw statistic has different meaning by role.

Examples:

- ten tackles by an openside flanker and ten tackles by a fly-half are not identical evidence,
- eight carries by a number eight and eight carries by a scrum-half are not identical evidence,
- kicking volume reflects tactical role as well as kicking ability,
- pass totals reflect possession and role, not just pass quality.

Therefore every statistical feature must declare a **comparison group**.

Possible comparison dimensions:

```text
format
position / role family
competition
season
starting / replacement role
team possession context where available
```

A feature should generally be expressed as a relative contextual indicator, not a raw total.

Possible representations include:

- per appearance,
- per start,
- per valid minute,
- per opportunity,
- success rate with valid denominator,
- percentile,
- robust z-score,
- expected-versus-observed residual.

The choice is metric-specific.

Per-80 is not universally appropriate and must not be blindly applied to Sevens.

---

# 10. Competition strength

The engine needs a versioned `CompetitionStrengthProfile`.

It must **not** be:

> famous league = automatic +5 OVR.

Competition strength affects how much evidence a performance provides about underlying ability.

## 10.1 Initial implementation

A first version may use a manually researched, reviewed competition hierarchy with:

- competition ID,
- season,
- strength estimate,
- plausible range,
- evidence confidence,
- rationale,
- source refs.

The values are calibration parameters, not factual league ratings.

## 10.2 Later empirical model

A stronger later version can estimate relative competition strength using:

- players moving between competitions,
- cross-competition club matches,
- international selection and performance,
- repeated player-overlap bridges,
- team-strength models.

The empirical estimate should still be reviewed for selection bias and sparse bridges.

## 10.3 Guardrail

Competition context should modify **evidence interpretation**, not apply a universal final OVR bonus.

A player does not receive `+4` merely because the club name belongs to a stronger league.

---

# 11. Opposition strength

Where enough match-level information exists, the same performance against stronger opposition should generally provide stronger evidence.

The engine may use a versioned team-strength model.

Possible future methods:

- Elo-style team ratings,
- competition/table strength,
- international rankings where appropriate,
- opponent-adjusted residual models.

Opposition strength should be capped and calibrated so a handful of games against elite opponents cannot dominate a career assessment.

---

# 12. Team and tactical context

Players in dominant and weak teams experience different opportunities.

Possible contextual variables:

- team possession,
- territory,
- points differential,
- team attacking volume,
- defensive workload,
- role usage,
- starter vs replacement,
- tactical kicking responsibility,
- set-piece responsibility.

Where these data do not exist, the engine must not fabricate them.

The absence of team-context data should widen uncertainty or increase reliance on other evidence, not automatically lower the player.

---

# 13. Sample size and shrinkage

Small samples must not create extreme ratings.

For a statistical indicator, a conceptual shrinkage form is:

```text
reliability = effectiveSample / (effectiveSample + priorStrength)

posteriorEvidence =
    reliability × observedContextAdjustedPerformance
    + (1 - reliability) × justifiedPrior
```

The exact model and prior strength are configuration/calibration decisions.

## 13.1 Prior hierarchy

A prior may be informed by:

1. documented position / role,
2. competition level,
3. previous seasons for the same player,
4. broader comparable-player population.

A player's name, fame, card family or legacy tier must not be a prior.

## 13.2 Effective sample size

Effective sample is not simply number of CSV rows.

It may account for:

- minutes,
- starts,
- valid denominators,
- repeated matches,
- missing fields,
- correlated observations,
- competition coverage,
- source reliability.

---

# 14. Multi-season current ability

A Standard card should use a **multi-season latent ability estimate**, not simply the latest raw season.

Initial calibration candidate:

| Evidence age | Starting influence |
|---|---:|
| Most recent complete / target season | ~45% |
| Previous season | ~30% |
| Two seasons earlier | ~17% |
| Three seasons earlier | ~8% |

These are **starting calibration parameters, not final constants**.

The final temporal model may vary by attribute family.

Examples:

- pace may change faster,
- game management may change more slowly,
- set-piece technique may be relatively stable,
- repeated injuries are not themselves an attribute but may reduce available recent evidence.

---

# 15. Trajectory

The engine should distinguish:

- sustained improvement,
- stable level,
- temporary spike,
- temporary dip,
- sustained decline,
- return after missing evidence.

Trajectory should modify how much old evidence informs the present estimate.

It should **not** become an unexplained "potential" bonus.

A young player with one exceptional season still needs enough evidence before being treated as historically elite.

A veteran with one poor short sample should not automatically lose years of established ability.

---

# 16. Age

**No direct age penalty or age bonus is allowed.**

Prohibited:

```text
age > 34 → -4 OVR
age < 22 → +3 potential
```

Age may influence:

- expected rate of change,
- interpretation of sustained trajectory,
- how quickly stale evidence loses relevance,
- uncertainty around future projection if such a feature is ever added.

The rating remains an assessment of current/edition ability.

---

# 17. Consistency

Consistency must be treated carefully.

A player with stable elite output provides stronger evidence of a stable elite level than a player with the same mean produced by alternating extremes.

Consistency may affect:

- confidence,
- shrinkage,
- plausible range,
- multi-season stability.

It must not become a generic `+X OVR` bonus.

Where an attribute explicitly concerns composure or decision-making, repeated pressure-context evidence may inform that attribute through its own rubric.

---

# 18. Match importance and major tournaments

Major tournaments matter, but not as universal prestige bonuses.

A World Cup performance can matter because:

- opposition may be stronger,
- pressure contexts may provide evidence for composure / game management,
- tournament editions specifically represent that window,
- repeated elite tournament performances strengthen the career evidence base.

Prohibited:

```text
World Cup winner = +3 to every attribute
Final appearance = +2 OVR
```

For a Standard card, major tournament performances contribute through the same evidence system, with context and sample-size controls.

For a Tournament edition, the tournament is the primary scope.

---

# 19. Evidence confidence

Confidence describes **how well we know**, not **how good the player is**.

Allowed:

```text
sprintSpeed = 88
confidence = low
plausibleRange = 82–92
```

Not allowed:

```text
88 × confidence 0.7 = 62
```

Low-confidence evidence may:

- increase shrinkage toward a justified prior,
- widen the plausible range,
- trigger review,
- block publication if evidence is too weak.

It does not directly multiply the published value.

---

# 20. Statistical baseline versus editorial assessment

The engine should support a hybrid model.

For every attribute:

```text
StatisticalBaseline (optional)
    +
Documented qualitative / measured evidence
    +
Explicit editorial adjustment
    =
Final AttributeAssessment
```

There is **no universal 60/40 split**.

Different attributes have different evidence structures.

Every editorial adjustment stores:

```text
baseline
finalValue
delta
reason
assessor
reviewStatus
rubricVersion
```

A proposed review trigger remains:

> Any adjustment greater than 5 points from a statistical baseline receives a separate written review.

This is a workflow trigger, not a maximum legal adjustment.

---

# 21. Attribute evidence classes

The 41 attributes are not equally automatable.

Use three broad classes:

- **A — statistically/measurement supported:** structured data can often establish a strong baseline.
- **B — hybrid:** statistics provide useful evidence but footage/context remain important.
- **C — predominantly qualitative/specialist:** structured match totals alone cannot honestly determine the rating.

These classes describe the **rating method**, not importance.

---

# 22. Attribute rubrics

## PAC

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| acceleration | B | direct tracking if available, repeated break/close-down footage, first-step actions | line breaks are outcomes, not acceleration measurements |
| sprintSpeed | B | direct tracking, long chase/break footage, measured speed where comparable | age/reputation cannot substitute for evidence |
| agility | B | change-of-direction footage, evasion sequences, defensive recovery movement | defenders beaten conflates deception and strength |
| evasion | B/A | defenders beaten, line breaks, tackle-avoidance outcomes, footage | opportunity and position strongly affect volume |

## PAS

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| shortPassing | B | pass execution, error rates, distribution footage, role-adjusted passing | pass volume mainly reflects role |
| longPassing | B | width/range execution footage, structured passing data where available | do not infer from short-pass volume |
| ruckDelivery | B/C | scrum-half/base-of-ruck footage, speed/cleanliness data if available | only relevant where role creates opportunities |
| offloading | A/B | offloads per opportunity, successful continuity, contact context | raw count depends heavily on carries |
| ballHandling | B | handling errors/opportunities, receipt/control footage | low error count can reflect few touches |
| aerialContesting | B/C | contested catches, kick receipts, aerial duel footage | ordinary catches are not contested skill |

## KIC

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| placeKicking | A/B | attempts, success, angle/distance/difficulty where available | raw percentage rewards easy attempts |
| dropKicking | B/C | documented attempts/outcomes and technique | often sparse; missing attempts do not imply low ability |
| kickingDistance | B | measured/observed controlled range | kicking metres mostly measure tactical volume |
| handKickAccuracy | B/C | kick outcomes, territory/contest execution, footage | metres alone are not accuracy |
| restartKicking | B/C | restart placement/contest outcomes, footage | sparse specialist responsibility |

## ATK

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| contactCarrying | A/B | carry efficiency, post-contact outcomes where available, defenders beaten, contact footage | metres depend on field position/system |
| finishing | B | tries relative to opportunities, near-line conversion, grounding/boundary footage | try count alone is strongly opportunity-driven |
| runningLines | C/B | line-break involvement, off-ball footage, timing/decoy analysis | difficult to infer from box-score stats |
| supportPlay | C/B | continuity involvement, support arrivals, recovery passing, footage | not identical to stamina |

## DEF

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| tackleTechnique | B | made/missed with opportunity, technique footage, legal execution | completion rate is not the rating itself |
| tacklePower | B/C | dominant tackle evidence, contact footage | tackle count gives almost no direct evidence |
| defensivePositioning | C/B | shape/coverage footage, role-adjusted errors if available | difficult to isolate statistically |
| defensiveReading | C/B | anticipatory actions, interception/cover decisions, footage | interceptions alone are noisy |

## PHY

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| strength | C/B | documented physical evidence, repeated contact/set-piece footage | body size and reputation are not exact strength |
| stamina | B | minutes, sustained involvement, late-match output, footage | minutes alone mainly reflect selection |
| balance | C/B | contact stability, recovery movement, carry footage | not equivalent to strength |
| repeatEffort | B | repeated action sequences, work-rate data, involvement density | raw event count depends on team context |

## SET

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| looseheadTechnique | C | scrum footage, specialist review, individual-role evidence | team scrum results are not one prop's rating |
| tightheadTechnique | C | scrum footage, specialist review, individual-role evidence | LH and TH are not interchangeable |
| hookingTechnique | C | scrum hook technique, specialist footage/review | not inferred from hooker label |
| lineoutJumping | B/C | target/win evidence where individualised, jump/timing footage | team lineout wins can misattribute credit |
| lineoutThrowing | A/B | throw success by target/difficulty, footage | team lineout result includes jumper/lift/call |
| lineoutLifting | C | specialist footage, unit analysis | rarely available in box scores |
| maulTechnique | C | binding/body position/drive/defence footage | team maul success is not individual ability |
| jackaling | A/B | turnovers won with breakdown context, footage | turnover definitions vary |
| cleanoutTechnique | C/B | ruck success/arrival footage, specialist review | generic ruck counts are insufficient |
| ballPresentation | C/B | carry-to-ruck footage, recycle quality | not represented reliably by carry totals |

## TAC

| Attribute | Class | Primary evidence | Important caveats |
|---|---|---|---|
| decisionMaking | C/B | repeated option-choice review, pressure/context actions | winning matches is not direct proof |
| gameManagement | C | score/time/territory decision review, tactical control | mainly relevant to decision-making roles |
| composure | C/B | repeated high-pressure execution across skills | famous moments alone are insufficient |
| discipline | A/B | penalties/cards relative to exposure plus offence context | role affects infringement exposure |

---

# 23. Attribute-specific statistical models

Each attribute that supports a StatisticalBaseline receives its own versioned recipe.

Example structure:

```text
AttributeModel {
    attributeId
    modelVersion
    supportedFormats
    comparisonGroupDefinition
    features[]
    missingDataPolicy
    contextAdjustments[]
    shrinkagePolicy
    scaleMapping
    calibrationAnchors[]
}
```

Example concept for `jackaling`:

```text
turnovers won
    → normalize for valid minutes / appearances
    → role-adjust
    → competition/opposition adjust
    → shrink sparse samples
    → combine multiple seasons for target edition
    → map to 1–99 using calibration anchors
    → footage/editorial review if required
```

The exact formula is deliberately postponed until coverage analysis and calibration.

---

# 24. Correlation and double-counting controls

Several indicators measure overlapping outcomes.

Examples:

- carries + metres + defenders beaten + line breaks,
- strength + contact carrying,
- passing + decision-making,
- tackle technique + defensive positioning,
- pace + finishing opportunities.

The engine must run correlation and contribution audits so the same underlying performance is not counted repeatedly.

A statistical model may use correlated inputs internally, but the final attribute structure must not become a hidden sum of the same event five times.

---

# 25. Missing data policy

Missing is not zero.

For every input:

```text
known
unknown
unavailable
notApplicable
```

The rating process must record which case applies.

If a statistical baseline cannot be generated:

1. use legitimate direct/qualitative evidence,
2. use a justified contextual prior with low confidence,
3. or keep the profile unpublished.

Never silently fill missing skills with:

- `50`,
- positional average,
- random noise,
- current OVR-derived values.

---

# 26. 2026 source-quality holdout

The current curated build has intentionally held out suspect 2026 numerical rows.

Policy:

- retain all 2026 raw evidence,
- keep fixture/team/position facts where appropriate,
- do not permanently discard the season,
- do not feed suspect numerical metrics into rating models until the source issue is understood or independently reconciled.

This is a data-quality decision, not a belief that 2026 performances are irrelevant.

---

# 27. Current database versus future enrichment

The 231,209-row match dataset is an important base, but it is **not sufficient to determine all 41 attributes at high confidence**.

The rating engine must be designed to accept later enrichment such as:

- official competition statistics,
- individual kicking detail,
- speed/tracking data,
- team/opponent strength,
- player biographical facts,
- career affiliations,
- representative footage annotations,
- historical archives,
- external specialist assessments.

The architecture must never assume the current source is the only source.

---

# 28. Position-specific OVR

After all 41 attributes are assessed:

```text
OVR(position) = pinned weighted model of relevant attributes
```

Use the existing Rugby Draft positional weight profiles.

Rules:

1. OVR cannot create eligibility.
2. OVR cannot be manually overridden.
3. Chemistry does not affect OVR.
4. Icon/Hero status does not affect OVR.
5. Card family does not affect OVR.
6. Missing attributes block a published profile rather than being silently ignored.
7. Same 41-attribute profile may legitimately produce different OVRs by position.

---

# 29. Summary card stats

PAC / PAS / KIC / ATK / DEF / PHY / SET / TAC are display summaries.

They must not become the hidden source of positional OVR.

OVR uses detailed attributes and the position model.

Summary stats are derived from the detailed profile using a pinned summary method.

---

# 30. Legacy classification interface

The rating engine exports ability profiles. A future **Legacy Engine** separately determines whether an edition/person qualifies for:

- Standard,
- Hero,
- Icon,
- or another historically defined family.

Potential legacy evidence includes:

- peak level,
- longevity,
- sustained international/top-level impact,
- major tournament history,
- club/national significance,
- era dominance,
- positional influence,
- documented historical recognition.

No single OVR threshold determines legacy status.

Example:

```text
legacyTier = Icon
primeOVR = 90
```

is valid.

Likewise:

```text
currentStandardOVR = 93
legacyTier = none/yet-unclassified
```

is valid.

---

# 31. Card-version rules

A person may own many PlayerEditions and PlayerCardDefinitions.

Examples:

```text
PlayerIdentity
 ├─ Standard 2026 edition
 ├─ Season 2025 edition
 ├─ World Cup 2023 edition
 ├─ Prime 2016–2018 edition
 └─ Event gameplay edition
```

Each factual edition receives its own evidence scope.

Do not copy the current rating and recolour the frame unless the design explicitly intends identical gameplay.

---

# 32. Calibration strategy

## Phase A — Initial 40-person pilot

Preserve the existing project plan:

- cover all XVs rating models,
- cover all Sevens rating models,
- include front-row specialists,
- include famous and non-famous professionals,
- include multiple competitions,
- include multiple evidence volumes,
- include at least one historical case,
- include at least one crossover case.

## Phase B — Expanded anchor set

After the first rubric pass, grow to approximately 80–120 carefully reviewed editions.

Include:

- world-reference players,
- strong internationals,
- average internationals,
- elite club players,
- ordinary professionals,
- low-data players,
- breakout players,
- declining veterans,
- specialists,
- versatile players.

The purpose is not to rate only stars. It is to establish the whole scale.

---

# 33. Calibration tests

## 33.1 Within-position ordering

Review pairs and clusters of players in the same role.

The system must produce explainable differences.

## 33.2 Context counterfactual

Feed equivalent raw output under different competition/opposition contexts.

The difference must be sensible and not absurdly large.

## 33.3 Sample-size counterfactual

Compare identical elite averages over:

- 3 matches,
- 15 matches,
- 60 matches.

The small sample should have greater shrinkage/uncertainty.

## 33.4 One-season spike

A single exceptional season must not automatically erase multiple prior seasons without trajectory evidence.

## 33.5 Veteran decline

Age alone must not reduce attributes. Decline must come from evidence.

## 33.6 Breakout player

Sustained recent improvement should eventually overcome the older prior.

## 33.7 Specialist discrimination

A fast winger cannot become an elite prop because physical attributes are high.

## 33.8 Set-piece isolation

Team scrum or lineout success must not automatically create elite individual set-piece ratings.

## 33.9 Fame blindness

Removing the player's name while preserving the evidence should not change the StatisticalBaseline.

## 33.10 Legacy blindness

Changing `Icon/Hero/Standard` labels must not change intrinsic ability.

---

# 34. Distribution audits

After rating a sufficiently broad sample:

- inspect OVR distribution by position,
- inspect attributes by position,
- inspect competition distribution,
- inspect category distribution,
- inspect age bands only for unintended bias,
- inspect evidence-confidence distribution,
- inspect 90+ compression,
- inspect whether low-data players are being over-rated,
- inspect whether famous players systematically receive positive manual deltas,
- inspect whether favourite nations/clubs receive systematic inflation.

Do not force a target histogram simply to look like another game.

---

# 35. Review rules

Automatic rating generation should produce **review candidates**, not unquestionable truth.

Trigger manual review when, for example:

- statistical baseline and qualitative assessment disagree strongly,
- manual delta exceeds 5 points,
- plausible range is unusually wide,
- OVR changes sharply between adjacent editions,
- competition adjustment dominates the result,
- a low-data player enters an elite rating band,
- a specialist skill has no direct evidence,
- cross-era evidence is weak,
- position mapping is uncertain,
- a player's ranking strongly conflicts with multiple calibration anchors.

Threshold values are versioned workflow parameters.

---

# 36. Publication states

Recommended pipeline:

```text
raw
→ reconciled
→ evidence-profiled
→ statistically-estimated
→ editorial-review
→ reviewed
→ published
```

Only `published` profiles enter normal release bundles.

A research/demo mode may allow reviewed-but-unpublished profiles with visible labels.

---

# 37. Versioning

At minimum store:

```text
ratingEngineSpecVersion
attributeSchemaVersion
metricSchemaVersion
contextModelVersion
competitionStrengthVersion
oppositionStrengthVersion
temporalModelVersion
attributeRubricVersion
assessmentVersion
ratingWeightsVersion
legacyRubricVersion
contentVersion
```

Changing one should not silently mutate historical saved drafts.

---

# 38. Reproducibility

For any published attribute, Rugby Draft should be able to answer:

> Why is this 87?

The audit record should provide:

1. edition scope,
2. evidence cutoff,
3. source observations,
4. contextual transformations,
5. statistical baseline if one exists,
6. shrinkage / temporal treatment,
7. calibration anchors,
8. editorial delta,
9. confidence,
10. reviewer,
11. version identifiers.

This does not mean exposing every detail in the game UI. It means the content team can reproduce and defend the assessment.

---

# 39. Final-generator architecture (future, NOT implemented now)

A later implementation can be divided into:

```text
rating/
  context/
    competition_strength
    opposition_strength
    role_normalization
  features/
    match_features
    season_features
    trajectory
  inference/
    shrinkage
    temporal_ability
  attributes/
    acceleration
    sprint_speed
    ...
    discipline
  calibration/
    anchors
    scale_mapping
    tests
  compile/
    ability_profile
    position_ovr
    summaries
  review/
    review_triggers
    audit_trail
```

The generator must consume configuration/versioned rubrics rather than burying constants in code.

---

# 40. Proposed development order

Do **not** attempt to generate 9,240 final ratings immediately.

Recommended order:

### Step 1 — Evidence coverage analysis
Determine which current metrics actually exist with sufficient coverage and which raw position labels must be mapped.

### Step 2 — Canonical context model
Create competition, team, position and season identifiers required for contextual comparison.

### Step 3 — Calibration cohort
Select and research the first 40 editions.

### Step 4 — Build 6–10 statistically supported attribute models first
Likely candidates are attributes with relatively direct structured evidence.

### Step 5 — Build hybrid / qualitative rubrics
Especially tactical, pace without tracking, and set-piece attributes.

### Step 6 — Compile 41-attribute pilot profiles
Do not publish incomplete profiles.

### Step 7 — Validate positional OVR
Use pairwise and sensitivity testing.

### Step 8 — Expand calibration anchors
80–120 reviewed editions.

### Step 9 — Implement bulk candidate generator
Generate draft assessments for the large database, including confidence and review flags.

### Step 10 — Human/LLM-assisted research and review queue
Use external evidence to resolve low-confidence and high-impact attributes.

### Step 11 — Publish reviewed card catalogue
Only after ratings, identities, editions and affiliations are sufficiently complete.

---

# 41. Non-negotiable guardrails

1. **Same stats do not imply same rating.**
2. **Raw totals are never direct OVR.**
3. **OVR is calculated from the 41 attributes, not vice versa.**
4. **Age is never a direct rating penalty.**
5. **Fame is never an ability input.**
6. **Trophies are not universal attribute bonuses.**
7. **World Cup participation/winning is not an automatic OVR bonus.**
8. **Competition strength changes evidence interpretation, not card prestige.**
9. **A tiny sample cannot create an extreme rating without extraordinary additional evidence.**
10. **Missing data are never zero.**
11. **Confidence measures evidence, not ability.**
12. **Position eligibility is separate from OVR.**
13. **Icon/Hero status is separate from OVR.**
14. **Historical players are assessed era-relatively, not with fabricated modern measurements.**
15. **Every published rating must be traceable and versioned.**
16. **Special/event boosts must be explicit gameplay changes, never rewritten history.**
17. **The engine should be able to disagree with raw stat rankings when context and sustained evidence justify it.**
18. **The final system must remain calibratable; no formula is sacred if validation shows unrealistic rugby relationships.**

---

# 42. Decisions still required before the final generator

These are intentionally unresolved in v0.1:

1. Exact calibration population policy for separate/mixed competition categories.
2. Exact competition-strength methodology for v1.
3. Exact opposition-strength model.
4. Final temporal weights by attribute family.
5. Prior-strength parameters for shrinkage.
6. Which current metrics are sufficiently reliable for automated baselines.
7. Exact statistical feature definitions per attribute.
8. Scale-mapping curves from latent evidence to 1–99.
9. Final calibration anchor cohort.
10. Manual review thresholds.
11. Final policy for current incomplete/suspect 2026 numerical evidence.
12. Separate Legacy Engine rubric for Hero/Icon classifications.

These should be resolved with the real database and calibration cohort, not guessed in advance.

---

# 43. Relationship to existing Rugby Draft documents

This specification **extends rather than replaces**:

- `ATTRIBUTE_SYSTEM.md` — owns the 41 attributes and positional OVR weight structure.
- `RATING_METHODOLOGY.md` — owns evidence/calibration principles.
- `PLAYER_DATABASE.md` — owns identities, editions, profiles, provenance and publication contracts.
- `GAME_DESIGN.md` — owns the playable draft mechanics.
- `DECISIONS.md` — owns approved/proposed status and unresolved product policy.

If this specification conflicts with those documents, the conflict must be reviewed explicitly rather than silently changing the earlier contract.

---

# 44. Immediate next step

The next task is **not the final rating generator**.

The next task is to use the completed evidence database to answer:

- Which performance metrics have enough coverage?
- Which raw position labels exist?
- How much evidence does each player have?
- Which attributes can obtain useful statistical baselines from the current data?
- Which attributes will require external enrichment or qualitative research?

That coverage analysis becomes the empirical basis for `Rating Engine Specification v0.2`.
