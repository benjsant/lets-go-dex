'use client'

import { useState, useRef, useEffect } from 'react'
import { sendChatMessage } from '@/lib/api'
import type { ChatResponse } from '@/lib/api'
import { MessageCircle, Send, User, Gamepad2, RotateCcw, ChevronDown, ChevronRight } from 'lucide-react'

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: ChatResponse['sources']
}

const SUGGESTIONS = [
  'Quel est le meilleur starter pour débuter ?',
  'Comment battre la Arène de Cendarmande ?',
  'Quels Pokémon sont efficaces contre les types Eau ?',
  'Comment obtenir Évoli dans Let\'s Go ?',
]

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [openSources, setOpenSources] = useState<number | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const send = async (text: string) => {
    const question = text.trim()
    if (!question || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: question }])
    setLoading(true)

    try {
      const res = await sendChatMessage(question, conversationId)
      setConversationId(res.conversation_id)
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: res.answer, sources: res.sources },
      ])
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          content: "Désolé, je n'arrive pas à contacter le serveur. Vérifie que l'API est démarrée.",
          sources: [],
        },
      ])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      send(input)
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-56px)] bg-eevee-light">

      {/* Header */}
      <div className="bg-pika-light border-b-2 border-pika-yellow px-3 sm:px-4 py-3 flex items-center gap-3 shrink-0">
        <div className="w-10 h-10 bg-pika-yellow rounded-full flex items-center justify-center shadow-sm border-2 border-pika-brown">
          <MessageCircle className="w-5 h-5 text-pika-brown" />
        </div>
        <div>
          <h1 className="font-extrabold text-pika-brown text-base sm:text-lg leading-tight">PokéAssistant</h1>
          <p className="text-[10px] sm:text-xs text-eevee-brown">
            Expert Pokémon Let&apos;s Go Pikachu / Évoli
          </p>
        </div>
        {conversationId && (
          <button
            onClick={() => { setMessages([]); setConversationId(undefined) }}
            className="ml-auto text-xs text-eevee-brown hover:text-pika-brown transition-colors px-2 py-1 rounded flex items-center gap-1"
            title="Nouvelle conversation"
          >
            <RotateCcw className="w-3.5 h-3.5" /> Nouvelle conversation
          </button>
        )}
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">

        {/* Welcome state */}
        {messages.length === 0 && !loading && (
          <div className="flex flex-col items-center justify-center h-full gap-6 text-center">
            <Gamepad2 className="w-12 h-12 text-pika-brown" />
            <div>
              <p className="text-pika-brown font-medium mb-1">
                Pose-moi tes questions sur Pokémon Let&apos;s Go !
              </p>
              <p className="text-eevee-brown text-sm">
                Stratégies, stats, capacités, astuces…
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-w-lg w-full">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  className="text-left text-sm bg-white border border-eevee-cream hover:border-pika-yellow rounded-xl px-4 py-3 text-gray-700 hover:text-gray-900 transition-all shadow-sm hover:shadow"
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Message bubbles */}
        {messages.map((msg, i) => (
          <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>

            {/* Avatar */}
            <div className={`w-8 h-8 rounded-full shrink-0 flex items-center justify-center shadow-sm ${
              msg.role === 'user' ? 'bg-eevee-brown text-white' : 'bg-pika-yellow text-pika-brown border border-pika-brown'
            }`}>
              {msg.role === 'user'
                ? <User className="w-4 h-4" />
                : <MessageCircle className="w-4 h-4" />
              }
            </div>

            <div className={`max-w-[75%] space-y-1 ${msg.role === 'user' ? 'items-end' : 'items-start'} flex flex-col`}>
              {/* Bubble */}
              <div className={`rounded-2xl px-4 py-3 text-sm leading-relaxed whitespace-pre-wrap ${
                msg.role === 'user'
                  ? 'bg-eevee-brown text-white rounded-tr-sm'
                  : 'bg-white border border-pika-yellow text-gray-800 rounded-tl-sm shadow-sm'
              }`}>
                {msg.content}
              </div>

              {/* Sources */}
              {msg.role === 'assistant' && msg.sources && msg.sources.length > 0 && (
                <div className="w-full">
                  <button
                    onClick={() => setOpenSources(openSources === i ? null : i)}
                    className="text-xs text-gray-400 hover:text-gray-600 flex items-center gap-1 transition-colors ml-1"
                  >
                    {openSources === i
                      ? <ChevronDown className="w-3 h-3" />
                      : <ChevronRight className="w-3 h-3" />
                    }
                    {msg.sources.length} source{msg.sources.length > 1 ? 's' : ''}
                  </button>
                  {openSources === i && (
                    <div className="mt-1 space-y-1">
                      {msg.sources.map((src, j) => (
                        <div key={j} className="bg-eevee-cream rounded-lg px-3 py-2 text-xs text-gray-600 border border-eevee-cream">
                          <p className="font-semibold text-gray-700 truncate">{src.title}</p>
                          <p className="text-gray-500 truncate">{src.source}</p>
                          {src.content_preview && (
                            <p className="mt-0.5 text-gray-500 line-clamp-2">{src.content_preview}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex gap-3">
            <div className="w-8 h-8 rounded-full bg-pika-yellow text-pika-brown flex items-center justify-center shadow-sm shrink-0 border border-pika-brown">
              <MessageCircle className="w-4 h-4" />
            </div>
            <div className="bg-white border border-eevee-cream rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
              <div className="flex gap-1 items-center h-4">
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="shrink-0 bg-white border-t border-eevee-cream px-4 py-3">
        <div className="flex gap-2 items-end max-w-4xl mx-auto">
          <textarea
            ref={inputRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Pose ta question… (Entrée pour envoyer, Maj+Entrée pour saut de ligne)"
            rows={1}
            className="flex-1 resize-none rounded-xl border-2 border-eevee-cream focus:border-pika-yellow outline-none px-4 py-2.5 text-sm text-gray-800 placeholder-gray-400 max-h-32 overflow-y-auto"
            style={{ minHeight: '44px' }}
            disabled={loading}
          />
          <button
            onClick={() => send(input)}
            disabled={!input.trim() || loading}
            className="bg-pika-yellow text-pika-brown rounded-xl px-4 py-2.5 font-bold text-sm hover:bg-pika-yellow/80 disabled:opacity-40 disabled:cursor-not-allowed transition-all shrink-0 flex items-center gap-1.5 border border-pika-brown"
          >
            <Send className="w-4 h-4" /> Envoyer
          </button>
        </div>
      </div>
    </div>
  )
}
