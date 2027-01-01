from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "编译原理第五章课后作业一答案.docx"
CN_FONT = "Songti SC"
MATH_FONT = "Times New Roman"


def font_run(run, size=11, bold=None, name=CN_FONT, color="000000"):
    run.font.name = name
    r_pr = run._element.get_or_add_rPr()
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        r_pr.rFonts.set(qn(f"w:{key}"), name)
    lang = r_pr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        r_pr.append(lang)
    lang.set(qn("w:val"), "zh-CN")
    lang.set(qn("w:eastAsia"), "zh-CN")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    return run


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def cell_border(cell, color="000000", size="5"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        node = borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:color"), color)


def cell_margins(cell, top=85, start=100, bottom=85, end=100):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def add_heading(doc, text, level=1, page_break=False):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.page_break_before = page_break
    for run in p.runs:
        font_run(run, size=16 if level == 1 else 13, bold=True)
    return p


def add_text(doc, text, indent=True, bold_lead=None):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(6)
    if indent:
        p.paragraph_format.first_line_indent = Pt(22)
    if bold_lead and text.startswith(bold_lead):
        font_run(p.add_run(bold_lead), bold=True)
        font_run(p.add_run(text[len(bold_lead) :]))
    else:
        font_run(p.add_run(text))
    return p


def add_formula(doc, lines, size=11, center=False):
    if isinstance(lines, str):
        lines = [lines]
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.32)
    p.paragraph_format.right_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.2
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.left_indent = Inches(0)
        p.paragraph_format.right_indent = Inches(0)
    for index, line in enumerate(lines):
        if index:
            p.add_run().add_break()
        font_run(p.add_run(line), size=size, name=MATH_FONT)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.25
        font_run(p.add_run(item))


def add_table(doc, headers, rows, widths=None, font_size=9.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font_run(p.add_run(str(header)), size=font_size, bold=True, color="FFFFFF")
        shade_cell(cell, "000000")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.1
            font_run(p.add_run(str(value)), size=font_size)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        for i, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell_border(cell)
            cell_margins(cell)
            if widths:
                cell.width = Inches(widths[i])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(1)
    return table


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.68)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.78)
section.right_margin = Inches(0.78)

styles = doc.styles
styles["Normal"].font.name = CN_FONT
styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
styles["Normal"].font.size = Pt(11)
for name, size in (("Title", 25), ("Heading 1", 16), ("Heading 2", 13)):
    style = styles[name]
    style.font.name = CN_FONT
    style._element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)

# 清除 Word 内置 Title 样式可能附带的彩色下边框。
title_style_ppr = styles["Title"]._element.get_or_add_pPr()
title_border = title_style_ppr.find(qn("w:pBdr"))
if title_border is not None:
    title_style_ppr.remove(title_border)

title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_after = Pt(12)
font_run(title.add_run("编译原理 第五章课后作业一 答案"), size=25, bold=True)
title_ppr = title._p.get_or_add_pPr()
title_border = title_ppr.find(qn("w:pBdr"))
if title_border is not None:
    title_ppr.remove(title_border)
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.paragraph_format.space_after = Pt(15)
font_run(subtitle.add_run("有限自动机 左递归与 LL 1 分析"), size=13)
add_text(
    doc,
    "本文完成题图中的三大题。第一题按题目所说的三个非空子集状态构造不完全 DFA；缺失的转移表示立即拒绝。若要求形式上的完全 DFA，只需补充死状态 ∅。",
)

add_heading(doc, "一 有限自动机", 1)
add_heading(doc, "1 NFA 接受字符串 babbab 的过程", 2)
add_text(
    doc,
    "记 Sᵢ 为读完长度为 i 的前缀后再取 ε 闭包得到的状态集。初态的 ε 闭包为 {0,2,3}。",
)
add_table(
    doc,
    ["步骤", "已读前缀", "输入字符", "状态集合"],
    [
        ["0", "ε", "—", "S₀={0,2,3}"],
        ["1", "b", "b", "S₁={0,2,3}"],
        ["2", "ba", "a", "S₂={1}"],
        ["3", "bab", "b", "S₃={1,2,3,4,5}"],
        ["4", "babb", "b", "S₄={1,2,3,4,5}"],
        ["5", "babba", "a", "S₅={1}"],
        ["6", "babbab", "b", "S₆={1,2,3,4,5}"],
    ],
    [0.65, 1.25, 0.95, 3.75],
)
add_text(
    doc,
    "最终集合 S₆ 含终态 3 和 4，因此 NFA N 接受字符串 babbab。",
    bold_lead="结论：",
)

