from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.document import Document as _Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def iter_block_items(parent):
    parent_elm = parent.element.body if isinstance(parent, _Document) else parent._tc
    for child in parent_elm.iterchildren():
        if child.tag.endswith("}p"):
            yield Paragraph(child, parent)
        elif child.tag.endswith("}tbl"):
            yield Table(child, parent)


def main(path: str) -> None:
    doc = Document(path)
    out = {
        "path": str(Path(path).resolve()),
        "sections": [],
        "blocks": [],
        "inline_shapes": len(doc.inline_shapes),
    }
    for idx, section in enumerate(doc.sections):
        out["sections"].append(
            {
                "index": idx,
                "width": section.page_width,
                "height": section.page_height,
                "top_margin": section.top_margin,
                "bottom_margin": section.bottom_margin,
                "left_margin": section.left_margin,
                "right_margin": section.right_margin,
                "header_distance": section.header_distance,
                "footer_distance": section.footer_distance,
            }
        )
    for idx, block in enumerate(iter_block_items(doc)):
        if isinstance(block, Paragraph):
            out["blocks"].append(
                {
                    "index": idx,
                    "type": "paragraph",
                    "style": block.style.name if block.style else None,
                    "text": block.text,
                    "runs": [
                        {
                            "text": run.text,
                            "bold": run.bold,
                            "italic": run.italic,
                            "size": run.font.size.pt if run.font.size else None,
                            "font": run.font.name,
                        }
                        for run in block.runs
                    ],
                }
            )
        else:
            rows = []
            for row in block.rows:
                rows.append([cell.text for cell in row.cells])
            out["blocks"].append(
                {
                    "index": idx,
                    "type": "table",
                    "style": block.style.name if block.style else None,
                    "rows": rows,
                }
            )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
