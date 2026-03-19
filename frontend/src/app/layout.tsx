import type { Metadata } from 'next'
import './globals.css'
import { Navbar } from '@/components/Navbar'

export const metadata: Metadata = {
  title: "Let's Go Dex",
  description: "Pokédex interactif avec TTS et assistant IA pour Pokémon Let's Go",
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fr">
      <body className="antialiased bg-white">
        <Navbar />
        <main>{children}</main>
      </body>
    </html>
  )
}
