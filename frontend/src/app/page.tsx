import Link from 'next/link'
import { BookOpen, Volume2, MessageCircle, Shield, Swords } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

export default function Home() {
  return (
    <div className="min-h-[calc(100vh-56px)] bg-pika-light flex flex-col items-center justify-center px-4 py-10 sm:py-16">

      {/* Hero */}
      <div className="text-center mb-10 sm:mb-14 animate-fade-in">
        {/* Pokeball logo */}
        <div className="w-20 h-20 sm:w-24 sm:h-24 mx-auto mb-5 rounded-full bg-gradient-to-b from-dex-red via-dex-red to-white border-4 border-pika-brown shadow-pokeball flex items-center justify-center">
          <div className="w-6 h-6 sm:w-8 sm:h-8 bg-white rounded-full border-[3px] border-pika-brown" />
        </div>

        <h1 className="text-4xl sm:text-5xl font-extrabold text-pika-brown mb-2 tracking-tight font-display">
          Let&apos;s Go Dex
        </h1>
        <p className="text-base sm:text-lg text-eevee-brown max-w-md mx-auto leading-relaxed">
          Pokédex interactif pour <strong className="text-pika-brown">Pokémon Let&apos;s Go Pikachu</strong> &amp; <strong className="text-pika-brown">Évoli</strong>
          <br />
          <span className="text-sm text-eevee-brown">Descriptions vocales &middot; Assistant IA</span>
        </p>

        <div className="mt-8 flex gap-3 sm:gap-4 justify-center flex-wrap">
          <Link
            href="/pokemon"
            className="bg-pika-yellow text-pika-brown font-bold px-6 sm:px-8 py-3 rounded-2xl shadow-lg hover:shadow-xl transition-all text-base sm:text-lg border-2 border-pika-brown"
          >
            Ouvrir le Pokédex
          </Link>
          <Link
            href="/chat"
            className="bg-eevee-cream text-eevee-brown font-bold px-6 sm:px-8 py-3 rounded-2xl shadow-lg hover:shadow-xl transition-all text-base sm:text-lg flex items-center gap-2 border-2 border-eevee-brown"
          >
            <MessageCircle className="w-5 h-5" /> PokéAssistant
          </Link>
        </div>
      </div>

      {/* Features */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 max-w-4xl w-full animate-slide-up">
        <FeatureCard Icon={BookOpen} title="Pokédex complet" description="188 Pokémon — Gen 1, Alola, Mega, Starter" href="/pokemon" />
        <FeatureCard Icon={Shield} title="Table des types" description="Matrice d'efficacité 18 types complète" href="/types" />
        <FeatureCard Icon={Swords} title="226 capacités" description="Recherche, filtres par type et catégorie" href="/moves" />
        <FeatureCard Icon={Volume2} title="Audio TTS" description="Descriptions vocales en français" href="/pokemon" />
      </div>

      <p className="mt-10 text-xs text-eevee-brown text-center">
        Gen 1 &middot; Formes Alola &middot; Méga-Évolutions &middot; 226 capacités &middot; 18 types
      </p>
    </div>
  )
}

function FeatureCard({
  Icon, title, description, href,
}: { Icon: LucideIcon; title: string; description: string; href: string }) {
  return (
    <Link href={href}>
      <div className="bg-eevee-cream rounded-2xl shadow-card hover:shadow-card-hover border-2 border-pika-yellow hover:border-pika-brown transition-all p-5 h-full cursor-pointer hover:-translate-y-0.5">
        <div className="w-10 h-10 bg-pika-yellow rounded-xl flex items-center justify-center mb-3">
          <Icon className="w-5 h-5 text-pika-brown" />
        </div>
        <h2 className="font-bold text-pika-brown mb-1 text-sm">{title}</h2>
        <p className="text-eevee-brown text-xs leading-relaxed">{description}</p>
      </div>
    </Link>
  )
}
