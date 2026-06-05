import { useState, useEffect } from 'react'
import { searchQuery, fetchStats } from './api/client'
import Header          from './components/Header'
import SearchBar       from './components/SearchBar'
import ConfidenceBar   from './components/ConfidenceBar'
import AnswerCard      from './components/AnswerCard'
import SourceCards     from './components/SourceCards'
import LoadingSkeleton from './components/LoadingSkeleton'

export default function App() {
  const [result,  setResult]  = useState(null)
  const [loading, setLoading] = useState(false)
  const [error,   setError]   = useState(null)
  const [stats,   setStats]   = useState(null)

  // Fetch DB stats on mount
  useEffect(() => {
    fetchStats()
      .then(setStats)
      .catch(() => {})
  }, [])

  const handleSearch = async (query) => {
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const data = await searchQuery(query)
      setResult(data)
    } catch (err) {
      if (err.response?.status === 422) {
        setError('Invalid query. Please try a different question.')
      } else if (err.code === 'ERR_NETWORK') {
        setError('Cannot connect to the backend. Make sure the FastAPI server is running on port 8000.')
      } else {
        setError(err.response?.data?.detail || 'Something went wrong. Please try again.')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-[#0f0f1a]">
      <div className="max-w-4xl mx-auto px-4 py-8">
        <Header totalChunks={stats?.total_chunks} />
        <SearchBar onSearch={handleSearch} loading={loading} />

        {/* Error state */}
        {error && (
          <div className="bg-red-500/10 border border-red-500/20 rounded-xl p-4 mb-4 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Loading state */}
        {loading && <LoadingSkeleton />}

        {/* Results */}
        {result && !loading && (
          <div>
            {/* Query echo */}
            <p className="text-xs text-gray-600 mb-4">
              Results for: <span className="text-gray-400">"{result.query}"</span>
              <span className="ml-2 text-gray-700">· {result.total_chunks_searched.toLocaleString()} chunks searched</span>
            </p>

            <ConfidenceBar metrics={result.metrics} />
            <AnswerCard
              answer={result.answer}
              citations={result.citations}
              numSources={result.metrics?.num_sources}
            />
            <SourceCards sources={result.sources} />
          </div>
        )}

        {/* Empty state */}
        {!result && !loading && !error && (
          <div className="text-center py-16 text-gray-700">
            <svg className="mx-auto mb-4 opacity-20" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.2">
              <path d="M12 3L4 7v5c0 5.25 3.5 10.15 8 11.5C16.5 22.15 20 17.25 20 12V7L12 3z"/>
            </svg>
            <p className="text-sm">Ask a legal question to search across indexed judgements</p>
            <p className="text-xs mt-1 text-gray-800">Powered by sentence-transformers · FAISS · Groq</p>
          </div>
        )}

        {/* Footer */}
        <div className="mt-12 pt-6 border-t border-white/5 flex items-center justify-between text-[11px] text-gray-700">
          <span>Legal Semantic Search · RAG Pipeline</span>
          <a
            href="https://github.com/kanakagrawal23/Legal-Semantic-Search"
            target="_blank"
            rel="noreferrer"
            className="hover:text-gold transition-colors flex items-center gap-1"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.531 1.032 1.531 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0 1 12 6.844a9.59 9.59 0 0 1 2.504.337c1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.02 10.02 0 0 0 22 12.017C22 6.484 17.522 2 12 2z"/>
            </svg>
            GitHub
          </a>
        </div>
      </div>
    </div>
  )
}