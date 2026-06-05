export default function SourceCards({ sources }) {
  if (!sources?.length) return null

  const scoreColor = (score) => {
    if (score >= 80) return 'text-emerald-400 bg-emerald-500/10'
    if (score >= 65) return 'text-yellow-400 bg-yellow-500/10'
    return 'text-red-400 bg-red-500/10'
  }

  // Clean up filename for display
  // "-0___jonew__judis__1089.pdf" → "Judis 1089"
  const cleanName = (filename) => {
    return filename
      .replace(/\.pdf$/i, '')
      .replace(/^-+\d*_+/, '')           // remove leading -0___
      .replace(/jonew__judis__/i, 'Judis ')
      .replace(/_+/g, ' ')
      .replace(/\s+/g, ' ')
      .trim()
      .replace(/\b\w/g, c => c.toUpperCase()) // Title Case
  }

  return (
    <div className="mb-4">
      <p className="text-[11px] font-medium text-gray-500 uppercase tracking-wider mb-2">
        Source Judgements
      </p>
      <div className="grid grid-cols-2 gap-2 lg:grid-cols-4">
        {sources.map((s, i) => (
          <div key={i} className="card p-3 hover:border-white/20 transition-colors">
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] bg-white/5 text-gray-500 px-1.5 py-0.5 rounded font-medium">
                Source {i + 1}
              </span>
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${scoreColor(s.score)}`}>
                {s.score}%
              </span>
            </div>

            <p className="text-xs font-medium text-gray-200 leading-tight mb-1.5 line-clamp-2">
              {cleanName(s.source_file)}
            </p>

            <div className="flex items-center gap-1 flex-wrap">
              {s.court !== 'Unknown' && (
                <span className="text-[10px] text-gray-400">{s.court}</span>
              )}
              {s.year !== 'Unknown' && (
                <>
                  {s.court !== 'Unknown' && <span className="text-[10px] text-gray-700">·</span>}
                  <span className="text-[10px] text-gold/70">{s.year}</span>
                </>
              )}
              {s.court === 'Unknown' && s.year === 'Unknown' && (
                <span className="text-[10px] text-gray-600">Source document</span>
              )}
            </div>

            <div className="h-1 bg-white/5 rounded-full mt-2 overflow-hidden">
              <div className="h-full bg-gold/50 rounded-full" style={{ width: `${s.score}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}