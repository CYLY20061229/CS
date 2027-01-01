from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).parent
PROJECT = ROOT / "work" / "04_学生起始工程_第9次课"
OUT = ROOT / "第9次课_2024302111036_陈扬" / "设计说明_2024302111036_陈扬.docx"


def set_run_font(run, name="微软雅黑", size=11, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    lang = run._element.rPr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        run._element.rPr.append(lang)
    lang.set(qn("w:eastAsia"), "zh-CN")
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, *, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.LEFT, size=10.5):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, color=color)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    set_run_font(run, size=9)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)
    run = paragraph.add_run(" 页")
    set_run_font(run, size=9)


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, "微软雅黑", 15 if level == 1 else 12, True)
    return p


def add_body(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.first_line_indent = Pt(22)
    r = p.add_run(text)
    set_run_font(r)
    return p


def add_code_block(doc, text):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    cell = table.cell(0, 0)
    shade(cell, "F4F6F8")
    cell.text = ""
    for i, line in enumerate(text.rstrip().splitlines()):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(line)
        r.font.name = "微软雅黑"
        r._element.rPr.rFonts.set(qn("w:ascii"), "微软雅黑")
        r._element.rPr.rFonts.set(qn("w:hAnsi"), "微软雅黑")
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        r._element.rPr.rFonts.set(qn("w:cs"), "微软雅黑")
        lang = OxmlElement("w:lang")
        lang.set(qn("w:eastAsia"), "zh-CN")
        r._element.rPr.append(lang)
        r.font.size = Pt(8.5)
    return table


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # Reuse the supplied Chinese task document as the font/theme carrier so the
    # final file renders consistently in the course environment.
    doc = Document(ROOT / "710ffe4f9af16424caf070d223f8c1ee.docx")
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = doc.styles
    styles["Normal"].font.name = "微软雅黑"
    styles["Normal"]._element.rPr.rFonts.set(qn("w:ascii"), "微软雅黑")
    styles["Normal"]._element.rPr.rFonts.set(qn("w:hAnsi"), "微软雅黑")
    styles["Normal"]._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    styles["Normal"].font.size = Pt(11)
    for style_name in ("Title", "Heading 1", "Heading 2"):
        style = styles[style_name]
        style.font.color.rgb = RGBColor(0, 0, 0)
    for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(8)
    r = title.add_run("第9次课实践设计说明")
    set_run_font(r, "微软雅黑", 18, True)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    r = subtitle.add_run("Spring AOP 校园活动办理记录")
    set_run_font(r, "微软雅黑", 13, True, (47, 84, 150))

    meta = doc.add_table(rows=2, cols=3)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta.style = "Table Grid"
    values = [("姓名", "陈扬", "学号"), ("课程任务", "第9次课", "2024302111036")]
    for i, row in enumerate(values):
        for j, val in enumerate(row):
            set_cell_text(meta.cell(i, j), val, bold=(j != 1), align=WD_ALIGN_PARAGRAPH.CENTER)
            if j != 1:
                shade(meta.cell(i, j), "D9EAF7")

    add_heading(doc, "1. 实现概述")
    add_body(doc, "保留 VenueService 与 EquipmentService 的业务职责，由 Spring 通过构造器注入 VenueStore 和 NoticeSender；AOP 在办理方法外统一输出开始、参数、完成和结果。BasicConfig 使用前置与返回后通知，AroundConfig 使用环绕通知，并分别扫描 basic 与 around 包，避免重复增强。")

    add_heading(doc, "2. 切点与修改位置")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(("文件", "修改", "作用")):
        set_cell_text(table.rows[0].cells[i], text, bold=True, color=(255, 255, 255), align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(table.rows[0].cells[i], "2F5597")
    rows = [
        ("BasicConfig", "启用接口代理", "加载基础通知切面"),
        ("RecordAspect", "@Before、@AfterReturning", "记录调用前与正常返回后"),
        ("AroundConfig", "启用接口代理", "加载环绕通知切面"),
        ("AroundRecordAspect", "一次 proceed 并返回 result", "包围真实调用且保留回执"),
    ]
    for row_data in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row_data):
            set_cell_text(cells[i], text, align=WD_ALIGN_PARAGRAPH.CENTER)

    add_body(doc, "切点仅匹配 VenueOperations.reserve(..) 与 EquipmentOperations.borrow(..)。两个查询方法不在表达式中，因此只返回数量，不输出办理记录。")

    add_heading(doc, "3. 调用关系图")
    flow = doc.add_table(rows=1, cols=7)
    flow.alignment = WD_TABLE_ALIGNMENT.CENTER
    flow.autofit = True
    labels = ["调用者", "→", "Spring 接口代理", "→", "切面通知", "→", "真实业务对象"]
    fills = ["D9EAF7", "FFFFFF", "B4C6E7", "FFFFFF", "FFE699", "FFFFFF", "C6E0B4"]
    for i, label in enumerate(labels):
        set_cell_text(flow.cell(0, i), label, bold=(i % 2 == 0), align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5)
        shade(flow.cell(0, i), fills[i])
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("返回路径：真实业务生成回执 → 切面记录结果 → 代理原样返回 → 调用者")
    set_run_font(r, size=10)

    add_heading(doc, "4. 关键问题说明")
    add_body(doc, "完成记录位于站内信之后，是因为站内信在真实业务方法内部执行；业务正常返回后，@AfterReturning 或 proceed() 后的语句才会输出完成记录。回执仍由业务方法创建，切面只读取并记录 result，环绕通知原样 return result。直接 new VenueService 能得到业务对象，却没有经过 Spring 容器创建的代理，因此不会触发切面；同理，this.inner() 形式的内部调用不经过外部代理。只写 @Aspect 而不注册为 Bean，Spring 无法发现该切面。")

    add_heading(doc, "5. IoC 与 AOP 的分工")
    add_body(doc, "IoC 负责创建对象并装配依赖，调用者面向 VenueOperations、EquipmentOperations 接口获取容器中的对象。AOP 由 Spring 创建代理，切点决定哪些代理调用被增强。@AfterReturning 只在正常返回后执行，不等同于无论成功失败都会执行的 @After。")

    doc.add_page_break()
    add_heading(doc, "附录：运行记录")
    for name in ("BasicTask", "AroundTask"):
        add_heading(doc, name, level=2)
        text = (PROJECT / f"{name}运行记录.txt").read_text(encoding="utf-8")
        add_code_block(doc, text)

    add_page_number(section.footer.paragraphs[0])
    doc.core_properties.title = "第9次课实践设计说明"
    doc.core_properties.subject = "Spring AOP 校园活动办理记录"
    doc.core_properties.author = "陈扬"
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
