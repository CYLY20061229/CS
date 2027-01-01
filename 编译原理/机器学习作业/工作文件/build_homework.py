from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


BASE = Path("/Users/chenyang/Desktop/编译原理/机器学习作业")
OUT = BASE / "完成版"
OUT.mkdir(parents=True, exist_ok=True)


def set_run_font(run, name="Arial Unicode MS", size=11, bold=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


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


def style_table(table, header=True, widths=None):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell)
            if header and r_idx == 0:
                set_cell_shading(cell, "D9EAF7")
            elif r_idx % 2 == 0:
                set_cell_shading(cell, "F7F9FB")
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, size=10.5, bold=(header and r_idx == 0))
            if widths and c_idx < len(widths):
                cell.width = Cm(widths[c_idx])


def add_table(doc, rows, widths=None, header=True):
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            table.cell(i, j).text = str(value)
    style_table(table, header=header, widths=widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_omath(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(7)
    omp = OxmlElement("m:oMathPara")
    omath = OxmlElement("m:oMath")
    mr = OxmlElement("m:r")
    mrpr = OxmlElement("m:rPr")
    sty = OxmlElement("m:sty")
    sty.set(qn("m:val"), "p")
    mrpr.append(sty)
    mt = OxmlElement("m:t")
    mt.set(qn("xml:space"), "preserve")
    mt.text = text
    mr.append(mrpr)
    mr.append(mt)
    omath.append(mr)
    omp.append(omath)
    p._p.append(omp)
    return p


def add_body(doc, text="", bold=False, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run(text)
    set_run_font(r, size=11, bold=bold)
    return p


def add_answer(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    r = p.add_run("答案：")
    set_run_font(r, size=11, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2, size=11)
    return p


def add_numbered(doc, number, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.42)
    p.paragraph_format.first_line_indent = Cm(-0.42)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.22
    r = p.add_run(f"（{number}）{text}")
    set_run_font(r, size=11)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(10 if level == 1 else 7)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=14 if level == 1 else 12, bold=True)
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def setup_doc(title, subtitle):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.3)
    sec.right_margin = Cm(2.3)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Arial Unicode MS"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Unicode MS")
    normal.font.size = Pt(11)
    for style_name in ("Title", "Subtitle", "Heading 1", "Heading 2"):
        style = styles[style_name]
        style.font.name = "Arial Unicode MS"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Unicode MS")
        style.font.color.rgb = RGBColor(0, 0, 0)
    title_ppr = styles["Title"]._element.get_or_add_pPr()
    title_border = title_ppr.find(qn("w:pBdr"))
    if title_border is not None:
        title_ppr.remove(title_border)
    p = doc.add_paragraph(style="Title")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(title)
    set_run_font(r, size=20, bold=True)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(14)
    r2 = p2.add_run(subtitle)
    set_run_font(r2, size=11)
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.paragraph_format.space_after = Pt(12)
    for text in ("姓名：陈扬", "    学号：2024302111036", "    班级：24级6班"):
        rr = meta.add_run(text)
        set_run_font(rr, size=10.5)
    return doc


def build_first():
    doc = setup_doc("机器学习第一次作业", "完整解答版")

    add_heading(doc, "1 机器学习基本概念")
    add_numbered(doc, 1, "请简述监督学习、无监督学习、半监督学习和强化学习的区别，并各举一例。")
    add_answer(doc, "四种范式的核心区别在于训练信号。")
    rows = [
        ["学习范式", "训练信息与目标", "示例"],
        ["监督学习", "使用带标签样本，学习输入到目标值的映射，用于分类或回归。", "根据历史邮件及其垃圾标签训练垃圾邮件分类器。"],
        ["无监督学习", "样本没有标签，主要发现数据的潜在结构、分布或低维表示。", "用 K-Means 将客户按消费行为聚类。"],
        ["半监督学习", "少量有标签样本与大量无标签样本共同训练，以降低标注成本。", "用少量已标注医学影像和大量未标注影像训练分类模型。"],
        ["强化学习", "智能体与环境交互，通过奖励信号学习使长期累计回报最大的策略。", "智能体通过奖励学习游戏操作或机器人导航。"],
    ]
    add_table(doc, rows, widths=[2.5, 8.5, 5.0])
    add_numbered(doc, 2, "在机器学习建模过程中，一般包括哪些主要步骤？")
    add_answer(doc, "通常包括：明确任务与评价指标；收集并理解数据；数据清洗、缺失值与异常值处理；特征工程和必要的标准化；划分训练集、验证集与测试集；选择模型并训练；使用交叉验证和超参数搜索进行模型选择；在独立测试集上评估；解释误差与模型；部署后持续监控数据漂移与性能，并按需更新模型。")

    add_heading(doc, "2 模型评估与选择计算")
    add_body(doc, "正类为垃圾邮件。由混淆矩阵可得 TP=40、FN=20、FP=10、TN=130，总样本数为 200。", indent=False)
    add_omath(doc, "Accuracy=(TP+TN)/N=(40+130)/200=0.85=85.00%")
    add_omath(doc, "Precision=TP/(TP+FP)=40/(40+10)=0.80=80.00%")
    add_omath(doc, "Recall=TP/(TP+FN)=40/(40+20)=0.6667=66.67%")
    add_omath(doc, "F₁=2×Precision×Recall/(Precision+Recall)=0.7273=72.73%")
    add_answer(doc, "准确率为 85.00%，精确率为 80.00%，召回率为 66.67%，F1 值为 72.73%。")

    add_heading(doc, "3 交叉验证与模型选择")
    add_omath(doc, "MSĒLR=(2.0+2.2+1.8+2.1+1.9)/5=2.00")
    add_omath(doc, "MSĒSVR=(1.5+1.7+1.6+1.4+1.8)/5=1.60")
    add_answer(doc, "MSE 越小越好，因此 SVR 的交叉验证表现更优。交叉验证通过多次更换训练子集和验证子集，充分利用有限数据，获得比单次划分更稳定的泛化误差估计；它还可用于模型比较、超参数选择，并帮助识别过拟合。最终性能仍应在未参与调参的独立测试集上确认。")

    add_heading(doc, "4 线性回归参数求解")
    add_body(doc, "样本为 x=(1,2,3,4,5)，y=(3,5,6,8,11)。最小二乘直线写为 ŷ=w₀+w₁x。", indent=False)
    add_omath(doc, "x̄=3，ȳ=6.6")
    add_omath(doc, "Σ(xᵢ−x̄)(yᵢ−ȳ)=19，Σ(xᵢ−x̄)²=10")
    add_omath(doc, "w₁=19/10=1.9，w₀=ȳ−w₁x̄=6.6−1.9×3=0.9")
    add_answer(doc, "截距 w₀=0.9，斜率 w₁=1.9，得到回归模型 ŷ=0.9+1.9x。")

    add_heading(doc, "5 岭回归正则化效果分析")
    add_numbered(doc, 1, "多重共线性对普通线性回归参数估计的影响。")
    add_answer(doc, "当特征高度相关时，XᵀX 接近奇异，普通最小二乘系数的方差会显著增大。数据出现很小扰动时，系数的大小甚至符号都可能明显变化；不同系数还可能相互抵消。模型在训练数据上拟合不一定很差，但参数解释不稳定，测试误差也可能上升。")
    add_numbered(doc, 2, "岭回归正则化项的作用。")
    add_omath(doc, "min Σ[yᵢ−w₀−xᵢᵀw]² + λΣwⱼ²，λ≥0")
    add_answer(doc, "L2 正则项惩罚过大的系数，使 XᵀX+λI 更容易求逆，并压缩高度相关特征的系数，从而以少量偏差换取更小的参数方差和更稳定的预测。通常不惩罚截距项。")
    add_numbered(doc, 3, "讨论 λ=0 与 λ 趋近正无穷时的影响。")
    add_answer(doc, "当 λ=0 时，岭回归退化为普通最小二乘，训练偏差最低，但共线性导致的高方差问题没有缓解。当 λ 很大时，各特征系数被压缩并趋近 0，模型趋近仅保留截距的常数预测；方差很小但偏差很大，容易欠拟合。因此应通过交叉验证选取有限的 λ，在偏差与方差之间折中。")

    add_heading(doc, "6 贝叶斯分类器计算")
    add_body(doc, "未归一化后验得分为：C₁ 对应 0.7×0.3=0.21，C₂ 对应 0.3×0.8=0.24；证据概率 P(x)=0.45。", indent=False)
    add_omath(doc, "P(C₁|x)=0.21/0.45=0.4667，P(C₂|x)=0.24/0.45=0.5333")
    add_answer(doc, "后验概率分别为 0.4667 和 0.5333。按最大后验概率准则，样本判为 C₂ 类。")

    add_heading(doc, "7 朴素贝叶斯分类器原理分析")
    add_numbered(doc, 1, "基本假设。")
    add_answer(doc, "在给定类别 C 的条件下，各特征彼此条件独立，即 P(x₁,…,x_d|C)=∏P(xⱼ|C)。这并不要求特征在总体上独立。")
    add_numbered(doc, 2, "优点与缺点。")
    add_answer(doc, "优点是模型简单、训练和预测速度快、所需样本较少，适合高维稀疏数据，并可直接输出概率。缺点是条件独立假设往往不成立；强相关或重复特征可能被重复计数，使概率校准变差。遇到训练集中未出现的离散取值还会产生零概率，通常用拉普拉斯或加性平滑处理。")
    add_numbered(doc, 3, "常见变体。")
    add_answer(doc, "常见变体包括高斯朴素贝叶斯（连续特征）、多项式朴素贝叶斯（词频或计数）、伯努利朴素贝叶斯（二值特征）、补集朴素贝叶斯（类别不平衡文本分类）以及分类朴素贝叶斯。")

    path = OUT / "机器学习第一次作业-完成版.docx"
    doc.save(path)
    return path


def build_second():
    doc = setup_doc("机器学习第二次作业", "完整解答版")

    add_heading(doc, "1 AdaBoost 权重更新与样本分布变化")
    add_body(doc, "初始权重均为 1/5。弱分类器将 C 和 E 预测错误，因此加权错误率为 2/5。", indent=False)
    add_omath(doc, "ε₁=2/5=0.4，α₁=½ln[(1−ε₁)/ε₁]=½ln(0.6/0.4)=0.2027")
    add_omath(doc, "D₂(i)=D₁(i)exp[−α₁yᵢh₁(xᵢ)]/Z₁")
    add_table(doc, [
        ["样本", "A", "B", "C", "D", "E"],
        ["是否分类正确", "是", "是", "否", "是", "否"],
        ["新权重 D₂", "1/6", "1/6", "1/4", "1/6", "1/4"],
        ["小数", "0.1667", "0.1667", "0.2500", "0.1667", "0.2500"],
    ], widths=[3.4, 2.4, 2.4, 2.4, 2.4, 2.4])
    add_answer(doc, "误分类样本 C、E 的权重由 0.2 上升到 0.25，正确分类样本 A、B、D 的权重降为约 0.1667。下一轮弱学习器会更关注 C 和 E，因为 AdaBoost 通过提高难分样本的权重，促使后续学习器修正当前集成的错误。")

    add_heading(doc, "2 Bagging 模型方差与集成优点")
    add_omath(doc, "Var(T̄)=σ²[ρ+(1−ρ)/N]")
    add_omath(doc, "N=30：Var(T̄)=1.5[0.1+0.9/30]=0.1950")
    add_omath(doc, "N=120：Var(T̄)=1.5[0.1+0.9/120]=0.16125")
    add_answer(doc, "Bagging 对多个学习器取平均，使每个学习器的独立随机波动按 1/N 衰减；但共同的相关部分 ρσ² 无法通过增加 N 消除。本题的理论下限为 1.5×0.1=0.15。因此，增加学习器数量可继续降方差但边际收益递减；通过自助采样、随机特征选择等方式降低学习器相关性，通常更有效。")

    add_heading(doc, "3 PCA 主成分方向与投影")
    add_body(doc, "采用样本协方差定义 1/(n−1)。数据均值为 μ=(3,2,5)ᵀ，中心化后的三个维度互不相关。", indent=False)
    add_omath(doc, "S=diag(2.50，0.10，0.06)")
    add_omath(doc, "λ₁=2.50，v₁=(1,0,0)ᵀ；λ₂=0.10，v₂=(0,1,0)ᵀ；λ₃=0.06，v₃=(0,0,1)ᵀ")
    add_answer(doc, "最大特征值为 2.50，因此第一主成分方向是 v₁=(1,0,0)ᵀ。单位特征向量如上；其符号可整体取反而不改变主成分。")
    add_omath(doc, "第一主成分贡献率=2.50/(2.50+0.10+0.06)=0.93985≈93.98%")
    add_omath(doc, "对 x=(4,1.6,4.8)ᵀ：z₁=v₁ᵀ(x−μ)=1")
    add_answer(doc, "仅保留第一主成分时，损失的方差为 0.10+0.06=0.16，信息损失比例约为 6.02%。这表示第二、第三主成分方向上的变化被舍弃，重构样本时无法保留这些方向的差异。若采用 1/n 定义协方差，特征值为 2、0.08、0.048，但特征向量、贡献率和投影不变。")

    add_heading(doc, "4 马氏距离及其与欧氏距离比较")
    add_body(doc, "两点差向量 d=x₁−x₂=(−3,1,−2)ᵀ。", indent=False)
    add_omath(doc, "S⁻¹=[[7/48,−1/16,−1/24],[−1/16,5/16,−1/8],[−1/24,−1/8,7/12]]")
    add_omath(doc, "dM=√(dᵀS⁻¹d)=√(13/3)≈2.0817")
    add_omath(doc, "dE=√[(−3)²+1²+(−2)²]=√14≈3.7417")
    add_answer(doc, "欧氏距离把三个坐标方向视为相同尺度且相互独立。马氏距离先用协方差的逆矩阵对白化后的差异进行度量，会降低高方差方向的影响，并考虑特征间相关性。因此它能捕捉数据椭球的尺度和方向结构，在量纲不同或特征相关时通常更合理。")

    add_heading(doc, "5 K-Means 聚类迭代与收敛分析")
    add_body(doc, "数据为 {1,2,3,7,8,15}，K=2。", indent=False)
    add_numbered(doc, 1, "初始中心 μ₁=2，μ₂=8，执行两次迭代。")
    add_table(doc, [
        ["迭代", "簇 C₁", "簇 C₂", "更新后的中心"],
        ["第 1 次", "{1,2,3}", "{7,8,15}", "μ₁=2，μ₂=10"],
        ["第 2 次", "{1,2,3}", "{7,8,15}", "μ₁=2，μ₂=10"],
    ], widths=[2.5, 4.2, 4.2, 5.0])
    add_numbered(doc, 2, "说明两步后是否收敛。")
    add_answer(doc, "第二次迭代后簇分配和中心都不再变化，因此已经收敛。")
    add_numbered(doc, 3, "将初始中心改为 μ₁=4，μ₂=15。")
    add_answer(doc, "第一次分配得到 C₁={1,2,3,7,8}、C₂={15}，更新中心为 4.2 和 15；后续分配不变并收敛。该结果与原初始化不同。K-Means 的目标函数非凸，迭代只保证到达某个局部最优；初始中心会改变早期分区边界，进而决定收敛到哪个局部解。实际常用 K-Means++ 和多次随机重启缓解此问题。")

    add_heading(doc, "6 高斯混合模型 GMM")
    add_body(doc, "样本 x=1。两个成分分别为 (π₁,μ₁,σ₁²)=(0.3,−1,1) 和 (π₂,μ₂,σ₂²)=(0.7,2,4)。", indent=False)
    add_omath(doc, "π₁N(1|−1,1)=0.0161973，π₂N(1|2,4)=0.1232229")
    add_omath(doc, "γ₁=0.0161973/(0.0161973+0.1232229)=0.11618")
    add_omath(doc, "γ₂=0.88382，γ₁/γ₂=0.13145")
    add_answer(doc, "成分 2 的责任度约为 88.38%，对样本 x=1 的解释更大。若两个方差同时增大，高斯密度会更平坦、成分重叠更强，责任度通常会变得不那么极端并更接近混合权重。较大的方差可降低对小偏差的敏感性，但也会削弱簇的可分性；这说明 GMM 的软分配高度依赖协方差估计，方差设置不当或受异常值影响时可能造成成分模糊和参数不稳定。")

    path = OUT / "机器学习第二次作业-完成版.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    print(build_first())
    print(build_second())
