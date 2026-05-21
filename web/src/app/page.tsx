"use client";

import { useState } from "react";
import { CodeInput } from "@/components/CodeInput";
import { ReviewResults } from "@/components/ReviewResults";

export default function Home() {
  const [results, setResults] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [streaming, setStreaming] = useState("");
  const [mode, setMode] = useState<"sync" | "stream">("sync");

  const handleReview = async (code: string, filename: string) => {
    setLoading(true);
    setResults(null);
    setStreaming("");

    if (mode === "stream") {
      const resp = await fetch("/api/review/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, filename }),
      });
      const reader = resp.body?.getReader();
      const decoder = new TextDecoder();
      let text = "";
      while (reader) {
        const { done, value } = await reader.read();
        if (done) break;
        text += decoder.decode(value, { stream: true });
        setStreaming(text);
      }
      setLoading(false);
    } else {
      const resp = await fetch("/api/review", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code, filename }),
      });
      const data = await resp.json();
      setResults(data);
      setLoading(false);
    }
  };

  return (
    <main style={{ maxWidth: 1200, margin: "0 auto", padding: "2rem" }}>
      <h1 style={{ fontSize: "2rem", marginBottom: "0.5rem" }}>orbit-code-review</h1>
      <p style={{ color: "#888", marginBottom: "2rem" }}>
        AI-powered code review agent — paste your code or diff, get instant analysis.
      </p>

      <div style={{ marginBottom: "1rem", display: "flex", gap: "0.5rem" }}>
        <button
          onClick={() => setMode("sync")}
          style={{
            padding: "0.4rem 1rem",
            background: mode === "sync" ? "#3b82f6" : "#333",
            color: "white",
            border: "none",
            borderRadius: 6,
            cursor: "pointer",
          }}
        >
          Standard Review
        </button>
        <button
          onClick={() => setMode("stream")}
          style={{
            padding: "0.4rem 1rem",
            background: mode === "stream" ? "#3b82f6" : "#333",
            color: "white",
            border: "none",
            borderRadius: 6,
            cursor: "pointer",
          }}
        >
          Streaming Review
        </button>
      </div>

      <CodeInput onSubmit={handleReview} loading={loading} />

      {streaming && <ReviewResults markdown={streaming} />}
      {results && <ReviewResults data={results} />}
    </main>
  );
}
