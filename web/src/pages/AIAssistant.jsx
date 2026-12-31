import React, { useState } from 'react'
import { Bot, Send } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'

const PROMPTS = [
  'What is my battery health?',
  'How far can I travel right now?',
  'When should I charge tonight?',
  'Check my temperature and fault risk',
]

export default function AIAssistant() {
  const { activeVehicleId } = useAuth()
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Hi! I am your grounded AI EV Assistant. Every answer queries your live backend telemetry and ML models.' },
  ])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)

  const send = async (text = input) => {
    if (!text.trim() || !activeVehicleId) return
    setMessages((m) => [...m, { role: 'user', text }])
    setInput('')
    setBusy(true)
    try {
      const { data } = await api.post('/assistant/chat/', { vehicle_id: activeVehicleId, message: text })
      setMessages((m) => [...m, { role: 'assistant', text: data.reply, intent: data.intent }])
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="flex h-[calc(100vh-130px)] flex-col rounded-2xl border border-slate-800 bg-[#0F172A]">
      <div className="flex items-center gap-2 border-b border-slate-800 px-5 py-3">
        <Bot className="h-5 w-5 text-violet-400" />
        <h1 className="text-sm font-semibold text-white">AI EV Assistant (Grounded Offline Engine)</h1>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-5">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-xl rounded-2xl px-4 py-2.5 text-sm ${m.role === 'user' ? 'bg-cyan-500 text-slate-950 font-medium' : 'bg-slate-800 text-slate-100'}`}>
              {m.text}
            </div>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap gap-2 border-t border-slate-800 px-5 pt-3">
        {PROMPTS.map((p) => (
          <button key={p} onClick={() => send(p)} className="rounded-full border border-slate-700 bg-slate-900 px-3 py-1 text-xs text-slate-300 hover:border-cyan-500 hover:text-cyan-300">
            {p}
          </button>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          send()
        }}
        className="flex gap-2 p-4"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about battery health, range, charging, or alerts..."
          className="flex-1 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2.5 text-sm text-white focus:border-cyan-500 focus:outline-none"
        />
        <button disabled={busy} className="inline-flex items-center gap-1.5 rounded-xl bg-gradient-to-r from-cyan-500 to-violet-600 px-4 py-2.5 text-sm font-semibold text-white">
          <Send className="h-4 w-4" /> Send
        </button>
      </form>
    </div>
  )
}
