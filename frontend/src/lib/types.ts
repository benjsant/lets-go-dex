/**
 * Pokemon type mapping between French (DB) and internal keys.
 * The DB stores types in French ("Plante", "Feu", etc.).
 * Tailwind classes use internal keys ("grass", "fire", etc.).
 */

/** Map French type name (lowercased) → internal key */
export const TYPE_KEY_FROM_FR: Record<string, string> = {
  normal:    'normal',
  feu:       'fire',
  eau:       'water',
  plante:    'grass',
  électrik:  'electric',
  electrik:  'electric',
  glace:     'ice',
  combat:    'fighting',
  poison:    'poison',
  sol:       'ground',
  vol:       'flying',
  psy:       'psychic',
  insecte:   'bug',
  roche:     'rock',
  spectre:   'ghost',
  dragon:    'dragon',
  ténèbres:  'dark',
  tenebres:  'dark',
  acier:     'steel',
  fée:       'fairy',
  fee:       'fairy',
}

/** All type internal keys (for filters) */
export const ALL_TYPE_KEYS = [
  'normal', 'fire', 'water', 'grass', 'electric', 'ice',
  'fighting', 'poison', 'ground', 'flying', 'psychic', 'bug',
  'rock', 'ghost', 'dragon', 'dark', 'steel', 'fairy',
] as const

/** Map internal key → French display label */
export const TYPE_FR: Record<string, string> = {
  normal:   'Normal',
  fire:     'Feu',
  water:    'Eau',
  grass:    'Plante',
  electric: 'Électrik',
  ice:      'Glace',
  fighting: 'Combat',
  poison:   'Poison',
  ground:   'Sol',
  flying:   'Vol',
  psychic:  'Psy',
  bug:      'Insecte',
  rock:     'Roche',
  ghost:    'Spectre',
  dragon:   'Dragon',
  dark:     'Ténèbres',
  steel:    'Acier',
  fairy:    'Fée',
}

/** Tailwind classes per type key */
export const TYPE_STYLES: Record<string, string> = {
  normal:   'bg-type-normal text-white',
  fire:     'bg-type-fire text-white',
  water:    'bg-type-water text-white',
  grass:    'bg-type-grass text-white',
  electric: 'bg-type-electric text-gray-800',
  ice:      'bg-type-ice text-gray-800',
  fighting: 'bg-type-fighting text-white',
  poison:   'bg-type-poison text-white',
  ground:   'bg-type-ground text-gray-800',
  flying:   'bg-type-flying text-white',
  psychic:  'bg-type-psychic text-white',
  bug:      'bg-type-bug text-white',
  rock:     'bg-type-rock text-white',
  ghost:    'bg-type-ghost text-white',
  dragon:   'bg-type-dragon text-white',
  dark:     'bg-type-dark text-white',
  steel:    'bg-type-steel text-gray-800',
  fairy:    'bg-type-fairy text-white',
}

/** Solid background color for PokemonCard (no transparency) */
export const TYPE_BG: Record<string, string> = {
  normal:   'bg-[#EAEACE]',
  fire:     'bg-[#FDE4C8]',
  water:    'bg-[#D4E4F9]',
  grass:    'bg-[#DDF0CE]',
  electric: 'bg-[#FDF3C8]',
  ice:      'bg-[#D8F3F3]',
  fighting: 'bg-[#F0CECE]',
  poison:   'bg-[#E8D0E8]',
  ground:   'bg-[#F3E8CE]',
  flying:   'bg-[#E4DCF9]',
  psychic:  'bg-[#FDDCE8]',
  bug:      'bg-[#E5ECCE]',
  rock:     'bg-[#ECE4C8]',
  ghost:    'bg-[#DFDBEA]',
  dragon:   'bg-[#D8CCFD]',
  dark:     'bg-[#DED8D0]',
  steel:    'bg-[#E4E4ED]',
  fairy:    'bg-[#FAE4EB]',
}

/** Convert a French type name from the API to the internal key */
export function toTypeKey(frenchName: string): string {
  return TYPE_KEY_FROM_FR[frenchName.toLowerCase()] ?? frenchName.toLowerCase()
}
