from __future__ import annotations

import sys
import zipfile
from pathlib import Path
from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
NS = {"w": W, "m": M}


def node_text(node):
    parts = []
    for child in node.iter():
        if child.tag in {f"{{{W}}}t", f"{{{M}}}t"} and child.text:
            parts.append(child.text)
        elif child.tag == f"{{{W}}}tab":
            parts.append("\t")
        elif child.tag == f"{{{W}}}br":
            parts.append("\n")
    return "".join(parts)


def main(path):
    with zipfile.ZipFile(path) as zf:
        xml = etree.fromstring(zf.read("word/document.xml"))
    body = xml.find("w:body", NS)
    for i, child in enumerate(body):
        local = etree.QName(child).localname
        if local == "p":
            print(f"P{i:03d}: {node_text(child)!r}")
        elif local == "tbl":
            print(f"TABLE{i:03d}")
            for r, tr in enumerate(child.findall("w:tr", NS)):
                vals = [node_text(tc) for tc in tr.findall("w:tc", NS)]
                print(f"  R{r}: {vals!r}")
        else:
            print(f"{local.upper()}{i:03d}: {node_text(child)!r}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
