Rugby Draft — Step 6 TypeScript compile fix

Cause:
The face-stat preservation patch added summaries to the runtime/schema layer but did not add the optional summaries field to the core Player TypeScript interface. React's Object.entries call also inferred the stat values too broadly.

Fixes:
- src/domain/types.ts: Player now has summaries?: SummaryRatings
- src/ui/App.tsx: headline-stat Object.entries is explicitly typed as [string, number][]

Extract into the project root and overwrite the two files, then run:
  npm.cmd run check
  npm.cmd run build
