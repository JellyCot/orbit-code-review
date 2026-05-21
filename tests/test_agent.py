"""Tests for orbit-code-review agent."""

import pytest
from code_review.agent import CodeReviewAgent
from code_review.models import ReviewRequest
from code_review.parsers.diff_parser import parse_diff, extract_changed_lines
from code_review.analyzers.security import detect_security_issues
from code_review.analyzers.performance import detect_performance_issues
from code_review.analyzers.quality import detect_quality_issues


@pytest.mark.asyncio
async def test_agent_mock_mode():
    agent = CodeReviewAgent()
    assert agent.client.mock_mode is True

    request = ReviewRequest(code='x = "hello"', filename="test.py")
    report, markdown = await agent.review(request)
    assert report is not None
    assert isinstance(report.summary, str)


@pytest.mark.asyncio
async def test_agent_review_finds_issues():
    agent = CodeReviewAgent()
    code = '''password = "admin123"
eval(user_input)
for i in items:
    for j in items:
        pass'''
    request = ReviewRequest(code=code, filename="test.py")
    report, markdown = await agent.review(request)
    assert len(report.findings) >= 2


@pytest.mark.asyncio
async def test_agent_diff_review():
    agent = CodeReviewAgent()
    diff = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,3 +1,6 @@
 import os
+password = "secret123"
+eval(user_input)
 x = 1
 y = 2"""
    request = ReviewRequest(code=diff, filename="app.py")
    report, markdown = await agent.review(request)
    assert len(report.findings) >= 1
    # Diff findings should have file info
    for f in report.findings:
        assert f.file != ""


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


def test_quality_detection_bare_except():
    code = """try:
    pass
except:
    pass"""
    findings = detect_quality_issues(code)
    assert any("bare except" in f["description"].lower() for f in findings)


def test_quality_detection_deep_nesting():
    code = """if a:
    if b:
        if c:
            if d:
                if e:
                    x = 1"""
    findings = detect_quality_issues(code)
    assert any("nesting" in f["description"].lower() for f in findings)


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


def test_extract_changed_lines():
    diff = """diff --git a/app.py b/app.py
--- a/app.py
+++ b/app.py
@@ -1,3 +1,5 @@
 import os
+import sys
+password = "secret"
 x = 1
 y = 2"""
    lines = extract_changed_lines(diff)
    assert len(lines) == 2
    assert lines[0]["content"] == "import sys"
    assert lines[1]["content"] == 'password = "secret"'


@pytest.mark.asyncio
async def test_agent_prompt_selection():
    agent = CodeReviewAgent()
    # Security-related filename
    req = ReviewRequest(code="x = 1", filename="auth.py")
    prompt = agent._select_prompt(req)
    assert "security" in prompt.lower() or "Security" in prompt

    # Performance-related code
    req = ReviewRequest(code="for i in loop: cache.get(i)", filename="data.py")
    prompt = agent._select_prompt(req)
    assert "performance" in prompt.lower() or "Performance" in prompt
