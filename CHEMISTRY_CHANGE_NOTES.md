# FC-style rugby chemistry – drop-in change

## What to replace

Replace each of the 10 linked files at its exact `src/...` or `tests/...` path. **Do not replace `App.module.css`, `global.css`, `cardArtwork.ts`, `persistence.ts`, or other files.** The patch assumes that your last FC-style UI (`App.tsx`, `PitchBoard.tsx`, `App.module.css`, `cardArtwork.ts`) is installed.

## Rules

- **Standard:** contributes +1 to nation, league, and club counts if present. Its chemistry is the sum of earned nation/league/club threshold tiers plus at most one matching coach point, capped at 3.
- **Icon:** own chemistry 3/3 in an eligible starting position; contributes **+2 nation counts** and **+1 to each represented league**, has no league or club of its own; display team is "Rugby Icons".
- **Club Hero:** own chemistry 3/3; contributes +1 nation and +2 to *one* league; its featured club is for card presentation and does not additionally add club chemistry.
- **International Hero:** own chemistry 3/3; contributes +2 nation counts and no league or club count. This is a Rugby Draft custom rule, NOT a claim about FC 26.
- **Coach:** adds +1 individual chemistry to a Standard player with the same nation **or** league, once even if both match; Bronze/Silver/Gold does not modify chemistry.
- **Starting players only** affect or earn chemistry. Bench cards never contribute. Wrong-position cards contribute and earn nothing (the current draft already prevents illegal starter placements).
- **XVs:** club 2/4/7, league 3/5/8, nation 2/5/8. 15 starters × 3 = **45** maximum.
- **Sevens (balanced game rule):** club 2/3/5, league 2/4/6, nation 2/4/6. 7 starters × 3 = **21** maximum.
- Each starter has **0–3 chemistry diamonds**. The draft score uses chemistry normalized to 0–100, while the pitch and result show the FC-like total `/45` or `/21`.
- No chemistry lines. No real players, images or logos were added: synthetic fixture cards are examples for all four types.

## Compatibility

The new synthetic content uses `fc-chemistry-v1`; previous `experiment-v1` exports/drafts are accepted without rewriting or discarding their saved content. Missing old league/chemistry data is **not invented**: legacy cards are treated as ordinary cards with stored nationality and club only. Old results may score differently because the new engine replaces the old pairwise system.

The `partnerships` field remains in the synthetic-v1 bundle *only* so historical saved exports continue to validate. Newly generated fixture bundles leave it empty; it is not consulted by chemistry.

## Run

```powershell
npm.cmd run check
npm.cmd run dev
```

If you want to test a fresh version of the synthetic demo, click **Start your draft**; **Resume** opens existing saved drafts under their recorded rule ID.
