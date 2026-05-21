"""Core code review agent."""

import json
from .client import MiMoClient
from .models import ReviewReport, Finding, ReviewRequest, Severity, ReviewCategory
from .prompts.system import SYSTEM_PROMPT
from .analyzers.security import detect_security_issues
from .analyzers.performance import detect_performance_issues
from .formatters.markdown import format_report


class CodeReviewAgent:
    """AI-powered code review agent using LLM + pattern matching."""

    def __init__(self, client: MiMoClient | None = None):
        self.client = client or MiMoClient()

    async def review(self, request: ReviewRequest) -> tuple[ReviewReport, str]:
        """Run full code review pipeline. Returns (report, markdown)."""
        pattern_findings = self._pattern_scan(request.code)
        llm_findings, summary, stats = await self._llm_review(request)
        all_findings = pattern_findings + llm_findings
        all_findings.sort(key=lambda f: list(Severity).index(f.severity))

        report = ReviewReport(
            summary=summary,
            findings=all_findings,
            stats=stats,
        )
        markdown = format_report(report)
        return report, markdown

    async def review_stream(self, request: ReviewRequest):
        """Stream the review report as markdown chunks."""
        pattern_findings = self._pattern_scan(request.code)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Review this code:\n\n```\n{request.code}\n```\n\nFilename: {request.filename}"},
        ]

        full_response = ""
        async for chunk in self.client.chat_stream(messages):
            full_response += chunk
            yield chunk

        llm_findings = self._parse_llm_response(full_response)
        all_findings = pattern_findings + llm_findings

        if all_findings:
            report = ReviewReport(
                summary=full_response[:200] if full_response else "Review complete.",
                findings=all_findings,
                stats={"files_reviewed": 1, "issues_found": len(all_findings)},
            )
            yield "\n\n---\n\n" + format_report(report)

    def _pattern_scan(self, code: str) -> list[Finding]:
        """Run static pattern-based analysis."""
        findings = []
        for f in detect_security_issues(code):
            findings.append(Finding(**f))
        for f in detect_performance_issues(code):
            findings.append(Finding(**f))
        return findings

    async def _llm_review(self, request: ReviewRequest) -> tuple[list[Finding], str, dict]:
        """Run LLM-based review."""
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Review this code:\n\n```\n{request.code}\n```\n\nFilename: {request.filename}"},
        ]

        try:
            result = await self.client.structured_output(messages, schema={})
            summary = result.get("summary", "Review complete.")
            stats = result.get("stats", {})
            findings = []
            for f in result.get("findings", []):
                try:
                    findings.append(Finding(**f))
                except Exception:
                    continue
            return findings, summary, stats
        except Exception:
            return [], "Review completed with pattern-based analysis only.", {}

    def _parse_llm_response(self, text: str) -> list[Finding]:
        """Try to extract findings from raw LLM text response."""
        try:
            data = json.loads(text)
            findings = []
            for f in data.get("findings", []):
                try:
                    findings.append(Finding(**f))
                except Exception:
                    continue
            return findings
        except json.JSONDecodeError:
            return []
