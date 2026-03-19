'use client'

import { useState } from 'react'
import { Swords, Sparkles, Minus, RefreshCw } from 'lucide-react'
import { TypeBadge } from './TypeBadge'

interface Move {
  move_name: string
  move_type: string
  power?: number | null
  accuracy?: number | null
  category: string
  learn_method: string
  learn_level?: number | null
}

interface MoveTableProps {
  moves: Move[]
}

function CategoryIcon({ category }: { category: string }) {
  const key = category.toLowerCase()
  if (key === 'physique' || key === 'physical')
    return <Swords className="w-4 h-4 text-orange-500 mx-auto" />
  if (key === 'spéciale' || key === 'special')
    return <Sparkles className="w-4 h-4 text-blue-500 mx-auto" />
  if (key === 'statut' || key === 'status' || key === 'autre')
    return <RefreshCw className="w-4 h-4 text-gray-400 mx-auto" />
  return <Minus className="w-4 h-4 text-gray-300 mx-auto" />
}

const LEARN_METHOD_FR: Record<string, string> = {
  level_up:         'Niveau',
  ct:               'CT',
  move_tutor:       'Donneur',
  before_evolution: 'Pré-évolution',
  evolution:        'Évolution',
  starter_exclusive:'Partenaire',
  mega_exclusive:   'Méga',
}

export function MoveTable({ moves }: MoveTableProps) {
  const methods = Array.from(new Set(moves.map((m) => m.learn_method))).sort()
  const [activeTab, setActiveTab] = useState(methods[0] ?? '')

  if (moves.length === 0) {
    return (
      <div className="text-center py-8 text-gray-400 text-sm">
        Les capacités seront disponibles après l&apos;import des données.
      </div>
    )
  }

  const filtered = moves.filter((m) => m.learn_method === activeTab)
  const sorted =
    activeTab === 'level_up'
      ? [...filtered].sort((a, b) => (a.learn_level ?? 0) - (b.learn_level ?? 0))
      : filtered

  return (
    <div>
      {/* Tabs */}
      <div className="flex gap-2 mb-4 flex-wrap">
        {methods.map((method) => (
          <button
            key={method}
            onClick={() => setActiveTab(method)}
            className={`px-4 py-1.5 rounded-full text-sm font-semibold transition-colors ${
              activeTab === method
                ? 'bg-dex-red text-white'
                : 'bg-eevee-cream text-pika-brown hover:bg-pika-yellow/40'
            }`}
          >
            {LEARN_METHOD_FR[method] ?? method}
          </button>
        ))}
      </div>

      {/* Table */}
      <div className="overflow-x-auto rounded-xl border border-eevee-cream">
        <table className="w-full text-sm">
          <thead>
            <tr className="bg-eevee-cream text-pika-brown">
              {activeTab === 'level_up' && (
                <th className="px-3 py-2 text-left font-semibold w-12">Niv.</th>
              )}
              <th className="px-3 py-2 text-left font-semibold">Capacité</th>
              <th className="px-3 py-2 text-left font-semibold">Type</th>
              <th className="px-3 py-2 text-center font-semibold w-12">Cat.</th>
              <th className="px-3 py-2 text-center font-semibold w-14">Puiss.</th>
              <th className="px-3 py-2 text-center font-semibold w-14">Préc.</th>
            </tr>
          </thead>
          <tbody>
            {sorted.map((move, i) => (
              <tr
                key={`${move.move_name}-${i}`}
                className={`border-t border-eevee-cream/50 hover:bg-pika-yellow/10 transition-colors ${
                  i % 2 === 0 ? 'bg-white' : 'bg-eevee-cream/20'
                }`}
              >
                {activeTab === 'level_up' && (
                  <td className="px-3 py-2 text-gray-500 font-mono text-xs">
                    {move.learn_level != null && move.learn_level > 0 ? move.learn_level : '—'}
                  </td>
                )}
                <td className="px-3 py-2 font-medium text-gray-800 capitalize">
                  {move.move_name}
                </td>
                <td className="px-3 py-2">
                  <TypeBadge type={move.move_type} size="sm" />
                </td>
                <td className="px-3 py-2">
                  <CategoryIcon category={move.category} />
                </td>
                <td className="px-3 py-2 text-center font-mono text-gray-700">
                  {move.power ?? '—'}
                </td>
                <td className="px-3 py-2 text-center font-mono text-gray-700">
                  {move.accuracy != null ? `${move.accuracy}%` : '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
