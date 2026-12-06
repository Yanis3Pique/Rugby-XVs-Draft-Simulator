import { useEffect, useRef, useState } from 'react';
import type {
  Bundle,
  Coach,
  Command,
  Draft,
  Player,
  Population,
} from '../domain/types';

import {
  attributes,
  attributeIds,
  displayName,
  player,
  round,
  personId,
} from '../domain/types';

import { slots } from '../domain/formats';

import {
  captainSlots,
  startDraft,
} from '../domain/draft';

import { evaluateDraft } from '../domain/evaluation';

import {
  evaluatePlayerPosition,
} from '../domain/ratings';

import { loadRuntimeBundle } from '../content/runtime';

import {
  decodeExport,
  deleteLegacyDraftDatabases,
  DraftRepository,
  hashBundle,
} from '../adapters/persistence';

import { DraftController } from '../application/controller';
import { cardView } from '../application/selectors';

import styles from './App.module.css';
import PitchBoard from './PitchBoard';
import { artworkFor } from './cardArtwork';

const repo = new DraftRepository();

const phaseNames: Record<Draft['phase'], string> = {
  captainOffer: 'Choose your captain',
  captainPlacement: 'Place your captain',
  starters: 'Build your starting side',
  bench: 'Strengthen the bench',
  coachOffer: 'Choose your coach',
  arranging: 'Finalizing draft',
  completed: 'Your draft, complete',
};

const label = (s: string) =>
  s.replace(/([A-Z])/g, ' $1')
    .replace(/^./, s => s.toUpperCase());

function Profile({
  cards,
  bundle,
  close,
}: {
  cards: (Player | Coach)[];
  bundle: Bundle;
  close: () => void;
}) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    ref.current?.showModal();
  }, []);

  return (
    <dialog
      ref={ref}
      className={styles.dialog}
      onCancel={close}
    >
      <div className={styles.dialogTop}>
        <h2>
          {cards.length > 1
            ? 'Compare profiles'
            : 'Player archive'}
        </h2>

        <button onClick={close} autoFocus>
          Close
        </button>
      </div>

      <p className={styles.notice}>
        {bundle.version === 'real-current-v1'
          ? 'CANONICAL REAL CONTENT · Published primary OVR is frozen; detailed attributes drive role suitability and card summaries.'
          : 'LEGACY SYNTHETIC FIXTURE · This saved draft predates the canonical real-content integration.'}
      </p>

      <div className={styles.profileGrid}>
        {cards.map(c => (
          <section key={c.id}>
            <h3>{displayName(bundle, c)}</h3>

            <p>
              {c.kind === 'player'
                ? c.positions.join(' / ')
                : `${c.rarity} coach · ${c.format.toUpperCase()}`}
            </p>

            <p>
              Nationality: {cardView(bundle, c).nationality}
              <br />
              Representation: {cardView(bundle, c).team}
              <br />
              Featured team: {cardView(bundle, c).club || 'None'}
              <br />
              Chemistry league: {cardView(bundle, c).league || 'None'}
              <br />
              Chemistry type: {cardView(bundle, c).chemistryKind}
            </p>

            {c.kind === 'player' ? (
              <>
                <p>
                  {bundle.version === 'real-current-v1'
                    ? '2026 current edition · Eligibility comes from the canonical master data. Primary OVR remains frozen; alternate-role ratings are attribute-driven.'
                    : 'Legacy synthetic edition · Eligibility comes from the original deterministic test fixture.'}
                </p>

                <p>
                  SET is a broad average, not a scrum
                  rating. OVR uses detailed position
                  weights, not the eight card averages.
                </p>

                <div className={styles.modelList}>
                  {c.positions.map(m => (
                    <span key={m}>
                      {m}: {' '}
                      <b>
                        {evaluatePlayerPosition(bundle, c, m).display}
                      </b>
                    </span>
                  ))}
                </div>

                <dl className={styles.attributes}>
                  {attributeIds.map(a => (
                    <div key={a}>
                      <dt>{label(a)}</dt>
                      <dd>
                        {attributes(bundle, c)[a]}
                      </dd>
                    </div>
                  ))}
                </dl>
              </>
            ) : (
              <p>
                Coach rarity is cosmetic. Matching nationality OR league gives +1 coach chemistry (maximum one).
              </p>
            )}
          </section>
        ))}
      </div>
    </dialog>
  );
}

