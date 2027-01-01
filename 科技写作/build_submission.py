from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "科技论文作业_提交版_请替换姓名学号.docx"
FIG1 = ROOT / "evidencegate_flow.png"
FIG2 = ROOT / "evidencegate_results.png"


def simulate(seed=20261130, n=12000):
    rng = np.random.default_rng(seed)
    # 三类检索环境：充分证据、证据稀疏、证据冲突。
    scene = rng.choice(3, size=n, p=[0.45, 0.30, 0.25])
    claims = rng.integers(2, 7, size=n)
    coverage = np.zeros(n)
    conflict = np.zeros(n)
    confidence = np.zeros(n)
    concentration = np.zeros(n)
    unsafe = np.zeros(n, dtype=bool)
    for i, s in enumerate(scene):
        m = int(claims[i])
        if s == 0:
            support = rng.beta(8, 2, size=m)
            contra = rng.beta(1, 12, size=m)
        elif s == 1:
            support = rng.beta(3, 5, size=m)
            contra = rng.beta(1.5, 9, size=m)
        else:
            support = rng.beta(5, 3, size=m)
            contra = rng.beta(4, 4, size=m)
        weights = rng.dirichlet(np.ones(m))
        coverage[i] = float(np.sum(weights * support))
        conflict[i] = float(np.max(contra))
        concentration[i] = float(rng.beta(5, 2) if s != 0 else rng.beta(2, 5))
        confidence[i] = float(np.clip(0.48 + 0.46 * coverage[i] - 0.08 * conflict[i] + rng.normal(0, .09), 0, 1))
        # 风险真值只由仿真中的潜在支持与冲突决定，避免用门控分数自我证明。
        unsafe[i] = (np.min(support) < .34) or (np.max(contra) > .66)

    accept_conf = confidence >= .72
    accept_cov = coverage >= .64
    score = coverage - .55 * conflict - .18 * concentration
    accept_joint = (score >= .28) & (conflict <= .66)

    def metrics(accept):
        accepted = int(accept.sum())
        risky = int((accept & unsafe).sum())
        safe = int((~unsafe).sum())
        return {
            "acceptance": accepted / n,
            "risk": risky / max(accepted, 1),
            "safe_recall": int((accept & ~unsafe).sum()) / max(safe, 1),
        }
    return {
        "置信度门控": metrics(accept_conf),
        "覆盖率门控": metrics(accept_cov),
        "联合门控": metrics(accept_joint),
    }


RESULTS = simulate()


