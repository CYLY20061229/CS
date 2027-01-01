#!/usr/bin/env python3
"""Build the Mini lexical analysis internship report."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "词法分析实习报告_陈扬_2024302111036.docx"
DFA_IMAGE = ROOT / "lexer_dfa.png"

BODY_FONT = "Arial Unicode MS"
HEAD_FONT = "Arial Unicode MS"
MONO_FONT = "Menlo"


def set_run_font(run, name=BODY_FONT, size=11, bold=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.bold = bold
    return run


def set_cell_border(cell, **edges):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_borders = tc_pr.first_child_found_in("w:tcBorders")
    if tc_borders is None:
        tc_borders = OxmlElement("w:tcBorders")
        tc_pr.append(tc_borders)
    for edge_name, settings in edges.items():
        tag = "w:" + edge_name
        edge = tc_borders.find(qn(tag))
        if edge is None:
            edge = OxmlElement(tag)
            tc_borders.append(edge)
        for key, value in settings.items():
            edge.set(qn("w:" + key), str(value))


def set_cell_margins(cell, top=90, start=100, bottom=90, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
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


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_table_borders(table, color="D9D9D9", size="6"):
    for row in table.rows:
        for cell in row.cells:
            set_cell_border(
                cell,
                top={"val": "single", "sz": size, "color": color},
                bottom={"val": "single", "sz": size, "color": color},
                start={"val": "single", "sz": size, "color": color},
                end={"val": "single", "sz": size, "color": color},
                insideH={"val": "single", "sz": size, "color": color},
                insideV={"val": "single", "sz": size, "color": color},
            )
            set_cell_margins(cell)


def remove_table_borders(table):
    for row in table.rows:
        for cell in row.cells:
            set_cell_border(
                cell,
                top={"val": "nil"}, bottom={"val": "nil"},
                start={"val": "nil"}, end={"val": "nil"},
                insideH={"val": "nil"}, insideV={"val": "nil"},
            )


def set_fixed_cell_width(cell, width_inches):
    cell.width = Inches(width_inches)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    tc_w.set(qn("w:w"), str(int(width_inches * 1440)))
    tc_w.set(qn("w:type"), "dxa")


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = BODY_FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(11)
    pf = normal.paragraph_format
    pf.line_spacing = 1.45
    pf.space_after = Pt(5)
    pf.first_line_indent = Cm(0.74)

    title = styles["Title"]
    title.font.name = HEAD_FONT
    title._element.rPr.rFonts.set(qn("w:eastAsia"), HEAD_FONT)
    title.font.size = Pt(20)
    title.font.bold = True
    title.font.color.rgb = RGBColor(0, 0, 0)
    title.paragraph_format.space_after = Pt(16)

    for style_name, size, before, after in (
        ("Heading 1", 16, 10, 10),
        ("Heading 2", 13, 9, 5),
        ("Heading 3", 11, 7, 3),
    ):
        style = styles[style_name]
        style.font.name = HEAD_FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), HEAD_FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def set_page(section):
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(1.25)
    section.right_margin = Inches(1.25)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.2)


def add_page_number(section, start=1):
    sect_pr = section._sectPr
    pg_num_type = sect_pr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num_type)
    pg_num_type.set(qn("w:start"), str(start))

    footer = section.footer
    footer.is_linked_to_previous = False
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = None
    run = paragraph.add_run()
    set_run_font(run, BODY_FONT, 10)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, instr, separate, text, end):
        run._r.append(node)


def add_centered(doc, text, size, bold=False, font=HEAD_FONT, before=0, after=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    set_run_font(p.add_run(text), font, size, bold)
    return p


def add_cover(doc):
    score = doc.add_table(rows=2, cols=13)
    score.alignment = WD_TABLE_ALIGNMENT.CENTER
    score.autofit = False
    labels = ["实习", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "总评", "教师签名"]
    for index, text in enumerate(labels):
        width = 0.48 if index < 12 else 0.9
        for row in score.rows:
            set_fixed_cell_width(row.cells[index], width)
            row.cells[index].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = score.cell(0, index).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(text), BODY_FONT, 9)
    p = score.cell(1, 0).paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    set_run_font(p.add_run("成绩"), BODY_FONT, 9)
    set_table_borders(score, color="000000", size="8")

    add_centered(doc, "武汉大学计算机学院", 18, bold=True, before=46, after=10)
    add_centered(doc, "《编译原理》课程", 21, bold=True, after=22)
    add_centered(doc, "词法分析", 30, bold=True, after=5)
    add_centered(doc, "实习报告", 30, bold=True, after=36)

    info = doc.add_table(rows=6, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    info.autofit = False
    entries = [
        ("编    号：", "班序号 CP"),
        ("实习题目：", "Mini 语言词法分析程序"),
        ("专业（班）：", "24 级软件工程 A 班"),
        ("学生学号：", "2024302111036"),
        ("学生姓名：", "陈扬"),
        ("任课教师：", "杜 卓 敏"),
    ]
    for row, (label, value) in zip(info.rows, entries):
        set_fixed_cell_width(row.cells[0], 1.22)
        set_fixed_cell_width(row.cells[1], 4.4)
        row.cells[0].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        row.cells[1].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        lp = row.cells[0].paragraphs[0]
        lp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        lp.paragraph_format.first_line_indent = None
        lp.paragraph_format.space_after = Pt(5)
        set_run_font(lp.add_run(label), BODY_FONT, 13)
        vp = row.cells[1].paragraphs[0]
        vp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        vp.paragraph_format.first_line_indent = None
        vp.paragraph_format.space_after = Pt(5)
        set_run_font(vp.add_run(value), BODY_FONT, 13)
        set_cell_border(row.cells[0], top={"val": "nil"}, bottom={"val": "nil"}, start={"val": "nil"}, end={"val": "nil"})
        set_cell_border(row.cells[1], top={"val": "nil"}, bottom={"val": "single", "sz": "6", "color": "000000"}, start={"val": "nil"}, end={"val": "nil"})

    add_centered(doc, "２０２６ 年 １１ 月 ２７ 日", 12, font=BODY_FONT, before=30)


def add_contents(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_centered(doc, "目    录", 18, bold=True, before=26, after=28)
    toc = [
        ("第一部分", "语言形式化描述（正规式与文法）", "1"),
        ("第二部分", "单词编码表", "2"),
        ("第三部分", "状态转换图", "4"),
        ("第四部分", "词法分析算法", "5"),
        ("第五部分", "测试计划（报告）", "7"),
    ]
    table = doc.add_table(rows=len(toc), cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    for row, (part, name, page) in zip(table.rows, toc):
        widths = (1.15, 4.6, 0.4)
        for cell, width in zip(row.cells, widths):
            set_fixed_cell_width(cell, width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for cell in row.cells:
            cell.paragraphs[0].paragraph_format.first_line_indent = None
            cell.paragraphs[0].paragraph_format.space_after = Pt(16)
        row.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        row.cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        row.cells[2].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
        set_run_font(row.cells[0].paragraphs[0].add_run(part), BODY_FONT, 13, True)
        p = row.cells[1].paragraphs[0]
        set_run_font(p.add_run(name), BODY_FONT, 13, True)
        set_run_font(p.add_run("  " + "·" * 18), BODY_FONT, 13)
        set_run_font(row.cells[2].paragraphs[0].add_run(page), BODY_FONT, 13, True)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.first_line_indent = None
    return p


def add_body(doc, text, bold_lead=None):
    p = doc.add_paragraph()
    if bold_lead and text.startswith(bold_lead):
        set_run_font(p.add_run(bold_lead), BODY_FONT, 11, True)
        set_run_font(p.add_run(text[len(bold_lead):]), BODY_FONT, 11)
    else:
        set_run_font(p.add_run(text), BODY_FONT, 11)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.space_after = Pt(3)
    set_run_font(p.add_run(text), BODY_FONT, 11)
    return p


def add_code(doc, text):
    for line in text.splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.left_indent = Cm(0.74)
        p.paragraph_format.right_indent = Cm(0.4)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        set_run_font(p.add_run(line or " "), MONO_FONT, 9)


def add_formal_description(doc):
    add_heading(doc, "第一部分  语言形式化描述", 1)
    add_body(doc, "本词法分析器对 Mini 语言源程序进行从左到右扫描，把字符流转换为带有词素和源位置的属性字序列。关键字不区分大小写，标识符保留原始拼写；空白和注释仅用于分隔，不进入输出。扫描遵循最长匹配原则，多字符运算符优先于其前缀。")
    add_heading(doc, "1.1 字符集与记号", 2)
    add_body(doc, "设 letter = A…Z | a…z，digit = 0…9，ws = 空格 | 制表符 | 回车 | 换行。源文件采用 UTF-8 编码，但 Mini 的标识符只接受 ASCII 英文字母和数字。")
    add_heading(doc, "1.2 正规式", 2)
    add_code(doc, "ID       = letter (letter | digit)*\nINT      = digit+\nKEYWORD  = program | begin | end | if | then | while | do | and | or | not\nRELOP    = = | <> | < | <= | > | >=\nARITHOP  = + | - | * | /\nASSIGN   = :=\nDELIM    = ; | , | . | ( | )\nCOMMENT  = { [^}]* } | // [^\\n]*\nSKIP     = ws+ | COMMENT")
    add_heading(doc, "1.3 词法文法", 2)
    add_code(doc, "<identifier> ::= <letter> { <letter> | <digit> }\n<integer>    ::= <digit> { <digit> }\n<token>      ::= <keyword> | <identifier> | <integer>\n               | <operator> | <delimiter>\n<source>     ::= { <token> | <skip> } EOF")
    add_heading(doc, "1.4 判定规则", 2)
    add_bullet(doc, "读到字母时连续吸收字母或数字，随后用小写形式查询关键字表；命中则输出关键字，否则输出 ID。")
    add_bullet(doc, "读到数字时连续吸收数字；若紧接字母，则把整个字母数字串报告为“标识符不能以数字开头”。")
    add_bullet(doc, "对 :=、<=、>=、<> 采用双字符优先匹配；单独的冒号非法。")
    add_bullet(doc, "花括号注释必须闭合；双斜线注释在换行或文件结束处终止。")
    add_bullet(doc, "无法归入任何规则的字符记录为词法错误；分析器继续扫描，以便一次报告多个错误。")


def add_token_table(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, "第二部分  单词编码表", 1)
    add_body(doc, "属性字采用四元组（类别编码，词素，行号，列号）。类别编码使用可读字符串，便于直接交给后续语法分析程序；行号和列号均从 1 开始。EOF 的词素固定为“-”。")
    rows = [
        ("关键字", "program", "program", "程序头"), ("关键字", "begin", "begin", "复合语句开始"),
        ("关键字", "end", "end", "复合语句结束"), ("关键字", "if", "if", "条件分支"),
        ("关键字", "then", "then", "分支连接"), ("关键字", "while", "while", "循环"),
        ("关键字", "do", "do", "循环连接"), ("关键字", "and", "and", "逻辑与"),
        ("关键字", "or", "or", "逻辑或"), ("关键字", "not", "not", "逻辑非"),
        ("属性字", "ID", "ex1、count2", "标识符"), ("属性字", "INT", "0、123", "非负整数"),
        ("运算符", ":=", ":=", "赋值"), ("运算符", "+  -  *  /", "同左", "算术运算"),
        ("运算符", "=  <>  <  <=  >  >=", "同左", "关系运算"),
        ("界符", ";  ,  .", "同左", "分隔或结束"), ("界符", "(  )", "同左", "表达式分组"),
        ("结束", "EOF", "-", "输入结束"),
    ]
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = (1.0, 1.65, 1.55, 2.05)
    headers = ("类别", "类别编码", "词素示例", "说明")
    header = table.rows[0]
    set_repeat_table_header(header)
    for i, (cell, width, text) in enumerate(zip(header.cells, widths, headers)):
        set_fixed_cell_width(cell, width)
        shade_cell(cell, "D9EAF7")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(text), HEAD_FONT, 10, True)
    for ri, values in enumerate(rows):
        row = table.add_row()
        for ci, (cell, width, value) in enumerate(zip(row.cells, widths, values)):
            set_fixed_cell_width(cell, width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ri % 2:
                shade_cell(cell, "F6FAFD")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci < 3 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = None
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            set_run_font(p.add_run(value), BODY_FONT, 9.5)
    set_table_borders(table)
    add_heading(doc, "输出示例", 2)
    add_code(doc, "program    program    1    1\nID         ex1        1    9\n;          ;          1    12\nbegin      begin      2    1\nID         i          3    3\n:=         :=         3    5\nINT        1          3    8\nEOF        -          9    1")


def add_transition(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, "第三部分  状态转换图", 1)
    add_body(doc, "图 1 给出主扫描自动机。双圈为接受状态；ID 状态回退一个未被吸收的字符后完成识别。INT 后遇到字母进入错误状态，用于拒绝以数字开头的非法单词。空白从 q0 自循环但不输出。关键字由 ID 接受后查询关键字表得到。")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = None
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(DFA_IMAGE), width=Inches(6.25))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = None
    cap.paragraph_format.space_after = Pt(10)
    set_run_font(cap.add_run("图 1  Mini 语言词法分析状态转换图"), BODY_FONT, 10)
    add_heading(doc, "状态动作说明", 2)
    actions = [
        ("q0", "初始状态；跳过空白，按首字符选择后继状态。"),
        ("ID", "接受字母数字串；结束后执行关键字查询。"),
        ("INT", "接受数字串；若后继是字母，则转入 error。"),
        (":、<、>、/", "查看一个后继字符，完成最长匹配；没有合法组合时按单字符规则处理或报错。"),
        ("{ }、//", "消耗注释内容但不产生属性字；花括号注释在 EOF 前未闭合则报错。"),
        ("single", "接受单字符运算符或界符。"),
    ]
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for cell, width, text in zip(table.rows[0].cells, (1.2, 5.0), ("状态", "动作")):
        set_fixed_cell_width(cell, width)
        shade_cell(cell, "D9EAF7")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(text), HEAD_FONT, 10, True)
    for state, action in actions:
        row = table.add_row()
        for ci, (cell, width, text) in enumerate(zip(row.cells, (1.2, 5.0), (state, action))):
            set_fixed_cell_width(cell, width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = None
            p.paragraph_format.space_after = Pt(0)
            set_run_font(p.add_run(text), BODY_FONT, 9.5)
    set_table_borders(table)


def add_algorithm(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, "第四部分  词法分析算法", 1)
    add_heading(doc, "4.1 数据结构", 2)
    add_body(doc, "Lexer 保存源字符串、当前下标、行号和列号。Token 记录 type、lexeme、line、column；LexicalError 记录错误消息、非法词素和位置。关键字集合与双字符、单字符符号集合使用哈希集合，成员查询平均为常数时间。")
    add_heading(doc, "4.2 主算法", 2)
    add_code(doc, "while current is not EOF:\n    if current is whitespace: advance\n    else if current begins a comment: skip_comment\n    else if current is letter: scan_identifier_or_keyword\n    else if current is digit: scan_integer\n    else if current + next is a two-character token: emit\n    else if current is a one-character token: emit\n    else: report invalid character and advance\nemit EOF")
    add_heading(doc, "4.3 位置维护与最长匹配", 2)
    add_body(doc, "advance 每消费一个普通字符就把列号加 1；消费换行时行号加 1、列号复位为 1。每次识别属性字前保存起始行列。对可能构成双字符运算符的首字符，先查看下一个字符，若组合存在于双字符集合就一次消费两个字符，因此 <= 不会被拆成 < 和 =。")
    add_heading(doc, "4.4 出错处理", 2)
    add_body(doc, "错误信息写入标准错误，格式为“第 n 行第 m 列：原因（词素）”。无法识别的字符、以数字开头的字母数字串、孤立冒号和未闭合花括号注释均产生错误。词法错误返回码为 1；文件读取、编码或输出失败返回 2；无错误返回 0。除未闭合注释已经到达文件末尾外，扫描器在错误后继续，以便一次运行定位多个问题。")
    add_heading(doc, "4.5 复杂度", 2)
    add_body(doc, "每个字符至多被常数次查看和消费，设输入长度为 n，则时间复杂度为 O(n)。属性字与错误列表的空间复杂度为 O(k)，k 为输出记录数；除输出外，扫描状态只占 O(1) 附加空间。")
    add_heading(doc, "4.6 运行方法", 2)
    add_code(doc, "python3 mini_lexer.py sample.mini\npython3 mini_lexer.py sample.mini -o sample_tokens.tsv\npython3 mini_lexer.py sample.mini --json\npython3 test_lexer.py")


def add_tests(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    add_heading(doc, "第五部分  测试计划（报告）", 1)
    add_body(doc, "测试采用等价类与边界值相结合的方法，覆盖关键字、标识符、整数、运算符、界符、空白、注释及三类典型错误。使用 Python 3.12.14 运行 test_lexer.py，10 项断言全部通过。")
    tests = [
        ("01", "题目正例", "program ex1; begin i:=1 end.", "正确分词", "通过"),
        ("02", "关键字大小写", "PROGRAM P; BEGIN X:=2 END.", "关键字不区分大小写", "通过"),
        ("03", "算术与括号", "x:=-(a+20)*3/4", "识别算术符号和括号", "通过"),
        ("04", "关系运算符", "a<=b a>=b a<>b a=b", "采用最长匹配", "通过"),
        ("05", "逻辑关键字", "if a and not b or c then x:=1", "识别逻辑关键字", "通过"),
        ("06", "两种注释", "x:=1 {skip} // line", "跳过注释", "通过"),
        ("07", "非法字符", "x:=@", "报告第 1 行第 4 列", "通过"),
        ("08", "数字开头", "x:=123abc", "报告非法单词", "通过"),
        ("09", "未闭合注释", "x:=1 {missing", "报告第 1 行第 6 列", "通过"),
        ("10", "非 ASCII 字符", "x:=变量", "报告无法识别字符", "通过"),
    ]
    table = doc.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = (0.42, 1.05, 2.55, 1.75, 0.55)
    headers = ("序号", "测试点", "输入摘要", "预期", "结果")
    header = table.rows[0]
    set_repeat_table_header(header)
    for cell, width, text in zip(header.cells, widths, headers):
        set_fixed_cell_width(cell, width)
        shade_cell(cell, "D9EAF7")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(text), HEAD_FONT, 9, True)
    for ri, values in enumerate(tests):
        row = table.add_row()
        for ci, (cell, width, value) in enumerate(zip(row.cells, widths, values)):
            set_fixed_cell_width(cell, width)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if ri % 2:
                shade_cell(cell, "F6FAFD")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci in (1, 2, 3) else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = None
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            set_run_font(p.add_run(value), BODY_FONT, 8.5)
    set_table_borders(table)
    add_heading(doc, "5.1 正确程序实测", 2)
    add_code(doc, "program ex1;\nbegin\n  i := 1;\n  while i <= 10 do\n    begin\n      if not i = 5 then i := i + 1\n    end\nend.")
    add_body(doc, "运行命令 python3 mini_lexer.py sample.mini -o sample_tokens.tsv，退出码为 0，共输出 28 个有效属性字和 1 个 EOF。program 位于第 1 行第 1 列，ex1 位于第 1 行第 9 列，<= 位于第 4 行第 11 列，位置与源文件一致。")
    add_heading(doc, "5.2 错误程序实测", 2)
    add_code(doc, "输入：x:=@\n输出：第 1 行第 4 列：无法识别的字符（'@'）。\n\n输入：x:=123abc\n输出：第 1 行第 4 列：非法单词：标识符不能以数字开头（'123abc'）。\n\n输入：x:=1 {missing\n输出：第 1 行第 6 列：注释缺少右花括号（'{missing'）。")
    add_heading(doc, "5.3 测试结论", 2)
    add_body(doc, "实测结果与预期一致。分析器能够识别 Mini 语言的关键字、标识符、整数、运算符和界符，正确跳过空白与注释，并对非法字符、非法单词和未闭合注释给出准确行列。输出格式可以直接保存为 TSV，供后续语法分析实习读取。")


def build():
    doc = Document()
    configure_styles(doc)
    set_page(doc.sections[0])
    add_cover(doc)
    add_contents(doc)

    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_page(body_section)
    body_section.header.is_linked_to_previous = False
    add_page_number(body_section, 1)

    add_formal_description(doc)
    add_token_table(doc)
    add_transition(doc)
    add_algorithm(doc)
    add_tests(doc)

    core = doc.core_properties
    core.title = "Mini 语言词法分析实习报告"
    core.subject = "编译原理词法分析实习"
    core.author = "陈扬"
    core.keywords = "编译原理, 词法分析, Mini, Lexer"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build()
