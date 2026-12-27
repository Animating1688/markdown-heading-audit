#!/usr/bin/env python3
"""Offline audit of Markdown heading structure."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.*?)\s*$")


@dataclass
class Issue:
    file: str
    line: int
    code: str
    message: str


@dataclass
class Report:
    root: str
    files_scanned: int = 0
    headings_found: int = 0
    issues: list[Issue] = field(default_factory=list)


def audit_file(path: Path) -> Report:
    report = Report(root=str(path), files_scanned=1)
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    in_fence = False
    fence_char = ""
    prev_level: int | None = None
    seen_h1 = False
    seen_texts: dict[str, int] = {}
    for line_number, line in enumerate(lines, start=1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
                continue
            if marker == fence_char:
                in_fence = False
                continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if not match:
            continue
        report.headings_found += 1
        level = len(match.group(1))
        text = match.group(2).strip()
        if not text:
            report.issues.append(
                Issue(str(path), line_number, "empty-heading", "标题内容为空")
            )
            continue
        if level == 1:
            if seen_h1:
                report.issues.append(
                    Issue(str(path), line_number, "multiple-h1", "文档中出现多个一级标题")
                )
            seen_h1 = True
        if prev_level is not None and level > prev_level + 1:
            report.issues.append(
                Issue(
                    str(path),
                    line_number,
                    "skipped-level",
                    f"标题层级从 H{prev_level} 跳到 H{level}",
                )
            )
        prev_level = level
        normalized = text.casefold()
        if normalized in seen_texts:
            report.issues.append(
                Issue(
                    str(path),
                    line_number,
                    "duplicate-heading",
                    f"标题与第 {seen_texts[normalized]} 行重复",
                )
            )
        else:
            seen_texts[normalized] = line_number
    return report


def audit(root: Path) -> Report:
    report = Report(root=str(root))
    files = [root] if root.is_file() else sorted(root.rglob("*.md"))
    for path in files:
        part = audit_file(path)
        report.files_scanned += part.files_scanned
        report.headings_found += part.headings_found
        report.issues.extend(part.issues)
    return report


def render_text(report: Report) -> str:
    lines = [
        f"Root: {report.root}",
        f"Markdown files: {report.files_scanned}",
        f"Headings found: {report.headings_found}",
        f"Issues: {len(report.issues)}",
    ]
    for issue in report.issues:
        lines.append(f"- {issue.file}:{issue.line}: {issue.code}: {issue.message}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Markdown heading structure offline.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if not args.root.exists():
        print(f"Error: path not found: {args.root}", file=sys.stderr)
        return 2
    report = audit(args.root)
    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    else:
        print(render_text(report))
    return 0 if not report.issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
