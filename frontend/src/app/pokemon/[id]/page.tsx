'use client'

import { useEffect, useState, useRef } from 'react'
import { useParams } from 'next/navigation'
import Link from 'next/link'
import Image from 'next/image'
import { getPokemon, getPokemonAudioUrl } from '@/lib/api'
import type { PokemonDetail } from '@/lib/api'
import { ChevronLeft, Volume2, Square, Loader2 } from 'lucide-react'
import { TypeBadge } from '@/components/TypeBadge'
import { StatBar } from '@/components/StatBar'
import { MoveTable } from '@/components/MoveTable'
import EvolutionChain from '@/components/EvolutionChain'

const STAT_KEYS = ['hp', 'attack', 'defense', 'sp_attack', 'sp_defense', 'speed'] as const

export default function PokemonDetailPage() {
  const { id } = useParams<{ id: string }>()
  const [pokemon, setPokemon] = useState<PokemonDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [audioPlaying, setAudioPlaying] = useState(false)
  const [audioLoading, setAudioLoading] = useState(false)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  useEffect(() => {
    getPokemon(Number(id))
      .then(setPokemon)
      .catch(() => setError('Pokémon introuvable.'))
      .finally(() => setLoading(false))
  }, [id])

  useEffect(() => {
    return () => {
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current.src = ''
        audioRef.current = null
      }
    }
  }, [])

  const handleAudio = async () => {
    if (!pokemon) return
    if (audioRef.current && audioPlaying) {
      audioRef.current.pause()
      setAudioPlaying(false)
      return
    }
    if (audioRef.current) {
      audioRef.current.pause()
      audioRef.current.src = ''
    }
    setAudioLoading(true)
    const audio = new Audio(getPokemonAudioUrl(pokemon.id))
    audioRef.current = audio
    audio.onended = () => setAudioPlaying(false)
    audio.onerror = () => { setAudioPlaying(false); setAudioLoading(false) }
    audio.oncanplay = () => setAudioLoading(false)
    try {
      await audio.play()
      setAudioPlaying(true)
    } catch {
      setAudioPlaying(false)
      setAudioLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-pika-light flex items-center justify-center">
        <div className="w-12 h-12 rounded-full bg-gradient-to-b from-dex-red to-white border-2 border-pika-brown animate-pokeball" />
      </div>
    )
  }

  if (error || !pokemon) {
    return (
      <div className="min-h-screen bg-pika-light flex flex-col items-center justify-center gap-4 px-4">
        <div className="text-4xl text-eevee-brown">?</div>
        <p className="text-red-600 font-semibold">{error ?? 'Pokémon introuvable'}</p>
        <Link href="/pokemon" className="flex items-center gap-1 text-pika-brown underline text-sm">
          <ChevronLeft className="w-4 h-4" /> Retour au Pokédex
        </Link>
      </div>
    )
  }

  const spriteUrl = pokemon.sprite_url
    ?? `https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/${pokemon.pokedex_number}.png`
  const totalStats = STAT_KEYS.reduce((sum, k) => sum + (pokemon.stats[k] ?? 0), 0)

  return (
    <div className="min-h-screen bg-eevee-light">
      <div className="container mx-auto px-3 sm:px-4 py-4 sm:py-6 max-w-4xl">

        {/* Breadcrumb */}
        <Link href="/pokemon" className="text-sm text-eevee-brown/60 hover:text-pika-brown flex items-center gap-1 mb-4 sm:mb-6 w-fit transition-colors">
          <ChevronLeft className="w-4 h-4" /> Pokédex
        </Link>

        {/* Hero card */}
        <div className="bg-white rounded-2xl sm:rounded-3xl shadow-card overflow-hidden mb-4 sm:mb-6 animate-fade-in">
          <div className="bg-gradient-to-r from-pika-yellow via-pika-yellow/90 to-eevee-cream px-4 sm:px-6 py-3 sm:py-4 flex items-center justify-between">
            <div>
              <p className="text-pika-brown text-xs sm:text-sm font-mono">
                #{String(pokemon.pokedex_number).padStart(3, '0')}
              </p>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-pika-brown capitalize font-display">{pokemon.name}</h1>
              <p className="text-eevee-brown text-xs sm:text-sm mt-0.5 capitalize">{pokemon.form}</p>
            </div>
            <div className="flex flex-col gap-1 items-end">
              {pokemon.types.map((type) => (
                <TypeBadge key={type} type={type} />
              ))}
            </div>
          </div>

          <div className="p-4 sm:p-6 flex flex-col md:flex-row gap-4 sm:gap-6 items-center md:items-start">
            {/* Sprite — HD artwork */}
            <div className="shrink-0 w-36 h-36 sm:w-44 sm:h-44 relative">
              <Image
                src={spriteUrl}
                alt={pokemon.name}
                fill
                sizes="(max-width: 640px) 144px, 176px"
                className="object-contain drop-shadow-lg"
                unoptimized
              />
            </div>

            {/* Info */}
            <div className="flex-1 w-full">
              {/* Physical */}
              <div className="flex gap-3 sm:gap-4 mb-4">
                <div className="bg-pika-yellow rounded-xl px-3 sm:px-4 py-2 text-center flex-1 sm:flex-none">
                  <p className="text-[10px] sm:text-xs text-pika-brown">Taille</p>
                  <p className="font-bold text-pika-brown text-sm sm:text-base">{pokemon.height_m} m</p>
                </div>
                <div className="bg-eevee-cream rounded-xl px-3 sm:px-4 py-2 text-center flex-1 sm:flex-none">
                  <p className="text-[10px] sm:text-xs text-eevee-brown">Poids</p>
                  <p className="font-bold text-eevee-brown text-sm sm:text-base">{pokemon.weight_kg} kg</p>
                </div>
              </div>

              {/* Description */}
              {pokemon.description && (
                <div className="bg-pika-light rounded-xl p-3 sm:p-4 mb-4 border border-pika-yellow">
                  <p className="text-xs sm:text-sm text-pika-brown leading-relaxed italic">
                    &ldquo;{pokemon.description}&rdquo;
                  </p>
                </div>
              )}

              {/* Audio */}
              {pokemon.audio_url && (
                <button
                  onClick={handleAudio}
                  disabled={audioLoading}
                  className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold transition-all select-none ${
                    audioPlaying
                      ? 'bg-eevee-cream text-eevee-brown'
                      : 'bg-pika-yellow text-pika-brown hover:bg-pika-yellow/80'
                  } disabled:opacity-50`}
                >
                  {audioLoading
                    ? <Loader2 className="w-4 h-4 animate-spin" />
                    : audioPlaying
                      ? <><Square className="w-4 h-4" /> Stop</>
                      : <><Volume2 className="w-4 h-4" /> Écouter</>
                  }
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Stats */}
        <div className="bg-white rounded-2xl sm:rounded-3xl shadow-card p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base sm:text-lg font-extrabold text-pika-brown">Statistiques de base</h2>
            <span className="text-xs sm:text-sm text-eevee-brown font-mono">Total: <strong className="text-pika-brown">{totalStats}</strong></span>
          </div>
          <div className="flex flex-col gap-2.5 sm:gap-3">
            {STAT_KEYS.map((key) => (
              <StatBar key={key} stat={key} value={pokemon.stats[key] ?? 0} />
            ))}
          </div>
        </div>

        {/* Type matchups */}
        {(pokemon.weaknesses.length > 0 || pokemon.resistances.length > 0 || pokemon.immunities.length > 0) && (
          <div className="bg-white rounded-2xl sm:rounded-3xl shadow-card p-4 sm:p-6 mb-4 sm:mb-6">
            <h2 className="text-base sm:text-lg font-extrabold text-pika-brown mb-4">Matchups de type</h2>

            {pokemon.weaknesses.length > 0 && (
              <div className="mb-4">
                <h3 className="text-sm font-bold text-eevee-brown mb-2">Faiblesses</h3>
                <div className="flex flex-wrap gap-2">
                  {pokemon.weaknesses.map((w) => (
                    <div key={w.type_name} className="flex items-center gap-1">
                      <TypeBadge type={w.type_name} />
                      <span className="text-xs font-bold text-red-600">×{w.multiplier}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {pokemon.resistances.length > 0 && (
              <div className="mb-4">
                <h3 className="text-sm font-bold text-eevee-brown mb-2">Résistances</h3>
                <div className="flex flex-wrap gap-2">
                  {pokemon.resistances.map((r) => (
                    <div key={r.type_name} className="flex items-center gap-1">
                      <TypeBadge type={r.type_name} />
                      <span className="text-xs font-bold text-green-600">×{r.multiplier}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {pokemon.immunities.length > 0 && (
              <div>
                <h3 className="text-sm font-bold text-eevee-brown mb-2">Immunités</h3>
                <div className="flex flex-wrap gap-2">
                  {pokemon.immunities.map((type) => (
                    <div key={type} className="flex items-center gap-1">
                      <TypeBadge type={type} />
                      <span className="text-xs font-bold text-pika-brown">×0</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Evolutions */}
        {(pokemon.evolutions.length > 0 || pokemon.pre_evolutions.length > 0) && (
          <div className="mb-4 sm:mb-6">
            <EvolutionChain
              currentName={pokemon.name}
              currentPokedexNumber={pokemon.pokedex_number}
              currentSpriteUrl={pokemon.sprite_url}
              preEvolutions={pokemon.pre_evolutions}
              evolutions={pokemon.evolutions}
            />
          </div>
        )}

        {/* Moves */}
        <div className="bg-white rounded-2xl sm:rounded-3xl shadow-card p-4 sm:p-6">
          <h2 className="text-base sm:text-lg font-extrabold text-pika-brown mb-4">
            Capacités
            {pokemon.moves.length > 0 && (
              <span className="ml-2 text-sm font-normal text-eevee-brown">({pokemon.moves.length})</span>
            )}
          </h2>
          <MoveTable moves={pokemon.moves} />
        </div>

      </div>
    </div>
  )
}
