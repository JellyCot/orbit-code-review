"""Tests for diff parser module."""

from code_review.parsers.diff_parser import parse_diff, extract_changed_lines


SAMPLE_DIFF = """diff --git a/src/app.py b/src/app.py
--- a/src/app.py
+++ b/src/app.py
@@ -10,6 +10,8 @@ import os
 def process(data):
+    password = "secret123"
+    eval(data)
     return data

diff --git a/tests/test_app.py b/tests/test_app.py
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -1,3 +1,5 @@
 import pytest
+from app import process
+assert process("test") == "test"
"""


def test_parse_diff_multiple_files():
    files = parse_diff(SAMPLE_DIFF)
    assert len(files) == 2
    assert files[0]["file"] == "src/app.py"
    assert files[1]["file"] == "tests/test_app.py"


def test_parse_diff_single_file():
    diff = """diff --git a/config.py b/config.py
--- a/config.py
+++ b/config.py
@@ -1 +1,2 @@
-DEBUG = False
+DEBUG = True
+PORT = 8080"""
    files = parse_diff(diff)
    assert len(files) == 1
    assert files[0]["file"] == "config.py"


def test_parse_diff_empty():
    files = parse_diff("")
    assert files == []


def test_extract_changed_lines_multi_file():
    lines = extract_changed_lines(SAMPLE_DIFF)
    assert len(lines) >= 4
    files = set(l["file"] for l in lines)
    assert "src/app.py" in files
    assert "tests/test_app.py" in files


def test_extract_changed_lines_line_numbers():
    diff = """diff --git a/a.py b/a.py
--- a/a.py
+++ b/a.py
@@ -5,3 +5,5 @@
 x = 1
+y = 2
+z = 3
 w = 4"""
    lines = extract_changed_lines(diff)
    assert len(lines) == 2
    assert lines[0]["line"] == 6
    assert lines[1]["line"] == 7
