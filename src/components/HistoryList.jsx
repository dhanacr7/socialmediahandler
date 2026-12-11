import { useEffect, useState } from "react";

export default function HistoryList() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await fetch("/api/history", {
          credentials: 'include'  // Include credentials (cookies) with the request
        });
        if (!res.ok) throw new Error("Failed to fetch history");
        const data = await res.json();
        setHistory(data);
      } catch (err) {
        console.error("❌ Error fetching history:", err);
        setError("Unable to fetch scan history.");
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, []);

  return (
    <div className="modern-cyber-card p-6">
      <h3 className="text-xl font-bold text-white mb-4 font-orbitron tracking-wide border-b border-gray-700 pb-2">
        RECENT SCANS
      </h3>

      {loading && (
        <div className="text-blue-400 text-sm text-center font-rajdhani">
          Fetching scan history...
        </div>
      )}

      {error && (
        <div className="text-red-400 text-sm text-center font-rajdhani">
          {error}
        </div>
      )}

      {!loading && history.length === 0 && (
        <div className="text-blue-300/70 text-center text-sm font-rajdhani">
          No previous scans yet. Try analyzing a username!
        </div>
      )}

      <div className="space-y-3">
        {history.map((item, index) => (
          <div
            key={index}
            className="flex items-center justify-between p-3 bg-blue-900/10 rounded-lg border border-blue-500/20 hover:border-blue-500/40 transition-all duration-300"
          >
            <div className="flex items-center gap-3">
              <div
                className={`w-3 h-3 rounded-full ${
                  item.status === "genuine"
                    ? "bg-green-500"
                    : item.status === "suspicious"
                    ? "bg-yellow-500"
                    : "bg-red-500"
                }`}
              ></div>
              <span className="text-blue-200 font-rajdhani font-medium">
                {item.username}
              </span>
            </div>
            <div className="flex items-center gap-4">
              <span
                className={`text-sm font-rajdhani ${
                  item.status === "genuine"
                    ? "text-green-400"
                    : item.status === "suspicious"
                    ? "text-yellow-400"
                    : "text-red-400"
                }`}
              >
                {item.status.toUpperCase()}
              </span>
              <span className="text-blue-300/70 text-xs font-rajdhani">
                {new Date(item.created_at).toLocaleString("en-IN", {
                  hour12: true,
                })}
              </span>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 text-center">
        <button className="text-blue-400 hover:text-blue-300 text-sm font-rajdhani font-semibold transition-colors">
          VIEW FULL HISTORY →
        </button>
      </div>
    </div>
  );
}
