"use client";

import { useState } from "react";

interface Finding {
  file: string;
  line: number;
  severity: string;
  category: string;
  description: string;
  suggestion: string;
  diff_fix?: string;
}

interface ReviewData {
  report: {
    summary: string;
    findings: Finding[];
    stats: Record<string, unknown>;
  };
  tokens_used: number;
  model: string;
}

export function ReviewResults({ data, markdown }: { data?: ReviewData; markdown?: string }) {
  const [filter, setFilter] = useState<string>("all");
  const [expanded, setExpanded] = useState<Record<number, boolean>>({});

  if (markdown) {
    return (
      <div style={{
        padding: "1.5rem",
        background: "#1a1a1a",
        border: "1px solid #333",
        borderRadius: 8,
        whiteSpace: "pre-wrap",
        fontFamily: "monospace",
        fontSize: "0.85rem",
        lineHeight: 1.6,
      }}>
        {markdown}
      </div>
    );
  }

  if (!data) return null;
  const { report, tokens_used, model } = data;

  const severityColor: Record<string, string> = {
    critical: "#ef4444",
    high: "#f97316",
    medium: "#eab308",
    low: "#3b82f6",
    info: "#888",
  };

  const filteredFindings = filter === "all"
    ? report.findings
    : report.findings.filter(f => f.severity === filter);

  const severityCounts = report.findings.reduce((acc, f) => {
    acc[f.severity] = (acc[f.severity] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const toggleExpand = (i: number) => {
    setExpanded(prev => ({ ...prev, [i]: !prev[i] }));
  };

  return (
    <div>
      <div style={{ marginBottom: "1rem", padding: "1rem", background: "#1a1a1a", borderRadius: 8, border: "1px solid #333" }}>
        <p style={{ margin: 0, color: "#ccc" }}>{report.summary}</p>
        <p style={{ margin: "0.5rem 0 0", fontSize: "0.8rem", color: "#666" }}>
          Model: {model} | Tokens: {tokens_used} | Issues: {report.findings.length}
        </p>
      </div>

      {report.findings.length > 0 && (
        <div style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem", flexWrap: "wrap" }}>
          <button
            onClick={() => setFilter("all")}
            style={{
              padding: "0.3rem 0.8rem",
              background: filter === "all" ? "#3b82f6" : "#333",
              color: "white",
              border: "none",
              borderRadius: 4,
              cursor: "pointer",
              fontSize: "0.8rem",
            }}
          >
            All ({report.findings.length})
          </button>
          {Object.entries(severityCounts).map(([sev, count]) => (
            <button
              key={sev}
              onClick={() => setFilter(sev)}
              style={{
                padding: "0.3rem 0.8rem",
                background: filter === sev ? severityColor[sev] : "#333",
                color: "white",
                border: "none",
                borderRadius: 4,
                cursor: "pointer",
                fontSize: "0.8rem",
              }}
            >
              {sev.toUpperCase()} ({count})
            </button>
          ))}
        </div>
      )}

      {filteredFindings.length === 0 ? (
        <p style={{ color: "#22c55e" }}>No issues found.</p>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          {filteredFindings.map((f, i) => (
            <div
              key={i}
              style={{
                padding: "1rem",
                background: "#1a1a1a",
                borderLeft: `4px solid ${severityColor[f.severity] || "#888"}`,
                borderRadius: 6,
                cursor: "pointer",
              }}
              onClick={() => toggleExpand(i)}
            >
              <div style={{ display: "flex", gap: "0.5rem", marginBottom: "0.5rem", alignItems: "center" }}>
                <span style={{
                  padding: "0.15rem 0.5rem",
                  background: severityColor[f.severity] || "#888",
                  color: "white",
                  borderRadius: 4,
                  fontSize: "0.75rem",
                  fontWeight: "bold",
                }}>
                  {f.severity.toUpperCase()}
                </span>
                <span style={{ fontSize: "0.8rem", color: "#888" }}>{f.category}</span>
                <span style={{ fontSize: "0.8rem", color: "#666" }}>{f.file}:{f.line}</span>
                <span style={{ marginLeft: "auto", fontSize: "0.75rem", color: "#555" }}>
                  {expanded[i] ? "▼" : "▶"}
                </span>
              </div>
              <p style={{ margin: "0 0 0.5rem", color: "#e0e0e0" }}>{f.description}</p>
              {expanded[i] && (
                <>
                  <p style={{ margin: "0.5rem 0", fontSize: "0.85rem", color: "#aaa" }}>
                    <strong>Suggestion:</strong> {f.suggestion}
                  </p>
                  {f.diff_fix && (
                    <pre style={{
                      marginTop: "0.5rem",
                      padding: "0.75rem",
                      background: "#0d1117",
                      borderRadius: 4,
                      fontSize: "0.8rem",
                      overflow: "auto",
                    }}>
                      {f.diff_fix}
                    </pre>
                  )}
                </>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