def make_figures():
    font_path = "/System/Library/Fonts/PingFang.ttc"
    font = ImageFont.truetype(font_path, 34)
    small = ImageFont.truetype(font_path, 27)
    bold = ImageFont.truetype(font_path, 34, index=1)
    img = Image.new("RGB", (1800, 500), "white")
    d = ImageDraw.Draw(img)
    boxes = [
        (40, "回答分解\n原子事实主张"),
        (480, "证据对齐\n支持与冲突匹配"),
        (920, "联合评分\n覆盖 冲突 来源集中"),
        (1360, "策略输出\n回答 引证 或拒答"),
    ]
    for x, label in boxes:
        d.rounded_rectangle((x, 120, x+340, 325), radius=14, fill="#EAF2F8", outline="#355C7D", width=4)
        d.multiline_text((x+170, 222), label, font=font, fill="#111111", anchor="mm", align="center", spacing=12)
    for x in (390, 830, 1270):
        d.line((x, 222, x+65, 222), fill="#355C7D", width=6)
        d.polygon([(x+65, 222), (x+48, 210), (x+48, 234)], fill="#355C7D")
    d.text((900, 420), "所有分数均由同一组检索证据计算，门控不修改生成内容", font=small, fill="#444444", anchor="mm")
    img.save(FIG1)

    names = list(RESULTS)
    acceptance = [RESULTS[n]["acceptance"] * 100 for n in names]
    risk = [RESULTS[n]["risk"] * 100 for n in names]
    safe_recall = [RESULTS[n]["safe_recall"] * 100 for n in names]
    img = Image.new("RGB", (1500, 850), "white")
    d = ImageDraw.Draw(img)
    left, top, right, bottom = 130, 120, 1430, 700
    for v in range(0, 101, 20):
        y = bottom - (bottom-top) * v / 100
        d.line((left, y, right, y), fill="#D9D9D9", width=2)
        d.text((left-20, y), str(v), font=small, fill="#333333", anchor="rm")
    d.line((left, top, left, bottom), fill="#333333", width=3)
    d.line((left, bottom, right, bottom), fill="#333333", width=3)
    colors = ["#4C78A8", "#E45756", "#72B7B2"]
    legends = ["接受率", "接受后风险率", "安全样本召回率"]
    values = [acceptance, risk, safe_recall]
    group_w, bar_w = 400, 90
    for gi, name in enumerate(names):
        cx = left + 220 + gi * group_w
        for bi in range(3):
            val = values[bi][gi]
            x0 = cx + (bi-1)*bar_w
            y0 = bottom - (bottom-top) * val / 100
            d.rectangle((x0, y0, x0+bar_w-8, bottom), fill=colors[bi])
            d.text((x0+(bar_w-8)/2, y0-10), f"{val:.1f}", font=small, fill="#222222", anchor="mb")
        d.text((cx+bar_w/2-4, bottom+40), name, font=small, fill="#222222", anchor="ma")
    lx = 420
    for i, label in enumerate(legends):
        x0 = lx + i*340
        d.rectangle((x0, 45, x0+42, 75), fill=colors[i])
        d.text((x0+55, 60), label, font=small, fill="#222222", anchor="lm")
    d.text((45, (top+bottom)/2), "比例（%）", font=small, fill="#222222", anchor="mm")
    img.save(FIG2)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_border(cell, color="D9D9D9", sz="6"):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        node = borders.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), sz)
        node.set(qn("w:color"), color)


def set_cell_margins(cell, top=100, start=100, bottom=100, end=100):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in("w:tcMar")
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        el = tcMar.find(qn(f"w:{m}"))
        if el is None:
            el = OxmlElement(f"w:{m}")
            tcMar.append(el)
        el.set(qn("w:w"), str(v))
        el.set(qn("w:type"), "dxa")


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.append(fld)
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)


