# Rugby Draft — playable experimental application

A local React/TypeScript application implementing XVs (15 + 8) and Sevens (7 + 5), built from the eight foundation documents in this folder. All included people, ratings, eligibility and relationship evidence are **synthetic fixtures**, not real-player research. There are 190 fictional players and 10 fictional coaches. No photographs, union logos or third-party sports datasets are included.

## Run locally

Tested with Node **24.14.1** and npm **11.11.0**. Exact dependency versions are committed in `package-lock.json`; Node 22.12+ is required by the toolchain.

```sh
npm ci
npm run dev
```

Open http://127.0.0.1:5173. On this Windows machine, the PowerShell `npm.ps1` launcher is broken; **use `npm.cmd`** in place of `npm` (for example, `npm.cmd run dev`). No global installation or machine configuration change is necessary.

```sh
npm run check
npm run build
npm run test:browser
```

Browser tests use installed Microsoft Edge through Playwright. On another machine install Edge or change `channel` in `playwright.config.ts` to an installed Playwright Chromium browser. Production assets are generated in `dist/`; deployment is not part of this delivery.

## Play

1. Choose Sevens or XVs and a numeric seed. Start with a captain; select a card and confirm it, then choose its eligible starter slot.
2. Choose each vacant starter position. Draft replacements (XVs reserves distinct LH, HK and TH cover first), then your coach.
3. Inspect all 41 attributes, compare offered cards, review chemistry reasons, swap eligible players, choose a captain and optionally designate a kicker.
4. Complete to freeze the result. The home screen lists saved drafts. Click the Rugby Draft masthead to return home.

Accepted actions autosave to IndexedDB. The saved status appears only after the transaction commits. A failed save remains visible with retry, reload and JSON export. Export is a backup of the entire content bundle and current offer/RNG. Import validates data, references, phases and hash, then creates a separate draft so existing saves are preserved. Two tabs cannot silently overwrite one another.

## Approved experimental defaults

The user approved documented proposals as experimental defaults on 21 September 2026. This implementation uses the 41 attributes, eight fixed summary stats, unique-person squad/offer policy, captain first, coach last, edition-scoped chemistry, named format presets, distinct XVs front-row cover and proposed formulas.

- Positional OVR is the raw weighted detailed-attribute sum, rounded only for display. All 19 profiles use the documented 60/30/10 tier allocations compiled into direct weights.
- Each starter uses the strongest two peer links: nationality 0.5, represented team/institution 1, explicit compatible partnership 3. Evidence classes use maximum, never addition. Coach links are 0.5/1/2 with date checks. Bench does not contribute chemistry.
- `C_i = 100 × (0.8 × (top1 + top2)/6 + 0.2 × coachLink/2)`.
- `Q = 100 × ((0.85 × starterRawOVR + 0.15 × benchBestEligibleRawOVR) − 1)/98`.
- Final score is `0.9 × Q + 0.1 × C`, rounded half-up to one decimal. Captain, rarity, artwork and confidence never boost ability or chemistry.

The demo uses uniform identity sampling and up to five completion-safe choices. **It does not claim strict five-wide future reachability.** Strict release mode is unavailable. The matching solver proves completion under the declared reservation schedule, not every future five-choice branch. It supports arbitrary starter targeting; bench drafting follows the displayed reservation schedule. After drafting, bench coverage is validated by distinct-person matching rather than fixed shirt labels.

## Code boundaries

- `src/domain`: pure deterministic types, format definitions, ratings, eligibility/coverage, matching, mulberry32 PRNG, command transitions, chemistry and evaluation. No React, storage or ambient randomness.
- `src/content`: explicitly fictional fixture generator; strict Zod boundary schemas and graph/state validation. This initial demo schema deliberately accepts synthetic bundles only. It does not pretend to implement the future researched-publication pipeline.
- `src/application`: ordered autosave controller and card view selectors.
- `src/adapters`: Dexie transactional repository, SHA-256 canonical bundle hashing and versioned import/export.
- `src/ui`: original Touchline Archive CSS card families, accessible HTML controls, native dialog profiles, mobile offer scrolling and squad/results screens.

Save schema 1 is the first released local schema. No historical application saves exist to migrate. Future versions are rejected and preserved; no fabricated migration path or automatic reset. `experiment-v1`, `synthetic-v1`, `mulberry32-v1` and the bundle hash pin reproducibility. Changes to mechanics require a new engine version and explicit compatibility handling.

## Verification and limits

See `IMPLEMENTATION_REPORT.md` for checks actually run. Current runtime scope is a playable experimental demo, not the researched V1 release described in the roadmap. Still outstanding: sourced player/coach research and full provenance ingestion; calibration/population decisions; weighted offer variety and strict width certification; further card-family design review; formal accessibility and cross-browser audit; and public content/asset clearance. Historical statistics are shown as unknown. No real-player facts or ratings have been invented.
