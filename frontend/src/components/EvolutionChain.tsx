'use client'

import Image from 'next/image'
import Link from 'next/link'
import {
  ArrowRight,
  ArrowLeft,
  Flame,
  Droplets,
  Zap,
  Leaf,
  Moon,
  Sun,
  Sparkles,
  CloudMoon,
  Sunrise,
  Snowflake,
  Repeat2,
  Heart,
  Gem,
  HelpCircle,
  Shield,
  Cpu,
  Disc,
  Swords,
  AlertTriangle,
} from 'lucide-react'

interface Evolution {
  trigger: string
  min_level?: number | null
  item_name?: string | null
  item_name_fr?: string | null
  to_pokemon_id: number
  to_pokedex_number: number
  to_name: string
  to_sprite_url?: string | null
  is_alternate_form?: boolean
}

interface PreEvolution {
  trigger: string
  min_level?: number | null
  item_name?: string | null
  item_name_fr?: string | null
  from_pokemon_id: number
  from_pokedex_number: number
  from_name: string
  from_sprite_url?: string | null
  is_alternate_form?: boolean
}

interface Props {
  currentName: string
  currentPokedexNumber: number
  currentSpriteUrl?: string | null
  preEvolutions: PreEvolution[]
  evolutions: Evolution[]
}

// Lucide icon + color per PokeAPI item slug
const STONE_CONFIG: Record<string, { icon: React.ElementType; color: string }> = {
  'fire-stone':    { icon: Flame,     color: 'text-orange-500' },
  'water-stone':   { icon: Droplets,  color: 'text-blue-500' },
  'thunder-stone': { icon: Zap,       color: 'text-yellow-500' },
  'leaf-stone':    { icon: Leaf,      color: 'text-green-500' },
  'moon-stone':    { icon: Moon,      color: 'text-indigo-400' },
  'sun-stone':     { icon: Sun,       color: 'text-amber-500' },
  'shiny-stone':   { icon: Sparkles,  color: 'text-sky-400' },
  'dusk-stone':    { icon: CloudMoon, color: 'text-violet-600' },
  'dawn-stone':    { icon: Sunrise,   color: 'text-pink-400' },
  'ice-stone':     { icon: Snowflake, color: 'text-cyan-400' },
  'kings-rock':    { icon: Shield,    color: 'text-yellow-600' },
  'metal-coat':    { icon: Cpu,       color: 'text-slate-500' },
  'dragon-scale':  { icon: Swords,    color: 'text-emerald-600' },
  'upgrade':       { icon: Cpu,       color: 'text-teal-500' },
  'dubious-disc':  { icon: Disc,      color: 'text-gray-500' },
}

function StoneIcon({ itemSlug }: { itemSlug: string }) {
  const config = STONE_CONFIG[itemSlug]
  if (!config) return <Gem className="w-3.5 h-3.5 text-purple-500" />
  const Icon = config.icon
  return <Icon className={`w-3.5 h-3.5 ${config.color}`} />
}

function TriggerLabel({ trigger, minLevel, itemName, itemNameFr }: {
  trigger: string
  minLevel?: number | null
  itemName?: string | null
  itemNameFr?: string | null
}) {
  if (trigger === 'level_up' && minLevel) {
    return (
      <span className="flex items-center gap-1 text-xs font-semibold bg-pika-yellow text-pika-brown rounded-full px-2 py-0.5 whitespace-nowrap">
        <Swords className="w-3 h-3" />
        Niv. {minLevel}
      </span>
    )
  }
  if (trigger === 'use_item') {
    const label = itemNameFr ?? itemName ?? 'Objet'
    return (
      <span className="flex items-center gap-1 text-xs font-semibold bg-eevee-cream text-eevee-brown rounded-full px-2 py-0.5 whitespace-nowrap">
        {itemName ? <StoneIcon itemSlug={itemName} /> : <Gem className="w-3.5 h-3.5" />}
        {label}
      </span>
    )
  }
  if (trigger === 'trade') {
    return (
      <span className="flex items-center gap-1 text-xs font-semibold bg-eevee-cream text-eevee-brown rounded-full px-2 py-0.5 whitespace-nowrap">
        <Repeat2 className="w-3.5 h-3.5" />
        Échange
      </span>
    )
  }
  if (trigger === 'friendship') {
    return (
      <span
        className="flex items-center gap-1 text-xs font-semibold bg-eevee-cream text-eevee-brown rounded-full px-2 py-0.5 whitespace-nowrap"
        title="Peut différer dans Pokémon Let's Go"
      >
        <Heart className="w-3.5 h-3.5" />
        Amitié*
      </span>
    )
  }
  return (
    <span className="flex items-center gap-1 text-xs font-semibold bg-gray-200 text-gray-600 rounded-full px-2 py-0.5 whitespace-nowrap">
      <HelpCircle className="w-3.5 h-3.5" />
      Évolution
    </span>
  )
}

