// server.js — Insta Fake ID Detector with Hugging Face Integration (by Arkvortex)
const express = require("express");
const cors = require("cors");
const csrf = require("csurf");
const cookieParser = require("cookie-parser");
const { Pool } = require("pg");
require("dotenv").config();

const app = express();
const port = process.env.PORT || 5000;

// Security middleware
app.use(cookieParser());
app.use(express.json());

// CSRF protection middleware - configured to exclude GET, HEAD, OPTIONS, TRACE methods
const csrfProtection = csrf({ 
  cookie: {
    httpOnly: true,
    secure: process.env.NODE_ENV === 'production', // Set to true in production
    sameSite: 'strict' // Strongest setting for CSRF protection
  }
});

// Apply CSRF protection to all routes except safe methods
app.use((req, res, next) => {
  // Skip CSRF for safe HTTP methods (GET, HEAD, OPTIONS, TRACE)
  if (['GET', 'HEAD', 'OPTIONS', 'TRACE'].includes(req.method)) {
    return next();
  }
  // Apply CSRF protection to unsafe methods (POST, PUT, DELETE, PATCH)
  csrfProtection(req, res, next);
});

// Security Headers
app.use((req, res, next) => {
  // Prevent cross-site scripting (XSS) attacks
  res.setHeader('X-XSS-Protection', '1; mode=block');
  // Prevent MIME-type sniffing
  res.setHeader('X-Content-Type-Options', 'nosniff');
  // Prevent clickjacking
  res.setHeader('X-Frame-Options', 'DENY');
  // Strict transport security
  res.setHeader('Strict-Transport-Security', 'max-age=63072000; includeSubDomains; preload');
  next();
});

// CORS configuration
app.use(cors({
  origin: process.env.FRONTEND_URL || "http://localhost:5173", // Specify your frontend origin
  credentials: true // Allow credentials to be sent with requests
}));

// 🧠 PostgreSQL Connection
const pool = new Pool({
  user: process.env.PGUSER,
  host: process.env.PGHOST,
  database: process.env.PGDATABASE,
  password: process.env.PGPASSWORD,
  port: process.env.PGPORT || 5433,
});

// ✅ Create Table if not Exists
const createTable = async () => {
  try {
    await pool.query(`
      CREATE TABLE IF NOT EXISTS fraud_checks (
        id SERIAL PRIMARY KEY,
        username VARCHAR(255) NOT NULL,
        platform VARCHAR(50) NOT NULL,
        status VARCHAR(20) NOT NULL,
        confidence INTEGER NOT NULL,
        reasons TEXT[] NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      );
    `);
    console.log("✅ Table created or already exists");
  } catch (err) {
    console.error("❌ Error creating table:", err);
  }
};
createTable();


const analyzeWithMockLLM = async (username, platform) => {
  await new Promise((r) => setTimeout(r, 800));

  const usernameLength = username.length;
  const hasNumbers = /\d/.test(username);
  const hasSpecialChars = /[._-]/.test(username);

  let status, confidence;

  if (usernameLength < 5 || usernameLength > 20) {
    status = "suspicious";
    confidence = 65;
  } else if (hasNumbers && hasSpecialChars) {
    status = "fraudulent";
    confidence = 82;
  } else if (username === "test" || username === "admin") {
    status = "fraudulent";
    confidence = 95;
  } else {
    status = "genuine";
    confidence = 88;
  }

  const reasons = {
    genuine: [
      "Username follows common patterns",
      "Appropriate username length",
      "No suspicious character combinations",
    ],
    fraudulent: [
      "Username contains suspicious patterns",
      "Unusual character combinations detected",
      "Matches known fake account patterns",
    ],
    suspicious: [
      "Username length outside normal range",
      "Some unusual characteristics detected",
    ],
  };

  return { status, confidence, reasons: reasons[status] };
};

// 🤖 Hugging Face Integration
const analyzeWithHuggingFace = async (username, platform) => {
  const HF_KEY = process.env.HF_API_KEY;
  const model = "facebook/bart-large-mnli";

  try {
    const response = await fetch(
      `https://api-inference.huggingface.co/models/${model}`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${HF_KEY}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          inputs: `Determine if the username "${username}" is real, fake, or suspicious on ${platform}.`,
          parameters: { candidate_labels: ["real", "fake", "suspicious"] },
        }),
      }
    );

    const data = await response.json();

    if (!response.ok || !data.labels) {
      console.warn("⚠️ Hugging Face failed, fallback used.");
      return analyzeWithMockLLM(username, platform);
    }

    const topLabel = data.labels[0].toLowerCase();
    const topScore = Math.round(data.scores[0] * 100);

    const statusMap = {
      real: "genuine",
      fake: "fraudulent",
      suspicious: "suspicious",
    };

    const status = statusMap[topLabel] || "suspicious";

    return {
      status,
      confidence: topScore,
      reasons: [
        `Model predicted: ${topLabel} (${topScore}%)`,
        `Platform analyzed: ${platform}`,
      ],
    };
  } catch (error) {
    console.error("❌ Hugging Face API Error:", error.message);
    return analyzeWithMockLLM(username, platform);
  }
};

// 🧩 Analyze Endpoint
app.post("/api/check", async (req, res) => {
  try {
    const { username, platform } = req.body;
    if (!username || !platform)
      return res.status(400).json({ error: "Username and platform required" });

    const analysis = await analyzeWithHuggingFace(username, platform);

    await pool.query(
      "INSERT INTO fraud_checks (username, platform, status, confidence, reasons) VALUES ($1, $2, $3, $4, $5)",
      [
        username,
        platform,
        analysis.status,
        analysis.confidence,
        analysis.reasons,
      ]
    );

    res.json(analysis);
  } catch (error) {
    console.error("❌ /api/check error:", error);
    res.status(500).json({ error: "Internal server error" });
  }
});

// 🕵️‍♂️ History Endpoint
app.get("/api/history", async (req, res) => {
  try {
    const result = await pool.query(
      "SELECT * FROM fraud_checks ORDER BY created_at DESC LIMIT 10"
    );
    res.json(result.rows);
  } catch (error) {
    console.error("❌ /api/history error:", error);
    res.status(500).json({ error: "Internal server error" });
  }
});

// 🔐 CSRF Token Endpoint - GET requests are excluded from CSRF protection
app.get("/api/csrf-token", (req, res) => {
  // This route is safe because GET requests are excluded from CSRF protection
  res.json({ csrfToken: req.csrfToken() });
});

// ❤️ Health Endpoint
app.get("/api/health", async (req, res) => {
  try {
    await pool.query("SELECT 1");
    res.json({ status: "OK", database: "Connected" });
  } catch (error) {
    res.status(500).json({ status: "Error", database: "Disconnected" });
  }
});

// 🚀 Start Server
app.listen(port, () => {
  console.log(`🚀 Server running on port ${port}`);
  console.log(`🔗 Health check: http://localhost:${port}/api/health`);
});
