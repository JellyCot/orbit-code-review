"""Core code review agent."""

import json
from .client import MiMoClient
from .models import ReviewReport, Finding, ReviewRequest, Severity, ReviewCategory
from .prompts.system import SYSTEM_PROMPT, SECURITY_PROMPT, PERFORMANCE_PROMPT, QUALITY_PROMPT
from .analyzers.security import detect_security_issues
from .analyzers.performance import detect_performance_issues
from .analyzers.quality import detect_quality_issues
from .parsers.diff_parser import parse_diff, extract_changed_lines
from .formatters.markdown import format_report


class CodeReviewAgent:
    """AI-powered code review agent using LLM + pattern matching."""

    def __init__(self, client: MiMoClient | None = None):
        self.client = client or MiMoClient()

    async def review(self, request: ReviewRequest) -> tuple[ReviewReport, str]:
        """Run full code review pipeline. Returns (report, markdown)."""
        pattern_findings = self._pattern_scan(request.code, request.filename)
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
        pattern_findings = self._pattern_scan(request.code, request.filename)

        prompt = self._select_prompt(request)
        messages = [
            {"role": "system", "content": prompt},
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

    def _pattern_scan(self, code: str, filename: str = "") -> list[Finding]:
        """Run static pattern-based analysis with optional diff awareness."""
        findings = []

        # If code looks like a diff, extract only changed lines for analysis
        if code.startswith("diff --git"):
            changed = extract_changed_lines(code)
            analysis_code = "\n".join(c["content"] for c in changed)
            files = parse_diff(code)
            for f in files:
                for c in detect_security_issues(f["changes"]):
                    c["file"] = f["file"]
                    findings.append(Finding(**c))
                for c in detect_performance_issues(f["changes"]):
                    c["file"] = f["file"]
                    findings.append(Finding(**c))
                for c in detect_quality_issues(f["changes"]):
                    c["file"] = f["file"]
                    findings.append(Finding(**c))
        else:
            for f in detect_security_issues(code):
                f["file"] = filename
                findings.append(Finding(**f))
            for f in detect_performance_issues(code):
                f["file"] = filename
                findings.append(Finding(**f))
            for f in detect_quality_issues(code):
                f["file"] = filename
                findings.append(Finding(**f))

        return findings

    def _select_prompt(self, request: ReviewRequest) -> str:
        """Select the most appropriate system prompt based on filename/code."""
        lower = (request.filename + " " + request.code).lower()
        if any(kw in lower for kw in ["sql", "auth", "password", "token", "secret", "eval", "exec"]):
            return SECURITY_PROMPT
        if any(kw in lower for kw in ["loop", "query", "cache", "async", "await", "performance"]):
            return PERFORMANCE_PROMPT
        if any(kw in lower for kw in ["class", "function", "def ", "complex", "refactor"]):
            return QUALITY_PROMPT
        return SYSTEM_PROMPT

    async def _llm_review(self, request: ReviewRequest) -> tuple[list[Finding], str, dict]:
        """Run LLM-based review."""
        prompt = self._select_prompt(request)
        messages = [
            {"role": "system", "content": prompt},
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
