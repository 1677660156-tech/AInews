#!/usr/bin/env python3
"""将 Markdown 报告转换为 Word 文档（.docx）。"""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document


def is_table_separator(line: str) -> bool:
    content = line.strip().replace("|", "").replace(":", "").replace("-", "")
    return content == ""



def parse_markdown_lines(md_text: str) -> list[str]:
    return md_text.splitlines()



def add_markdown_table(document: Document, table_lines: list[str]) -> None:
    rows: list[list[str]] = []
    for line in table_lines:
        stripped = line.strip()
        if not stripped:
            continue
        if is_table_separator(stripped):
            continue
        cols = [c.strip() for c in stripped.strip("|").split("|")]
        rows.append(cols)

    if not rows:
        return

    max_cols = max(len(r) for r in rows)
    table = document.add_table(rows=len(rows), cols=max_cols)
    table.style = "Table Grid"

    for r_idx, row in enumerate(rows):
        for c_idx in range(max_cols):
            value = row[c_idx] if c_idx < len(row) else ""
            table.cell(r_idx, c_idx).text = value

    document.add_paragraph("")



def markdown_to_docx(md_path: Path, docx_path: Path) -> None:
    text = md_path.read_text(encoding="utf-8")
    lines = parse_markdown_lines(text)

    doc = Document()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped:
            doc.add_paragraph("")
            i += 1
            continue

        if stripped.startswith("|"):
            table_lines: list[str] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            add_markdown_table(doc, table_lines)
            continue

        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=3)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=2)
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=1)
        elif stripped.startswith("- "):
            doc.add_paragraph(stripped[2:].strip(), style="List Bullet")
        else:
            doc.add_paragraph(stripped)

        i += 1

    doc.save(docx_path)



def main() -> None:
    parser = argparse.ArgumentParser(description="将 Markdown 文件转换为 Word 文档")
    parser.add_argument("markdown_file", help="输入的 Markdown 文件路径")
    parser.add_argument(
        "-o",
        "--output",
        help="输出 docx 文件路径，默认为与 Markdown 同名",
    )
    args = parser.parse_args()

    md_path = Path(args.markdown_file).expanduser().resolve()
    if not md_path.exists():
        raise FileNotFoundError(f"找不到 Markdown 文件：{md_path}")

    docx_path = (
        Path(args.output).expanduser().resolve()
        if args.output
        else md_path.with_suffix(".docx")
    )

    markdown_to_docx(md_path, docx_path)
    print(f"Word 文档已生成：{docx_path}")


if __name__ == "__main__":
    main()
