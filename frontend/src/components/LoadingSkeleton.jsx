export default function LoadingSkeleton() {
  return (
    <div className="space-y-4 animate-pulse">
      {/* Confidence bar skeleton */}
      <div className="card p-4">
        <div className="flex justify-between mb-3">
          <div className="h-3 bg-white/10 rounded w-40" />
          <div className="h-5 bg-white/10 rounded-full w-16" />
        </div>
        <div className="h-2 bg-white/10 rounded-full mb-3" />
        <div className="grid grid-cols-4 gap-2">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="bg-white/5 rounded-lg p-2.5">
              <div className="h-5 bg-white/10 rounded mb-1 mx-auto w-12" />
              <div className="h-2 bg-white/5 rounded w-16 mx-auto" />
            </div>
          ))}
        </div>
      </div>

      {/* Answer skeleton */}
      <div className="card gold-border-left rounded-r-xl p-4">
        <div className="h-3 bg-white/10 rounded w-48 mb-4" />
        <div className="space-y-2">
          <div className="h-3 bg-white/10 rounded w-full" />
          <div className="h-3 bg-white/10 rounded w-5/6" />
          <div className="h-3 bg-white/10 rounded w-4/6" />
        </div>
      </div>

      {/* Source cards skeleton */}
      <div className="grid grid-cols-2 gap-2 lg:grid-cols-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="card p-3">
            <div className="h-3 bg-white/10 rounded w-full mb-2" />
            <div className="h-3 bg-white/10 rounded w-3/4 mb-2" />
            <div className="h-2 bg-white/5 rounded-full mt-2" />
          </div>
        ))}
      </div>
    </div>
  )
}