def set_run_font(run, east="Arial Unicode MS", west="Times New Roman", size=10.5, bold=False):
    run.font.name = west
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_para(doc, text, first=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=2, line=1.25):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if first:
        p.paragraph_format.first_line_indent = Cm(.74)
    r = p.add_run(text)
    set_run_font(r)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8 if level == 1 else 5)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east="Arial Unicode MS", size=12 if level == 1 else 11, bold=True)
    return p


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    set_run_font(r, size=9)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        set_cell_shading(hdr[i], "355C7D")
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            if widths:
                cell.width = Cm(widths[ci])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            set_cell_border(cell)
            if ri > 0 and ri % 2 == 0:
                set_cell_shading(cell, "F3F7FA")
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci != len(headers)-1 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    set_run_font(r, size=9, bold=(ri == 0))
                    if ri == 0:
                        r.font.color.rgb = RGBColor(255, 255, 255)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def build_doc():
    make_figures()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.4)
    sec.header_distance = Cm(1.0)
    sec.footer_distance = Cm(1.0)
    add_page_number(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Unicode MS")
    normal.font.size = Pt(10.5)

    title_style = doc.styles["Title"]
    title_style.font.color.rgb = RGBColor(0, 0, 0)
    title_style._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Unicode MS")
    ppr = title_style._element.get_or_add_pPr()
    pbd = ppr.find(qn("w:pBdr"))
    if pbd is not None:
        ppr.remove(pbd)

    title = doc.add_paragraph()
    title.style = doc.styles["Title"]
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(8)
    r = title.add_run("面向检索增强生成的证据覆盖与冲突联合门控方法")
    set_run_font(r, east="Arial Unicode MS", size=18, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("作者：请替换姓名    学号：请替换学号")
    set_run_font(r, east="Arial Unicode MS", size=11, bold=True)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("单位：请替换学院与专业")
    set_run_font(r, size=10)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("摘要  ")
    set_run_font(r, east="Arial Unicode MS", size=10.5, bold=True)
    abstract = (
        "检索增强生成通过外部证据缓解大语言模型的知识滞后，但检索到文档并不等于回答中的每项事实都获得支持。"
        "现有系统常依据生成置信度或整体相关性决定是否回答，容易忽略局部事实缺证与证据相互冲突。"
        "本文提出EvidenceGate，一种面向回答后校验的联合门控方法。该方法先将回答分解为带权原子事实主张，再在同一组检索证据上计算加权覆盖率、最大冲突度与来源集中度，最后依据联合分数选择完整回答、附带不确定性提示或拒答。"
        "本文给出门控规则的边界分析，并在固定随机种子的12000个合成样本上进行机制验证。仿真结果表明，联合门控的接受后风险率为"
        f"{RESULTS['联合门控']['risk']*100:.1f}%，低于置信度门控的{RESULTS['置信度门控']['risk']*100:.1f}%和覆盖率门控的{RESULTS['覆盖率门控']['risk']*100:.1f}%；"
        f"同时保留{RESULTS['联合门控']['safe_recall']*100:.1f}%的安全样本。"
        "这些结果仅说明三个信号在受控分布下的互补性，不代表真实问答系统的最终性能。本文进一步讨论了主张分解误差、证据源相关性和阈值迁移等限制，为后续真实数据评测提供可执行方案。"
    )
    r = p.add_run(abstract)
    set_run_font(r)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("关键词  ")
    set_run_font(r, east="Arial Unicode MS", bold=True)
    r = p.add_run("检索增强生成；事实一致性；证据覆盖；冲突检测；选择性回答")
    set_run_font(r)

    add_heading(doc, "1 引言")
    add_para(doc, "大语言模型能够生成连贯文本，却可能给出缺乏依据或与事实不符的内容。检索增强生成（Retrieval-Augmented Generation，RAG）在生成前从外部语料中检索相关片段，使回答能够利用更新、更可追溯的知识[1]。稠密检索、开放域问答基准与通用检索评测推动了这一范式的发展[2-4]。然而，检索只保证系统获得了若干候选文档，并不保证回答中的全部事实都被这些文档支持。")
    add_para(doc, "实际系统中的失败通常不是“整段回答完全错误”这么简单。一段回答可能包含多个事实主张，其中主要结论有证据，附带的时间、数量或因果关系却没有证据；不同来源也可能分别支持和反驳同一主张。若系统仅使用生成概率、检索相似度或平均支持分数，一个高分主张可能掩盖低分主张，冲突证据也可能被整体平均值稀释。对医疗、法律和科研检索等场景而言，这类局部失真会削弱引用的可审计性。")
    add_para(doc, "本文关注的问题是：在不重新训练生成模型的条件下，如何利用已有检索证据决定回答、提示不确定性或拒答。为此，本文提出EvidenceGate。方法将回答转换为原子事实主张集合，用重要性权重聚合逐主张支持度，同时保留最大冲突度，并以来源集中度惩罚多个表面独立、实则来自同一信息源的证据。三个信号共同进入门控规则，避免把“回答流畅”误作“证据充分”。")
    add_para(doc, "本文的主要工作如下。第一，给出回答主张、证据支持、证据冲突和来源集中度的统一形式化描述。第二，设计包含硬冲突约束的联合门控规则，并说明覆盖率与冲突度不可相互替代。第三，构造可复现仿真实验，对比置信度门控、覆盖率门控和联合门控；实验仅用于验证机制互补性，并明确区分合成证据与真实系统结论。")

    add_heading(doc, "2 相关工作")
    add_heading(doc, "2.1 检索增强生成", 2)
    add_para(doc, "RAG将参数化记忆与非参数化文档索引结合，在知识密集型任务中改善了事实获取和来源追踪[1]。DPR利用双编码器实现开放域问答中的稠密检索[2]，FiD则在生成阶段融合多篇检索文档[3]。BEIR表明，不同数据域和查询类型会显著影响检索器的迁移表现[4]。因此，即使生成器保持不变，检索证据的覆盖和质量仍会随部署环境变化。")
    add_heading(doc, "2.2 事实一致性与选择性回答", 2)
    add_para(doc, "TruthfulQA从问题设计角度评估模型是否模仿常见误解[5]；SelfCheckGPT通过多次采样的一致性识别潜在幻觉[6]；FActScore将长文本分解为原子事实并逐项核验[7]。Self-RAG进一步把检索、生成和反思控制整合到同一模型中[8]。这些工作表明，长回答应在事实粒度上检查，而不是只给出单一整体标签。本文采用回答后门控路线，不要求重新训练生成器，重点分析支持、冲突和来源依赖三个信号如何共同影响回答决策。")

    add_heading(doc, "3 问题定义")
    add_para(doc, "设生成回答被分解为m个原子事实主张a₁，a₂，…，aₘ，每个主张具有重要性权重wᵢ，且所有权重之和为1。检索器返回证据集合E。对于主张aᵢ和证据eⱼ，证据匹配器输出支持分数sᵢⱼ与冲突分数hᵢⱼ，二者均位于0到1之间。这里的分数表示模型判断，不等同于事实真值。")
    add_para(doc, "逐主张支持度定义为cᵢ＝maxⱼsᵢⱼ，加权覆盖率定义为C＝Σᵢwᵢcᵢ。最大冲突度定义为H＝maxᵢ,ⱼhᵢⱼ，用于保留最强反证，避免平均操作将局部冲突抵消。若证据片段来自k个来源，令各来源贡献比例为p₁至pₖ，则来源集中度D＝Σpᵣ²。D越大，证据越集中于少数来源，独立交叉验证越弱。")
    add_para(doc, "系统的输出不是简单的对错判断，而是三种动作：当证据充分且冲突较低时完整回答；当覆盖接近阈值但存在局部缺证时，保留有证据部分并附加不确定性提示；当冲突超过上限或联合分数不足时拒答，并返回需要补充的主张。该设计将风险控制与用户可用性分开，避免把所有不确定回答都静默删除。")

    add_heading(doc, "4 EvidenceGate方法")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(FIG1), width=Cm(15.6))
    add_caption(doc, "图1 EvidenceGate处理流程")
    add_heading(doc, "4.1 回答分解与证据对齐", 2)
    add_para(doc, "回答分解阶段删除纯修辞成分，将可被外部证据验证的陈述拆为最小主张。时间、主体、数值、比较关系和因果关系应分别保留，避免一个复合句只得到一个支持标签。重要性权重由主张是否直接回答问题、是否包含关键数量以及是否影响结论确定。为减少主观性，部署时可先使用固定规则，再通过标注集校准。")
    add_para(doc, "证据对齐阶段对每个主张检索候选句，并同时估计支持与冲突。支持度回答“证据是否足以推出该主张”，冲突度回答“证据是否与该主张不相容”。二者不是互补概率：同一主张可能既缺少直接支持，也没有明确反证；多个来源也可能同时给出相反结论。")
    add_heading(doc, "4.2 联合门控规则", 2)
    add_para(doc, "本文使用联合分数G＝C－λH－μD，其中λ和μ分别控制冲突与来源集中惩罚。若H高于硬阈值τₕ，则无论G多高都拒绝完整回答；否则，当G不低于接受阈值τₐ时完整回答，当G位于提示区间时输出带不确定性提示的回答，其余情况拒答。仿真实验设置λ＝0.55、μ＝0.18、τₕ＝0.66、τₐ＝0.28。阈值仅用于受控实验，不能直接迁移到真实业务。")
    add_para(doc, "覆盖率和冲突度具有互补性。假设一个回答含有一个高权重但被明确反驳的主张，以及若干高支持的次要主张，则整体覆盖率仍可能较高；硬冲突约束可以阻止该回答被接受。反之，若所有证据均未形成直接反驳，但多个关键主张缺证，则H较低，只有覆盖率能够触发拒答。来源集中度则处理第三种情况：多个证据片段虽然数量较多，却都复制自同一原始来源。")
    add_heading(doc, "4.3 计算复杂度", 2)
    add_para(doc, "设回答含m个主张，每个主张比较n个候选证据，则证据对齐需要O(mn)次匹配计算。覆盖率、最大冲突度和来源集中度的聚合复杂度分别为O(mn)、O(mn)和O(n)。若匹配器可以批量推理，额外时延主要由主张分解和证据对计算决定。方法不修改检索器与生成器，因此可以作为现有RAG系统的后处理模块。")

    add_heading(doc, "5 仿真实验")
    add_heading(doc, "5.1 实验目的与设置", 2)
    add_para(doc, "实验目的不是估计真实大模型的准确率，而是检验三个信号在已知生成机制下是否具有互补作用。固定随机种子20261130生成12000个样本。每个样本包含2至6个主张，并从“证据充分”“证据稀疏”“证据冲突”三种环境中按0.45、0.30和0.25的概率抽取。支持度和冲突度由不同Beta分布生成，主张权重由Dirichlet分布生成。若任一主张的潜在支持低于0.34，或任一冲突高于0.66，则把该样本记为风险回答。")
    add_para(doc, "对比方法包括：第一，置信度门控，仅当模拟生成置信度不低于0.72时接受；第二，覆盖率门控，仅当C不低于0.64时接受；第三，本文联合门控。评价指标包括接受率、接受后风险率和安全样本召回率。接受后风险率越低，表示被系统放行的回答中风险样本越少；安全样本召回率越高，表示对可回答问题的保留能力越强。")
    add_table(doc, ["场景", "比例", "支持分布", "冲突分布", "用途"], [
        ["证据充分", "45%", "Beta(8,2)", "Beta(1,12)", "检验可用性"],
        ["证据稀疏", "30%", "Beta(3,5)", "Beta(1.5,9)", "检验覆盖缺口"],
        ["证据冲突", "25%", "Beta(5,3)", "Beta(4,4)", "检验反证约束"],
    ], widths=[2.5, 1.5, 3.0, 3.0, 4.0])
    add_caption(doc, "表1 合成数据生成设置")

    add_heading(doc, "5.2 实验结果", 2)
    rows = []
    for name, m in RESULTS.items():
        rows.append([name, f"{m['acceptance']*100:.1f}%", f"{m['risk']*100:.1f}%", f"{m['safe_recall']*100:.1f}%"])
    add_table(doc, ["方法", "接受率", "接受后风险率", "安全样本召回率"], rows, widths=[4.0, 3.0, 4.0, 4.0])
    add_caption(doc, "表2 三种门控策略的仿真结果")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(FIG2), width=Cm(14.8))
    add_caption(doc, "图2 三种门控策略的指标比较")
    joint = RESULTS["联合门控"]
    conf = RESULTS["置信度门控"]
    cov = RESULTS["覆盖率门控"]
    add_para(doc, f"联合门控的接受后风险率为{joint['risk']*100:.1f}%，较置信度门控下降{(conf['risk']-joint['risk'])*100:.1f}个百分点，较覆盖率门控下降{(cov['risk']-joint['risk'])*100:.1f}个百分点。结果说明，生成置信度无法稳定识别证据冲突，而只使用覆盖率仍会放行部分高覆盖但存在强反证的样本。联合门控通过显式保留最大冲突度降低了这类风险。")
    add_para(doc, f"风险降低伴随可用性代价。联合门控的接受率为{joint['acceptance']*100:.1f}%，安全样本召回率为{joint['safe_recall']*100:.1f}%。这说明门控目标不应只追求最低风险率；若阈值过严，系统会拒绝大量本可回答的问题。真实部署需要依据场景损失函数，在误答成本与拒答成本之间校准阈值。")

    add_heading(doc, "6 讨论")
    add_heading(doc, "6.1 方法适用边界", 2)
    add_para(doc, "EvidenceGate依赖三个前提。首先，回答必须能够被较稳定地分解为原子主张；若分解器遗漏限定条件，后续支持分数会被高估。其次，证据库需要包含足够信息；门控只能识别“当前证据不足”，不能证明现实世界中不存在支持。最后，支持与冲突匹配器本身可能产生偏差，特别是在长距离推理、数值换算和跨文档因果判断中。")
    add_para(doc, "来源集中度也只是证据独立性的近似。不同网站可能复制同一新闻稿，同一机构的多份文件也可能基于独立实验。因而D适合用于风险提示，不应被解释为来源质量的最终评价。对于高风险领域，还需要结合来源权威性、发布日期、文档版本和人工复核。")
    add_heading(doc, "6.2 从仿真到真实评测", 2)
    add_para(doc, "后续实验应在公开问答数据和真实检索索引上进行。具体流程包括：由两名标注者独立拆分主张并标注证据支持、冲突与来源关系；比较不同主张分解器和自然语言推断模型；在域内验证集上校准阈值，再在跨域数据上测试迁移；除选择性风险外，同时报告答案正确率、引用完整率、拒答率与端到端时延。只有完成这些步骤，才能判断方法是否优于现有RAG校验方案。")

    add_heading(doc, "7 结论")
    add_para(doc, "本文针对RAG系统中“检索到文档但回答仍可能局部失真”的问题，提出证据覆盖、最大冲突和来源集中度联合门控方法EvidenceGate。方法在事实主张粒度上核验回答，并通过硬冲突约束避免平均支持分数掩盖关键反证。固定随机种子的仿真实验表明，三个信号在受控分布下具有互补性，联合门控能够降低接受后风险，同时保留一部分安全回答。由于实验基于合成分布，本文不把数值结果外推为真实系统性能。后续工作将重点评估主张分解误差、跨域阈值迁移和真实检索环境中的端到端收益。")

    add_heading(doc, "参考文献")
    refs = [
        "[1] LEWIS P, PEREZ E, PIKTUS A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks[C]//Advances in Neural Information Processing Systems. 2020: 9459-9474.",
        "[2] KARPUKHIN V, OĞUZ B, MIN S, et al. Dense passage retrieval for open-domain question answering[C]//Proceedings of EMNLP. 2020: 6769-6781.",
        "[3] IZACARD G, GRAVE E. Leveraging passage retrieval with generative models for open domain question answering[C]//Proceedings of EACL. 2021: 874-880.",
        "[4] THAKUR N, REIMERS N, DAXENBERGER J, et al. BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models[C]//NeurIPS Datasets and Benchmarks. 2021.",
        "[5] LIN S, HILTON J, EVANS O. TruthfulQA: Measuring how models mimic human falsehoods[C]//Proceedings of ACL. 2022: 3214-3252.",
        "[6] MANAKUL P, LIMSOPATHAM N, GURUNGSETHANONT T. SelfCheckGPT: Zero-resource black-box hallucination detection for generative large language models[C]//Proceedings of EMNLP. 2023: 9004-9017.",
        "[7] MIN S, KRISHNA K, LYU X, et al. FActScore: Fine-grained atomic evaluation of factual precision in long form text generation[C]//Proceedings of EMNLP. 2023: 12076-12100.",
        "[8] ASAI A, WU Z, WANG Y, et al. Self-RAG: Learning to retrieve, generate, and critique through self-reflection[C]//International Conference on Learning Representations. 2024.",
        "[9] GAO Y, XIONG Y, GAO X, et al. Retrieval-augmented generation for large language models: A survey[J]. arXiv preprint arXiv:2312.10997, 2023.",
        "[10] JI Z, LEE N, FRIESKE R, et al. Survey of hallucination in natural language generation[J]. ACM Computing Surveys, 2023, 55(12): 1-38.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(.72)
        p.paragraph_format.first_line_indent = Cm(-.72)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(ref)
        set_run_font(r, size=9)

    add_heading(doc, "附录A 仿真复现说明")
    add_para(doc, "实验使用固定随机种子20261130。每个样本的主张数在2至6之间均匀抽取，场景比例、Beta分布参数和门控阈值见表1及第4.2节。风险标签只由潜在支持和冲突变量确定，不直接使用任何门控分数。提交稿随文档生成脚本保存在同一文件夹中，可重新运行并核对表2数值。", first=False)

    # 避免孤立标题和表格跨页时的首行问题。
    for p in doc.paragraphs:
        if p.text.strip().startswith(("图", "表")):
            p.paragraph_format.keep_with_next = False
    doc.core_properties.title = "面向检索增强生成的证据覆盖与冲突联合门控方法"
    doc.core_properties.subject = "科技论文写作课程提交稿"
    doc.core_properties.author = "请替换姓名"
    doc.save(OUT)
    print(OUT)
    print(RESULTS)


if __name__ == "__main__":
    build_doc()
