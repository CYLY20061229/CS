#!/usr/bin/env python3
"""Build the final submission PDF with an embedded Chinese TrueType font."""

from __future__ import annotations

from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    LongTable,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "output" / "pdf" / "词法分析实习报告_陈扬_2024302111036.pdf"
FONT_PATH = Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf")
DFA_IMAGE = ROOT / "lexer_dfa.png"


pdfmetrics.registerFont(TTFont("CJK", str(FONT_PATH)))
pdfmetrics.registerFontFamily("CJK", normal="CJK", bold="CJK", italic="CJK", boldItalic="CJK")


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(
            filename,
            pagesize=A4,
            leftMargin=27 * mm,
            rightMargin=27 * mm,
            topMargin=20 * mm,
            bottomMargin=18 * mm,
            title="Mini 语言词法分析实习报告",
            author="陈扬",
            subject="编译原理词法分析实习",
        )
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="all", frames=[frame], onPage=self.draw_page))

    def draw_page(self, canvas, doc):
        if doc.page >= 3:
            canvas.saveState()
            canvas.setFont("CJK", 9)
            canvas.setFillColor(colors.black)
            canvas.drawCentredString(A4[0] / 2, 10 * mm, str(doc.page - 2))
            canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name == "H1":
            key = "section-" + flowable.getPlainText().split()[0]
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(), key, level=0, closed=False)
            self.notify("TOCEntry", (0, flowable.getPlainText(), self.page - 2, key))


styles = getSampleStyleSheet()
BODY = ParagraphStyle(
    "BodyCJK", parent=styles["BodyText"], fontName="CJK", fontSize=10.5,
    leading=16, textColor=colors.black, alignment=TA_LEFT,
    firstLineIndent=21, spaceAfter=5,
)
BODY_NO_INDENT = ParagraphStyle(
    "BodyNoIndent", parent=BODY, firstLineIndent=0,
)
H1 = ParagraphStyle(
    "H1", parent=styles["Heading1"], fontName="CJK", fontSize=16,
    leading=22, textColor=colors.black, spaceBefore=2, spaceAfter=11,
    keepWithNext=True,
)
H2 = ParagraphStyle(
    "H2", parent=styles["Heading2"], fontName="CJK", fontSize=12.5,
    leading=18, textColor=colors.black, spaceBefore=7, spaceAfter=5,
    keepWithNext=True,
)
SMALL = ParagraphStyle(
    "Small", parent=BODY_NO_INDENT, fontSize=8.5, leading=11,
)
CODE = ParagraphStyle(
    "Code", parent=BODY_NO_INDENT, fontSize=8.6, leading=12,
    leftIndent=14, rightIndent=8, spaceBefore=3, spaceAfter=5,
)
CAPTION = ParagraphStyle(
    "Caption", parent=BODY_NO_INDENT, fontSize=9.5, leading=13,
    alignment=TA_CENTER, spaceAfter=7,
)


def P(text, style=BODY):
    return Paragraph(text, style)


def code(text):
    return Paragraph(escape(text).replace("\n", "<br/>"), CODE)


def bullet(text):
    style = ParagraphStyle(
        "BulletTmp", parent=BODY_NO_INDENT, leftIndent=18, firstLineIndent=-10,
        bulletIndent=5, spaceAfter=3,
    )
    return Paragraph("• " + text, style)


def table_paragraph(text, size=8.3, align=TA_CENTER):
    style = ParagraphStyle("CellTmp", parent=SMALL, fontSize=size, leading=size + 2.5, alignment=align)
    return Paragraph(escape(str(text)), style)


def add_cover(story):
    labels = ["实习", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "总评", "教师签名"]
    score_data = [[table_paragraph(x, 7.5) for x in labels], [table_paragraph("成绩", 7.5)] + [""] * 12]
    score = Table(score_data, colWidths=[11 * mm] * 12 + [18 * mm], rowHeights=[9 * mm, 8 * mm])
    score.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.8, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 1),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1),
    ]))
    story += [score, Spacer(1, 28 * mm)]

    def centered(text, size, leading, space=0):
        return Paragraph(text, ParagraphStyle(
            f"Cover{size}", fontName="CJK", fontSize=size, leading=leading,
            alignment=TA_CENTER, textColor=colors.black, spaceAfter=space,
        ))

    story += [
        centered("武汉大学计算机学院", 18, 24, 7),
        centered("《编译原理》课程", 21, 28, 16),
        centered("词法分析", 28, 34, 2),
        centered("实习报告", 28, 34, 20),
    ]
    info = [
        ("编    号：", "班序号 CP"),
        ("实习题目：", "Mini 语言词法分析程序"),
        ("专业（班）：", "24 级软件工程 A 班"),
        ("学生学号：", "2024302111036"),
        ("学生姓名：", "陈扬"),
        ("任课教师：", "杜 卓 敏"),
    ]
    info_data = [[table_paragraph(a, 11, TA_RIGHT), table_paragraph(b, 11, TA_CENTER)] for a, b in info]
    info_table = Table(info_data, colWidths=[34 * mm, 100 * mm], rowHeights=[9 * mm] * 6, hAlign="CENTER")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]
    for r in range(6):
        commands.append(("LINEBELOW", (1, r), (1, r), 0.6, colors.black))
    info_table.setStyle(TableStyle(commands))
    story += [info_table, Spacer(1, 13 * mm), centered("２０２６ 年 １１ 月 ２７ 日", 11, 15), PageBreak()]