add_heading(doc, "2 子集构造法得到 DFA", 2)
add_formula(
    doc,
    [
        "A = ε-closure({0}) = {0,2,3}",
        "B = Dtrans(A,a) = ε-closure({1}) = {1}",
        "C = Dtrans(B,b) = ε-closure({4}) = {1,2,3,4,5}",
    ],
)
add_table(
    doc,
    ["DFA 状态", "对应 NFA 状态集", "读 a", "读 b", "终态"],
    [
        ["A", "{0,2,3}", "B", "A", "是"],
        ["B", "{1}", "∅", "C", "否"],
        ["C", "{1,2,3,4,5}", "B", "C", "是"],
    ],
    [0.9, 2.45, 0.8, 0.8, 0.8],
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(ROOT / "dfa.png"), width=Inches(3.85))
cap = doc.add_paragraph("图 1  三状态不完全 DFA M")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in cap.runs:
    font_run(run, size=9)

add_heading(doc, "3 DFA 最小化", 2)
add_text(
    doc,
    "初始划分为终态组 {A,C} 与非终态组 {B}。A 与 C 读 a 都到 B，读 b 都留在 {A,C} 中，因此二者不可区分，可以合并。B 与终态组可由空串区分。",
)
add_table(
    doc,
    ["最小状态", "原状态", "读 a", "读 b", "终态"],
    [["[AC]", "{A,C}", "[B]", "[AC]", "是"], ["[B]", "{B}", "∅", "[AC]", "否"]],
    [1.15, 1.4, 1.0, 1.0, 0.9],
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(ROOT / "min_dfa.png"), width=Inches(3.1))
cap = doc.add_paragraph("图 2  最小不完全 DFA")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in cap.runs:
    font_run(run, size=9)
add_text(
    doc,
    "若课程定义要求 DFA 的转移函数必须完备，则再加入死状态 ∅，令 ∅ 在 a、b 上均自环，并令 [B] 在 a 上转到 ∅；此时最小完全 DFA 有三个状态。",
)

add_heading(doc, "4 语言的自然语言描述", 2)
add_text(
    doc,
    "N 生成由 a、b 构成的所有字符串，其中每个 a 的后面必须紧跟至少一个 b。等价地，字符串不能以 a 结尾，也不能出现连续的 aa；空串属于该语言。",
)

add_heading(doc, "5 正规表达式", 2)
add_formula(doc, "r = (b | ab)*", size=13, center=True)
add_text(
    doc,
    "每次循环选择 b 或 ab。单独的 b 可以任意出现，而每个 a 都只能作为块 ab 的首字符，因此该表达式与上述语言描述一致。",
)

add_heading(doc, "二 消除文法 G X 的左递归", 1, page_break=True)
add_heading(doc, "1 原文法", 2)
add_formula(doc, ["X → Ya | Zb | c", "Y → Zd | Xe | f", "Z → Xc | Yf | a"], center=True)
add_heading(doc, "2 处理非终结符 Y", 2)
add_text(doc, "按顺序 X、Y、Z 处理。先把 Y → Xe 中的 X 用 X 的产生式替换：")
add_formula(doc, "Y → Zd | Yae | Zbe | ce | f", center=True)
add_text(doc, "其中 Y → Yae 是直接左递归。引入 Y′ 后得到：")
add_formula(doc, ["Y → ZdY′ | ZbeY′ | ceY′ | fY′", "Y′ → aeY′ | ε"], center=True)

add_heading(doc, "3 处理非终结符 Z", 2)
add_text(doc, "先在 Z → Xc | Yf | a 中替换 X，再替换产生式右部开头的 Y：")
add_formula(
    doc,
    [
        "Z → Yac | Zbc | cc | Yf | a",
        "Z → ZdY′ac | ZbeY′ac | ceY′ac | fY′ac | Zbc | cc",
        "    | ZdY′f | ZbeY′f | ceY′f | fY′f | a",
    ],
    size=10.5,
)
add_text(doc, "消除 Z 的直接左递归并引入 Z′，得到最终等价文法：")
add_formula(
    doc,
    [
        "X → Ya | Zb | c",
        "Y → ZdY′ | ZbeY′ | ceY′ | fY′",
        "Y′ → aeY′ | ε",
        "Z → ceY′acZ′ | fY′acZ′ | ccZ′ | ceY′fZ′ | fY′fZ′ | aZ′",
        "Z′ → dY′acZ′ | beY′acZ′ | bcZ′ | dY′fZ′ | beY′fZ′ | ε",
    ],
    size=10.5,
)
add_text(doc, "最终文法中不存在任何形如 A ⇒⁺ Aα 的左递归链。")

