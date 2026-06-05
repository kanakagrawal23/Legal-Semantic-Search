export default function ConfidenceBar({ metrics }) {
  if (!metrics) return null

  const { mean_score, top_score, score_spread, confidence_band, confidence_pct, num_sources, unique_judgements } = metrics

  const bandColor = {
    High:       { bar: 'bg-emerald-500', text: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/20' },
    Medium:     { bar: 'bg-yellow-500',  text: 'text-yellow-400',  bg: 'bg-yellow-500/10  border-yellow-500/20'  },
    Low:        { bar: 'bg-red-500',     text: 'text-red-400',     bg: 'bg-red-500/10     border-red-500/20'     },
    'No results': { bar: 'bg-gray-600', text: 'text-gray-500',    bg: 'bg-gray-500/10    border-gray-500/20'    },
  }[confidence_band] || {}

  return (
    <div className="card p-4 mb-4">
      {/* Header row */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#c9a84c" strokeWidth="2">
            <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
          </svg>
          <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">Retrieval Confidence</span>
        </div>
        <span className={`text-xs font-semibold px-2.5 py-0.5 rounded-full border ${bandColor.bg} ${bandColor.text}`}>
          {confidence_band}
        </span>
      </div>

      {/* Progress bar */}
      <div className="h-2 bg-white/5 rounded-full mb-3 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${bandColor.bar}`}
          style={{ width: `${confidence_pct}%` }}
        />
      </div>

      {/* Metric cards */}
      <div className="grid grid-cols-4 gap-2">
        {[
          { label: 'Mean score',   value: `${mean_score}%`,   tip: 'Avg similarity of retrieved chunks' },
          { label: 'Top score',    value: `${top_score}%`,    tip: 'Best matching chunk similarity'     },
          { label: 'Spread (σ)',   value: score_spread,        tip: 'Lower = more consistent results'   },
          { label: 'Judgements',   value: unique_judgements,   tip: 'Distinct source PDFs cited'        },
        ].map(({ label, value, tip }) => (
          <div key={label} className="bg-white/5 rounded-lg p-2.5 text-center" title={tip}>
            <div className="text-base font-semibold text-gray-100">{value}</div>
            <div className="text-[10px] text-gray-500 mt-0.5">{label}</div>
          </div>
        ))}
      </div>

      {/* Explainer */}
      <p className="text-[11px] text-gray-600 mt-3">
        Cosine similarity between query embedding and retrieved chunks via FAISS.
        {confidence_band === 'High' && ' High confidence — answer is well-grounded in indexed judgements.'}
        {confidence_band === 'Medium' && ' Medium confidence — verify answer against source excerpts below.'}
        {confidence_band === 'Low' && ' Low confidence — query may be outside the scope of indexed judgements.'}
      </p>
    </div>
  )
}