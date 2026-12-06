RUGBY DRAFT — STEP 4: SWITCH THE APP TO CANONICAL REAL CONTENT

What this patch does
- App.tsx now loads public/data/runtime through src/content/runtime.ts.
- Men and Women XV are selectable and use the canonical real-player database.
- Sevens stays intentionally disabled for now: the engine supports it, but the final player master does not yet contain complete explicit VII-Hooker / VII-Fly-half coverage (and contains no explicit Women Sevens player population). No XV-to-Sevens eligibility is invented.
- Real coaches replace the synthetic coach bridge.
- Published player baseOvr remains frozen. Alternate-position ratings remain attribute-differential.
- Human-readable nation / club / league names are shown on cards while chemistry continues to use stable IDs.
- Real bundle hashing is cached and the large content-addressed bundle is written to IndexedDB only once per hash instead of on every autosave.
- Import limit is raised to 50 MB because real-content draft exports include the pinned content bundle.
- decodeBundle graph validation is indexed rather than quadratic for the 6k+ player XV bundles.
- Browser tests are aligned to the current real-content scope.

Apply
1. Extract this ZIP into the Rugby Draft Simulator project root and overwrite files.
2. Run:
   npm.cmd run check
   npm.cmd run build
3. If both pass, run the app:
   npm.cmd run dev
4. Verify one Men XV draft starts and one Women XV draft starts.
5. Then remove the old bridge:
   powershell -ExecutionPolicy Bypass -File .\scripts\content\remove_legacy_bridge.ps1
6. Run check/build once more after cleanup.

Optional deeper browser test after the app starts correctly:
   npm.cmd run test:browser

Expected current scope
- Men XV: enabled
- Women XV: enabled
- Men Sevens: disabled until explicit VII-HK and VII-FH player-role coverage is completed
- Women Sevens: disabled until an explicit player population exists