/** Draft offer presentation: eight summaries ALWAYS visible; no hover stat panel. */
function Card({
  c, b, model, onInspect, onChoose, selected, onCompare, compared,
}: {
  c: Player | Coach;
  b: Bundle;
  model?: string;
  onInspect: () => void;
  onChoose: () => void;
  selected: boolean;
  onCompare: () => void;
  compared: boolean;
}) {
  const v = cardView(b, c, model);
  const art = artworkFor(c.id);
  const isCoach = c.kind === 'coach';
  const isArchive = v.family === 'archive';
  const editionLabel = v.chemistryKind === 'icon' ? 'ICON' : v.chemistryKind === 'clubHero' ? 'CLUB HERO' : v.chemistryKind === 'internationalHero' ? 'INTERNATIONAL HERO' : v.rarity.toUpperCase();
  const flagLabel = v.nationality || 'Nationality not recorded';
  const leagueLabel = v.league || 'League not assigned';
  const clubLabel = v.club || 'Club not assigned';
  const monogram = v.name.split(' ').slice(0, 2).map(x => x[0]).join('');

  return (
    <article
      className={`${styles.card} ${styles.draftCard} ${isArchive ? styles.archive : ''} ${selected ? styles.selected : ''}`}
      data-rarity={v.rarity}
      aria-label={`${v.name}, ${isCoach ? `${v.rarity} coach` : `${v.ovr} overall, ${v.position}`}`}
    >
      <div className={styles.draftCardHero}>
        <div className={styles.draftCardTop}>
          <div className={styles.draftCardOverall}>
            <strong>{isCoach ? '◆' : v.ovr}</strong>
            <span>{isCoach ? 'COACH' : v.position.replace(/XV-|VII-/, '')}</span>
            <small>{isCoach ? c.format.toUpperCase() : c.primary.startsWith('VII') ? 'SEVENS' : 'XVs'}</small>
          </div>
          <span className={styles.draftCardRarity}>{editionLabel}</span>
        </div>
        <div className={styles.draftCardPortrait}>
          {art.portrait ? (
            <img src={art.portrait} alt={`${v.name} portrait`} draggable={false}/>
          ) : (
            <div className={styles.draftPortraitPlaceholder} aria-label="Portrait not available">
              <span className={styles.draftPlaceholderHead}/>
              <span className={styles.draftPlaceholderShoulders}/>
              <span className={styles.draftPlaceholderMonogram}>{monogram}</span>
            </div>
          )}
        </div>
        <div className={styles.draftCardName} title={v.name}>{v.name}</div>
        <div className={styles.draftCardBadges} aria-label="Card affiliations">
          <div className={styles.draftAffiliation} title={`Nationality: ${flagLabel}`}>
            {art.flag ? <img src={art.flag} alt=""/> : <span className={styles.draftFlagPlaceholder} aria-hidden="true">⚑</span>}
            <span>{flagLabel}</span>
          </div>
          {!!v.league && <div className={styles.draftAffiliation} title={`League: ${leagueLabel}`}>
            {art.leagueLogo ? <img src={art.leagueLogo} alt=""/> : <span className={styles.draftLogoPlaceholder} aria-hidden="true">◇</span>}
            <span>{art.leagueName ?? leagueLabel}</span>
          </div>}
          {!!v.club && <div className={styles.draftAffiliation} title={`Team: ${clubLabel}`}>
            {art.clubLogo ? <img src={art.clubLogo} alt=""/> : <span className={styles.draftLogoPlaceholder} aria-hidden="true">⬡</span>}
            <span>{clubLabel}</span>
          </div>}
        </div>
      </div>
      {v.stats ? (
        <dl className={styles.draftCardStats} aria-label="Eight headline rugby attributes">
          {(Object.entries(v.stats) as Array<[string, number]>).map(([stat, value]) => (
            <div key={stat}><dt>{stat}</dt><dd>{value}</dd></div>
          ))}
        </dl>
      ) : (
        <div className={styles.draftCoachNotice}>CHEMISTRY ONLY <span>No coach overall or attribute boosts.</span></div>
      )}
      <div className={styles.draftCardActions}>
        <button className={styles.pick} onClick={onChoose}>{selected ? 'CONFIRM PICK ✓' : 'SELECT CARD'}</button>
        <div className={styles.cardActions}>
          <button onClick={onInspect}>Full profile</button>
          <button aria-pressed={compared} onClick={onCompare}>{compared ? 'Compared ✓' : 'Compare'}</button>
        </div>
      </div>
    </article>
  );
}

