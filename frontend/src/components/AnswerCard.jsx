import { useState } from 'react'

export default function AnswerCard({ answer, citations, numSources }) {
  const [expanded, setExpanded] = useState(false)

  // Highlight [Source N] references in the answer text
  const renderAnswer = (text) => {
    const parts = text.split(/(\[Source \d+\])/g)
    return parts.map((part, i) => {
      const match = part.match(/\[Source (\d+)\]/)
      if (match) {
        const idx = parseInt(match[1])
        const citation = citations?.find(c => c.source_index === idx)
        return (
          <span
            key={i}
            className="inline-flex items-center gap-1 bg-gold/15 text-gold text-xs font-medium
                       px-1.5 py-0.5 rounded mx-0.5 cursor-pointer hover:bg-gold/25 transition-colors"
            title={citation ? `${citation.source_file} (${citation.year}) — ${citation.score}% match` : ''}
          >
            {part}
            {citation && <span className="text-[10px] opacity-70">{citation.score}%</span>}
          </span>
        )
      }
      return <span key={i}>{part}</span>
    })
  }

  return (
    <div className="card gold-border-left rounded-r-xl p-4 mb-4">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#c9a84c" strokeWidth="2">
          <path d="M12 2a10 10 0 1 0 10 10A10 10 0 0 0 12 2zm0 18a8 8 0 1 1 8-8 8 8 0 0 1-8 8z"/>
          <path d="M12 6v6l4 2"/>
        </svg>
        <span className="text-[11px] font-medium text-gold uppercase tracking-wider">
          AI Answer · synthesised from {numSources} source{numSources !== 1 ? 's' : ''}
        </span>
      </div>

      {/* Answer text with highlighted citations */}
      <p className="text-sm text-gray-200 leading-relaxed">
        {renderAnswer(answer)}
      </p>

      {/* Citations panel toggle */}
      {citations?.length > 0 && (
        <div className="mt-4">
          <button
            onClick={() => setExpanded(!expanded)}
            className="flex items-center gap-2 text-xs text-gray-500 hover:text-gold transition-colors"
          >
            <svg
              width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
              className={`transition-transform ${expanded ? 'rotate-90' : ''}`}
            >
              <path d="m9 18 6-6-6-6"/>
            </svg>
            {expanded ? 'Hide' : 'Show'} citation excerpts ({citations.length})
          </button>

          {expanded && (
            <div className="mt-3 space-y-2">
              {citations.map(c => (
                <div key={c.source_index} className="bg-white/5 rounded-lg p-3 border border-white/5">
                  <div className="flex items-center gap-2 mb-1.5">
                    <span className="text-[10px] bg-gold/15 text-gold px-2 py-0.5 rounded font-medium">
                      Source {c.source_index}
                    </span>
                    <span className="text-[11px] text-gray-400 font-medium truncate">{c.source_file}</span>
                    <span className="ml-auto text-[10px] text-emerald-400 font-medium flex-shrink-0">
                      {c.score}% match
                    </span>
                  </div>
                  <p className="text-[11px] text-gray-500 leading-relaxed italic">
                    "{c.excerpt}"
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}