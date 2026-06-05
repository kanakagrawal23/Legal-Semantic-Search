export default function Header({ totalChunks }) {
  return (
    <div className="flex items-center gap-3 mb-8">
      <div className="w-10 h-10 bg-navy rounded-lg flex items-center justify-center flex-shrink-0 border border-gold/30">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#c9a84c" strokeWidth="1.8">
          <path d="M12 3L4 7v5c0 5.25 3.5 10.15 8 11.5C16.5 22.15 20 17.25 20 12V7L12 3z"/>
          <path d="M8 12l2.5 2.5L16 9"/>
        </svg>
      </div>
      <div className="flex-1">
        <h1 className="text-lg font-semibold tracking-tight">
          Legal <span className="text-gold">Semantic Search</span>
        </h1>
        <p className="text-xs text-gray-500 mt-0.5">AI-powered case law research · RAG system</p>
      </div>
      {totalChunks > 0 && (
        <div className="bg-navy border border-gold/20 text-gold text-xs font-medium px-3 py-1 rounded-full">
          {totalChunks.toLocaleString()} chunks indexed
        </div>
      )}
    </div>
  )
}