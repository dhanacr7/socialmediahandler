import { useState, useEffect } from "react";
import InputForm from "../components/InputForm";
import ResultCard from "../components/ResultCard";
import HistoryList from "../components/HistoryList";

export default function Home() {
  const [result, setResult] = useState(null);

  useEffect(() => {
    // Floating Hexagons
    const container = document.querySelector(".floating-hexagons");
    if (container) {
      for (let i = 0; i < 8; i++) {
        const hex = document.createElement("div");
        hex.className = "floating-hex";
        hex.style.left = `${Math.random() * 100}%`;
        hex.style.top = `${Math.random() * 100}%`;
        hex.style.animationDelay = `${Math.random() * 15}s`;
        container.appendChild(hex);
      }
    }

    // Data Lines
    const dataContainer = document.querySelector(".data-lines");
    if (dataContainer) {
      for (let i = 0; i < 12; i++) {
        const line = document.createElement("div");
        line.className = "data-line";
        line.style.left = `${Math.random() * 100}%`;
        line.style.animationDelay = `${Math.random() * 4}s`;
        dataContainer.appendChild(line);
      }
    }

    // Cyber Glows
    const glowContainer = document.querySelector(".cyber-glow-container");
    if (glowContainer) {
      const glows = [
        { left: "10%", top: "20%", delay: "0s" },
        { left: "80%", top: "60%", delay: "4s" },
        { left: "30%", top: "80%", delay: "8s" },
      ];
      glows.forEach((glow) => {
        const glowEl = document.createElement("div");
        glowEl.className = "cyber-glow";
        glowEl.style.left = glow.left;
        glowEl.style.top = glow.top;
        glowEl.style.animationDelay = glow.delay;
        glowContainer.appendChild(glowEl);
      });
    }

    // Binary Rain
    const binaryContainer = document.querySelector(".binary-rain-container");
    if (binaryContainer) {
      for (let i = 0; i < 25; i++) {
        const binary = document.createElement("div");
        binary.className = "binary-rain";
        binary.style.left = `${Math.random() * 100}%`;
        binary.style.animationDelay = `${Math.random() * 10}s`;
        binary.style.animationDuration = `${8 + Math.random() * 8}s`;
        binary.textContent = Math.random() > 0.5 ? "1" : "0";
        binaryContainer.appendChild(binary);
      }
    }
  }, []);

  return (
    <div className="relative min-h-screen flex flex-col justify-center items-center overflow-hidden cyber-dark-bg text-white">
      {/* Animated Grid Background */}
      <div className="enhanced-grid absolute inset-0"></div>

      {/* Animated Effects */}
      <div className="floating-hexagons absolute inset-0 pointer-events-none"></div>
      <div className="data-lines absolute inset-0 pointer-events-none"></div>
      <div className="cyber-glow-container absolute inset-0 pointer-events-none"></div>
      <div className="binary-rain-container absolute inset-0 pointer-events-none"></div>

      {/* Subtle Scan Lines */}
      <div className="subtle-scanlines absolute inset-0 pointer-events-none"></div>

      {/* Main Content */}
      <div className="relative z-10 w-full max-w-6xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="subtle-header text-5xl md:text-7xl font-black mb-2 font-orbitron tracking-tighter">
            Team ARC’s
          </h1>
          <h2 className="subtle-subheader text-xl md:text-2xl font-rajdhani mb-6 tracking-widest">
            FAKE PROFILE DETECTOR
          </h2>
          <div className="w-32 h-1 bg-gradient-to-r from-transparent via-blue-400 to-transparent mx-auto mb-2 opacity-60"></div>
          <p className="text-blue-300/70 text-sm font-rajdhani font-medium tracking-wide">
            Advanced Cyber Intelligence System
          </p>
        </div>

        {/* Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">
          {/* Input Form */}
          <div className="lg:col-span-1 flex justify-center">
            <InputForm setResult={setResult} />
          </div>

          {/* Results + History */}
          <div className="lg:col-span-3">
            <ResultCard result={result} />
            <HistoryList />
          </div>
        </div>
      </div>
    </div>
  );
}