def add_toc(story):
    story.append(Spacer(1, 12 * mm))
    story.append(Paragraph("目    录", ParagraphStyle(
        "TOCTitle", fontName="CJK", fontSize=18, leading=24,
        alignment=TA_CENTER, spaceAfter=20, textColor=colors.black,
    )))
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle(
        "TOCLevel1", fontName="CJK", fontSize=12.5, leading=28,
        leftIndent=8, firstLineIndent=0, rightIndent=8, textColor=colors.black,
    )]
    toc.dotsMinLevel = 0
    story += [toc, PageBreak()]


def add_formal(story):
    story += [
        P("第一部分  语言形式化描述", H1),
        P("本词法分析器对 Mini 语言源程序进行从左到右扫描，把字符流转换为带有词素和源位置的属性字序列。关键字不区分大小写，标识符保留原始拼写；空白和注释仅用于分隔，不进入输出。扫描遵循最长匹配原则，多字符运算符优先于其前缀。"),
        P("1.1 字符集与记号", H2),
        P("设 letter = A…Z | a…z，digit = 0…9，ws = 空格 | 制表符 | 回车 | 换行。源文件采用 UTF-8 编码，但 Mini 的标识符只接受 ASCII 英文字母和数字。"),
        P("1.2 正规式", H2),
        code("ID       = letter (letter | digit)*\nINT      = digit+\nKEYWORD  = program | begin | end | if | then | while | do | and | or | not\nRELOP    = = | <> | < | <= | > | >=\nARITHOP  = + | - | * | /\nASSIGN   = :=\nDELIM    = ; | , | . | ( | )\nCOMMENT  = { [^}]* } | // [^\\n]*\nSKIP     = ws+ | COMMENT"),
        P("1.3 词法文法", H2),
        code("<identifier> ::= <letter> { <letter> | <digit> }\n<integer>    ::= <digit> { <digit> }\n<token>      ::= <keyword> | <identifier> | <integer> | <operator> | <delimiter>\n<source>     ::= { <token> | <skip> } EOF"),
        P("1.4 判定规则", H2),
        bullet("读到字母时连续吸收字母或数字，随后用小写形式查询关键字表；命中则输出关键字，否则输出 ID。"),
        bullet("读到数字时连续吸收数字；若紧接字母，则把整个字母数字串报告为“标识符不能以数字开头”。"),
        bullet("对 :=、<=、>=、<> 采用双字符优先匹配；单独的冒号非法。"),
        bullet("花括号注释必须闭合；双斜线注释在换行或文件结束处终止。"),
        bullet("无法归入任何规则的字符记录为词法错误；分析器继续扫描，以便一次报告多个错误。"),
        PageBreak(),
    ]


