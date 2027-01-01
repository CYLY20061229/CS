from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUTPUT = Path("/Users/chenyang/Desktop/软件构件模式/7/设计说明_2024302111036_陈扬.docx")


def set_run_font(run, east_asia="PingFang SC", ascii_font="Arial", size=11, bold=False):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)
    fonts = run._element.get_or_add_rPr().get_or_add_rFonts()
    fonts.set(qn("w:eastAsia"), "PingFang SC")
    fonts.set(qn("w:ascii"), ascii_font)
    fonts.set(qn("w:hAnsi"), ascii_font)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=75, start=110, bottom=75, end=110):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color="D9D9D9", size="6"):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        node = borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:color"), color)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, "黑体", "Arial", 15 if level == 1 else 12, True)
    return p


def add_body(doc, text, first_line=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.45
    p.paragraph_format.space_after = Pt(6)
    if first_line:
        p.paragraph_format.first_line_indent = Pt(22)
    r = p.add_run(text)
    set_run_font(r, "宋体", "Arial", 11)
    return p


def add_code(doc, lines):
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.08
        r = p.add_run(line)
        set_run_font(r, "等线", "Courier New", 9.5)


doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.78)
section.bottom_margin = Inches(0.72)
section.left_margin = Inches(0.82)
section.right_margin = Inches(0.82)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Arial"
normal.font.size = Pt(11)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "PingFang SC")

# 清除Word内置Title样式可能携带的标题下边框。
title_ppr = styles["Title"]._element.get_or_add_pPr()
title_border = title_ppr.find(qn("w:pBdr"))
if title_border is not None:
    title_ppr.remove(title_border)

title = doc.add_paragraph(style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title.paragraph_format.space_before = Pt(20)
title.paragraph_format.space_after = Pt(8)
r = title.add_run("第七次课实践作业设计说明")
set_run_font(r, "黑体", "Arial", 23, True)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
subtitle.paragraph_format.space_after = Pt(20)
r = subtitle.add_run("反射基础与 JDK 动态代理")
set_run_font(r, "黑体", "Arial", 15, False)

info = doc.add_table(rows=3, cols=2)
info.alignment = WD_TABLE_ALIGNMENT.CENTER
info.autofit = False
info.columns[0].width = Inches(1.6)
info.columns[1].width = Inches(4.7)
set_table_borders(info)
for row, (label, value) in zip(info.rows, (("姓名", "陈扬"), ("学号", "2024302111036"), ("课程任务", "第七次课实践作业"))):
    for cell in row.cells:
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
    set_cell_shading(row.cells[0], "D9EAF7")
    p0 = row.cells[0].paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p0.add_run(label), "黑体", "Arial", 11, True)
    p1 = row.cells[1].paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p1.add_run(value), "宋体", "Arial", 11)

add_heading(doc, "一 任务概述", 1)
add_body(doc, "本工程围绕校园活动 A-701 的场地登记和设备借用展开。在不修改真实业务类的前提下，先使用 Java 反射查找并执行接口方法，再使用 JDK 动态代理为两个不同业务接口统一增加方法名、参数和真实返回值记录。")

table = doc.add_table(rows=1, cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.autofit = False
widths = (1.45, 1.6, 1.75, 2.1)
headers = ("任务", "完成位置", "关键技术", "验收结果")
for idx, cell in enumerate(table.rows[0].cells):
    cell.width = Inches(widths[idx])
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_shading(cell, "1F4E78")
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rr = p.add_run(headers[idx])
    rr.font.color.rgb = RGBColor(255, 255, 255)
    rr.font.bold = True
    rr.font.size = Pt(10)
    rr._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "PingFang SC")
