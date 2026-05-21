"""Security vulnerability pattern detector."""

import re

SECURITY_PATTERNS = [
    {
        "name": "sql_injection",
        "pattern": r'(execute|query|raw)\s*\(\s*["\'].*(%s|%\(|\{|\+)',
        "severity": "critical",
        "description": "Potential SQL injection: string concatenation in SQL query",
    },
    {
        "name": "hardcoded_secret",
        "pattern": r'(password|secret|api_key|token)\s*=\s*["\'][^"\']+["\']',
        "severity": "high",
        "description": "Hardcoded secret detected",
    },
    {
        "name": "eval_usage",
        "pattern": r'\beval\s*\(',
        "severity": "critical",
        "description": "Use of eval() can lead to code injection",
    },
    {
        "name": "xss_innerhtml",
        "pattern": r'\.innerHTML\s*=',
        "severity": "high",
        "description": "Direct innerHTML assignment may cause XSS",
    },
    {
        "name": "pickle_load",
        "pattern": r'pickle\.loads?\s*\(',
        "severity": "high",
        "description": "Deserializing untrusted data with pickle is unsafe",
    },
    {
        "name": "subprocess_shell",
        "pattern": r'subprocess\.\w+\(.*shell\s*=\s*True',
        "severity": "high",
        "description": "Shell=True in subprocess can lead to command injection",
    },
    {
        "name": "path_traversal",
        "pattern": r'open\s*\(.*\+',
        "severity": "medium",
        "description": "Potential path traversal with string concatenation in file open",
    },
]


def detect_security_issues(code: str) -> list[dict]:
    """Scan code for known security vulnerability patterns."""
    findings = []
    for i, line in enumerate(code.split("\n"), 1):
        for rule in SECURITY_PATTERNS:
            if re.search(rule["pattern"], line, re.IGNORECASE):
                findings.append({
                    "file": "",
                    "line": i,
                    "severity": rule["severity"],
                    "category": "security",
                    "description": rule["description"],
                    "suggestion": f"Review line {i}: {line.strip()}",
                    "diff_fix": "",
                })
    return findings
