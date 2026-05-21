"""Git diff parser."""

import re


def parse_diff(diff_text: str) -> list[dict]:
    """Parse a unified diff into structured file changes."""
    files = []
    current_file = None
    current_lines = []

    for line in diff_text.split("\n"):
        if line.startswith("diff --git"):
            if current_file:
                files.append({"file": current_file, "changes": "\n".join(current_lines)})
            match = re.search(r"b/(.+)$", line)
            current_file = match.group(1) if match else "unknown"
            current_lines = [line]
        elif current_file:
            current_lines.append(line)

    if current_file:
        files.append({"file": current_file, "changes": "\n".join(current_lines)})

    return files


def extract_changed_lines(diff_text: str) -> list[dict]:
    """Extract only the added/changed lines from a diff with line numbers."""
    results = []
    current_file = ""
    line_num = 0

    for line in diff_text.split("\n"):
        if line.startswith("diff --git"):
            match = re.search(r"b/(.+)$", line)
            current_file = match.group(1) if match else "unknown"
            line_num = 0
        elif line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            if match:
                line_num = int(match.group(1))
        elif line.startswith("+") and not line.startswith("+++"):
            results.append({"file": current_file, "line": line_num, "content": line[1:]})
            line_num += 1
        elif line.startswith("-") and not line.startswith("---"):
            pass  # removed line, skip line_num increment
        else:
            line_num += 1

    return results
