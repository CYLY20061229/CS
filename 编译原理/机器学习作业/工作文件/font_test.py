from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

doc = Document()
for font in ["STSong", "Songti SC", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "SimSun", "Microsoft YaHei"]:
    p = doc.add_paragraph()
    r = p.add_run(f"{font}：机器学习中文字体测试，答案与计算步骤。")
    r.font.name = font
    r.font.size = Pt(14)
    r._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), font)
    r._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), font)
    r._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), font)
doc.save("/Users/chenyang/Desktop/编译原理/机器学习作业/工作文件/font_test.docx")
