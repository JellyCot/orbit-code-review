"""Code quality pattern detector."""

import re

QUALITY_PATTERNS = [
    {
        "name": "long_function",
        "pattern": r"(?:def|function|func)\s+\w+.*?(?=\n(?:def|function|func|\Z))",
        "severity": "medium",
        "description": "Function exceeds 50 lines — consider splitting into smaller functions",
        "check": "multiline",
    },
    {
        "name": "deep_nesting",
        "pattern": r"^(?:    ){4,}\S",
        "severity": "medium",
        "description": "Deep nesting detected (>4 levels) — refactor to reduce complexity",
        "check": "line",
    },
    {
        "name": "bare_except",
        "pattern": r"except\s*:",
        "severity": "medium",
        "description": "Bare except clause — catch specific exceptions instead",
        "check": "line",
    },
    {
        "name": "todo_fixme",
        "pattern": r"#\s*(TODO|FIXME|HACK|XXX)\b",
        "severity": "low",
        "description": "Unresolved TODO/FIXME comment found",
        "check": "line",
    },
    {
        "name": "magic_number",
        "pattern": r"(?<![a-zA-Z_\d.])\b(?!0\b|1\b|2\b|10\b)\d{3,}\b(?!\.\d)",
        "severity": "info",
        "description": "Magic number detected — consider extracting to a named constant",
        "check": "line",
    },
    {
        "name": "complex_function",
        "pattern": r"(?:def|function)\s+\w+",
        "severity": "low",
        "description": "Function may have high cyclomatic complexity — review branching logic",
        "check": "complexity",
    },
]


def _check_complexity(code: str) -> list[dict]:
    """Check for functions with too many branches (high cyclomatic complexity)."""
    findings = []
    func_pattern = re.compile(r"(?:def|function)\s+(\w+)")
    branch_pattern = re.compile(r"\b(if|elif|else|for|while|except|and|or|case)\b")

    current_func = None
    func_start = 0
    indent_level = 0

    for i, line in enumerate(code.split("\n"), 1):
        match = func_pattern.search(line)
        if match:
            current_func = match.group(1)
            func_start = i
            indent_level = len(line) - len(line.lstrip())
            branch_count = 0
            continue

        if current_func:
            stripped = line.lstrip()
            if stripped and not line.startswith(" " * (indent_level + 1)) and stripped:
                if branch_count > 10:
                    findings.append({
                        "file": "",
                        "line": func_start,
                        "severity": "medium",
                        "category": "quality",
                        "description": f"Function '{current_func}' has high cyclomatic complexity ({branch_count} branches)",
                        "suggestion": f"Refactor '{current_func}' into smaller functions",
                        "diff_fix": "",
                    })
                current_func = None
                continue

            branch_count += len(branch_pattern.findall(line))

    return findings


def _check_line_length(code: str, max_len: int = 120) -> list[dict]:
    """Check for lines exceeding max length."""
    findings = []
    for i, line in enumerate(code.split("\n"), 1):
        if len(line) > max_len and not line.strip().startswith("#"):
            findings.append({
                "file": "",
                "line": i,
                "severity": "info",
                "category": "quality",
                "description": f"Line exceeds {max_len} characters ({len(line)} chars)",
                "suggestion": "Break long line into multiple lines",
                "diff_fix": "",
            })
    return findings


def detect_quality_issues(code: str) -> list[dict]:
    """Scan code for quality issues."""
    findings = []
    lines = code.split("\n")

    for i, line in enumerate(lines, 1):
        for rule in QUALITY_PATTERNS:
            if rule["check"] == "line":
                if re.search(rule["pattern"], line):
                    findings.append({
                        "file": "",
                        "line": i,
                        "severity": rule["severity"],
                        "category": "quality",
                        "description": rule["description"],
                        "suggestion": f"Review line {i}: {line.strip()[:60]}",
                        "diff_fix": "",
                    })

    findings.extend(_check_complexity(code))
    findings.extend(_check_line_length(code))

    return findings