add_heading(doc, "三 C 语言数组初始化文法", 1, page_break=True)
add_heading(doc, "1 语句 {{n},n} 的最左推导", 2)
add_formula(
    doc,
    [
        "I ⇒ {L}",
        "  ⇒ {L,L}",
        "  ⇒ {I,L}",
        "  ⇒ {{L},L}",
        "  ⇒ {{I},L}",
        "  ⇒ {{n},L}",
        "  ⇒ {{n},I}",
        "  ⇒ {{n},n}",
    ],
    center=True,
)

add_heading(doc, "2 直接改写法消除左递归", 2)
add_text(doc, "原产生式 L → L,L | I 中，左递归部分 α 为 ,L，非左递归部分 β 为 I。引入 L′：")
add_formula(doc, ["I → {L} | n", "L → IL′", "L′ → ,LL′ | ε"], center=True)

add_heading(doc, "3 First 集和 Follow 集", 2)
add_table(
    doc,
    ["非终结符", "First 集", "Follow 集"],
    [
        ["I", "{ {, n }", "{ $, ',', '}' }"],
        ["L", "{ {, n }", "{ ',', '}' }"],
        ["L′", "{ ',', ε }", "{ ',', '}' }"],
    ],
    [1.3, 2.35, 2.35],
)
add_text(
    doc,
    "由于 L′ 可推出 ε，而 L′ 又出现在 L′ → ,LL′ 的末尾，所以逗号属于 Follow(L′)。这个结果会在预测分析表中形成冲突。",
)

add_heading(doc, "4 LL 1 分析表及冲突", 2)
add_table(
    doc,
    ["非终结符", "{", "n", ",", "}", "$"],
    [
        ["I", "I→{L}", "I→n", "", "", ""],
        ["L", "L→IL′", "L→IL′", "", "", ""],
        ["L′", "", "", "L′→,LL′\nL′→ε", "L′→ε", ""],
    ],
    [1.1, 1.1, 1.1, 1.75, 1.1, 0.75],
    font_size=9,
)
add_text(
    doc,
    "表项 M[L′, ','] 同时包含 L′ → ,LL′ 和 L′ → ε 两个产生式，因此分析表不是单值的，消除左递归后的 G′(I) 仍不是 LL(1) 文法。",
    bold_lead="结论：",
)

add_heading(doc, "5 语句 {{n},n} 的正确分析过程", 2)
add_text(doc, "下表约定分析栈的栈顶写在最左侧。在冲突表项 M[L′, ','] 处选择 L′ → ,LL′，即可得到一条正确分析路径。")
add_table(
    doc,
    ["步骤", "分析栈", "剩余输入", "动作"],
    [
        ["1", "I$", "{{n},n}$", "I→{L}"],
        ["2", "{L}$", "{{n},n}$", "匹配 {"],
        ["3", "L}$", "{n},n}$", "L→IL′"],
        ["4", "IL′}$", "{n},n}$", "I→{L}"],
        ["5", "{L}L′}$", "{n},n}$", "匹配 {"],
        ["6", "L}L′}$", "n},n}$", "L→IL′"],
        ["7", "IL′}L′}$", "n},n}$", "I→n"],
        ["8", "nL′}L′}$", "n},n}$", "匹配 n"],
        ["9", "L′}L′}$", "},n}$", "L′→ε"],
        ["10", "}L′}$", "},n}$", "匹配 }"],
        ["11", "L′}$", ",n}$", "选 L′→,LL′"],
        ["12", ",LL′}$", ",n}$", "匹配 ,"],
        ["13", "LL′}$", "n}$", "L→IL′"],
        ["14", "IL′L′}$", "n}$", "I→n"],
        ["15", "nL′L′}$", "n}$", "匹配 n"],
        ["16", "L′L′}$", "}$", "L′→ε"],
        ["17", "L′}$", "}$", "L′→ε"],
        ["18", "}$", "}$", "匹配 }"],
        ["19", "$", "$", "接受"],
    ],
    [0.55, 2.2, 1.7, 2.25],
    font_size=8.6,
)

# 黑白页脚页码
for sec in doc.sections:
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("编译原理第五章课后作业一    ")
    font_run(run, size=8)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instr, end])

doc.core_properties.title = "编译原理 第五章课后作业一 答案"
doc.core_properties.subject = "有限自动机 左递归 First Follow 与 LL 1 分析"
doc.save(OUTPUT)
print(OUTPUT)
