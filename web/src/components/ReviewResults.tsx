"use client";

export function ReviewResults({ data, markdown }: { data?: any; markdown?: string }) {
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

  return (
    <div>
      <div style={{ marginBottom: "1rem", padding: "1rem", background: "#1a1a1a", borderRadius: 8, border: "1px solid #333" }}>
        <p style={{ margin: 0, color: "#ccc" }}>{report.summary}</p>
        <p style={{ margin: "0.5rem 0 0", fontSize: "0.8rem", color: "#666" }}>
          Model: {model} | Tokens: {tokens_used} | Issues: {report.findings.length}
        </p>
      </div>

      {report.findings.length === 0 ? (
        <p style={{ color: "#22c55e" }}>No issues found.</p>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
          {report.findings.map((f: any, i: number) => (
            <div
              key={i}
              style={{
                padding: "1rem",
                background: "#1a1a1a",
                borderLeft: `4px solid ${severityColor[f.severity] || "#888"}`,
                borderRadius: 6,
              }}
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
              </div>
              <p style={{ margin: "0 0 0.5rem", color: "#e0e0e0" }}>{f.description}</p>
              <p style={{ margin: 0, fontSize: "0.85rem", color: "#aaa" }}>{f.suggestion}</p>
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
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
