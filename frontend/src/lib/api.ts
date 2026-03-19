/**
 * API client for Let's Go Dex backend.
 */

// Relative path — all requests go through the /api/[...path] Next.js proxy.
// FastAPI is never called directly by the browser.
const API_BASE_URL = '/api'

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    throw new Error(`API error: ${response.status} ${response.statusText}`)
  }

  return response.json()
}

// Pokemon
export const getPokemonList = () => fetchAPI<PokemonSummary[]>('/pokemon')
export const getPokemon = (id: number) => fetchAPI<PokemonDetail>(`/pokemon/${id}`)
export const searchPokemon = (q: string) => fetchAPI<PokemonSummary[]>(`/pokemon/search?q=${q}`)

// TTS
export const getPokemonAudioUrl = (id: number) => `${API_BASE_URL}/tts/pokemon/${id}/audio`

// Moves
export const getMoveList = () => fetchAPI<MoveSummary[]>('/moves')
export const searchMoves = (q: string) => fetchAPI<MoveSummary[]>(`/moves/search?q=${q}`)

// Types
export const getTypeList = () => fetchAPI<TypeInfo[]>('/types')
export const getTypeEffectiveness = () => fetchAPI<TypeEffectiveness[]>('/types/effectiveness')

// Chat
export const sendChatMessage = (message: string, conversationId?: string) =>
  fetchAPI<ChatResponse>('/chat', {
    method: 'POST',
    body: JSON.stringify({ message, conversation_id: conversationId }),
  })

// Types
export interface MoveSummary {
  id: number
  name: string
  power?: number | null
  accuracy?: number | null
  type: string
  category: string
  priority: number
}

export interface TypeInfo {
  id: number
  name: string
}

export interface TypeEffectiveness {
  attacking_type: string
  defending_type: string
  multiplier: number
}

export interface PokemonSummary {
  id: number
  name: string
  pokedex_number: number
  types: string[]
  sprite_url?: string
  form_name?: string
}

export interface TypeMatchup {
  type_name: string
  multiplier: number
}

export interface PokemonDetail extends PokemonSummary {
  form: string
  stats: {
    hp: number
    attack: number
    defense: number
    sp_attack: number
    sp_defense: number
    speed: number
  }
  height_m: number
  weight_kg: number
  description?: string
  audio_url?: string
  weaknesses: TypeMatchup[]
  resistances: TypeMatchup[]
  immunities: string[]
  moves: Array<{
    move_name: string
    move_type: string
    power?: number | null
    accuracy?: number | null
    category: string
    learn_method: string
    learn_level?: number | null
  }>
  pre_evolutions: Array<{
    trigger: string
    min_level?: number | null
    item_name?: string | null
    item_name_fr?: string | null
    from_pokemon_id: number
    from_pokedex_number: number
    from_name: string
    from_sprite_url?: string | null
    is_alternate_form?: boolean
  }>
  evolutions: Array<{
    trigger: string
    min_level?: number | null
    item_name?: string | null
    item_name_fr?: string | null
    to_pokemon_id: number
    to_pokedex_number: number
    to_name: string
    to_sprite_url?: string | null
    is_alternate_form?: boolean
  }>
}

export interface ChatResponse {
  answer: string
  sources: Array<{
    title: string
    source: string
    content_preview: string
  }>
  conversation_id: string
}
