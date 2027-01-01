#!/usr/bin/env python3
"""生成数据库系统课程实验 2 的 Word 实验报告。"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "数据库系统课程实验2_实验报告.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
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


def set_cell_border(cell, color="D9D9D9", size="6"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def font_run(run, name="Songti SC", size=11, bold=None, color="000000"):
    run.font.name = name
    r_pr = run._element.get_or_add_rPr()
    for font_key in ("ascii", "hAnsi", "eastAsia", "cs"):
        r_pr.rFonts.set(qn(f"w:{font_key}"), name)
    lang = r_pr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        r_pr.append(lang)
    lang.set(qn("w:val"), "zh-CN")
    lang.set(qn("w:eastAsia"), "zh-CN")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    return run


def add_text(doc, text, bold_lead=None, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.35
    if indent:
        p.paragraph_format.first_line_indent = Pt(22)
    if bold_lead and text.startswith(bold_lead):
        font_run(p.add_run(bold_lead), bold=True)
        font_run(p.add_run(text[len(bold_lead) :]))
    else:
        font_run(p.add_run(text))
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.25
        font_run(p.add_run(item))


def add_code(doc, code):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.right_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.05
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F3F5F7")
    p_pr.append(shd)
    for i, line in enumerate(code.strip().splitlines()):
        if i:
            p.add_run().add_break()
        font_run(p.add_run(line), name="Songti SC", size=8.8)
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    header = table.rows[0].cells
    for i, text in enumerate(headers):
        header[i].text = ""
        p = header[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font_run(p.add_run(str(text)), size=9.5, bold=True, color="FFFFFF")
        set_cell_shading(header[i], "244A73")
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(value)) < 20 else WD_ALIGN_PARAGRAPH.LEFT
            font_run(p.add_run(str(value)), size=9.2)
            if row_index % 2:
                set_cell_shading(cells[i], "F2F6FA")
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            set_cell_border(cell)
            if widths:
                cell.width = Inches(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    for run in p.runs:
        font_run(run, size=16 if level == 1 else 13, bold=True)
    return p


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.75)
section.bottom_margin = Inches(0.7)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

styles = doc.styles
styles["Normal"].font.name = "Songti SC"
styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Songti SC")
styles["Normal"].font.size = Pt(11)
for style_name, size in (("Title", 28), ("Heading 1", 16), ("Heading 2", 13)):
    style = styles[style_name]
    style.font.name = "Songti SC"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Songti SC")
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)

# 封面
doc.add_paragraph().paragraph_format.space_after = Pt(70)
title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
font_run(title.add_run("数据库系统课程实验 2"), size=28, bold=True)
subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
font_run(subtitle.add_run("ER 建模 函数依赖 3NF 与 Armstrong 关系"), size=15)
doc.add_paragraph().paragraph_format.space_after = Pt(80)
info = add_table(
    doc,
    ["项目", "填写内容"],
    [["学号", "请填写"], ["姓名", "请填写"], ["课程", "数据库系统"], ["学期", "2026 年秋季"], ["日期", "2026 年 11 月"]],
    [1.4, 4.0],
)
doc.add_paragraph().paragraph_format.space_after = Pt(55)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
font_run(p.add_run("课程讲师  魏子恒"), size=11)
overview_heading = add_heading(doc, "实验概述", 1)
overview_heading.paragraph_format.page_break_before = True
add_text(
    doc,
    "本实验围绕跨境电商平台“环球购”完成概念结构设计、函数依赖分析、候选键计算、第三范式判定与分解，以及 Armstrong 关系构造。实现采用集合闭包和 3NF 综合法，所有算法均支持中文属性名和复合函数依赖，并通过课件给出的全部样例验证。",
)
add_heading(doc, "提交内容", 2)
add_bullets(
    doc,
    [
        "ER 图源文件 er_diagram.dot 与可直接查看的 er_diagram.png",
        "候选键程序 candidate_keys.py",
        "3NF 判定与分解程序 normal_form.py",
        "Armstrong 关系程序 armstrong_relation.py 与 LLM 域值字典 llm_domains.json",
        "课件全部输入样例、自动化测试与本实验报告",
    ],
)
add_heading(doc, "核心结论", 2)
add_text(
    doc,
    "候选键算法采用必含属性加分层枚举，并剪去已知候选键的超集。3NF 分解先求最小覆盖，再按同一左部合并关系，删除被包含的关系，并在必要时补充候选键关系。Armstrong 构造以 F 下的闭集生成二元组反例块，最后穷举全部原子函数依赖验证“当且仅当被 F 蕴含”。",
)

add_heading(doc, "一 ER 图设计", 1)
add_text(
    doc,
    "图 1 使用下划线标出主键。橙色实体为联系实体。上架批次独立成实体，是因为同一商品可以在同一站点重复上架；库存和订单明细使用复合主键表达多对多联系。",
)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(str(ROOT / "er_diagram.png"), width=Inches(6.75))
caption = doc.add_paragraph("图 1  环球购跨境电商平台 ER 图")
caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
for run in caption.runs:
    font_run(run, size=9)

add_heading(doc, "实体与联系说明", 2)
add_table(
    doc,
    ["联系", "基数", "联系属性或实现"],
    [
        ["卖家提交企业认证", "1:1", "认证资料以统一社会信用代码为主键"],
        ["买家创建订单", "1:N", "每个订单必须属于一名买家"],
        ["商品在站点上架", "M:N", "上架批次号、上架时间、销售价格"],
        ["商品存放于海外仓", "M:N", "当前库存数量"],
        ["订单生成物流运单", "1:0..1", "运单编号、承运商、物流费用"],
        ["卖家销售商品", "1:N", "按每件商品归属一个卖家建模"],
        ["订单包含商品", "M:N", "用订单明细实体消解"],
    ],
    [2.0, 0.9, 3.4],
)
add_text(
    doc,
    "建模假设：题干未明确商品是否可由多个卖家共同销售，本报告按“一件商品归属一个卖家”处理；题干也未给出订单明细的数量、单价等属性，因此订单明细只保留复合主键，不虚构业务属性。",
    bold_lead="建模假设：",
)

fd_heading = add_heading(doc, "二 函数依赖与候选键", 1)
fd_heading.paragraph_format.page_break_before = True
add_heading(doc, "关系模式与业务假设", 2)
add_text(
    doc,
    "海外仓库存关系记为 R(库存编号, 商品编号, EAN码, 仓库编号, 仓库名称, 所在国家, 库位编号, 库存数量, 最近盘点日期)。库存编号唯一标识一条库存记录；商品编号与 EAN 码一一对应；仓库编号决定仓库信息；同一商品在同一仓库只有一条当前库存记录；一个仓库内的库位编号唯一。样例中“同仓库盘点日期相同”只是一种数据现象，不能据此认定仓库编号决定最近盘点日期。",
)
add_heading(doc, "最简非平凡函数依赖", 2)
add_table(
    doc,
    ["编号", "函数依赖", "业务含义"],
    [
        ["F1", "库存编号 → 商品编号", "库存记录对应商品"],
        ["F2", "库存编号 → 仓库编号", "库存记录对应仓库"],
        ["F3", "库存编号 → 库位编号", "库存记录对应库位"],
        ["F4", "库存编号 → 库存数量", "库存记录保存当前数量"],
        ["F5", "库存编号 → 最近盘点日期", "库存记录保存最近盘点日期"],
        ["F6", "商品编号 → EAN码", "商品编号决定 EAN"],
        ["F7", "EAN码 → 商品编号", "EAN 唯一标识商品"],
        ["F8", "仓库编号 → 仓库名称", "仓库编号决定名称"],
        ["F9", "仓库编号 → 所在国家", "仓库编号决定国家"],
        ["F10", "商品编号,仓库编号 → 库存编号", "每个商品在每仓只有一条当前库存"],
        ["F11", "仓库编号,库位编号 → 库存编号", "仓内库位唯一"],
    ],
    [0.55, 2.55, 3.35],
)
add_heading(doc, "全部候选键", 2)
add_text(
    doc,
    "全部候选键为 {库存编号}、{商品编号, 仓库编号}、{EAN码, 仓库编号}、{仓库编号, 库位编号}。每组属性都能推出全部属性，去掉其中任一属性后均不再是超键。",
)
add_heading(doc, "属性闭包推导", 2)
add_code(
    doc,
    "{库存编号}+\n"
    "= {库存编号, 商品编号, 仓库编号, 库位编号, 库存数量, 最近盘点日期}  (F1-F5)\n"
    "= U  (再用 F6、F8、F9)\n\n"
    "{商品编号, 仓库编号}+\n"
    "= {商品编号, 仓库编号, EAN码, 仓库名称, 所在国家}  (F6、F8、F9)\n"
    "= 上式 ∪ {库存编号}  (F10)\n"
    "= U  (再用 F3-F5)\n\n"
    "{EAN码, 仓库编号}+ = U  (F7 后同上)\n"
    "{仓库编号, 库位编号}+ = U  (F11 后用 F1-F9)"
)

add_heading(doc, "三 候选键计算算法", 1)
add_heading(doc, "算法设计", 2)
add_text(
    doc,
    "任何没有出现在函数依赖右部的属性都不能由其他属性推出，因此必定出现在每个候选键中。程序先求这些必含属性，再按属性个数从小到大枚举其余属性；若当前集合包含已发现候选键，直接剪枝；若闭包等于 U，则记录为候选键。按大小枚举保证记录结果具有最小性。",
)
add_code(
    doc,
    "mandatory = U - RHS(F)\n"
    "for size = 0 .. |U - mandatory|:\n"
    "    for S in combinations(U - mandatory, size):\n"
    "        X = mandatory ∪ S\n"
    "        if no known_key is a subset of X and closure(X, F) == U:\n"
    "            output X"
)
add_text(
    doc,
    "设属性数为 n、函数依赖数为 m。闭包计算的时间复杂度为 O(nm)，最坏情况下需检查 2ⁿ 个属性子集，因此总时间复杂度为 O(2ⁿnm)。候选键枚举本身具有指数级下界，必含属性和超集剪枝能显著减少常见输入的搜索量。",
)
add_heading(doc, "课件样例结果", 2)
add_table(
    doc,
    ["用例", "全部候选键"],
    [
        ["(a)", "{A}, {B}"],
        ["(b)", "{A}, {E}, {B,C}, {C,D}"],
        ["(c)", "{A,B}, {A,D}, {B,C}, {C,D}"],
    ],
    [1.1, 5.2],
)
add_text(
    doc,
    "用例 (b) 中 {C,D} 容易被遗漏：C,D → E，E → A，A → B,C，因此其闭包也是 U。程序输出属性按字典序排列，不依赖输入中函数依赖的先后顺序。",
)

add_heading(doc, "四 3NF 判定与分解", 1)
add_heading(doc, "判定方法", 2)
add_text(
    doc,
    "程序先调用候选键算法得到全部素属性，再计算最小覆盖。对最小覆盖中的每个非平凡依赖 X → A，若 X 不是超键且 A 不是素属性，则该依赖违反 3NF。输出同时给出违规依赖和统一的违规原因。",
)
add_heading(doc, "3NF 综合分解", 2)
add_bullets(
    doc,
    [
        "把函数依赖右部拆成单属性，删除左部冗余属性和冗余函数依赖，得到最小覆盖 G。",
        "对 G 中相同左部 X 的依赖合并，建立关系模式 X ∪ {所有对应右部属性}。",
        "删除被其他子关系真包含的子关系。",
        "若没有任何子关系包含原关系的候选键，则补充一个候选键子关系。",
    ],
)
add_text(
    doc,
    "综合法直接保留最小覆盖中的每条函数依赖；某个子关系包含原关系候选键时，分解具有无损连接性。若原有子关系不包含候选键，补充候选键关系即可同时满足这两个性质。",
)
add_heading(doc, "课件样例判定与分解", 2)
add_table(
    doc,
    ["用例", "判定", "候选键", "分解结果"],
    [
        ["(a)", "不属于", "订单编号", "(买家编号,买家所在国); (买家所在国,关税税率); (订单编号,买家编号,承运商)"],
        ["(b)", "属于", "商品编号; EAN码", "保持原关系即可"],
        ["(c)", "不属于", "商品编号,仓库编号", "(商品编号,商品名称); (仓库编号,所在国家); (商品编号,仓库编号,库存数量)"],
        ["(d)", "不属于", "商品编号,仓库编号", "(商品编号,类目编号); (类目编号,类目名称); 补充(商品编号,仓库编号)"],
        ["(e)", "不属于", "订单号,商品号; 订单号,EAN码", "(商品号,EAN码,商品名称); (订单号,商品号,数量)"],
    ],
    [0.45, 0.65, 1.35, 4.0],
)

add_heading(doc, "五 Armstrong 关系构造", 1)
add_heading(doc, "LLM 域值字典", 2)
add_text(
    doc,
    "本次对话中的大语言模型按跨境电商语义生成了 JSON 域值字典，覆盖商品编号、品牌、原产国、关税税率、仓库、库存、订单、买家、收货国家和承运商等属性。程序通过 json.loads 读取该文件，检查每个属性均对应互不相同的字符串数组，并在域值不足时明确报错。",
)
add_code(
    doc,
    '{\n  "商品编号": ["SKU001", "SKU002", "SKU003", "..."],\n'
    '  "仓库编号": ["WH001", "WH002", "WH003", "..."],\n'
    '  "订单编号": ["ORD001", "ORD002", "ORD003", "..."]\n}'
)
add_heading(doc, "构造原理", 2)
add_text(
    doc,
    "对每个属性子集 X 计算闭包 X+，并去除重复闭包。对每个非全集闭集 C 构造两个元组，使它们恰好在 C 中的属性上取相同值，在 U−C 中的属性上取不同值。不同闭集对应的二元组块使用互不重复的域值，避免块之间产生额外相等关系。若存在空集决定的属性，则这些属性在所有元组中使用全局相同值。",
)
add_text(
    doc,
    "正确性依据：若 Y → A 被 F 蕴含，则 Y ⊆ C 时必有 A ∈ C，因此任何二元组只要在 Y 上相等，也会在 A 上相等；构造关系满足 F+。反之，若 F 不能推出 Y → A，则 A 不属于 Y+，对应闭集 Y+ 的两个元组在 Y 上相等、在 A 上不同，从而反驳该依赖。因此关系中成立的全部函数依赖恰好为 F+。",
)
add_heading(doc, "验证方法与样例规模", 2)
add_text(
    doc,
    "程序对 U 的每个子集 X 和每个属性 A 穷举原子依赖 X → A。一方面用闭包判断 F 是否蕴含该依赖，另一方面直接扫描构造关系判断依赖是否成立；两者必须完全一致，否则程序抛出异常。",
)
add_table(
    doc,
    ["用例", "属性数", "构造结果", "自动验证"],
    [
        ["(a) 商品跨境税率", "4", "由不同闭集生成二元组块", "通过"],
        ["(b) 商品与海外仓", "4", "由不同闭集生成二元组块", "通过"],
        ["(c) 订单清关信息", "5", "由不同闭集生成二元组块", "通过"],
    ],
    [1.8, 0.8, 2.7, 0.9],
)
add_heading(doc, "使用方法", 2)
add_code(
    doc,
    "python3 armstrong_relation.py samples/armstrong_a.txt llm_domains.json\n"
    "python3 armstrong_relation.py samples/armstrong_b.txt llm_domains.json\n"
    "python3 armstrong_relation.py samples/armstrong_c.txt llm_domains.json"
)

add_heading(doc, "六 测试与结果", 1)
add_text(
    doc,
    "自动化测试共 9 项，覆盖课件三个候选键用例、五个 3NF 用例和三个 Armstrong 主用例。候选键测试比较完整集合而非只检查单个答案；3NF 测试检查判定、分解结构、候选键补充和最小覆盖去冗余；Armstrong 测试逐一验证全部原子函数依赖。",
)
add_code(
    doc,
    "python3 -m unittest discover -s tests -v\n\n"
    "Ran 9 tests\n"
    "OK"
)
add_heading(doc, "异常处理", 2)
add_bullets(
    doc,
    [
        "输入为空、函数依赖缺少箭头或出现未知属性时，程序输出清晰错误信息并返回非零状态码。",
        "函数依赖右部可以包含多个属性，解析后自动拆为右部单属性形式。",
        "平凡函数依赖自动忽略，重复函数依赖自动去重。",
        "域值 JSON 缺少属性、类型错误、值重复或数量不足时停止构造。",
    ],
)
add_heading(doc, "实验总结", 1)
add_text(
    doc,
    "本实验把属性闭包作为统一基础：候选键通过闭包判断超键，3NF 通过闭包判断左部是否为超键，最小覆盖通过闭包删除冗余，Armstrong 关系则直接利用闭集构造反例。统一的数据结构减少了重复逻辑，也便于用同一组测试检查不同算法之间的一致性。",
)

# 页脚页码
for section in doc.sections:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("数据库系统课程实验 2    ")
    font_run(run, size=8, color="666666")
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)

doc.core_properties.title = "数据库系统课程实验 2 实验报告"
doc.core_properties.subject = "ER 建模 函数依赖 候选键 3NF Armstrong 关系"
doc.core_properties.author = "请填写姓名"
doc.save(OUTPUT)
print(OUTPUT)
