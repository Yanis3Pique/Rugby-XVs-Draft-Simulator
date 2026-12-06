/**
 * UI-only artwork registry. The current content bundle contains synthetic
 * identities but does not contain photographs, real flags, league or club logos.
 * Add licensed / original artwork here without changing draft or rating rules.
 *
 * Paths are served by Vite from public/, e.g. /art/players/your-card.webp.
 * Keep leagueId / leagueName separate: the current domain Context has no league.
 */
export interface CardArtwork {
  portrait?: string;
  flag?: string;
  leagueLogo?: string;
  clubLogo?: string;
  leagueName?: string;
}

const cardArtwork: Record<string, CardArtwork> = {};

export function artworkFor(cardId: string): CardArtwork {
  return cardArtwork[cardId] ?? {};
}
