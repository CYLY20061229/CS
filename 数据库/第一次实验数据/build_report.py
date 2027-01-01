from copy import deepcopy
from pathlib import Path
import shutil

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "实验报告模板.docx"
OUTPUT = ROOT / "数据库系统课程实验报告_已完成.docx"
FONT = "Arial Unicode MS"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_borders(cell, color: str = "D9D9D9", size: str = "6") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = qn(f"w:{edge}")
        element = borders.find(tag)
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.find(qn("w:tcMar"))
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def configure_run(run, size=10.5, bold=False, color="000000") -> None:
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def add_body(doc, text: str, *, bold_lead: str | None = None, indent=True):
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.first_line_indent = Cm(0.74) if indent else Cm(0)
    if bold_lead and text.startswith(bold_lead):
        lead = p.add_run(bold_lead)
        configure_run(lead, bold=True)
        rest = p.add_run(text[len(bold_lead) :])
        configure_run(rest)
    else:
        run = p.add_run(text)
        configure_run(run)
    return p


def add_code(doc, sql: str):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.45)
    p.paragraph_format.right_indent = Cm(0.3)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.keep_together = True
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F3F5F5")
    p_pr.append(shd)
    run = p.add_run(sql.strip())
    configure_run(run, size=8.7, color="1F2933")
    return p


def add_heading(doc, text: str, level: int):
    style = "BigHead" if level == 1 else "SmallHead"
    p = doc.add_paragraph(style=style)
    run = p.add_run(text)
    configure_run(run, size=14 if level == 1 else 11.5, bold=True, color="000000")
    p.paragraph_format.keep_with_next = True
    if text == "二、实验环境与数据准备":
        p.paragraph_format.page_break_before = True
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if widths:
        for j, width in enumerate(widths):
            table.columns[j].width = width
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for j, header in enumerate(headers):
        cell = table.rows[0].cells[j]
        if widths:
            cell.width = widths[j]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, "244B48")
        set_cell_borders(cell)
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(str(header))
        configure_run(r, size=9.5, bold=True, color="FFFFFF")
    for i, row in enumerate(rows):
        cells = table.add_row().cells
        cells[0]._tc.getparent().get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, value in enumerate(row):
            cell = cells[j]
            if widths:
                cell.width = widths[j]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_borders(cell)
            set_cell_margins(cell)
            if i % 2:
                set_cell_shading(cell, "F2F7F6")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 1 and len(headers) > 2 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(value))
            configure_run(r, size=9.2)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def clear_body_keep_section(doc):
    body = doc._body._element
    sect_pr = body.sectPr
    for child in list(body):
        if child is not sect_pr:
            body.remove(child)


