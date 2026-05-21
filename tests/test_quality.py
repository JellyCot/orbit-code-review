"""Tests for quality analyzer."""

from code_review.analyzers.quality import detect_quality_issues


def test_bare_except():
    code = """try:
    x = 1
except:
    pass"""
    findings = detect_quality_issues(code)
    assert any("bare except" in f["description"].lower() for f in findings)


def test_deep_nesting():
    code = """if a:
    if b:
        if c:
            if d:
                x = 1"""
    findings = detect_quality_issues(code)
    assert any("nesting" in f["description"].lower() for f in findings)


def test_todo_fixme():
    code = """# TODO: fix this later
x = 1
# FIXME: broken
y = 2"""
    findings = detect_quality_issues(code)
    todo_findings = [f for f in findings if "todo" in f["description"].lower() or "fixme" in f["description"].lower()]
    assert len(todo_findings) >= 2


def test_line_too_long():
    code = "x = " + '"' + "a" * 150 + '"'
    findings = detect_quality_issues(code)
    long_line = [f for f in findings if "exceeds" in f["description"].lower()]
    assert len(long_line) >= 1


def test_clean_code():
    code = """def process(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result"""
    findings = detect_quality_issues(code)
    # Should have no critical/high issues
    severe = [f for f in findings if f["severity"] in ("critical", "high")]
    assert len(severe) == 0


def test_high_complexity():
    code = """def complex_func(x):
    if x > 0:
        for i in range(x):
            if i % 2 == 0:
                if i > 10:
                    while i > 5:
                        i -= 1
                    for j in range(i):
                        if j > 3:
                            pass
                        elif j > 2:
                            pass
                        else:
                            pass
                        or_val = True or False
                        and_val = True and False"""
    findings = detect_quality_issues(code)
    complexity = [f for f in findings if "cyclomatic" in f["description"].lower() or "complexity" in f["description"].lower()]
    assert len(complexity) >= 1
