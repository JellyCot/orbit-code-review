"use client";

import { useState } from "react";

export function CodeInput({ onSubmit, loading }: { onSubmit: (code: string, filename: string) => void; loading: boolean }) {
  const [code, setCode] = useState("");
  const [filename, setFilename] = useState("example.py");

  return (
    <div style={{ marginBottom: "2rem" }}>
      <input
        type="text"
        value={filename}
        onChange={(e) => setFilename(e.target.value)}
        placeholder="filename.py"
        style={{
          width: "100%",
          padding: "0.5rem",
          marginBottom: "0.5rem",
          background: "#1a1a1a",
          color: "#e0e0e0",
          border: "1px solid #333",
          borderRadius: 6,
          fontFamily: "monospace",
        }}
      />
      <textarea
        value={code}
        onChange={(e) => setCode(e.target.value)}
        placeholder="Paste your code or git diff here..."
        rows={20}
        style={{
          width: "100%",
          padding: "1rem",
          background: "#1a1a1a",
          color: "#e0e0e0",
          border: "1px solid #333",
          borderRadius: 6,
          fontFamily: "monospace",
          fontSize: "0.9rem",
          resize: "vertical",
          boxSizing: "border-box",
        }}
      />
      <button
        onClick={() => onSubmit(code, filename)}
        disabled={loading || !code.trim()}
        style={{
          marginTop: "0.5rem",
          padding: "0.6rem 2rem",
          background: loading ? "#555" : "#3b82f6",
          color: "white",
          border: "none",
          borderRadius: 6,
          cursor: loading ? "not-allowed" : "pointer",
          fontSize: "1rem",
        }}
      >
        {loading ? "Reviewing..." : "Review Code"}
      </button>
    </div>
  );
}