def main():
    shutil.copyfile(SOURCE, OUTPUT)
    doc = Document(OUTPUT)
    clear_body_keep_section(doc)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.35

    title = doc.add_paragraph(style="ReportTitle")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(18)
    title.paragraph_format.space_after = Pt(6)
    r = title.add_run("数据库系统课程实验报告")
    configure_run(r, size=22, bold=True, color="000000")

    term = doc.add_paragraph()
    term.alignment = WD_ALIGN_PARAGRAPH.CENTER
    term.paragraph_format.space_after = Pt(18)
    r = term.add_run("2026 年秋季学期")
    configure_run(r, size=12)

    for text in (
        "姓　名：陈扬            学　号：2024302111036",
        "班　级：6班             日　期：2026 年 10 月 10 日",
    ):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        configure_run(r, size=10.5)

    add_heading(doc, "一、实验目的", 1)
    add_body(
        doc,
        "本实验使用 DuckDB 完成 CSV 数据导入、基础查询、多表连接、聚合分组、子查询及表内增删改查。通过 Python 调用 DuckDB 执行 SQL，并将查询结果导出为 CSV，从而熟悉嵌入式分析型数据库的基本工作流程。",
    )
    add_body(
        doc,
        "实验重点是正确理解 students、courses、scores 三张表的主外键关系，并通过 student_id 与 course_id 完成成绩记录、学生信息和课程信息的关联。所有平均分统一使用 ROUND(..., 2) 保留两位小数。",
    )

    add_heading(doc, "二、实验环境与数据准备", 1)
    add_table(
        doc,
        ["项目", "配置或规模"],
        [
            ("操作系统", "macOS（Apple Silicon）"),
            ("运行环境", "Python 3.12、DuckDB 1.4.0"),
            ("开发方式", "Python 脚本调用 DuckDB，CSV 保存查询结果"),
            ("students.csv", "3000 条学生记录"),
            ("courses.csv", "80 条课程记录"),
            ("scores.csv", "60000 条成绩记录"),
            ("teachers.csv", "50 条教师原始记录；实验五按题目给出的 5 条数据重建 teachers 表"),
        ],
        [Cm(3.5), Cm(11.5)],
    )
    add_body(
        doc,
        "各脚本通过 Path(__file__).resolve().parent 确定文件位置。当脚本同级存在 data 目录时从 data 目录读取 CSV，否则从脚本所在目录读取。数据库文件统一命名为 school.duckdb。",
    )
    add_code(
        doc,
        "CREATE OR REPLACE TABLE students AS\n"
        "SELECT * FROM read_csv_auto('students.csv', header=TRUE);\n\n"
        "CREATE OR REPLACE TABLE courses AS\n"
        "SELECT * FROM read_csv_auto('courses.csv', header=TRUE);\n\n"
        "CREATE OR REPLACE TABLE scores AS\n"
        "SELECT * FROM read_csv_auto('scores.csv', header=TRUE);",
    )

    add_heading(doc, "三、实验内容与过程", 1)
    add_heading(doc, "3.1 实验一：基础查询", 2)
    add_body(
        doc,
        "首先查询所有学生的学号、姓名与出生年月。strftime 将 DATE 类型生日转换为 YYYY-MM，ORDER BY student_id 保证结果按学号升序。随后筛选 gender='女' 的记录。结果分别保存为 exp1_students.csv 和 exp1_females.csv。",
    )
    add_code(
        doc,
        "SELECT student_id AS 学号, name AS 姓名,\n"
        "       strftime(birthday, '%Y-%m') AS 出生年月\n"
        "FROM students\nORDER BY student_id;\n\n"
        "SELECT student_id AS 学号, name AS 姓名, gender AS 性别,\n"
        "       birthday AS 出生日期, department AS 学院,\n"
        "       class_name AS 班级, grade AS 年级\n"
        "FROM students\nWHERE gender = '女'\nORDER BY student_id;",
    )

    add_heading(doc, "3.2 实验二：JOIN 查询", 2)
    add_body(
        doc,
        "以 scores 为事实表，先按 student_id 连接 students，再按 course_id 连接 courses。完整成绩单输出学号、姓名、课程名和成绩；第二个查询增加 score > 80 条件，并按成绩降序排列。",
    )
    add_code(
        doc,
        "SELECT s.student_id AS 学号, s.name AS 姓名,\n"
        "       c.course_name AS 课程名, sc.score AS 成绩\n"
        "FROM scores AS sc\n"
        "JOIN students AS s ON sc.student_id = s.student_id\n"
        "JOIN courses AS c ON sc.course_id = c.course_id\n"
        "ORDER BY s.student_id, c.course_id, sc.semester;\n\n"
        "-- 在上述连接基础上增加筛选条件\n"
        "WHERE sc.score > 80\nORDER BY sc.score DESC, s.student_id, c.course_id;",
    )

    add_heading(doc, "3.3 实验三：聚合与分组", 2)
    add_body(
        doc,
        "课程统计按课程号和课程名分组，使用 AVG 计算平均分、COUNT 统计选课人次。HAVING 在分组完成后筛选平均分大于 70 的课程。学生最高成绩按学生分组并使用 MAX 计算。",
    )
    add_code(
        doc,
        "SELECT c.course_id AS 课程号, c.course_name AS 课程名,\n"
        "       ROUND(AVG(sc.score), 2) AS 平均分,\n"
        "       COUNT(*) AS 选课人次\n"
        "FROM scores AS sc\n"
        "JOIN courses AS c ON sc.course_id = c.course_id\n"
        "GROUP BY c.course_id, c.course_name\n"
        "HAVING AVG(sc.score) > 70\nORDER BY 平均分 DESC;\n\n"
        "SELECT s.student_id AS 学号, s.name AS 姓名,\n"
        "       MAX(sc.score) AS 最高成绩\n"
        "FROM scores AS sc\n"
        "JOIN students AS s ON sc.student_id = s.student_id\n"
        "GROUP BY s.student_id, s.name\nORDER BY s.student_id;",
    )

    add_heading(doc, "3.4 实验四：子查询", 2)
    add_body(
        doc,
        "先在公共表表达式 student_avg 中计算每名学生的平均分，再通过标量子查询取得最高平均分，外层查询返回所有达到该值的学生，可正确处理并列第一。另一个查询在 IN 子查询中定位选修指定课程的学号，外层返回去重后的学生姓名与学号。",
    )
    add_code(
        doc,
        "WITH student_avg AS (\n"
        "    SELECT s.student_id, s.name, AVG(sc.score) AS avg_score\n"
        "    FROM scores AS sc\n"
        "    JOIN students AS s ON sc.student_id = s.student_id\n"
        "    GROUP BY s.student_id, s.name\n"
        ")\n"
        "SELECT student_id AS 学号, name AS 姓名,\n"
        "       ROUND(avg_score, 2) AS 平均分\n"
        "FROM student_avg\n"
        "WHERE avg_score = (SELECT MAX(avg_score) FROM student_avg);\n\n"
        "SELECT DISTINCT s.student_id AS 学号, s.name AS 姓名\n"
        "FROM students AS s\n"
        "WHERE s.student_id IN (\n"
        "    SELECT sc.student_id\n"
        "    FROM scores AS sc\n"
        "    JOIN courses AS c ON sc.course_id = c.course_id\n"
        "    WHERE c.course_name IN ('数据库优化', '高性能计算')\n"
        ")\nORDER BY s.student_id;",
    )

    add_heading(doc, "3.5 实验五：数据库增删改查", 2)
    add_body(
        doc,
        "按照题目给出的结构新建 teachers 表并插入 5 条数据。随后将李老师的职称由讲师改为副教授，删除王老师的记录，最后查询所有男老师的姓名。为便于核对，脚本同时导出修改后的完整 teachers 表。",
    )
    add_code(
        doc,
        "CREATE TABLE teachers (\n"
        "    teacher_id VARCHAR PRIMARY KEY,\n"
        "    name VARCHAR NOT NULL,\n"
        "    title VARCHAR NOT NULL,\n"
        "    gender VARCHAR NOT NULL\n"
        ");\n\n"
        "UPDATE teachers SET title = '副教授' WHERE name = '李老师';\n"
        "DELETE FROM teachers WHERE name = '王老师';\n"
        "SELECT name AS 姓名 FROM teachers\n"
        "WHERE gender = '男' ORDER BY teacher_id;",
    )

    add_heading(doc, "四、实验结果与分析", 1)
    add_table(
        doc,
        ["实验", "输出文件", "结果摘要"],
        [
            ("实验一", "exp1_students.csv", "3000 行，按学号升序"),
            ("实验一", "exp1_females.csv", "1449 行女生记录"),
            ("实验二", "exp2_transcript.csv", "60000 行关联成绩，全部成绩均成功匹配学生和课程"),
            ("实验二", "exp2_filter.csv", "18543 行成绩大于 80"),
            ("实验三", "exp3_course_stats.csv", "80 门课程的平均分与选课人次"),
            ("实验三", "exp3_courses_avg_gt70.csv", "80 门课程平均分均大于 70"),
            ("实验三", "exp3_student_max_scores.csv", "3000 名学生的最高成绩"),
            ("实验四", "exp4_top_student.csv", "S00808 郑凯808，平均分 84.50"),
            ("实验四", "exp4_selected_course_students.csv", "1233 名学生选修至少一门指定课程"),
            ("实验五", "exp5_teachers_final.csv", "更新与删除后剩余 4 条记录"),
            ("实验五", "exp5_male_teachers.csv", "张老师、周老师"),
        ],
        [Cm(2.0), Cm(5.0), Cm(8.0)],
    )
    add_body(
        doc,
        "课程平均分范围为 73.08 至 75.51。专业课程44 的平均分最高，为 75.51；专业课程47 的平均分最低，为 73.08。由于所有课程平均分都超过 70，HAVING 查询返回全部 80 门课程，这与原始成绩整体分布一致。",
    )
    add_body(
        doc,
        "成绩表连接后仍为 60000 行，说明 scores 中的 student_id 和 course_id 均能在对应维表中找到匹配记录。实验五执行后，李老师职称为副教授，王老师已删除；剩余男老师为张老师和周老师。",
    )

    add_heading(doc, "五、实验问题与解决方法", 1)
    add_body(
        doc,
        "问题一：CSV 表头包含 UTF-8 BOM。解决方法是使用 read_csv_auto 自动识别编码和字段类型，导入后字段名可正常作为 student_id、course_id 等列使用。",
        bold_lead="问题一：",
    )
    add_body(
        doc,
        "问题二：结果文件可能与数据库或脚本不在同一工作目录。解决方法是以 __file__ 为基准构造绝对路径，使脚本从任意终端目录启动时仍能找到数据并将结果写到脚本所在位置。",
        bold_lead="问题二：",
    )
    add_body(
        doc,
        "问题三：WHERE 不能直接筛选聚合后的平均分。解决方法是在 GROUP BY 之后使用 HAVING AVG(score) > 70。最高平均分学生则先计算每名学生平均分，再用子查询取得最大值。",
        bold_lead="问题三：",
    )
    add_body(
        doc,
        "问题四：同一学生可能在不同学期选修同一课程。完整成绩单保留每条成绩记录；查询指定课程学生时使用 DISTINCT 去重，避免同一学生重复出现。",
        bold_lead="问题四：",
    )

    add_heading(doc, "六、实验总结", 1)
    add_body(
        doc,
        "本次实验完成了 DuckDB 数据库创建、CSV 导入、基础过滤、三表连接、分组聚合、子查询以及教师表的插入、更新、删除和查询。运行结果验证了表间连接完整性，并通过 CSV 输出保留了每项实验的可复查结果。",
    )
    add_body(
        doc,
        "DuckDB 无需部署独立服务器，适合对本地 CSV 做分析查询。通过在 Python 中封装数据装载和结果导出逻辑，可以保持 SQL 清晰，并让实验过程具有较好的可重复性。",
    )

    doc.core_properties.title = "数据库系统课程实验报告"
    doc.core_properties.subject = "DuckDB 基础使用与 SQL 查询实验"
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
