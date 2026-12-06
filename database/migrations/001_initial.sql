PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS build_metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS import_runs (
    id INTEGER PRIMARY KEY,
    import_type TEXT NOT NULL,
    source_path TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    as_of_date TEXT,
    row_count INTEGER NOT NULL CHECK (row_count >= 0),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS rugby_formats (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    players_on_field INTEGER NOT NULL CHECK (players_on_field > 0)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS countries (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_normalized TEXT NOT NULL
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_countries_name ON countries(name_normalized);

CREATE TABLE IF NOT EXISTS competitions (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    format_id TEXT REFERENCES rugby_formats(id) ON UPDATE CASCADE,
    gender TEXT NOT NULL DEFAULT 'UNKNOWN' CHECK (gender IN ('MEN','WOMEN','MIXED','UNKNOWN')),
    competition_level TEXT,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1))
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_competitions_format ON competitions(format_id);

CREATE TABLE IF NOT EXISTS teams (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    canonical_name TEXT NOT NULL,
    team_type TEXT NOT NULL,
    country_id TEXT REFERENCES countries(id) ON UPDATE CASCADE,
    gender TEXT NOT NULL DEFAULT 'UNKNOWN' CHECK (gender IN ('MEN','WOMEN','MIXED','UNKNOWN')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1))
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_teams_name ON teams(canonical_name);
CREATE INDEX IF NOT EXISTS idx_teams_type ON teams(team_type);

CREATE TABLE IF NOT EXISTS team_competitions (
    team_id TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE ON UPDATE CASCADE,
    competition_id TEXT NOT NULL REFERENCES competitions(id) ON DELETE CASCADE ON UPDATE CASCADE,
    valid_from TEXT,
    valid_to TEXT,
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0,1)),
    PRIMARY KEY (team_id, competition_id)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_team_competitions_comp ON team_competitions(competition_id);

CREATE TABLE IF NOT EXISTS persons (
    id INTEGER PRIMARY KEY,
    canonical_name TEXT NOT NULL,
    date_of_birth TEXT,
    birth_country_text TEXT,
    height_cm REAL CHECK (height_cm IS NULL OR height_cm > 0),
    weight_kg REAL CHECK (weight_kg IS NULL OR weight_kg > 0),
    biographical_confidence TEXT,
    biographical_notes TEXT
);
CREATE INDEX IF NOT EXISTS idx_persons_name ON persons(canonical_name);

CREATE TABLE IF NOT EXISTS players (
    id TEXT PRIMARY KEY,
    person_id INTEGER NOT NULL UNIQUE REFERENCES persons(id) ON DELETE CASCADE,
    source_player_id TEXT NOT NULL UNIQUE,
    player_number_global INTEGER NOT NULL UNIQUE CHECK (player_number_global > 0),
    batch_number INTEGER,
    format_id TEXT REFERENCES rugby_formats(id) ON UPDATE CASCADE,
    career_status_raw TEXT NOT NULL,
    status_category TEXT NOT NULL CHECK (status_category IN ('ACTIVE','RETIRED','UNKNOWN','OTHER_CODE')),
    is_union_player INTEGER NOT NULL DEFAULT 1 CHECK (is_union_player IN (0,1)),
    latest_observed_year INTEGER,
    as_of_date TEXT,
    external_player_data_url TEXT,
    team_context_label TEXT,
    position_evidence_confidence TEXT,
    nationality_confidence TEXT,
    team_confidence TEXT,
    review_confidence TEXT,
    review_notes TEXT
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_players_status ON players(status_category);
CREATE INDEX IF NOT EXISTS idx_players_format ON players(format_id);
CREATE INDEX IF NOT EXISTS idx_players_latest_year ON players(latest_observed_year);

CREATE TABLE IF NOT EXISTS player_nationalities (
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    country_id TEXT NOT NULL REFERENCES countries(id) ON UPDATE CASCADE,
    nationality_type TEXT NOT NULL CHECK (nationality_type IN ('PRIMARY','REPRESENTED')),
    is_primary INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
    confidence TEXT,
    basis TEXT,
    PRIMARY KEY (player_id, country_id, nationality_type)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_player_nationalities_country ON player_nationalities(country_id);

CREATE TABLE IF NOT EXISTS player_team_memberships (
    id INTEGER PRIMARY KEY,
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    team_id TEXT NOT NULL REFERENCES teams(id) ON UPDATE CASCADE,
    competition_id TEXT REFERENCES competitions(id) ON UPDATE CASCADE,
    membership_status TEXT NOT NULL CHECK (membership_status IN ('CURRENT','LAST_KNOWN','HISTORICAL')),
    valid_from TEXT,
    valid_to TEXT,
    is_current INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1)),
    confidence TEXT,
    source_note TEXT
);
CREATE INDEX IF NOT EXISTS idx_memberships_player ON player_team_memberships(player_id);
CREATE INDEX IF NOT EXISTS idx_memberships_team ON player_team_memberships(team_id);
CREATE INDEX IF NOT EXISTS idx_memberships_comp ON player_team_memberships(competition_id);
CREATE UNIQUE INDEX IF NOT EXISTS uq_current_team_per_player
ON player_team_memberships(player_id) WHERE is_current = 1;

CREATE TABLE IF NOT EXISTS positions (
    id TEXT PRIMARY KEY,
    format_id TEXT NOT NULL REFERENCES rugby_formats(id) ON UPDATE CASCADE,
    name TEXT NOT NULL,
    unit TEXT NOT NULL,
    sort_order INTEGER NOT NULL DEFAULT 999,
    UNIQUE (format_id, name)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_positions_format ON positions(format_id, sort_order);

CREATE TABLE IF NOT EXISTS player_positions (
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    position_id TEXT NOT NULL REFERENCES positions(id) ON UPDATE CASCADE,
    eligibility_type TEXT NOT NULL CHECK (eligibility_type IN ('PRIMARY','ALTERNATE','OBSERVED')),
    confidence TEXT,
    evidence TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (player_id, position_id, eligibility_type)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_player_positions_position ON player_positions(position_id, eligibility_type);
CREATE UNIQUE INDEX IF NOT EXISTS uq_player_primary_position
ON player_positions(player_id) WHERE eligibility_type = 'PRIMARY';

CREATE TABLE IF NOT EXISTS rating_schemes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    as_of_date TEXT NOT NULL,
    min_rating INTEGER NOT NULL DEFAULT 1,
    max_rating INTEGER NOT NULL DEFAULT 99,
    description TEXT,
    is_current INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1))
) WITHOUT ROWID;
CREATE UNIQUE INDEX IF NOT EXISTS uq_current_rating_scheme
ON rating_schemes(is_current) WHERE is_current = 1;

