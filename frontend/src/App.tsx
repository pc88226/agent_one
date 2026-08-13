import { useEffect, useRef, useState } from 'react'
import type { FormEvent, KeyboardEvent } from 'react'
import { sendChatMessage } from './api'
import './styles.css'

type Role = 'user' | 'assistant'

type Message = {
  id: string
  role: Role
  text: string
}

const SESSION_KEY = 'agent_one_support_session_id'

const WELCOME: Message = {
  id: 'welcome',
  role: 'assistant',
  text: 'Hi — I can help with orders, shipping, returns, billing, and New York weather. Try asking about order ORD-1001 or “What’s the weather in NYC?”',
}

function loadSessionId(): string | null {
  try {
    return sessionStorage.getItem(SESSION_KEY)
  } catch {
    return null
  }
}

function saveSessionId(id: string) {
  try {
    sessionStorage.setItem(SESSION_KEY, id)
  } catch {
    /* ignore */
  }
}

export default function App() {
  const [messages, setMessages] = useState<Message[]>([WELCOME])
  const [input, setInput] = useState('')
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const listRef = useRef<HTMLDivElement>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    setSessionId(loadSessionId())
  }, [])

  useEffect(() => {
    const el = listRef.current
    if (el) {
      el.scrollTop = el.scrollHeight
    }
    bottomRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' })
  }, [messages, pending])

  useEffect(() => {
    if (!pending) {
      inputRef.current?.focus()
    }
  }, [pending, messages])

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    const text = input.trim()
    if (!text || pending) return

    setError(null)
    setInput('')
    const userMsg: Message = {
      id: `u-${Date.now()}`,
      role: 'user',
      text,
    }
    setMessages((prev) => [...prev, userMsg])
    setPending(true)

    try {
      const data = await sendChatMessage(text, sessionId)
      setSessionId(data.session_id)
      saveSessionId(data.session_id)
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          text: data.reply,
        },
      ])
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Something went wrong'
      setError(msg)
    } finally {
      setPending(false)
    }
  }

  function onKeyDown(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      void handleSubmit(e as unknown as FormEvent)
    }
  }

  return (
    <div className="page">
      <div className="atmosphere" aria-hidden="true" />
      <main className="shell">
        <header className="brand">
          <p className="brand-name">Agent One</p>
          <h1>Support &amp; Weather</h1>
          <p className="lede">
            Ask about orders, shipping, returns, billing, or New York weather.
          </p>
        </header>

        <section className="chat" aria-label="Agent conversation">
          <div className="messages" ref={listRef} role="log" aria-live="polite">
            {messages.map((m) => (
              <div key={m.id} className={`bubble ${m.role}`}>
                <span className="label">
                  {m.role === 'user' ? 'You' : 'Agent'}
                </span>
                <p>{m.text}</p>
              </div>
            ))}
            {pending && (
              <div className="bubble assistant pending">
                <span className="label">Agent</span>
                <p className="typing">
                  <span />
                  <span />
                  <span />
                </p>
              </div>
            )}
            <div ref={bottomRef} aria-hidden="true" />
          </div>

          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}

          <form className="composer" onSubmit={handleSubmit}>
            <label className="sr-only" htmlFor="message">
              Message
            </label>
            <textarea
              id="message"
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={onKeyDown}
              placeholder="Type your question…"
              rows={2}
              disabled={pending}
            />
            <button type="submit" disabled={pending || !input.trim()}>
              Send
            </button>
          </form>
        </section>
      </main>
    </div>
  )
}
