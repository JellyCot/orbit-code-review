"""Tests for orbit-code-review agent."""

import pytest
from code_review.agent import CodeReviewAgent
from code_review.models import ReviewRequest
from code_review.parsers.diff_parser import parse_diff
from code_review.analyzers.security import detect_security_issues
from code_review.analyzers.performance import detect_performance_issues


@pytest.mark.asyncio
async def test_agent_mock_mode():
    agent = CodeReviewAgent()
    assert agent.client.mock_mode is True

    request = ReviewRequest(code='x = "hello"', filename="test.py")
    report, markdown = await agent.review(request)
    assert report is not None
    assert isinstance(report.summary, str)


def test_security_detection():
    code = 'password = "admin123"\neval(user_input)'
    findings = detect_security_issues(code)
    assert len(findings) >= 2
    severities = [f["severity"] for f in findings]
    assert "critical" in severities or "high" in severities


def test_performance_detection():
    code = """for i in items:
    for j in items:
        pass"""
    findings = detect_performance_issues(code)
    assert len(findings) >= 1


def test_diff_parser():
    diff = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,3 +1,4 @@
 import os
+import sys
 x = 1
 y = 2"""
    files = parse_diff(diff)
    assert len(files) == 1
    assert files[0]["file"] == "app.py"
