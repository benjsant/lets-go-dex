'use client'

import { useEffect, useState } from 'react'
import { getTypeList, getTypeEffectiveness } from '@/lib/api'
import type { TypeInfo, TypeEffectiveness } from '@/lib/api'
import { toTypeKey, TYPE_FR, TYPE_STYLES } from '@/lib/types'
import { Loader2, AlertTriangle } from 'lucide-react'

/** Multiplier → cell style */
function cellStyle(multiplier: number): string {
  if (multiplier === 0) return 'bg-gray-800 text-gray-400 font-bold'
  if (multiplier === 0.5) return 'bg-red-700/80 text-white'
  if (multiplier === 2) return 'bg-green-600 text-white font-bold'
  return 'bg-gray-100 text-gray-400'
}

function cellLabel(multiplier: number): string {
  if (multiplier === 0) return '0'
  if (multiplier === 0.5) return '½'
  if (multiplier === 2) return '2'
  return ''
}

export default function TypesPage() {
  const [types, setTypes] = useState<TypeInfo[]>([])
  const [matrix, setMatrix] = useState<Record<string, Record<string, number>>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([getTypeList(), getTypeEffectiveness()])
      .then(([typeList, effectiveness]) => {
        setTypes(typeList)
        // Build lookup: matrix[attacker][defender] = multiplier
        const m: Record<string, Record<string, number>> = {}
        for (const t of typeList) {
          m[t.name] = {}
          for (const t2 of typeList) {
            m[t.name][t2.name] = 1 // default
          }
        }
        for (const e of effectiveness) {
          if (m[e.attacking_type]) {
            m[e.attacking_type][e.defending_type] = e.multiplier
          }
        }
        setMatrix(m)
      })
      .catch(() => setError("Impossible de charger les types."))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen bg-eevee-light flex items-center justify-center">
        <div className="w-12 h-12 rounded-full bg-gradient-to-b from-dex-red to-white border-2 border-pika-brown/30 animate-pokeball" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen bg-eevee-light flex items-center justify-center">
        <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-6 text-center">
          <AlertTriangle className="w-8 h-8 mx-auto mb-2" />
          <p className="font-semibold">{error}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-b from-pika-light/50 via-eevee-light/30 to-white">
      <div className="container mx-auto px-3 sm:px-4 py-6 sm:py-8">
        <div className="mb-6 sm:mb-8">
          <h1 className="text-3xl sm:text-4xl font-extrabold text-pika-brown mb-1 font-display">Table des Types</h1>
          <p className="text-eevee-brown text-xs sm:text-sm">
            Matrice d&apos;efficacité — lignes = attaquant, colonnes = défenseur
          </p>
        </div>

        {/* Legend */}
        <div className="flex flex-wrap gap-3 sm:gap-4 mb-5 sm:mb-6 text-xs sm:text-sm">
          <div className="flex items-center gap-1.5">
            <span className="inline-flex w-6 h-6 rounded bg-green-600 text-white text-xs font-bold items-center justify-center">2</span>
            <span className="text-eevee-brown">Super efficace</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="inline-flex w-6 h-6 rounded bg-red-700/80 text-white text-xs items-center justify-center">½</span>
            <span className="text-eevee-brown">Pas très efficace</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="inline-flex w-6 h-6 rounded bg-gray-800 text-gray-400 text-xs font-bold items-center justify-center">0</span>
            <span className="text-eevee-brown">Aucun effet</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="inline-flex w-6 h-6 rounded bg-gray-100 border border-gray-200 text-xs items-center justify-center" />
            <span className="text-eevee-brown">Normal (×1)</span>
          </div>
        </div>

        {/* Matrix */}
        <div className="bg-white rounded-2xl shadow-card overflow-x-auto">
          <table className="border-collapse text-xs">
            <thead>
              <tr>
                <th className="sticky left-0 z-10 bg-gray-50 p-1.5 border border-gray-200 min-w-[60px]">
                  <span className="text-[10px] text-gray-400">ATK ↓ / DEF →</span>
                </th>
                {types.map((def) => {
                  const key = toTypeKey(def.name)
                  return (
                    <th key={def.id} className="p-1 border border-gray-200 min-w-[36px]">
                      <span className={`inline-block px-1.5 py-0.5 rounded text-[10px] font-bold whitespace-nowrap ${TYPE_STYLES[key] ?? 'bg-gray-300 text-white'}`}>
                        {(TYPE_FR[key] ?? def.name).slice(0, 3).toUpperCase()}
                      </span>
                    </th>
                  )
                })}
              </tr>
            </thead>
            <tbody>
              {types.map((atk) => {
                const atkKey = toTypeKey(atk.name)
                return (
                  <tr key={atk.id}>
                    <td className="sticky left-0 z-10 bg-gray-50 p-1 border border-gray-200">
                      <span className={`inline-block px-1.5 py-0.5 rounded text-[10px] font-bold whitespace-nowrap ${TYPE_STYLES[atkKey] ?? 'bg-gray-300 text-white'}`}>
                        {TYPE_FR[atkKey] ?? atk.name}
                      </span>
                    </td>
                    {types.map((def) => {
                      const mult = matrix[atk.name]?.[def.name] ?? 1
                      return (
                        <td
                          key={def.id}
                          className={`text-center p-1 border border-gray-200 w-9 h-9 ${cellStyle(mult)}`}
                          title={`${TYPE_FR[atkKey] ?? atk.name} → ${TYPE_FR[toTypeKey(def.name)] ?? def.name}: ×${mult}`}
                        >
                          {cellLabel(mult)}
                        </td>
                      )
                    })}
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
