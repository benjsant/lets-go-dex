'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { BookOpen, MessageCircle, Shield, Swords, Menu, X } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

const NAV_LINKS: { href: string; label: string; Icon?: LucideIcon }[] = [
  { href: '/pokemon', label: 'Pokédex' },
  { href: '/types', label: 'Types', Icon: Shield },
  { href: '/moves', label: 'Capacités', Icon: Swords },
  { href: '/chat', label: 'PokéAssistant', Icon: MessageCircle },
]

export function Navbar() {
  const pathname = usePathname()
  const [open, setOpen] = useState(false)

  return (
    <nav className="bg-pika-brown sticky top-0 z-50 shadow-lg">
      <div className="container mx-auto px-4 h-14 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 group" onClick={() => setOpen(false)}>
          <div className="w-8 h-8 bg-pika-yellow rounded-full flex items-center justify-center">
            <BookOpen className="w-4 h-4 text-pika-brown" />
          </div>
          <span className="font-extrabold text-pika-yellow text-lg tracking-tight group-hover:text-white transition-colors">
            Let&apos;s Go Dex
          </span>
        </Link>

        {/* Desktop nav */}
        <div className="hidden md:flex items-center gap-1">
          {NAV_LINKS.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`px-4 py-1.5 rounded-full text-sm font-semibold transition-all flex items-center gap-1.5 ${
                pathname.startsWith(link.href)
                  ? 'bg-pika-yellow text-pika-brown shadow-md'
                  : 'text-eevee-cream hover:bg-eevee-brown hover:text-white'
              }`}
            >
              {link.Icon && <link.Icon className="w-4 h-4" />}
              {link.label}
            </Link>
          ))}
        </div>

        {/* Mobile toggle */}
        <button
          className="md:hidden text-pika-yellow p-1.5 rounded-lg hover:bg-eevee-brown transition-colors"
          onClick={() => setOpen(!open)}
        >
          {open ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
        </button>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="md:hidden bg-eevee-brown border-t-2 border-pika-yellow animate-fade-in">
          <div className="container mx-auto px-4 py-3 space-y-1">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all ${
                  pathname.startsWith(link.href)
                    ? 'bg-pika-yellow text-pika-brown'
                    : 'text-eevee-cream hover:bg-pika-brown hover:text-pika-yellow'
                }`}
              >
                {link.Icon && <link.Icon className="w-5 h-5" />}
                {link.label}
              </Link>
            ))}
          </div>
        </div>
      )}
    </nav>
  )
}
