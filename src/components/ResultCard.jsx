export default function ResultCard({ result }) {
  if (!result) return null;

  const statusColor =
    result.status?.toLowerCase() === "fraudulent"
      ? "text-red-400"
      : result.status?.toLowerCase() === "suspicious"
      ? "text-yellow-400"
      : "text-green-400";

  const barColor =
    result.status?.toLowerCase() === "fraudulent"
      ? "bg-gradient-to-r from-red-500 to-red-400"
      : result.status?.toLowerCase() === "suspicious"
      ? "bg-gradient-to-r from-yellow-500 to-yellow-400"
      : "bg-gradient-to-r from-green-500 to-green-400";

  return (
    <div className="modern-cyber-card p-6 mb-6">
      {/* Title */}
      <h3 className="text-2xl font-bold text-white mb-6 font-orbitron tracking-wide border-b border-gray-700 pb-3 flex items-center gap-3">
        <span>DETECTION RESULTS</span>
        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
      </h3>

      {/* Username + Status */}
      <div className="result-item">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 mb-3">
          <div className="flex items-center gap-3">
            <span className="username-text text-lg font-semibold">
              {result.username}
            </span>
            <span className="platform-badge font-rajdhani uppercase">
              {result.platform || "instagram"}
            </span>
          </div>

          <div className="flex items-center gap-4">
            <span className={`${statusColor} font-rajdhani text-sm`}>
              Status: {result.status?.toUpperCase() || "UNKNOWN"}
            </span>
            <span className="confidence-text font-rajdhani text-sm">
              Confidence: {result.confidence || 0}%
            </span>
          </div>
        </div>

        {/* Confidence Bar */}
        <div className="w-full bg-gray-800 rounded-full h-2 mb-4">
          <div
            className={`h-2 rounded-full ${barColor}`}
            style={{ width: `${result.confidence || 0}%` }}
          ></div>
        </div>

        {/* Reasons Section */}
        {result.reasons && result.reasons.length > 0 && (
          <div className="text-sm text-blue-200 mt-3">
            <h4 className="text-blue-300 font-semibold mb-2 font-rajdhani">
              AI Analysis Summary:
            </h4>
            <ul className="list-disc list-inside space-y-1">
              {result.reasons.map((reason, index) => (
                <li key={index}>{reason}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Divider */}
      <div className="w-full h-px bg-blue-500/20 my-6"></div>

      {/* AI Confidence Summary */}
      <div className="grid grid-cols-3 text-center text-sm font-rajdhani">
        <div>
          <div className="text-2xl font-bold text-blue-400 font-orbitron">
            1
          </div>
          <div className="text-blue-200">Profiles Scanned</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-green-400 font-orbitron">
            {result.status?.toLowerCase() === "genuine" ? 1 : 0}
          </div>
          <div className="text-green-300">Genuine</div>
        </div>
        <div>
          <div className="text-2xl font-bold text-red-400 font-orbitron">
            {result.status?.toLowerCase() === "fraudulent" ? 1 : 0}
          </div>
          <div className="text-red-300">Fake</div>
        </div>
      </div>
    </div>
  );
}
