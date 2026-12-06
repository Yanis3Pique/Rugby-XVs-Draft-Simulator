# Rugby Draft — card design system

Foundation v0.1 · 21 September 2026 · Original visual direction proposed for collaboration; no final artwork or licences assumed

## Visual direction

**Working direction: “Touchline Archive.”** Modern broadcast clarity with archival rugby texture: deep ink, warm paper, restrained metal accents and pitch-line geometry. An upright rectangular card with an offset information rail and an open portrait window; no copied FC shield silhouette or branded trophy/union emblem. Original identity should come from typography, spacing and structure, not excessive foil effects.

Proposed core tokens: ink #102825, paper #F1E9D7, chalk #FAF8F2, emerald #2F7464, brass #B28B4C. These are art-direction starting points; verify text/background contrast before adopting pairs. Brass is primarily decorative, not small body text. Use a licensed condensed display face for nameplates and a highly legible sans-serif for statistics; font choice and licences are a later asset decision, not assumed bundled rights.

Pitch screens should feel like a rugby broadcast board: visible positions, comfortable card spacing, restrained crowd/light texture and an explanation panel. Main menu, draft choice tray, full profile, squad and results share tokens and type scales. Keep focus on choices and team identity, not animations.

## Information hierarchy (P02)

| Card region | Player | Coach |
|---|---|---|
| Top rail | OVR + primary position + format marker | COACH + format marker, no numeric rating |
| Main window | Rights-cleared portrait or original generic silhouette | Same artwork policy |
| Nameplate | Display name with controlled wrapping | Coach name |
| Edition strip | Season/period/tournament label; hypothetical badge when applicable | Declared coaching context/period |
| Identity line | Representation label and selected affiliation context | Relevant appointment/institution |
| Lower panel | Fixed eight-stat grid PAC/PAS/KIC/ATK/DEF/PHY/SET/TAC | Bronze/Silver/Gold label plus applicable connection summary |
| Footer | Family mark, rarity text, inspection affordance | Family mark and inspection affordance |

Nationality and represented team must not be silently conflated. Avoid a flag-only identity field; use explicit labels in the detailed view. Full profile reveals all attributes, eligibility, role, sources and confidence. Confidence is visible in the profile, not a stamp implying a player is weak.

In a squad thumbnail show only name, slot/position, OVR, edition/format marker and accessible chemistry status; on selection expose a readable full card. Full-size card comparisons always use the same eight labels in the same order. OVR changes with the chosen slot; distinguish “primary-position OVR” from “at this slot”. Chemistry appears as an adjacent badge/panel, not baked into printed base statistics.

## Reusable composition

`CardViewModel` is prepared by application selectors: name, formatted edition, OVR, format/positions, eight summary values, speciality labels, artwork asset ID and accessibility text. `CoachCardViewModel` is a separate tagged variant. React card components display these values and emit actions; they never compute eligibility, OVR, rarity or chemistry.

`CardFamilyDefinition` contains familyId, templateId, palette tokens, background asset, frame treatment, typography tokens, decoration assets, permitted rarity treatments, default portrait positioning and statLayoutId. Card-level `PresentationReference` contains familyId, portraitAssetId?, focalPoint?, crop?, and approved decorative overrides. It does not contain ability bonuses or chemistry flags.

Render composition: base surface → texture/background → portrait mask → decorative frame → readable HTML text/stat panel → interaction/focus outline. Use SVG/CSS for original frames and geometry; keep labels/numbers in accessible HTML. Raster assets are suitable for textures/portraits, not flattened text. No remote arbitrary CSS or executable family definitions.

Adding a palette/frame family should need data/assets only. Adding a genuinely new structural layout needs one new registered template plus tests; pretending every possible design can fit one configuration object would be architectural theatre. Do not put `if (family === 'icon')` branches across unrelated components.

## Proposed family registry

| Family | Visual treatment | Gameplay semantics |
|---|---|---|
| Standard | Quiet pitch-line geometry; Bronze/Silver/Gold material accents | None from appearance; rarity policy P14 separate |
| Icon | Warm archive paper, fine engraved lines, restrained dark-metal rail | Historical-great editorial eligibility; no universal links or automatic OVR |
| Prime | Sharper ink/emerald planes, etched date line | Must reference a defined outstanding period/composite; no implicit stat increase |
| World Cup | Original tournament-year geometry and celebratory colour | Sourced competition edition required; no official logo/trophy silhouette assumed |
| Sevens | Open-field spacing motif and flowing linear pattern | Style can mark Sevens content but eligibility remains data-driven |
| Special Event | Curated new art direction built from registry | Explicit event metadata; no hidden modifier |

