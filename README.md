# markdown-heading-audit

离线检查 Markdown 文档的标题结构，适合 README、文档目录和静态站点内容。

## 为什么需要它

文档改版后常见标题问题包括：多个一级标题、标题层级跳级、空标题、同一文档里重复标题。这些问题会影响目录生成、阅读结构和静态站点导航。

## 它做什么

- 检查多个一级标题；
- 检查标题层级是否跳级；
- 检查空标题；
- 检查重复标题；
- 跳过代码块中的示例标题；
- 输出文本或 JSON 报告。

## 快速开始

```bash
python3 scripts/markdown_heading_audit.py /path/to/docs
python3 scripts/markdown_heading_audit.py /path/to/docs --json
```

## 看懂报告

```text
Root: /path/to/docs
Markdown files: 3
Headings found: 12
Issues: 2
- /path/to/docs/guide.md:5: skipped-level: 标题层级从 H1 跳到 H3
- /path/to/docs/guide.md:9: duplicate-heading: 标题与第 3 行重复
```

## 边界

- 只读、离线，不修改文件；
- 只使用 Python 标准库；
- 不检查链接、表格、frontmatter 或正文内容；
- 代码块中的标题会被跳过。

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```

## 版本与许可

- 当前版本：`1.0.0`
- 许可：Apache License 2.0（见 `LICENSE`）