rows = [
    ("B 反射调用", "ReflectionTask", "Class、getMethod、Method.invoke", "借用结果为 2，场地登记成功"),
    ("C 统一记录", "StudentHandler", "InvocationHandler", "记录方法、参数和真实结果"),
    ("D 跨接口复用", "ProxyTask", "Proxy.newProxyInstance", "同一处理器类服务两个接口"),
    ("选做 Lambda", "LambdaDemo", "Lambda InvocationHandler", "行为与普通处理器一致"),
]
for ri, values in enumerate(rows):
    cells = table.add_row().cells
    for idx, value in enumerate(values):
        cells[idx].width = Inches(widths[idx])
        cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cells[idx])
        if ri % 2 == 1:
            set_cell_shading(cells[idx], "F2F7FB")
        p = cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in (0, 1) else WD_ALIGN_PARAGRAPH.LEFT
        set_run_font(p.add_run(value), "宋体", "Arial", 9.5)
set_table_borders(table)

add_heading(doc, "二 设计说明", 1)
add_body(doc, "VenueService.reserve 接收活动编号和场地名并返回登记回执；EquipmentService.borrow 接收设备名和数量，更新真实对象中的累计数量并返回回执，getBorrowedCount 返回累计值。反射任务通过 EquipmentService.class 获得类型信息，使用方法名和声明参数类型查找 Method。borrow 的第二个形参是基本类型，所以查找签名必须使用 int.class。Method.invoke(target, args) 在指定真实对象上执行方法，因此借用后查询同一个 target 才能得到 2。动态代理中，JDK 生成的代理对象接收接口调用，并把本次方法和实参交给 StudentHandler.invoke。target 在构造处理器时保存；处理器输出开始记录后，通过 ProxySupport.callTarget 只委托一次，取得真实 result，再输出完成记录并原样返回。InvocationHandler.invoke 是统一拦截入口，Method.invoke 才负责执行真实业务。场地和设备分别创建目标对象、处理器实例和代理对象，但复用同一个 StudentHandler 类，因此记录逻辑只维护一份。直接调用与代理调用最终执行相同业务方法，输入相同时业务结果一致，代理调用仅额外产生统一记录。")

add_heading(doc, "三 对象调用路径", 1)
path = doc.add_paragraph()
path.alignment = WD_ALIGN_PARAGRAPH.CENTER
path.paragraph_format.space_before = Pt(10)
path.paragraph_format.space_after = Pt(10)
path.paragraph_format.line_spacing = 1.5
for index, text in enumerate((
    "调用者",
    "JDK 代理对象",
    "StudentHandler.invoke(proxy, method, args)",
    "ProxySupport.callTarget(target, method, args)",
    "Method.invoke(target, args)",
    "真实业务对象",
)):
    if index:
        rr = path.add_run("\n↓\n")
        set_run_font(rr, "黑体", "Arial", 11, True)
    rr = path.add_run(text)
    set_run_font(rr, "黑体", "Arial", 11, index in (0, 5))

add_body(doc, "method 和 args 由 JDK 代理机制在接口调用发生时提供；target 在 new StudentHandler(target) 时保存。真实对象返回的 result 依次经过 Method.invoke、ProxySupport、StudentHandler 和代理对象，最终回到调用者。", False)

add_heading(doc, "四 核心实现", 1)
add_heading(doc, "4.1 反射调用", 2)
add_code(doc, [
    'Method borrow = EquipmentService.class.getMethod(',
    '        "borrow", String.class, int.class);',
    'Object result = borrow.invoke(target, "投影仪", 2);',
    'Method count = EquipmentService.class.getMethod("getBorrowedCount");',
    'Object countResult = count.invoke(target);',
])
add_heading(doc, "4.2 动态代理处理器", 2)
add_code(doc, [
    'System.out.println("开始:" + method.getName()',
    '        + " 参数:" + ProxySupport.arguments(args));',
    'Object result = ProxySupport.callTarget(target, method, args);',
    'System.out.println("完成:" + method.getName() + " 结果:" + result);',
    'return result;',
])
add_heading(doc, "4.3 两个接口复用同一处理器类", 2)
add_body(doc, "场地代理的接口数组、变量类型和 target 都对应 VenueService；设备代理的三者都对应 EquipmentService。二者分别 new StudentHandler(target)，复用的是处理器类中的记录与委托代码，而不是混用同一个目标对象。", False)

