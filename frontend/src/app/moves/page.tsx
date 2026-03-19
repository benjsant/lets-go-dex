'use client'

import { useEffect, useState, useCallback, useRef } from 'react'
import { getMoveList, searchMoves } from '@/lib/api'
import type { MoveSummary } from '@/lib/api'
import { TypeBadge } from '@/components/TypeBadge'
import { toTypeKey, ALL_TYPE_KEYS, TYPE_FR } from '@/lib/types'
import { Loader2, AlertTriangle, SearchX, Swords, ArrowUpDown } from 'lucide-react'

const CATEGORIES = ['Physique', 'Spéciale', 'Statut'] as const

type SortField = 'name' | 'power' | 'accuracy' | 'type'
type SortDir = 'asc' | 'desc'

function categoryIcon(cat: string) {
  const c = cat.toLowerCase()
  if (c === 'physique' || c === 'physical') return '💥'
  if (c === 'spéciale' || c === 'special' || c === 'speciale') return '🌀'
  return '⚡'
}

export default function MovesPage() {
  const [allMoves, setAllMoves] = useState<MoveSummary[]>([])
  const [displayed, setDisplayed] = useState<MoveSummary[]>([])
  const [search, setSearch] = useState('')
  const [activeType, setActiveType] = useState<string | null>(null)
  const [activeCategory, setActiveCategory] = useState<string | null>(null)
  const [sortField, setSortField] = useState<SortField>('name')
  const [sortDir, setSortDir] = useState<SortDir>('asc')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const searchTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    getMoveList()
      .then((data) => {
        const sorted = [...data].sort((a, b) => a.name.localeCompare(b.name, 'fr'))
        setAllMoves(sorted)
        setDisplayed(sorted)
      })
      .catch(() => setError("Impossible de charger les capacités."))
      .finally(() => setLoading(false))
  }, [])

  const sortMoves = useCallback((moves: MoveSummary[], field: SortField, dir: SortDir) => {
    return [...moves].sort((a, b) => {
      let cmp = 0
      switch (field) {
        case 'name':
          cmp = a.name.localeCompare(b.name, 'fr')
          break
        case 'power':
          cmp = (a.power ?? 0) - (b.power ?? 0)
          break
        case 'accuracy':
          cmp = (a.accuracy ?? 0) - (b.accuracy ?? 0)
          break
        case 'type':
          cmp = a.type.localeCompare(b.type, 'fr')
          break
      }
      return dir === 'asc' ? cmp : -cmp
    })
  }, [])

  const applyFilters = useCallback(
    (query: string, typeKey: string | null, category: string | null, base: MoveSummary[], field: SortField, dir: SortDir) => {
      let result = base
      if (typeKey) {
        result = result.filter((m) => toTypeKey(m.type) === typeKey)
      }
      if (category) {
        result = result.filter((m) => m.category === category)
      }
      if (query.trim()) {
        const q = query.toLowerCase()
        result = result.filter((m) => m.name.toLowerCase().includes(q))
      }
      setDisplayed(sortMoves(result, field, dir))
    },
    [sortMoves]
  )

  const handleSearch = (value: string) => {
    setSearch(value)
    if (searchTimerRef.current) clearTimeout(searchTimerRef.current)
    applyFilters(value, activeType, activeCategory, allMoves, sortField, sortDir)

    if (!activeType && !activeCategory && value.trim().length >= 2) {
      searchTimerRef.current = setTimeout(async () => {
        try {
          const results = await searchMoves(value)
          setDisplayed(sortMoves(results, sortField, sortDir))
        } catch {
          // Keep local filter results
        }
      }, 300)
    }
  }

  const handleTypeFilter = (typeKey: string | null) => {
    setActiveType(typeKey)
    applyFilters(search, typeKey, activeCategory, allMoves, sortField, sortDir)
  }

  const handleCategoryFilter = (cat: string | null) => {
    setActiveCategory(cat)
    applyFilters(search, activeType, cat, allMoves, sortField, sortDir)
  }

  const handleSort = (field: SortField) => {
    const newDir = sortField === field && sortDir === 'asc' ? 'desc' : 'asc'
    setSortField(field)
    setSortDir(newDir)
    applyFilters(search, activeType, activeCategory, allMoves, field, newDir)
  }

  const SortHeader = ({ field, label }: { field: SortField; label: string }) => (
    <th
      className="px-3 py-2 text-left text-xs font-semibold text-gray-500 uppercase cursor-pointer hover:text-dex-red select-none"
      onClick={() => handleSort(field)}
    >
      <span className="flex items-center gap-1">
        {label}
        {sortField === field && (
          <ArrowUpDown className="w-3 h-3 text-dex-red" />
        )}
      </span>
    </th>
  )

  return (
    <div className="min-h-screen bg-eevee-light">
      <div className="container mx-auto px-3 sm:px-4 py-6 sm:py-8">
        <div className="mb-6 sm:mb-8">
          <h1 className="text-3xl sm:text-4xl font-extrabold text-pika-brown mb-1 font-display">Capacités</h1>
          <p className="text-eevee-brown text-xs sm:text-sm">
            Toutes les capacités disponibles dans Pokémon Let&apos;s Go
          </p>
        </div>

        {/* Search */}
        <div className="relative mb-4 max-w-md">
          <input
            type="text"
            placeholder="Rechercher une capacité..."
            value={search}
            onChange={(e) => handleSearch(e.target.value)}
            className="w-full pl-4 pr-4 py-2.5 rounded-xl border-2 border-eevee-cream focus:border-pika-yellow outline-none text-sm bg-white shadow-sm"
          />
        </div>

        {/* Type filters */}
        <div className="flex flex-wrap gap-1.5 mb-3">
          <button
            onClick={() => handleTypeFilter(null)}
            className={`px-3 py-1 rounded-full text-xs font-semibold border transition-colors shrink-0 ${
              activeType === null
                ? 'bg-pika-yellow text-pika-brown border-pika-yellow shadow-sm'
                : 'bg-white text-gray-600 border-gray-200 hover:border-pika-yellow'
            }`}
          >
            Tous types
          </button>
          {ALL_TYPE_KEYS.map((typeKey) => (
            <button
              key={typeKey}
              onClick={() => handleTypeFilter(activeType === typeKey ? null : typeKey)}
              className={`transition-opacity ${activeType === typeKey ? 'opacity-100 ring-2 ring-pika-brown rounded-full' : 'opacity-80 hover:opacity-100'}`}
            >
              <TypeBadge type={TYPE_FR[typeKey] ?? typeKey} size="sm" />
            </button>
          ))}
        </div>

        {/* Category filters */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => handleCategoryFilter(null)}
            className={`px-3 py-1 rounded-full text-xs font-semibold border transition-colors ${
              activeCategory === null
                ? 'bg-pika-yellow text-pika-brown border-pika-yellow shadow-sm'
                : 'bg-white text-gray-600 border-gray-200 hover:border-pika-yellow'
            }`}
          >
            Toutes catégories
          </button>
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              onClick={() => handleCategoryFilter(activeCategory === cat ? null : cat)}
              className={`px-3 py-1 rounded-full text-xs font-semibold border transition-colors ${
                activeCategory === cat
                  ? 'bg-pika-yellow text-pika-brown border-pika-yellow'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-pika-yellow'
              }`}
            >
              {categoryIcon(cat)} {cat}
            </button>
          ))}
        </div>

        {/* Count */}
        {!loading && !error && (
          <p className="text-xs text-gray-400 mb-4">
            {displayed.length} capacité{displayed.length > 1 ? 's' : ''}{displayed.length !== allMoves.length ? ` sur ${allMoves.length}` : ''}
          </p>
        )}

        {/* States */}
        {loading && (
          <div className="flex items-center justify-center py-24 gap-3 text-gray-400">
            <Loader2 className="w-6 h-6 animate-spin" />
            <span>Chargement des capacités...</span>
          </div>
        )}

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-6 text-center">
            <AlertTriangle className="w-8 h-8 mx-auto mb-2" />
            <p className="font-semibold mb-1">Erreur de connexion</p>
            <p className="text-sm">{error}</p>
          </div>
        )}

        {!loading && !error && displayed.length === 0 && (
          <div className="text-center py-16 text-gray-400">
            <SearchX className="w-10 h-10 mx-auto mb-3" />
            <p>Aucune capacité trouvée pour &ldquo;{search}&rdquo;</p>
          </div>
        )}

        {/* Table */}
        {!loading && !error && displayed.length > 0 && (
          <div className="bg-white rounded-2xl shadow-card overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="border-b border-gray-100">
                <tr>
                  <SortHeader field="name" label="Nom" />
                  <SortHeader field="type" label="Type" />
                  <th className="px-3 py-2 text-left text-xs font-semibold text-gray-500 uppercase">Cat.</th>
                  <SortHeader field="power" label="Puiss." />
                  <SortHeader field="accuracy" label="Préc." />
                  <th className="px-3 py-2 text-left text-xs font-semibold text-gray-500 uppercase">Prio.</th>
                </tr>
              </thead>
              <tbody>
                {displayed.map((move) => (
                  <tr key={move.id} className="border-b border-gray-50 hover:bg-eevee-cream/20 transition-colors">
                    <td className="px-3 py-2 font-medium text-gray-800">{move.name}</td>
                    <td className="px-3 py-2">
                      <TypeBadge type={move.type} size="sm" />
                    </td>
                    <td className="px-3 py-2 text-gray-500">
                      <span title={move.category}>{categoryIcon(move.category)}</span>
                    </td>
                    <td className="px-3 py-2 text-gray-700 font-mono">
                      {move.power ?? <span className="text-gray-300">—</span>}
                    </td>
                    <td className="px-3 py-2 text-gray-700 font-mono">
                      {move.accuracy ? `${move.accuracy}%` : <span className="text-gray-300">—</span>}
                    </td>
                    <td className="px-3 py-2 text-gray-500 font-mono text-center">
                      {move.priority !== 0 ? (
                        <span className={move.priority > 0 ? 'text-green-600 font-bold' : 'text-red-500 font-bold'}>
                          {move.priority > 0 ? `+${move.priority}` : move.priority}
                        </span>
                      ) : '0'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
