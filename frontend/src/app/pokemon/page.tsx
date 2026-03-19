'use client'

import { useEffect, useState, useCallback, useRef, useMemo } from 'react'
import { getPokemonList, searchPokemon } from '@/lib/api'
import type { PokemonSummary } from '@/lib/api'
import { PokemonCard } from '@/components/PokemonCard'
import { TypeBadge } from '@/components/TypeBadge'
import { toTypeKey, ALL_TYPE_KEYS, TYPE_FR } from '@/lib/types'
import { Loader2, AlertTriangle, SearchX, Search, ChevronDown, ChevronRight } from 'lucide-react'

interface FormSection {
  key: string
  label: string
  match: (form?: string) => boolean
}

const FORM_SECTIONS: FormSection[] = [
  {
    key: 'base',
    label: 'Pokédex',
    match: (form) => form === 'base' || !form,
  },
  {
    key: 'alola',
    label: "Formes d'Alola",
    match: (form) => form === 'alola',
  },
  {
    key: 'mega',
    label: 'Méga-Évolutions',
    match: (form) => form === 'mega' || form === 'mega_x' || form === 'mega_y',
  },
  {
    key: 'starter',
    label: 'Partenaires',
    match: (form) => form === 'starter',
  },
]

export default function PokemonListPage() {
  const [allPokemon, setAllPokemon] = useState<PokemonSummary[]>([])
  const [displayed, setDisplayed] = useState<PokemonSummary[]>([])
  const [search, setSearch] = useState('')
  const [activeType, setActiveType] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [collapsedSections, setCollapsedSections] = useState<Set<string>>(() => new Set())
  const searchTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    getPokemonList()
      .then((data) => {
        const sorted = [...data].sort((a, b) => a.pokedex_number - b.pokedex_number)
        setAllPokemon(sorted)
        setDisplayed(sorted)
      })
      .catch(() => setError("Impossible de contacter l'API. Vérifie que le serveur tourne."))
      .finally(() => setLoading(false))
  }, [])

  const applyFilters = useCallback(
    (query: string, typeKey: string | null, base: PokemonSummary[]) => {
      let result = base
      if (typeKey) {
        result = result.filter((p) =>
          p.types.some((t) => toTypeKey(t) === typeKey)
        )
      }
      if (query.trim()) {
        const q = query.toLowerCase()
        result = result.filter((p) => p.name.toLowerCase().includes(q))
      }
      setDisplayed(result)
    },
    []
  )

  const handleSearch = (value: string) => {
    setSearch(value)
    if (searchTimerRef.current) {
      clearTimeout(searchTimerRef.current)
      searchTimerRef.current = null
    }
    applyFilters(value, activeType, allPokemon)
    if (!activeType && value.trim().length >= 2) {
      searchTimerRef.current = setTimeout(async () => {
        try {
          const results = await searchPokemon(value)
          const sorted = [...results].sort((a, b) => a.pokedex_number - b.pokedex_number)
          setDisplayed(sorted)
        } catch {
          // Keep local filter results
        }
      }, 300)
    }
  }

  const handleTypeFilter = (typeKey: string | null) => {
    setActiveType(typeKey)
    applyFilters(search, typeKey, allPokemon)
  }

  const toggleSection = (key: string) => {
    setCollapsedSections((prev) => {
      const next = new Set(prev)
      if (next.has(key)) {
        next.delete(key)
      } else {
        next.add(key)
      }
      return next
    })
  }

  const groupedSections = useMemo(() => {
    return FORM_SECTIONS.map((section) => {
      const pokemon = displayed.filter((p) => section.match(p.form_name))
      return { ...section, pokemon }
    }).filter((section) => section.pokemon.length > 0)
  }, [displayed])

  const totalDisplayed = displayed.length

  return (
    <div className="min-h-screen bg-eevee-light">
      <div className="container mx-auto px-3 sm:px-4 py-6 sm:py-8">

        {/* Header */}
        <div className="mb-6 sm:mb-8">
          <h1 className="text-3xl sm:text-4xl font-extrabold text-pika-brown mb-1 font-display">Pokédex</h1>
          <p className="text-eevee-brown text-xs sm:text-sm">
            Pokémon Let&apos;s Go Pikachu / Évoli — Gen 1 + Alola &amp; Mega
          </p>
        </div>

        {/* Search */}
        <div className="relative mb-4 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-eevee-brown" />
          <input
            type="text"
            placeholder="Rechercher un Pokémon..."
            value={search}
            onChange={(e) => handleSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-xl border-2 border-eevee-cream focus:border-pika-yellow outline-none text-sm bg-white shadow-sm transition-colors"
          />
        </div>

        {/* Type filters */}
        <div className="flex flex-wrap gap-1.5 mb-6 overflow-x-auto pb-1">
          <button
            onClick={() => handleTypeFilter(null)}
            className={`px-3 py-1 rounded-full text-xs font-semibold border transition-colors shrink-0 ${
              activeType === null
                ? 'bg-pika-yellow text-pika-brown border-pika-yellow shadow-sm'
                : 'bg-white text-gray-600 border-gray-200 hover:border-pika-yellow'
            }`}
          >
            Tous
          </button>
          {ALL_TYPE_KEYS.map((typeKey) => (
            <button
              key={typeKey}
              onClick={() => handleTypeFilter(activeType === typeKey ? null : typeKey)}
              className={`transition-all shrink-0 ${activeType === typeKey ? 'scale-110 ring-2 ring-pika-brown ring-offset-1 rounded-full' : 'opacity-80 hover:opacity-100'}`}
            >
              <TypeBadge type={TYPE_FR[typeKey] ?? typeKey} size="sm" />
            </button>
          ))}
        </div>

        {/* Count */}
        {!loading && !error && (
          <p className="text-xs text-eevee-brown mb-4">
            {totalDisplayed} Pokémon{totalDisplayed !== allPokemon.length ? ` sur ${allPokemon.length}` : ''}
          </p>
        )}

        {/* Loading */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-24 gap-3 text-eevee-brown">
            <div className="w-12 h-12 rounded-full bg-gradient-to-b from-dex-red to-white border-2 border-pika-brown animate-pokeball" />
            <span className="text-sm">Chargement du Pokédex...</span>
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-6 text-center max-w-md mx-auto">
            <AlertTriangle className="w-8 h-8 mx-auto mb-2" />
            <p className="font-semibold mb-1">Erreur de connexion</p>
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* Empty */}
        {!loading && !error && totalDisplayed === 0 && (
          <div className="text-center py-16 text-eevee-brown">
            <SearchX className="w-10 h-10 mx-auto mb-3" />
            <p>Aucun Pokémon trouvé pour &ldquo;{search}&rdquo;</p>
          </div>
        )}

        {/* Grouped sections */}
        {!loading && !error && groupedSections.map((section) => (
          <div key={section.key} className="mb-6">
            {/* Section header */}
            <button
              onClick={() => toggleSection(section.key)}
              className="w-full flex items-center gap-3 mb-3 group cursor-pointer"
            >
              <div className="flex items-center gap-2 bg-pika-brown px-4 py-2 rounded-lg">
                {collapsedSections.has(section.key) ? (
                  <ChevronRight className="w-4 h-4 text-pika-yellow" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-pika-yellow" />
                )}
                <h2 className="text-sm sm:text-base font-bold text-pika-yellow">
                  {section.label}
                </h2>
                <span className="text-xs font-semibold text-eevee-cream">
                  ({section.pokemon.length})
                </span>
              </div>
              <div className="flex-1 h-px bg-eevee-cream" />
            </button>

            {/* Section grid */}
            {!collapsedSections.has(section.key) && (
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-2.5 sm:gap-3">
                {section.pokemon.map((pokemon) => (
                  <PokemonCard key={pokemon.id} pokemon={pokemon} />
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