function PokemonNode({
  name,
  pokemonId,
  pokedexNumber,
  spriteUrl,
  isCurrent,
}: {
  name: string
  pokemonId?: number
  pokedexNumber: number
  spriteUrl?: string | null
  isCurrent?: boolean
}) {
  const fallbackSprite = `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokedexNumber}.png`
  const content = (
    <div
      className={`flex flex-col items-center gap-1 p-3 rounded-xl transition-all ${
        isCurrent
          ? 'bg-pika-yellow ring-2 ring-pika-brown'
          : 'bg-eevee-cream hover:bg-pika-light cursor-pointer'
      }`}
    >
      <div className="relative w-16 h-16 sm:w-20 sm:h-20">
        <Image
          src={spriteUrl ?? fallbackSprite}
          alt={name}
          fill
          sizes="(max-width: 640px) 64px, 80px"
          className="object-contain"
          unoptimized
        />
      </div>
      <span className="text-xs text-gray-400">#{String(pokedexNumber).padStart(3, '0')}</span>
      <span className="text-sm font-semibold text-gray-800 text-center leading-tight">{name}</span>
    </div>
  )

  if (isCurrent) return content
  return <Link href={`/pokemon/${pokemonId ?? pokedexNumber}`}>{content}</Link>
}

export default function EvolutionChain({
  currentName,
  currentPokedexNumber,
  currentSpriteUrl,
  preEvolutions,
  evolutions,
}: Props) {
  if (evolutions.length === 0 && preEvolutions.length === 0) return null

  const hasFriendshipEvo = evolutions.some((e) => e.trigger === 'friendship')
    || preEvolutions.some((e) => e.trigger === 'friendship')
  const hasAlternateForm = evolutions.some((e) => e.is_alternate_form)
    || preEvolutions.some((e) => e.is_alternate_form)

  return (
    <div className="bg-white rounded-2xl p-5 shadow-card border-2 border-pika-yellow">
      <h2 className="text-lg font-bold text-gray-800 mb-4">Évolutions</h2>
      <div className="flex flex-wrap items-center gap-3">
        {/* Pre-evolutions */}
        {preEvolutions.map((pre, i) => (
          <div key={`pre-${i}`} className="flex items-center gap-3">
            <PokemonNode
              name={pre.from_name}
              pokemonId={pre.from_pokemon_id}
              pokedexNumber={pre.from_pokedex_number}
              spriteUrl={pre.from_sprite_url}
            />
            <div className="flex flex-col items-center gap-1">
              <ArrowRight className="w-5 h-5 text-gray-300" />
              <TriggerLabel
                trigger={pre.trigger}
                minLevel={pre.min_level}
                itemName={pre.item_name}
                itemNameFr={pre.item_name_fr}
              />
            </div>
          </div>
        ))}

        {/* Current Pokemon */}
        <PokemonNode
          name={currentName}
          pokedexNumber={currentPokedexNumber}
          spriteUrl={currentSpriteUrl}
          isCurrent
        />

        {/* Forward evolutions */}
        {evolutions.map((evo, i) => (
          <div key={`fwd-${i}`} className="flex items-center gap-3">
            <div className="flex flex-col items-center gap-1">
              <ArrowRight className="w-5 h-5 text-gray-300" />
              <TriggerLabel
                trigger={evo.trigger}
                minLevel={evo.min_level}
                itemName={evo.item_name}
                itemNameFr={evo.item_name_fr}
              />
            </div>
            <PokemonNode
              name={evo.to_name}
              pokemonId={evo.to_pokemon_id}
              pokedexNumber={evo.to_pokedex_number}
              spriteUrl={evo.to_sprite_url}
            />
          </div>
        ))}
      </div>

      {/* Warnings */}
      {hasAlternateForm && (
        <p className="flex items-center gap-1.5 text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2 mt-3">
          <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
          Forme alternative — la chaîne d&apos;évolution affichée provient de la forme classique. La méthode d&apos;obtention peut différer.
        </p>
      )}
      {hasFriendshipEvo && (
        <p className="text-xs text-gray-400 mt-3 italic">
          * La condition d&apos;amitié peut différer dans Pokémon Let&apos;s Go.
        </p>
      )}
    </div>
  )
}
