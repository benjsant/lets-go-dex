'use client'

import Link from 'next/link'
import Image from 'next/image'
import { TypeBadge } from './TypeBadge'
import { toTypeKey, TYPE_BG } from '@/lib/types'
import type { PokemonSummary } from '@/lib/api'

interface PokemonCardProps {
  pokemon: PokemonSummary
}

export function PokemonCard({ pokemon }: PokemonCardProps) {
  const primaryKey = toTypeKey(pokemon.types[0] ?? 'Normal')
  const bgColor = TYPE_BG[primaryKey] ?? 'bg-eevee-cream'
  const spriteUrl = pokemon.sprite_url
    ?? `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.pokedex_number}.png`

  return (
    <Link href={`/pokemon/${pokemon.id}`}>
      <div className={`
        group relative ${bgColor}
        rounded-2xl border-2 border-pika-yellow hover:border-pika-yellow
        shadow-card hover:shadow-card-hover transition-all duration-200 cursor-pointer
        overflow-hidden p-3 sm:p-4 flex flex-col items-center gap-1.5
        hover:-translate-y-1
      `}>
        <span className="self-start text-[10px] sm:text-xs font-mono text-pika-brown font-semibold">
          #{String(pokemon.pokedex_number).padStart(3, '0')}
        </span>

        <div className="relative w-20 h-20 sm:w-24 sm:h-24 group-hover:scale-110 transition-transform duration-200">
          <Image
            src={spriteUrl}
            alt={pokemon.name}
            fill
            sizes="(max-width: 640px) 80px, 96px"
            className="object-contain drop-shadow-md"
            unoptimized
          />
        </div>

        <h3 className="font-bold text-pika-brown text-xs sm:text-sm text-center capitalize leading-tight">
          {pokemon.name}
        </h3>

        <div className="flex gap-1 flex-wrap justify-center">
          {pokemon.types.map((type) => (
            <TypeBadge key={type} type={type} size="sm" />
          ))}
        </div>
      </div>
    </Link>
  )
}