export default function App() {
  const [, render] = useState(0);

  const [controller, setController] =
    useState<DraftController>();

  const [population, setPopulation] =
    useState<Population>('men');

  const [seed, setSeed] =
    useState('2026');

  const [error, setError] =
    useState('');

  const [busy, setBusy] =
    useState(false);

  const [saved, setSaved] = useState<{
    id: string;
    updatedAt: string;
    state: Draft;
  }[]>([]);

  const [inspect, setInspect] =
    useState<(Player | Coach)[]>([]);

  const [choice, setChoice] =
    useState('');

  const [compare, setCompare] =
    useState<string[]>([]);

  const s = controller?.state;
  const b = controller?.bundle;

  const activePopulation =
    b?.identities.find(identity => identity.population)?.population ?? population;

  async function refresh() {
    try {
      setSaved(await repo.list());
    } catch (e) {
      setError(
        `Local storage unavailable: ${String(e)}`
      );
    }
  }

  useEffect(() => {
    void (async () => {
      await deleteLegacyDraftDatabases();
      await refresh();
    })();
  }, []);

  function install(
    state: Draft,
    bundle: Bundle,
    revision: number | null
  ) {
    const c = new DraftController(
      state,
      bundle,
      repo,
      revision,
      () => render(x => x + 1)
    );

    setController(c);
    setChoice('');
    setCompare([]);
    setError('');

    return c;
  }

  async function begin() {
    setBusy(true);

    try {
      const bundle = await loadRuntimeBundle('xv', population);

      const hash = await hashBundle(bundle);

      const state = startDraft(
        crypto.randomUUID(),
        'xv',
        Number(seed),
        hash,
        bundle
      );

      const c = install(
        state,
        bundle,
        null
      );

      await c.persist();
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }

  async function resume(id: string) {
    setBusy(true);

    try {
      const e = await repo.load(id);

      install(
        e.state,
        e.bundle,
        e.state.revision
      );
    } catch (e) {
      setError(
        `Could not resume. Original save preserved. ${String(e)}`
      );
    } finally {
      setBusy(false);
    }
  }

  function send(command: Command) {
    if (!controller) return;

    const wasCoachPick =
      command.type === 'pick' &&
      controller.state.phase === 'coachOffer';

    const r = controller.dispatch(command);

    if (!r.ok) {
      setError(r.error);
      return;
    }

    if (wasCoachPick) {
      const completed = controller.dispatch({
        type: 'complete',
        revision: controller.state.revision,
      });

      if (!completed.ok) {
        setError(completed.error);
        return;
      }
    }

    setError('');
    setChoice('');
    setCompare([]);
  }

  function exportDraft() {
    if (!s || !b) return;

    const url = URL.createObjectURL(
      new Blob(
        [
          JSON.stringify(
            {
              saveSchemaVersion: 1,
              state: s,
              bundle: b,
            },
            null,
            2
          ),
        ],
        {
          type: 'application/json',
        }
      )
    );

    const a = document.createElement('a');

    a.href = url;
    a.download =
      `rugby-draft-${s.format}-${s.seed}.json`;

    a.click();

    URL.revokeObjectURL(url);
  }

  async function importDraft(file?: File) {
    if (!file) return;

    setBusy(true);

    try {
      if (file.size > 50_000_000) {
        throw Error(
          'Maximum import size is 50 MB.'
        );
      }

      const e = await decodeExport(
        JSON.parse(
          await file.text()
        )
      );

      e.state = {
        ...e.state,
        id: crypto.randomUUID(),
        revision: 0,
      };

      const c = install(
        e.state,
        e.bundle,
        null
      );

      await c.persist();
    } catch (e) {
      setError(
        `Import rejected: ${String(e)}`
      );
    } finally {
      setBusy(false);
    }
  }

  const all = s
    ? slots(s.format)
    : [];

  const offer = s?.offer;

  const result =
    s &&
    b &&
    s.phase === 'completed'
      ? evaluateDraft(s, b)
      : undefined;

  const target = all.find(
    x => x.id === offer?.target
  );

  const options =
    b && offer
      ? offer.cards.map(
          id =>
            b.players.find(p => p.id === id) ??
            b.coaches.find(c => c.id === id)!
        )
      : [];

  const progress = s
    ? Math.round(
        (
          s.selections.length +
          (s.coach ? 1 : 0)
        ) /
        (all.length + 1) *
        100
      )
    : 0;

  return (
    <div className={styles.app}>
      <header className={styles.header}>
        <a
          className={styles.brand}
          href="#"
          onClick={async e => {
            e.preventDefault();

            await controller?.flush();

            setController(undefined);

            void refresh();
          }}
        >
          <span className={styles.logo}>
            R<span>D</span>
          </span>

          <span>
            RUGBY DRAFT

            <small>
              THE DRAFT ARENA
            </small>
          </span>
        </a>

        <div className={styles.headerRight}>
          <span className={styles.demo}>
            REAL DATA BUILD
          </span>

          {s && (
            <button onClick={exportDraft}>
              Export draft ↗
            </button>
          )}
        </div>
      </header>

      <div className={styles.banner}>
        CANONICAL REAL-PLAYER CONTENT

        <span>
          Frozen player OVRs · 41 detailed rugby attributes · real XV coaches
        </span>
      </div>

      {error && (
        <div
          className={styles.error}
          role="alert"
        >
          {error}

          <button
            onClick={() => setError('')}
          >
            Dismiss
          </button>
        </div>
      )}

      {!s || !b ? (
        <main className={styles.landing}>
          <div className={styles.hero}>
            <div
              className={styles.heroLights}
              aria-hidden="true"
            />

            <div
              className={styles.heroBall}
              aria-hidden="true"
            >
              <span />
            </div>

            <p className={styles.eyebrow}>
              RUGBY DRAFT / YOUR GAME STARTS HERE
            </p>

            <h1>
              BUILD
              <br />

              YOUR
              <br />

              <em>LEGACY.</em>
            </h1>

            <p>
              Pick your captain. Build the starting XV,
              complete the replacements bench, then choose
              the coach who finishes the squad.
            </p>

            <div
              className={styles.heroLines}
              aria-hidden="true"
            >
              XV <span>◆</span> MEN <span>◆</span> WOMEN
            </div>

            <div className={styles.heroMeta}>
              REAL PLAYERS · XVs · MEN &amp; WOMEN · 41 RUGBY ATTRIBUTES
            </div>
          </div>

          <section className={styles.setup}>
            <span className={styles.eyebrow}>
              WELCOME TO THE DRAFT
            </span>

            <h2>Choose your XV draft</h2>

            <p>
              Men and Women are separate XV draft modes. Each draft contains exactly a starting XV, eight replacements and one coach.
            </p>

            <span className={styles.eyebrow}>DRAFT MODE</span>
            <div className={styles.formatOptions}>
              {(['men', 'women'] as const).map(p => (
                <button
                  key={p}
                  aria-pressed={population === p}
                  onClick={() => setPopulation(p)}
                >
                  <strong>{p === 'men' ? 'XV Men' : 'XV Women'}</strong>
                  <span>15 starters · 8 replacements · 1 coach</span>
                  <small>{p === 'men' ? 'Senior men real-player pool.' : 'Senior women real-player pool.'}</small>
                </button>
              ))}
            </div>

            <label className={styles.seed}>
              Draft seed

              <input
                type="number"
                min="0"
                max="4294967295"
                value={seed}
                onChange={e =>
                  setSeed(e.target.value)
                }
              />
            </label>

            <p className={styles.help}>
              Same seed, content and choices reproduce the same draft.
              Real OVRs are frozen; alternate-position ratings are derived from the 41 skills.
            </p>

            <button
              className={styles.primary}
              disabled={busy || !seed.trim()}
              onClick={begin}
            >
              {busy
                ? 'Preparing…'
                : `Start ${population === 'men' ? 'XV Men' : 'XV Women'} draft →`}
            </button>

            <label className={styles.import}>
              Import a saved draft

              <input
                type="file"
                accept=".json"
                disabled={busy}
                onChange={e =>
                  void importDraft(
                    e.target.files?.[0]
                  )
                }
              />
            </label>

            {saved.length > 0 && (
              <div className={styles.saved}>
                <h3>
                  Back to the touchline
                </h3>

                {saved.map(x => (
                  <button
                    key={x.id}
                    onClick={() =>
                      void resume(x.id)
                    }
                    disabled={busy}
                  >
                    <span>
                      XV Draft

                      {' · Seed '}
                      {x.state.seed}

                      <small>
                        {phaseNames[x.state.phase]}

                        {' · '}

                        {new Date(
                          x.updatedAt
                        ).toLocaleDateString()}
                      </small>
                    </span>

                    <span>
                      Resume →
                    </span>
                  </button>
                ))}
              </div>
            )}
          </section>
        </main>
      ) : (
        <main className={styles.workspace}>
          <section className={styles.draftHeading}>
            <div>
              <p className={styles.eyebrow}>
                XV {activePopulation === 'men' ? 'MEN' : 'WOMEN'} / FULL FIELD

                {' · SEED '}
                {s.seed}
              </p>

              <h1>
                {phaseNames[s.phase]}
              </h1>

              <p>
                {s.phase === 'captainOffer'
                  ? 'Every side needs a starting point. Choose the player who sets yours.'
                  : s.phase === 'captainPlacement'
                    ? 'Choose an eligible position for your opening anchor.'
                    : s.phase === 'starters' && !offer
                      ? 'Select an empty pitch position to reveal your next choices.'
                      : s.phase === 'arranging'
                        ? 'Finalizing your XV draft.'
                        : s.phase === 'completed'
                          ? 'Starting XV, eight replacements and coach locked in.'
                          : target
                            ? `Choose your ${target.label.toLowerCase()}. Every offered pick preserves a complete squad.`
                            : 'The final connection. Choose the coach who brings your side together.'}
              </p>
            </div>

            <div className={styles.progress}>
              <strong>
                {s.selections.length}

                <span>
                  /{all.length}
                </span>
              </strong>

              <span>
                PLAYERS DRAFTED
              </span>

              <progress
                value={progress}
                max="100"
              />
            </div>
          </section>

          <div
            className={styles.saveStatus}
            role="status"
          >
            {controller?.error ? (
              <>
                <strong>
                  Unsaved changes · {controller.error}
                </strong>

                <button
                  onClick={() =>
                    void controller.retry()
                  }
                >
                  Retry save
                </button>

                <button
                  onClick={() =>
                    void resume(s.id)
                  }
                >
                  Reload saved draft
                </button>

                <button
                  onClick={exportDraft}
                >
                  Export backup
                </button>
              </>
            ) : controller?.savedRevision === s.revision ? (
              '✓ Saved on this device'
            ) : (
              'Saving…'
            )}
          </div>

          <div className={styles.steps}>
            {[
              'Captain',
              'Starting XV',
              'Replacements',
              'Coach',
            ].map((step, i) => (
              <span
                key={step}
                className={
                  i === ({
                    captainOffer: 0,
                    captainPlacement: 0,
                    starters: 1,
                    bench: 2,
                    coachOffer: 3,
                    arranging: 3,
                    completed: 3,
                  }[s.phase])
                    ? styles.activeStep
                    : ''
                }
              >
                <b>
                  0{i + 1}
                </b>

                {' '}
                {step}
              </span>
            ))}
          </div>

          {result && (
            <section className={styles.results}>
              <div className={styles.score}>
                <span>
                  DRAFT SCORE
                </span>

                <strong>
                  {result.score.toFixed(1)}
                </strong>

                <small>
                  EXPERIMENTAL / 100
                </small>
              </div>

              <div>
                <span>
                  SQUAD RATING
                </span>

                <strong>
                  {round(
                    result.squadRating,
                    1
                  )}
                </strong>

                <small>
                  85% starters + 15% bench
                </small>
              </div>

              <div>
                <span>
                  QUALITY
                </span>

                <strong>
                  {round(
                    result.quality,
                    1
                  )}
                </strong>

                <small>
                  Normalized from the 1–99 scale
                </small>
              </div>

              <div>
                <span>
                  CHEMISTRY
                </span>

                <strong>
                  {result.chemistry.total}
                </strong>

                <small>
                  MAX {result.chemistry.max} · {round(result.chemistry.raw,1)}%
                </small>
              </div>

              <p>
                Score = 90% quality + 10% chemistry.
                Starter OVR {round(result.starters, 2)}
                {' · '}
                Bench OVR {round(result.bench, 2)}.
                Compare only the same format and rules.
              </p>
            </section>
          )}

          <PitchBoard s={s} b={b} send={send} inspect={cardId => setInspect([player(b,cardId)])}/>
          {offer && (
            <section aria-label="Draft offer" className={styles.offerOverlay}>
              <div className={styles.offerInner}><p className={styles.pitchKicker}>THE DRAFT ROOM / {target ? `SLOT ${target.id.split('-')[1]} · ${target.label.toUpperCase()}` : offer.target === 'coach' ? 'COACH SELECTION' : 'CAPTAIN SELECTION'}</p>
              <div className={styles.sectionHeading}>
                <h2>
                  {offer.target === 'captain'
                    ? 'The captain’s selection'
                    : offer.target === 'coach'
                      ? 'From the touchline'
                      : target?.label}
                </h2>

                <span>
                  {options.length} CHOICES

                  {options.length < 5
                    ? ' · REDUCED SAFE OFFER'
                    : ''}

                  {' · SELECT ONE CARD'}
                </span>
              </div>

              <div className={styles.offers}>
                {options.map(c => (
                  <Card
                    key={c.id}
                    c={c}
                    b={b}
                    model={
                      c.kind === 'player'
                        ? target?.model
                        : undefined
                    }
                    selected={
                      choice === c.id
                    }
                    onChoose={() =>
                      choice === c.id
                        ? send({
                            type: 'pick',
                            cardId: c.id,
                            offerId: offer.id,
                            revision: s.revision,
                          })
                        : setChoice(c.id)
                    }
                    onInspect={() =>
                      setInspect([c])
                    }
                    compared={
                      compare.includes(c.id)
                    }
                    onCompare={() =>
                      setCompare(
                        compare.includes(c.id)
                          ? compare.filter(
                              x => x !== c.id
                            )
                          : [
                              ...compare.slice(-1),
                              c.id,
                            ]
                      )
                    }
                  />
                ))}
              </div>

              {compare.length > 0 && (
                <button
                  className={styles.compareButton}
                  onClick={() =>
                    setInspect(
                      options.filter(c =>
                        compare.includes(c.id)
                      )
                    )
                  }
                >
                  Compare selected ({compare.length}/2)
                </button>
              )}
              </div>
            </section>
          )}

        </main>
      )}

      <footer className={styles.footer}>
        <span>
          RUGBY DRAFT / THE DRAFT ARENA
        </span>

        <span>
          Original designs · Canonical real content · Local saves
        </span>
      </footer>

      {inspect.length > 0 && b && (
        <Profile
          cards={inspect}
          bundle={b}
          close={() =>
            setInspect([])
          }
        />
      )}
    </div>
  );
}