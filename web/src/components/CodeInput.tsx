"use client";

import { useState, useRef } from "react";

export function CodeInput({ onSubmit, loading }: { onSubmit: (code: string, filename: string) => void; loading: boolean }) {
  const [code, setCode] = useState("");
  const [filename, setFilename] = useState("example.py");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const lineCount = code.split("\n").length;

  return (
    <div style={{ marginBottom: "2rem" }}>
      <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.5rem" }}>
        <input
          type="text"
          value={filename}
          onChange={(e) => setFilename(e.target.value)}
          placeholder="filename.py"
          style={{
            flex: 1,
            padding: "0.5rem",
            background: "#1a1a1a",
            color: "#e0e0e0",
            border: "1px solid #333",
            borderRadius: 6,
            fontFamily: "monospace",
          }}
        />
        <span style={{
          padding: "0.5rem 0.8rem",
          background: "#1a1a1a",
          color: "#666",
          border: "1px solid #333",
          borderRadius: 6,
          fontSize: "0.8rem",
          fontFamily: "monospace",
        }}>
          {lineCount} lines
        </span>
      </div>

      <div style={{ position: "relative" }}>
        <div style={{
          position: "absolute",
          left: 0,
          top: 0,
          bottom: 0,
          width: "3rem",
          background: "#111",
          borderRight: "1px solid #333",
          borderRadius: "6px 0 0 6px",
          padding: "1rem 0",
          overflow: "hidden",
          userSelect: "none",
        }}>
          {Array.from({ length: lineCount }, (_, i) => (
            <div key={i} style={{
              fontFamily: "monospace",
              fontSize: "0.9rem",
              lineHeight: 1.5,
              textAlign: "right",
              paddingRight: "0.5rem",
              color: "#555",
            }}>
              {i + 1}
            </div>
          ))}
        </div>
        <textarea
          ref={textareaRef}
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="Paste your code or git diff here..."
          rows={20}
          style={{
            width: "100%",
            padding: "1rem 1rem 1rem 3.5rem",
            background: "#1a1a1a",
            color: "#e0e0e0",
            border: "1px solid #333",
            borderRadius: 6,
            fontFamily: "monospace",
            fontSize: "0.9rem",
            resize: "vertical",
            boxSizing: "border-box",
            lineHeight: 1.5,
          }}
        />
      </div>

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