def add_token_table(story):
    story += [
        P("第二部分  单词编码表", H1),
        P("属性字采用四元组（类别编码，词素，行号，列号）。类别编码使用可读字符串，便于直接交给后续语法分析程序；行号和列号均从 1 开始。EOF 的词素固定为“-”。"),
    ]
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
    data = [[table_paragraph(x, 8.2) for x in ("类别", "类别编码", "词素示例", "说明")]]
    data += [[table_paragraph(x, 8.0, TA_LEFT if i == 3 else TA_CENTER) for i, x in enumerate(row)] for row in rows]
    table = LongTable(data, colWidths=[24 * mm, 37 * mm, 38 * mm, 46 * mm], repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D9D9D9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6FAFD")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story += [table, P("输出示例", H2), code("program    program    1    1\nID         ex1        1    9\n;          ;          1    12\nbegin      begin      2    1\nID         i          3    3\n:=         :=         3    5\nINT        1          3    8\nEOF        -          9    1"), PageBreak()]


def add_transition(story):
    story += [
        P("第三部分  状态转换图", H1),
        P("图 1 给出主扫描自动机。双圈为接受状态；ID 状态在遇到非字母数字字符时完成识别。INT 后遇到字母进入错误状态，用于拒绝以数字开头的非法单词。空白从 q0 自循环但不输出。关键字由 ID 接受后查询关键字表得到。"),
    ]
    image = Image(str(DFA_IMAGE), width=118 * mm, height=118 * mm * 720 / 796)
    image.hAlign = "CENTER"
    actions = [
        ("q0", "初始状态；跳过空白，按首字符选择后继状态。"),
        ("ID", "接受字母数字串；结束后执行关键字查询。"),
        ("INT", "接受数字串；若后继是字母，则转入 error。"),
        ("prefix", "查看一个后继字符，完成 :=、<=、>=、<> 和 // 的最长匹配。"),
        ("comment", "消耗注释内容但不产生属性字；花括号注释未闭合则报错。"),
        ("single", "接受单字符运算符或界符。"),
    ]
    data = [[table_paragraph("状态", 8.5), table_paragraph("动作", 8.5)]] + [
        [table_paragraph(a, 8.2), table_paragraph(b, 8.2, TA_LEFT)] for a, b in actions
    ]
    table = Table(data, colWidths=[32 * mm, 113 * mm], hAlign="CENTER")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D9D9D9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story += [KeepTogether([image, P("图 1  Mini 语言词法分析状态转换图", CAPTION), table]), PageBreak()]


def add_algorithm(story):
    story += [
        P("第四部分  词法分析算法", H1),
        P("4.1 数据结构", H2),
        P("Lexer 保存源字符串、当前下标、行号和列号。Token 记录 type、lexeme、line、column；LexicalError 记录错误消息、非法词素和位置。关键字集合与双字符、单字符符号集合使用哈希集合，成员查询平均为常数时间。"),
        P("4.2 主算法", H2),
        code("while current is not EOF:\n    if current is whitespace: advance\n    else if current begins a comment: skip_comment\n    else if current is letter: scan_identifier_or_keyword\n    else if current is digit: scan_integer\n    else if current + next is a two-character token: emit\n    else if current is a one-character token: emit\n    else: report invalid character and advance\nemit EOF"),
        P("4.3 位置维护与最长匹配", H2),
        P("advance 每消费一个普通字符就把列号加 1；消费换行时行号加 1、列号复位为 1。每次识别属性字前保存起始行列。对可能构成双字符运算符的首字符，先查看下一个字符，若组合存在于双字符集合就一次消费两个字符，因此 <= 不会被拆成 < 和 =。"),
        P("4.4 出错处理", H2),
        P("错误信息写入标准错误，格式为“第 n 行第 m 列：原因（词素）”。无法识别的字符、以数字开头的字母数字串、孤立冒号和未闭合花括号注释均产生错误。词法错误返回码为 1；文件读取、编码或输出失败返回 2；无错误返回 0。扫描器在错误后尽量继续，以便一次运行定位多个问题。"),
        P("4.5 复杂度", H2),
        P("每个字符至多被常数次查看和消费，设输入长度为 n，则时间复杂度为 O(n)。属性字与错误列表的空间复杂度为 O(k)，k 为输出记录数；除输出外，扫描状态只占 O(1) 附加空间。"),
        P("4.6 运行方法", H2),
        code("python3 mini_lexer.py sample.mini\npython3 mini_lexer.py sample.mini -o sample_tokens.tsv\npython3 mini_lexer.py sample.mini --json\npython3 test_lexer.py"),
        PageBreak(),
    ]


def add_tests(story):
    story += [
        P("第五部分  测试计划（报告）", H1),
        P("测试采用等价类与边界值相结合的方法，覆盖关键字、标识符、整数、运算符、界符、空白、注释及三类典型错误。使用 Python 3.12.14 运行 test_lexer.py，10 项断言全部通过。"),
    ]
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
    data = [[table_paragraph(x, 7.8) for x in ("序号", "测试点", "输入摘要", "预期", "结果")]]
    data += [[table_paragraph(x, 7.5, TA_LEFT if i in (1, 2, 3) else TA_CENTER) for i, x in enumerate(row)] for row in tests]
    table = LongTable(data, colWidths=[12 * mm, 27 * mm, 57 * mm, 37 * mm, 14 * mm], repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#D9D9D9")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6FAFD")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story += [
        table,
        P("5.1 正确程序实测", H2),
        code("program ex1;\nbegin\n  i := 1;\n  while i <= 10 do\n    begin\n      if not i = 5 then i := i + 1\n    end\nend."),
        P("运行命令 python3 mini_lexer.py sample.mini -o sample_tokens.tsv，退出码为 0，共输出 28 个有效属性字和 1 个 EOF。program 位于第 1 行第 1 列，ex1 位于第 1 行第 9 列，<= 位于第 4 行第 11 列，位置与源文件一致。"),
        P("5.2 错误程序实测", H2),
        code("输入：x:=@\n输出：第 1 行第 4 列：无法识别的字符（'@'）。\n\n输入：x:=123abc\n输出：第 1 行第 4 列：非法单词：标识符不能以数字开头（'123abc'）。\n\n输入：x:=1 {missing\n输出：第 1 行第 6 列：注释缺少右花括号（'{missing'）。"),
        P("5.3 测试结论", H2),
        P("实测结果与预期一致。分析器能够识别 Mini 语言的关键字、标识符、整数、运算符和界符，正确跳过空白与注释，并对非法字符、非法单词和未闭合注释给出准确行列。输出格式可以直接保存为 TSV，供后续语法分析实习读取。"),
    ]


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    story = []
    add_cover(story)
    add_toc(story)
    add_formal(story)
    add_token_table(story)
    add_transition(story)
    add_algorithm(story)
    add_tests(story)
    doc = ReportDocTemplate(str(OUTPUT))
    doc.multiBuild(story)
    print(OUTPUT)


if __name__ == "__main__":
    build()
