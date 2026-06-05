import { useState } from 'react'

const SUGGESTIONS = [
  'What are the conditions for granting anticipatory bail?',
  'What is the right to a fair trial under Article 21?',
  'What are the principles of natural justice?',
  'Grounds for quashing an FIR under Section 482 CrPC',
  'Doctrine of promissory estoppel in contract law',
]

export default function SearchBar({ onSearch, loading }) {
  const [query, setQuery] = useState('')

  const handleSubmit = (q) => {
    const text = (q || query).trim()
    if (!text) return
    setQuery(text)
    onSearch(text)
  }

  return (
    <div className="mb-6">
      {/* Main search input */}
      <div className="flex gap-2 mb-3">
        <div className="flex-1 flex items-center gap-3 bg-[#1a1a2e] border border-white/10 rounded-xl px-4 py-3 focus-within:border-gold/50 transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2">
            <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
          </svg>
          <input
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSubmit()}
            placeholder="Ask a legal research question..."
            className="flex-1 bg-transparent text-sm text-gray-100 placeholder-gray-500 outline-none"
          />
          {query && (
            <button onClick={() => setQuery('')} className="text-gray-600 hover:text-gray-400">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M18 6 6 18M6 6l12 12"/>
              </svg>
            </button>
          )}
        </div>
        <button
          onClick={() => handleSubmit()}
          disabled={loading || !query.trim()}
          className="px-5 py-3 bg-gold text-navy font-semibold text-sm rounded-xl
                     hover:bg-gold/90 disabled:opacity-40 disabled:cursor-not-allowed transition-all duration-150"
        >
          {loading ? (
            <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M21 12a9 9 0 1 1-6.219-8.56"/>
            </svg>
          ) : 'Search'}
        </button>
      </div>

      {/* Suggestion chips */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTIONS.map((s, i) => (
          <button
            key={i}
            onClick={() => handleSubmit(s)}
            className="text-xs px-3 py-1.5 rounded-full border border-white/10 text-gray-400
                       hover:border-gold/40 hover:text-gold/80 transition-all duration-150 text-left"
          >
            {s.length > 50 ? s.slice(0, 50) + '…' : s}
          </button>
        ))}
      </div>
    </div>
  )
}