RUGBY DRAFT — STEP 3: REAL CONTENT DOMAIN FOUNDATION

Extract this ZIP into the ROOT of "Rugby Draft Simulator" and allow it to overwrite files.

This step deliberately DOES NOT switch App.tsx to the final runtime JSON yet.
It prepares the domain safely first:

1. Adds frozen baseOvr support to real player cards.
2. Primary position rating is exactly the published/frozen OVR.
3. Alternate-position rating = baseOvr + weighted target-profile difference from primary profile.
4. Keeps legacy/synthetic rating behaviour unchanged.
5. Adds src/content/runtime.ts for the new public/data/runtime JSON shards.
6. Raises bundle coach capacity for the real coach database.
7. Adds O(1) bundle lookup indexes for large real content.
8. Adds a scalable safe-offer path for real-current-v1 bundles, while preserving the old RNG/offer path for legacy/synthetic bundles.
9. Saved-offer validation checks only the actual five offered cards rather than enumerating every safe card in a 9k-player pool.
10. Adds an anchored-rating regression test.

AFTER EXTRACTING, RUN FROM PROJECT ROOT:

npm.cmd run check
npm.cmd run build

(or use npm instead of npm.cmd if PowerShell works normally on your machine.)

DO NOT DELETE YET:
- src/content/realMenBundle.ts
- src/content/realCatalogue.ts
- src/content/chemistryMetadata.ts
- src/ui/RealPlayerPilot.tsx
- old public/data/men runtime files

Those are removed in Step 4, after this foundation passes the existing tests.