doc.add_page_break()
add_heading(doc, "五 运行结果", 1)
add_heading(doc, "5.1 ReflectionTask", 2)
add_code(doc, [
    "设备借用已登记:投影仪:2",
    "累计借用:2",
    "场地已登记:A-701:教学楼201",
])
add_heading(doc, "5.2 ProxyTask", 2)
add_code(doc, [
    "开始:reserve 参数:[A-701, 教学楼201]",
    "完成:reserve 结果:场地已登记:A-701:教学楼201",
    "场地已登记:A-701:教学楼201",
    "开始:borrow 参数:[投影仪, 2]",
    "完成:borrow 结果:设备借用已登记:投影仪:2",
    "设备借用已登记:投影仪:2",
    "开始:getBorrowedCount 参数:[]",
    "完成:getBorrowedCount 结果:2",
    "累计借用:2",
])
add_heading(doc, "5.3 LambdaDemo 选做", 2)
add_code(doc, [
    "开始:borrow 参数:[投影仪, 2]",
    "完成:borrow 结果:设备借用已登记:投影仪:2",
    "设备借用已登记:投影仪:2",
    "开始:getBorrowedCount 参数:[]",
    "完成:getBorrowedCount 结果:2",
    "累计借用:2",
])

doc.add_page_break()
add_heading(doc, "六 验收要点", 1)
checks = [
    ("int.class 与 Integer.class", "反射按精确签名查找；原方法声明为 int，因此使用 int.class。"),
    ("两种 invoke", "InvocationHandler.invoke 接收代理分派；Method.invoke 在指定 target 上执行真实方法。"),
    ("不能 invoke(proxy)", "这会再次进入处理器并形成递归，应向真实 target 委托。"),
    ("无参方法", "无参调用的 args 可能为 null，ProxySupport.arguments 会安全显示为 []。"),
    ("真实返回值", "String 和 int 都可经 Object result 传递，int 会自动装箱为 Integer。"),
    ("代理类型", "JDK 代理实现接口，不能转换成 VenueServiceImpl 或 EquipmentServiceImpl。"),
]
check_table = doc.add_table(rows=1, cols=2)
check_table.alignment = WD_TABLE_ALIGNMENT.CENTER
check_table.autofit = False
for idx, (header, width) in enumerate((("问题", 2.0), ("回答", 4.6))):
    cell = check_table.rows[0].cells[idx]
    cell.width = Inches(width)
    set_cell_shading(cell, "D9EAF7")
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p.add_run(header), "黑体", "Arial", 10, True)
for ri, (question, answer) in enumerate(checks):
    cells = check_table.add_row().cells
    for idx, value in enumerate((question, answer)):
        cells[idx].width = Inches(2.0 if idx == 0 else 4.6)
        cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cells[idx])
        if ri % 2 == 1:
            set_cell_shading(cells[idx], "F7F7F7")
        p = cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_run_font(p.add_run(value), "宋体", "Arial", 9.5)
set_table_borders(check_table)

add_heading(doc, "七 自查结论", 1)
add_body(doc, "工程已完成必做任务 B、C、D、E，并补充 Lambda 选做版本。业务接口和真实实现保持不变；每次代理业务只委托一次；设备累计查询使用同一个真实对象；构建与四个必做入口及 LambdaDemo 均已验证。")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
rr = footer.add_run("陈扬  2024302111036  第七次课实践作业")
set_run_font(rr, "宋体", "Arial", 9)

doc.core_properties.title = "第七次课实践作业设计说明"
doc.core_properties.subject = "反射基础与JDK动态代理"
doc.core_properties.author = "陈扬"
doc.save(OUTPUT)
print(OUTPUT)
