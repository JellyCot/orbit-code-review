"""Performance issue pattern detector."""

import re

PERFORMANCE_PATTERNS = [
    {
        "name": "nested_loop",
        "pattern": r'for\s+.*\s+in\s+.*:\s*\n\s+for\s+',
        "severity": "high",
        "description": "Nested loops detected — potential O(n²) complexity",
    },
    {
        "name": "string_concat_loop",
        "pattern": r'for\s+.*:\s*\n\s*.*\+=\s*["\']',
        "severity": "medium",
        "description": "String concatenation in loop — use join() instead",
    },
    {
        "name": "global_import_in_loop",
        "pattern": r'for\s+.*:\s*\n\s*(import|from)\s+',
        "severity": "low",
        "description": "Import inside loop — move to module level",
    },
    {
        "name": "unused_variable",
        "pattern": r'=\s*\[.*\s+for\s+.*\s+in\s+.*\]\s*$',
        "severity": "info",
        "description": "List comprehension result may not be used — consider generator",
    },
]


def detect_performance_issues(code: str) -> list[dict]:
    """Scan code for known performance anti-patterns."""
    findings = []
    lines = code.split("\n")
    for i, line in enumerate(lines):
        for rule in PERFORMANCE_PATTERNS:
            context = "\n".join(lines[max(0, i - 1):i + 3])
            if re.search(rule["pattern"], context, re.MULTILINE):
                findings.append({
                    "file": "",
                    "line": i + 1,
                    "severity": rule["severity"],
                    "category": "performance",
                    "description": rule["description"],
                    "suggestion": f"Review around line {i + 1}",
                    "diff_fix": "",
                })
    return findings