CREATE TABLE IF NOT EXISTS player_editions (
    id TEXT PRIMARY KEY,
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    edition_type TEXT NOT NULL,
    label TEXT NOT NULL,
    season_year INTEGER,
    as_of_date TEXT NOT NULL,
    format_id TEXT REFERENCES rugby_formats(id) ON UPDATE CASCADE,
    is_current INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1)),
    is_draft_eligible INTEGER NOT NULL DEFAULT 0 CHECK (is_draft_eligible IN (0,1)),
    UNIQUE (player_id, edition_type, as_of_date)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_editions_player ON player_editions(player_id);
CREATE INDEX IF NOT EXISTS idx_editions_current ON player_editions(is_current, is_draft_eligible);
CREATE UNIQUE INDEX IF NOT EXISTS uq_current_edition_per_player
ON player_editions(player_id) WHERE is_current = 1;

CREATE TABLE IF NOT EXISTS rating_profiles (
    id INTEGER PRIMARY KEY,
    edition_id TEXT NOT NULL REFERENCES player_editions(id) ON DELETE CASCADE,
    scheme_id TEXT NOT NULL REFERENCES rating_schemes(id) ON UPDATE CASCADE,
    overall_rating INTEGER CHECK (overall_rating IS NULL OR overall_rating BETWEEN 1 AND 99),
    confidence TEXT,
    notes TEXT,
    UNIQUE (edition_id, scheme_id)
);
CREATE INDEX IF NOT EXISTS idx_rating_profiles_scheme_ovr ON rating_profiles(scheme_id, overall_rating DESC);

