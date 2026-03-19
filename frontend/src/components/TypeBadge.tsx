import { toTypeKey, TYPE_STYLES, TYPE_FR } from '@/lib/types'

interface TypeBadgeProps {
  type: string
  size?: 'sm' | 'md'
}

export function TypeBadge({ type, size = 'md' }: TypeBadgeProps) {
  const key = toTypeKey(type)
  const style = TYPE_STYLES[key] ?? 'bg-gray-400 text-white'
  const label = TYPE_FR[key] ?? type

  return (
    <span
      className={`
        inline-block font-semibold rounded-full tracking-wide uppercase
        ${size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-3 py-1 text-xs'}
        ${style}
      `}
    >
      {label}
    </span>
  )
}
