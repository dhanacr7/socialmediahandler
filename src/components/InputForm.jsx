import { useState } from "react";
import { getHeadersWithCsrf } from "../utils/csrfUtils";

export default function InputForm({ setResult }) {
  const [username, setUsername] = useState("");
  const [platform, setPlatform] = useState("instagram");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);

    if (!username.trim()) {
      setError("⚠️ Please enter a username to analyze.");
      return;
    }

    setLoading(true);

    try {
      // ✅ Send username + platform to backend API with CSRF token
      const headers = await getHeadersWithCsrf();
      const res = await fetch("/api/check", {
        method: "POST",
        headers: headers,
        body: JSON.stringify({ username, platform }),
      });

      if (!res.ok) throw new Error("Server Error");

      const data = await res.json();

      // ✅ Format output for ResultCard.jsx
      const formatted = {
        username: data.username,
        platform: data.platform,
        status: data.status,
        confidence: data.confidence,
        reasons: data.reasons,
      };

      setResult(formatted);
    } catch (err) {
      console.error("❌ API error:", err);
      setError("Unable to connect to backend. Check if your server is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="modern-cyber-card p-6 flex flex-col gap-4 w-full max-w-sm"
    >
      <h3 className="text-2xl font-bold text-white font-orbitron tracking-wide border-b border-gray-700 pb-3">
        Scan Username
      </h3>

      <select
        className="cyber-input p-3"
        value={platform}
        onChange={(e) => setPlatform(e.target.value)}
      >
        <option value="instagram">Instagram</option>
        <option value="twitter">Twitter</option>
        <option value="facebook">Facebook</option>
      </select>

      <input
        type="text"
        placeholder="Enter username"
        className="cyber-input p-3"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
      />

      <button
        type="submit"
        disabled={loading}
        className={`cyber-button py-3 ${
          loading ? "opacity-70 cursor-not-allowed" : ""
        }`}
      >
        {loading ? (
          <span className="loading-dots">
            <div></div>
            <div></div>
            <div></div>
          </span>
        ) : (
          "Analyze"
        )}
      </button>

      {error && (
        <p className="text-red-400 text-center text-sm mt-2 font-rajdhani">
          {error}
        </p>
      )}
    </form>
  );
}
