# Rugby Draft — rating methodology

Foundation v0.1 · 21 September 2026 · Editorial methodology proposal; no real-player ratings assigned

## What a rating means

A rating is our assessment of an edition's rugby ability on a declared game scale. It is not an official statistic, scientific measurement or precise prediction of match outcomes. Factual claims have sources; rating choices have evidence plus explicit judgment. Fame, trophy count, frame colour and coach rarity are not player attributes.

**P13 recommends era-relative excellence calibrated onto a common game scale.** A historical athlete can be elite without fabricated modern GPS values. Alternative: literal physical cross-era comparison; it requires unavailable comparable measurements and tends to privilege modern preparation. Another alternative, pure era-percentile ratings, can overrate small or weak comparison pools. The recommendation uses era/role context with cross-era reference cases and records its uncertainty. This trade-off needs Yanis's approval before bulk rating.

The scale must describe an explicit population. O01 (men/women/separate/mixed pools) remains open; define the calibration population before real rankings. A universal absolute physiological scale and a fantasy relative-excellence scale are different policies and must not be mixed silently.

## Provisional scale anchors

| Range | Editorial anchor within the defined comparison population |
|---|---|
| 1–19 | Extremely limited execution of this particular ability |
| 20–39 | Weak or very limited specialist proficiency |
| 40–59 | Functional but clearly below strong specialist standard |
| 60–74 | Competent to strong senior-level execution in relevant context |
| 75–84 | High-level international/elite specialist execution |
| 85–92 | Outstanding sustained ability |
| 93–97 | Exceptional historical reference level |
| 98–99 | Reserved, unusually well-supported ceiling assessments |

These are calibration anchors, not quotas or automatic league conversion rules. A low place-kicking score can coexist with an excellent prop OVR. A value of 1 means assessed minimal ability, never missing data. Do not force a distribution or award 99 because a player is famous.

## Research pipeline

1. **Define scope:** person, edition period, format, category, represented teams and evidence cutoff. Prime must declare a bounded period or explicitly composite treatment.
2. **Collect factual sources:** prefer official union/club biographies, competition match centres, lineups, statistical publications, archives and licensed datasets. Reputable contemporary reporting and documented footage help fill gaps. Community databases are leads requiring corroboration for consequential claims.
3. **Record observations:** exact metric definition, denominator, minutes/appearances, opposition/competition, role, source location and date. Store conflicts instead of cherry-picking favourable values.
4. **Assess each attribute:** choose a documented statistical mapping where comparable evidence exists; otherwise use a rubric with footage/historical descriptions. Never silently equate tackle count with tackle technique or team scrum wins with one prop.
5. **Review:** compare against adjacent calibration players; explain changes outside expected bands. Ideally a second reviewer handles disputed attributes. Until then label single-editor assessments honestly.
6. **Compile:** compute positional OVR using the pinned weight version, never hand-edit stored OVR to obtain a favourite ranking.
7. **Publish:** complete schema and evidence review, source audit, pool coverage audit and content version. Keep previous versions available for saved drafts.

## How evidence becomes a number

No universal “60% data + 40% expert” formula: data quality differs by attribute and era. Each attribute has a rubric declaring admissible indicators, confounders, anchors and fallback methods.

| Attribute family | Useful evidence | Confounders / weak shortcuts |
|---|---|---|
| Pace / repeat effort | Comparable timed/tracking observations; repeated footage actions; context-aware scouting | Camera perspective, edited highlights, ball-in-hand versus track speed, changing measurement systems |
| Passing/handling | Delivery quality/latency, direction/range, pressure context, ball-control errors with opportunities | Pass totals mostly reflect role and possession; assists are not pure passing skill |
| Kicking | Attempts and outcomes by angle/distance/technique; territorial execution and restart contests | Raw percentage rewards easy attempts; metres depend on tactical volume |
| Attack | Carry outcomes with contact/opposition context; running/support film | Metres and tries conflate system, opposition and opportunity |
| Defence | Tackle opportunities/outcomes, coverage film, dominant-contact definitions | Volume is workload; missed-tackle definitions differ |
| Physical | Relevant documented performance and film across sustained/repeated actions | Do not infer exact force or VO2max from reputation/appearance |
| Set piece | Technique review, unit context, role-specific outcomes and knowledgeable analysis | Unit success is not individual causation; rules and support differ by era |
| Tactical | Annotated option choice, score/time context, repeat decisions, infringement context | A win is not proof of excellent decisions; penalties depend on role and exposure |

When data support a mapping: validate coverage; stratify by role/context; estimate a suitably adjusted indicator; map through a monotone anchored rubric to 1–99. With sparse samples, use an explicit shrinkage approach only if the prior/comparison population is justified. Otherwise retain wider uncertainty and manual assessment. Do not compute percentiles from a tiny star-only pilot and present them as a universal scale.

An editorial adjustment stores baseline estimate, final value, signed delta, reason, assessor and rubric version. Proposed review trigger: a delta exceeding five points gets a separate written check; this is a workflow trigger, not a maximum. Do not add unexplained +5 “Icon” or “World Cup” bonuses.

