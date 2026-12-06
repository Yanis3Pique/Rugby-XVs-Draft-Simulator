RUGBY DRAFT — MANUAL PLAYER RATING BATCHES

Source:
data\curated\master\players_master_2026-09-28.csv

Players:
9223

Batch size:
10

Total batches:
923

PURPOSE
-------

Each CSV contains at most 10 players for individual research and
manual Rugby Draft rating.

The old OVR, face ratings and detailed 41 attributes have intentionally
NOT been copied into these files.

This prevents the previous ratings from influencing the new assessment.

Each reviewed batch should receive:

- reviewed_ovr
- review_confidence
- review_notes
- all 41 detailed attributes

IMPORTANT
---------

Ratings must describe the actual player's skills, rather than simply
assigning values from a positional template.

Examples:

A winger may rarely take place kicks but can still possess good
hand-kicking ability through chips, grubbers and kicks behind the
defensive line.

A forward may have unusually good passing/offloading.

A fly-half may be an elite tactical kicker without being an elite
place-kicker.

Front-row scrum techniques remain genuine specialist skills and should
not be inferred for unrelated positions.

Eligibility and ability are separate:
a player's theoretical ability in another position does not
automatically make that player eligible there.

FILES
-----

batch_0001_...
batch_0002_...
etc.

batch_manifest.csv tracks the review progress.


============================================================
BIOGRAPHICAL / NATIONALITY REVIEW — ADDED FIELDS
============================================================

For every player, research and fill:

reviewed_nationality
    The nationality/flag that Rugby Draft should display.
    If the player has represented a senior national team, use that nation.

reviewed_nation_id
    Rugby Draft nation ID corresponding to reviewed_nationality.

birth_country
    Country of birth. Keep this separate from represented nationality.

represented_nation
    Senior national rugby team actually represented, if any.
    Leave blank only if the player has not represented a senior national team.

represented_nation_id
    Nation ID for represented_nation.

nationality_basis
    One of:
      SENIOR_TEST
      SENIOR_SQUAD_UNCAPPED
      A_TEAM
      AGE_GRADE
      ELIGIBILITY_ONLY
      BIRTH_OR_CITIZENSHIP
      UNKNOWN

date_of_birth
    ISO date: YYYY-MM-DD where known.

age
    Age as of the batch/player as_of_date.
    Calculate from date_of_birth; do not guess from a rounded profile age.

height_cm
    Latest reliable official height in centimetres.

weight_kg
    Latest reliable official listed playing weight in kilograms.

career_status
    ACTIVE or RETIRED.

biographical_confidence
    HIGH, MEDIUM, or LOW.

biographical_notes
    Concise explanation of ambiguities, nationality changes, conflicting
    height/weight listings, retirement evidence, etc.

research_sources
    Pipe-separated source URLs, prioritising national-union and official
    club/team profiles.

NATIONALITY POLICY
------------------

1. A senior Test nation takes precedence for the Rugby Draft nationality flag.
2. Country of birth is stored separately and must not automatically determine
   the displayed nationality.
3. A-team, age-grade, eligibility and citizenship are evidence, but do not equal
   senior Test representation.
4. If a player has represented more than one union in different contexts, note
   the history in biographical_notes and use the current/legally binding senior
   representative nation for reviewed_nationality.
5. Never infer represented nationality solely from club location.
6. Do not overwrite the original nationality field inside the batch. Fill
   reviewed_nationality/reviewed_nation_id. The later merge step will promote
   the reviewed values into the canonical master after validation.

PHYSICAL-DATA POLICY
--------------------

- Prefer official national-union profiles first, then official club/team pages,
  then reputable competition/player databases.
- Height is relatively stable; weight is time-sensitive. Prefer the newest
  official roster/profile available near the evidence cutoff.
- If sources disagree materially, use the most recent authoritative source and
  record the disagreement in biographical_notes.
- Do not invent measurements.