CREATE TABLE IF NOT EXISTS attribute_definitions (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    category TEXT NOT NULL,
    sort_order INTEGER NOT NULL,
    min_value INTEGER NOT NULL DEFAULT 1,
    max_value INTEGER NOT NULL DEFAULT 99,
    CHECK (min_value < max_value)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_attributes_category ON attribute_definitions(category, sort_order);

CREATE TABLE IF NOT EXISTS rating_attribute_values (
    rating_profile_id INTEGER NOT NULL REFERENCES rating_profiles(id) ON DELETE CASCADE,
    attribute_id TEXT NOT NULL REFERENCES attribute_definitions(id) ON UPDATE CASCADE,
    value INTEGER NOT NULL CHECK (value BETWEEN 1 AND 99),
    PRIMARY KEY (rating_profile_id, attribute_id)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_attribute_values_attr_value ON rating_attribute_values(attribute_id, value DESC);

CREATE TABLE IF NOT EXISTS position_ratings (
    rating_profile_id INTEGER NOT NULL REFERENCES rating_profiles(id) ON DELETE CASCADE,
    position_id TEXT NOT NULL REFERENCES positions(id) ON UPDATE CASCADE,
    overall_rating INTEGER CHECK (overall_rating IS NULL OR overall_rating BETWEEN 1 AND 99),
    suitability REAL CHECK (suitability IS NULL OR suitability BETWEEN 0.0 AND 1.0),
    is_primary INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0,1)),
    PRIMARY KEY (rating_profile_id, position_id)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS data_sources (
    id INTEGER PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    source_type TEXT NOT NULL DEFAULT 'WEB',
    title TEXT,
    accessed_at TEXT
);

CREATE TABLE IF NOT EXISTS player_source_links (
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    source_id INTEGER NOT NULL REFERENCES data_sources(id) ON DELETE CASCADE,
    purpose TEXT NOT NULL,
    PRIMARY KEY (player_id, source_id, purpose)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS player_source_snapshots (
    player_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    import_run_id INTEGER NOT NULL REFERENCES import_runs(id) ON DELETE CASCADE,
    raw_json TEXT NOT NULL,
    PRIMARY KEY (player_id, import_run_id)
) WITHOUT ROWID;

-- Future coach module. Intentionally separate from player ratings/cards.
CREATE TABLE IF NOT EXISTS coaches (
    id TEXT PRIMARY KEY,
    person_id INTEGER NOT NULL UNIQUE REFERENCES persons(id) ON DELETE CASCADE,
    active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0,1)),
    notes TEXT
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS coach_assignments (
    id INTEGER PRIMARY KEY,
    coach_id TEXT NOT NULL REFERENCES coaches(id) ON DELETE CASCADE,
    team_id TEXT NOT NULL REFERENCES teams(id) ON UPDATE CASCADE,
    format_id TEXT REFERENCES rugby_formats(id) ON UPDATE CASCADE,
    role TEXT NOT NULL DEFAULT 'HEAD_COACH',
    valid_from TEXT,
    valid_to TEXT,
    is_current INTEGER NOT NULL DEFAULT 0 CHECK (is_current IN (0,1)),
    confidence TEXT
);
CREATE INDEX IF NOT EXISTS idx_coach_assignments_team ON coach_assignments(team_id, is_current);

-- Future card/edition module. Cards reference editions, never raw player rows.
CREATE TABLE IF NOT EXISTS card_families (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS rarities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    sort_order INTEGER NOT NULL
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS player_cards (
    id TEXT PRIMARY KEY,
    edition_id TEXT NOT NULL REFERENCES player_editions(id) ON DELETE CASCADE,
    card_family_id TEXT NOT NULL REFERENCES card_families(id) ON UPDATE CASCADE,
    rarity_id TEXT REFERENCES rarities(id) ON UPDATE CASCADE,
    visual_variant TEXT,
    is_available INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0,1)),
    UNIQUE (edition_id, card_family_id, visual_variant)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS idx_player_cards_edition ON player_cards(edition_id);

-- Future roles/abilities. These belong to editions, so Prime/World Cup/etc. can differ.
CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS abilities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    tier_max INTEGER NOT NULL DEFAULT 1 CHECK (tier_max >= 1)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS edition_roles (
    edition_id TEXT NOT NULL REFERENCES player_editions(id) ON DELETE CASCADE,
    role_id TEXT NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
    proficiency REAL CHECK (proficiency IS NULL OR proficiency BETWEEN 0.0 AND 1.0),
    PRIMARY KEY (edition_id, role_id)
) WITHOUT ROWID;

CREATE TABLE IF NOT EXISTS edition_abilities (
    edition_id TEXT NOT NULL REFERENCES player_editions(id) ON DELETE CASCADE,
    ability_id TEXT NOT NULL REFERENCES abilities(id) ON DELETE CASCADE,
    tier INTEGER NOT NULL DEFAULT 1 CHECK (tier >= 1),
    PRIMARY KEY (edition_id, ability_id)
) WITHOUT ROWID;

-- Explicit relationships only. Normal chemistry (team/nation/coach) should be derived by the engine.
CREATE TABLE IF NOT EXISTS player_relationships (
    player_a_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    player_b_id TEXT NOT NULL REFERENCES players(id) ON DELETE CASCADE,
    relationship_type TEXT NOT NULL,
    strength REAL CHECK (strength IS NULL OR strength BETWEEN 0.0 AND 1.0),
    valid_from TEXT,
    valid_to TEXT,
    source_id INTEGER REFERENCES data_sources(id) ON DELETE SET NULL,
    PRIMARY KEY (player_a_id, player_b_id, relationship_type),
    CHECK (player_a_id < player_b_id)
) WITHOUT ROWID;

CREATE VIEW IF NOT EXISTS v_current_players AS
SELECT
    p.id AS player_id,
    p.player_number_global,
    peo.canonical_name AS name,
    p.career_status_raw,
    p.status_category,
    p.format_id,
    c.id AS nationality_id,
    c.name AS nationality,
    pos.id AS primary_position_id,
    pos.name AS primary_position,
    t.id AS current_team_id,
    t.canonical_name AS current_team,
    comp.id AS competition_id,
    comp.name AS competition,
    ed.id AS edition_id,
    ed.is_draft_eligible,
    rp.overall_rating,
    rp.confidence AS rating_confidence,
    p.as_of_date
FROM players p
JOIN persons peo ON peo.id = p.person_id
LEFT JOIN player_nationalities pn
    ON pn.player_id = p.id AND pn.nationality_type = 'PRIMARY' AND pn.is_primary = 1
LEFT JOIN countries c ON c.id = pn.country_id
LEFT JOIN player_positions pp
    ON pp.player_id = p.id AND pp.eligibility_type = 'PRIMARY'
LEFT JOIN positions pos ON pos.id = pp.position_id
LEFT JOIN player_team_memberships ptm
    ON ptm.player_id = p.id AND ptm.is_current = 1
LEFT JOIN teams t ON t.id = ptm.team_id
LEFT JOIN competitions comp ON comp.id = ptm.competition_id
LEFT JOIN player_editions ed
    ON ed.player_id = p.id AND ed.is_current = 1
LEFT JOIN rating_profiles rp ON rp.edition_id = ed.id;

CREATE VIEW IF NOT EXISTS v_draft_pool AS
SELECT *
FROM v_current_players
WHERE is_draft_eligible = 1
  AND overall_rating IS NOT NULL
  AND status_category <> 'RETIRED';