Confidence (high/medium/low) describes strength and comparability of evidence. **It does not multiply the rating.** High confidence needs strong coverage and consistent context; medium has credible but partial support; low relies on limited descriptions or adaptation assumptions. Every classification carries a reason. Low-confidence historical values remain viable but visibly uncertain. Unsupported records stay unpublished instead of receiving fictitious precision.

## Historical footage and editions

Use full matches or representative passages where available; log match, timestamp, action type and context. Highlight reels systematically omit mistakes and routine positioning. Descriptions should cite the original period/source where possible. Achievements support stature and edition selection, not an across-the-board attribute increase.

For a bounded Prime, rate the same chosen window across attributes. For a careerComposite, disclose the synthetic construction and do not quietly pick each attribute's peak from different decades without a recorded policy. P07 freezes one chemistry context so composite cards cannot combine every historical affiliation. A hypothetical Sevens adaptation preserves its basis and labels every altered assumption; no fictional Sevens records are generated.

The first research pass must test whether all 41 proposed attributes can actually be assessed. If specialist estimates routinely lack any defensible basis, revise the catalogue or publication standard openly. Do not hide the burden by mass-producing low-confidence numbers.

## Calibration plan

Use the 30–50-person pilot in [PLAYER_DATABASE.md](PLAYER_DATABASE.md). Start with nine representative records, then expand only after rubric disagreements are understood. Include both formats, front-row specialists, varied back roles, multiple eras/regions and competent non-superstars. Exact names/periods are a research task, not invented evidence in this foundation.

Maintain a calibration sheet (later deliverable) with edition, attribute, assessment, confidence, comparator, explanation and reviewer outcome. Establish several anchor cases per skill rather than a single universal “best player”. Lock anchors for a content release. Do not recalibrate every old score whenever a new famous player is added.

Validation experiments:

- **Within-position ordering:** pairwise comparisons with written rubric reasons; independent ranking review when possible.
- **Specialist discrimination:** LH/TH/hooker technique changes should affect relevant models; a fast winger must not become a draftable prop.
- **Cross-era review:** inspect whether era or evidence availability alone drives ratings. Uncertainty widens; missing data does not lower ability automatically.
- **Sensitivity:** vary uncertain attributes over plausible ranges and weights by small declared amounts, renormalising. Flag unstable OVR orderings rather than chase false precision.
- **Correlation audit:** redundant inputs can double count ability; examine passing/composure and strength/contact-carry correlations before adding new attributes.
- **Format check:** Sevens-specific profiles can rank specialists differently without blanket XVs multipliers.
- **Distribution check:** detect compression at 90+, systematic national/favourite-player inflation, and unnatural scarcity of middle-tier cards. No forced histogram.

Acceptance: all profiles complete and traceable; each significant manual adjustment explained; each position represented by calibration cases; no unresolved severe evidence conflict published as fact; worked OVR tests pass; a review log records remaining uncertainty. Ratings still remain editorial, not “validated against reality” by passing software tests.

## Coach rarity rubric (P15)

The same research pipeline checks career achievements, appointment responsibility, format and period. The following categories are our proposed editorial rubric, **not an official rugby classification**.

| Rarity | Proposed criteria | Guardrails |
|---|---|---|
| Gold | Sustained exceptional international/top-level impact; or a defining major success with independently documented broader coaching legacy | One trophy as a minor assistant is insufficient; consider opportunity, format and historical competition structure |
| Silver | Substantial top-level success, sustained high performance, or well-documented transformative achievements relative to resources | A strong historical/Sevens career is not downgraded just for less global publicity |
| Bronze | Credible established senior coaching career not meeting the higher rubric's documented impact | Not a synonym for bad coaching, not a default for missing evidence |

Use no arbitrary trophy points or numerical coaching OVR. Evidence can include official competition results, official appointments and independent assessments of tactical/programme impact. Describe head/assistant responsibility, time in charge and context. For historical coaches without modern tournaments, assess documented contemporary significance rather than impose unavailable trophy opportunities. Mark contentious cases for review and date the assessment.

Chemistry never receives this rarity field as an input. A well-connected Bronze or Silver can beat Gold for a particular draft. Format experience gates applicable coach cards; no flat “Gold manager” or “Sevens coach” bonus. Five-card coach selection needs five distinct eligible coaches in strict mode; 30–50 players does not include that coaching research budget.

## Sources and honest boundaries

This methodology introduces no historical statistics or named career claims. World Rugby's [Law 3](https://passport.world.rugby/laws-of-the-game/laws-by-number/3-team/) supports distinct front-row experience requirements; its [Sevens FAQ](https://www.world.rugby/tournaments/olympics/faq) supports treating Sevens demands separately. Neither source supplies our 1–99 values, coach tiers or numerical weights. Consulted 21 September 2026.

See [ATTRIBUTE_SYSTEM.md](ATTRIBUTE_SYSTEM.md) for the complete proposed catalogue/weight profiles and [PLAYER_DATABASE.md](PLAYER_DATABASE.md) for exact provenance fields. Any later player research must cite its own actual sources; this document is not a substitute citation for a real rating.
