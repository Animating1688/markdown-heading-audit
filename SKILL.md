---
name: markdown-heading-audit
description: "离线检查 Markdown 文档的标题结构：是否出现多个一级标题、标题层级跳级、空标题、重复标题。当用户说「Markdown 标题层级乱」「文档结构检查」「多个 H1」「标题重复」时使用。Offline audit of Markdown heading structure: multiple H1, skipped heading levels, empty headings and duplicate headings."
metadata:
  version: "1.0.0"
license: Apache-2.0
---

# Markdown Heading Audit

## When to use

Use when a Markdown document or docs folder may have structural heading
problems: multiple H1 headings, skipped levels, empty headings, or duplicate
headings. It is read-only and offline.

## What it checks

- Multiple H1 headings in one document.
- Heading level jumps (for example H1 to H3).
- Empty headings (`#` with no text).
- Duplicate heading text in one document.

## Workflow

```bash
python3 scripts/markdown_heading_audit.py /path/to/docs
python3 scripts/markdown_heading_audit.py /path/to/docs --json
```

Review the reported file and line, fix the heading structure, then rerun.
Fenced code blocks are skipped.

## Boundaries

- Read-only; never modifies files.
- Offline; standard library only.
- Does not check links, tables, frontmatter, or body content.
