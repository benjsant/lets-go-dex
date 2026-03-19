const STAT_CONFIG: Record<string, { label: string; color: string; max: number }> = {
  hp:         { label: 'PV',       color: 'bg-red-500',    max: 255 },
  attack:     { label: 'Attaque',  color: 'bg-orange-500', max: 180 },
  defense:    { label: 'Défense',  color: 'bg-yellow-500', max: 180 },
  sp_attack:  { label: 'Atq. Spé',color: 'bg-blue-500',   max: 180 },
  sp_defense: { label: 'Déf. Spé',color: 'bg-teal-500',   max: 180 },
  speed:      { label: 'Vitesse',  color: 'bg-pink-500',   max: 180 },
}

interface StatBarProps {
  stat: keyof typeof STAT_CONFIG
  value: number
}

export function StatBar({ stat, value }: StatBarProps) {
  const config = STAT_CONFIG[stat] ?? { label: stat, color: 'bg-gray-400', max: 255 }
  const pct = Math.min(100, Math.round((value / config.max) * 100))

  return (
    <div className="flex items-center gap-3">
      <span className="w-20 text-xs font-medium text-gray-500 text-right shrink-0">
        {config.label}
      </span>
      <span className="w-8 text-sm font-bold text-gray-800 shrink-0">{value}</span>
      <div className="flex-1 h-2.5 bg-gray-100 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ${config.color}`}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  )
}
