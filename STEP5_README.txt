RUGBY DRAFT — STEP 5: XV-only mode cleanup

Extract this ZIP into the Rugby Draft Simulator project root and overwrite existing files.

Changes:
- Deletes legacy IndexedDB draft databases (rugby-draft and rugby-draft-v1) on first load.
- New saves use rugby-draft-v2.
- Removes the Sevens option from the UI for now; engine support remains untouched.
- Landing screen now has two explicit modes: XV Men and XV Women.
- Draft contains starting XV, 8 replacements, and coach only.
- After coach selection the draft auto-completes/freeze; no post-bench arrangement fields.
- Removes swap selectors, captain re-selection, goal-kicker field, Complete button, and post-draft connection fields from the visible draft flow.
- Browser tests updated for the new flow.

After extracting:
  npm.cmd run check
  npm.cmd run build
  npm.cmd run dev

Old saved drafts disappear automatically after the new app is loaded once.