Use `standard` as one family with rarity treatments, not three duplicated card implementations. A Sevens World Cup edition may use World Cup artwork and a VII badge. Icon/Prime/World Cup are overlapping content concepts; choose one visual family per presentation, preserve other metadata as labels. A re-skin should produce identical OVR/chemistry and offer eligibility. If a gameplay variant is intended, create a reviewed profile/card definition explicitly.

Bronze/Silver/Gold coach classification shares material tokens if useful but is editorial accomplishment; player rarity P14 may represent scarcity. Tooltips explain the difference. A Gold coach does not look numerically rated or imply a universal chemistry boost.

## UI and accessibility rules

- Full card baseline aspect ratio approximately 3:4.2; initial desktop size around 240×336 CSS pixels, adjusted during real text testing. Do not cram five cards into a narrow phone screen.
- Desktop draft tray shows five comparable cards when space permits. Mobile shows a horizontally scrollable, labelled set with an explicit “1 of 5” position and a comparison list option; offscreen options are discoverable and keyboard reachable.
- Use real buttons for select/inspect, visible focus, descriptive names, and a confirmation step for an irreversible pick. No hover-only information or drag-only squad manipulation.
- Proposed accessibility target: [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/), tested rather than claimed. Text contrast, focus visibility, touch sizes and zoom behavior must be checked with the implemented design. Colour is accompanied by words/icons for rarity, eligibility and chemistry.
- Respect reduced motion; offer reveal may be a short opacity/translation transition. Animations never determine state transitions or random draws.
- Long names, diacritics, multiple affiliations and three-digit hypothetical future labels must wrap predictably; never shrink essential text to unreadable sizes.
- Missing artwork uses a neutral original silhouette or initials and preserved layout. No generated lookalike portrait should be presented as an authentic photograph.

## Asset and rights workflow

Original card frames/branding do not grant rights to photographs, likenesses, club/union/competition marks, kits, typefaces or copied datasets. WIPO explains distinct roles for trademarks/designs and copyright in sport [S1]. Treat the following as public-release diligence requirements, not a jurisdiction-specific legal clearance:

| Asset/content | Required record/check before public use |
|---|---|
| Player/coach photograph | Creator/rightsholder, actual licence grant, web-game use, alteration/cropping, attribution, territory/term |
| Name/likeness | Review applicable personality/publicity rights and distribution context; photo permission alone may not settle this |
| Logos, badges, trophy/competition imagery | Explicit permitted use or replace with original neutral branding; factual mention does not grant logo rights |
| Historical artwork | Confirm copyright/public-domain status for relevant jurisdictions and the exact reproduction, not just age |
| Fonts/textures | Licence covers embedding/distribution and intended commercial/noncommercial context |
| Statistics/database extraction | Check source terms and any applicable database rights; citation is not blanket redistribution permission |
| Original/commissioned/generated work | Keep authorship/creation records, licence/assignment terms and a review for third-party marks or unintended imitation |

AssetRecord stores source, owner, licence text/reference, allowed uses, attribution, modification permissions, restrictions, expiry and review status. Public asset manifest includes only cleared assets. Unknown rights assets can be references in private research notes but are excluded from shipped builds. Do not hotlink portraits as a workaround. No real photos/logos were obtained or licensed in this milestone.

**S1:** [WIPO — Sports and Intellectual Property](https://www.wipo.int/en/web/sports/), accessed 21 September 2026. This supports the need to distinguish IP categories, not a claim that a specific asset is cleared.

## First collaborative design deliverable

After reviewing P02/O03, create three original card studies using fictional identities or generic silhouettes: a prop, a playmaker and a coach. Compare Standard and one special family on the same data. Deliver editable SVG/CSS assets and screenshots at full card, mobile and squad-tile sizes. Yanis chooses/refines the direction before a full screen catalogue is built.

Acceptance: readable eight-stat layout; SET visible for prop; no OVR on coach; hypothetical edition unmistakable; two visual families render identical underlying stats; long-name/diacritic/fallback tests; keyboard and contrast checks; rights manifest complete. Beautiful artwork is a subsequent collaborative milestone, not something this written design system claims to have already delivered.
