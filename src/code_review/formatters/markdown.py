"""Markdown report formatter."""

from ..models import ReviewReport


def format_report(report: ReviewReport) -> str:
    """Convert a ReviewReport to a readable markdown string."""
    severity_emoji = {
        "critical": "CRITICAL",
        "high": "HIGH",
        "medium": "MEDIUM",
        "low": "LOW",
        "info": "INFO",
    }

    lines = [f"## Code Review Report\n"]
    lines.append(f"**Summary:** {report.summary}\n")

    if report.stats:
        lines.append("### Stats\n")
        for k, v in report.stats.items():
            lines.append(f"- **{k}:** {v}")
        lines.append("")

    if not report.findings:
        lines.append("No issues found.\n")
        return "\n".join(lines)

    lines.append(f"### Findings ({len(report.findings)})\n")
    lines.append("| # | Severity | Category | File | Line | Description |")
    lines.append("|---|----------|----------|------|------|-------------|")

    for i, f in enumerate(report.findings, 1):
        sev = severity_emoji.get(f.severity, f.severity)
        lines.append(
            f"| {i} | {sev} | {f.category} | `{f.file}` | {f.line} | {f.description} |"
        )

    lines.append("")

    for i, f in enumerate(report.findings, 1):
        lines.append(f"#### {i}. [{f.severity.upper()}] {f.description}\n")
        lines.append(f"**File:** `{f.file}` **Line:** {f.line}\n")
        lines.append(f"**Suggestion:** {f.suggestion}\n")
        if f.diff_fix:
            lines.append(f"**Fix:**\n```diff\n{f.diff_fix}\n```\n")

    return "\n".join(lines)
