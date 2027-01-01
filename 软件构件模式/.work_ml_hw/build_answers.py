from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.shared import Cm, Pt, RGBColor


STUDENT = "学号：2024302111036    姓名：陈扬"
CN_FONT = "Arial Unicode MS"
MATH_FONT = "Cambria Math"


def set_run_font(run, name=CN_FONT, size=Pt(11), bold=None):
    run.font.name = name
    run.font.size = size
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)
    rfonts.set(qn("w:eastAsia"), name)


def paragraph_after(paragraph: Paragraph, text="", label=None) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = Paragraph(new_p, paragraph._parent)
    pf = p.paragraph_format
    pf.left_indent = Cm(0.5)
    pf.first_line_indent = Cm(0)
    pf.space_before = Pt(2)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.25
    if label:
        r = p.add_run(label)
        set_run_font(r, size=Pt(11), bold=True)
    if text:
        r = p.add_run(text)
        set_run_font(r, size=Pt(11))
    return p


def math_after(paragraph: Paragraph, linear_math: str) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = Paragraph(new_p, paragraph._parent)
    pf = p.paragraph_format
    pf.left_indent = Cm(1.0)
    pf.space_before = Pt(1)
    pf.space_after = Pt(4)
    omath = OxmlElement("m:oMath")
    mr = OxmlElement("m:r")
    mrpr = OxmlElement("m:rPr")
    msty = OxmlElement("m:sty")
    msty.set(qn("m:val"), "p")
    mrpr.append(msty)
    mt = OxmlElement("m:t")
    mt.text = linear_math
    mr.extend([mrpr, mt])
    omath.append(mr)
    new_p.append(omath)
    return p


def add_answer_after(paragraph: Paragraph, blocks):
    cursor = paragraph
    first = True
    for kind, text in blocks:
        if kind == "p":
            cursor = paragraph_after(cursor, text, "答：" if first else None)
            first = False
        elif kind == "m":
            cursor = math_after(cursor, text)
            first = False
        else:
            raise ValueError(kind)
    return cursor


def find_paragraph(doc, startswith: str) -> Paragraph:
    for p in doc.paragraphs:
        if p.text.strip().startswith(startswith):
            return p
    raise KeyError(startswith)


def add_student_line(doc):
    title = doc.paragraphs[0]
    p = paragraph_after(title, STUDENT)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.space_after = Pt(10)
    for r in p.runs:
        set_run_font(r, size=Pt(11))


def normalize_fonts(doc):
    for p in doc.paragraphs:
        for r in p.runs:
            if r.text:
                current_size = r.font.size or Pt(11)
                set_run_font(r, CN_FONT, current_size, r.bold)
                r.font.color.rgb = RGBColor(0, 0, 0)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        if r.text:
                            current_size = r.font.size or Pt(10.5)
                            set_run_font(r, CN_FONT, current_size, r.bold)
                            r.font.color.rgb = RGBColor(0, 0, 0)


def build_first(src: Path, out: Path):
    doc = Document(src)
    normalize_fonts(doc)
    add_student_line(doc)

    add_answer_after(find_paragraph(doc, "监督学习（Supervised"), [
        ("p", "监督学习使用带标签样本学习输入到输出的映射，目标是预测新样本的标签或数值。例如，根据历史房屋特征和成交价训练房价回归模型。"),
        ("p", "无监督学习只使用无标签数据，目标是发现数据的潜在结构。例如，用 K-Means 将客户按消费行为分群。"),
        ("p", "半监督学习同时使用少量有标签数据和大量无标签数据，以降低标注成本。例如，利用少量已标注医学影像和大量未标注影像训练分类器。"),
        ("p", "强化学习通过智能体与环境交互，根据奖励信号学习策略，关注长期累积回报。例如，智能体通过胜负奖励学习下棋。"),
    ])

    add_answer_after(find_paragraph(doc, "在机器学习建模过程中"), [
        ("p", "主要步骤为：明确任务与评价指标；采集并理解数据；数据清洗、缺失值与异常值处理；特征工程；划分训练集、验证集和测试集；选择算法并训练；通过交叉验证和调参进行模型选择；在独立测试集上评估；最后部署、监控并根据新数据迭代。为避免数据泄漏，测试集不应参与训练和调参。"),
    ])

    add_answer_after(find_paragraph(doc, "请计算以下指标"), [
        ("p", "由混淆矩阵可得 TP=40、FN=20、FP=10、TN=130，总样本数为 200。"),
        ("m", "Accuracy=(TP+TN)/(TP+TN+FP+FN)=170/200=0.85"),
        ("m", "Precision=TP/(TP+FP)=40/50=0.80"),
        ("m", "Recall=TP/(TP+FN)=40/60=0.67"),
        ("m", "F1=2×Precision×Recall/(Precision+Recall)=0.73"),
        ("p", "因此，准确率为 0.85，精确率为 0.80，召回率为 0.67，F1 值为 0.73。"),
    ])

    # Fill the two requested mean-MSE cells in the original table.
    doc.tables[1].cell(1, 6).text = "2.00"
    doc.tables[1].cell(2, 6).text = "1.60"
    normalize_fonts(doc)
    add_answer_after(find_paragraph(doc, "（2） 简述交叉验证"), [
        ("p", "LR 的平均 MSE=(2.0+2.2+1.8+2.1+1.9)/5=2.00；SVR 的平均 MSE=(1.5+1.7+1.6+1.4+1.8)/5=1.60。MSE 越小越好，因此 SVR 更优。"),
        ("p", "交叉验证通过多次轮换训练集与验证集，更稳定地估计模型的泛化误差；它还可用于比较模型、选择超参数，并减少一次随机划分带来的偶然性。最终测试集仍应独立保留。"),
    ])

    add_answer_after(find_paragraph(doc, "请使用最小二乘法"), [
        ("p", "样本均值为 x̄=3，ȳ=6.6。斜率由离均差乘积和除以 x 的离均差平方和得到。"),
        ("m", "w₁=Σ(xᵢ−x̄)(yᵢ−ȳ)/Σ(xᵢ−x̄)²=19/10=1.9"),
        ("m", "w₀=ȳ−w₁x̄=6.6−1.9×3=0.9"),
        ("p", "因此拟合直线为 ŷ=0.9+1.9x。"),
    ])

    add_answer_after(find_paragraph(doc, "多重共线性会对普通"), [
        ("p", "（1）多重共线性使 XᵀX 接近奇异，普通最小二乘估计对样本扰动非常敏感。参数方差增大、系数数值和符号可能不稳定，单个系数的显著性下降；即使整体预测尚可，也难以可靠解释各特征的独立作用。"),
        ("p", "（2）岭回归在残差平方和上加入 L2 正则项 λΣwⱼ²，相当于限制系数规模，使 XᵀX+λI 更易求逆。它以引入少量偏差为代价降低参数方差，缓解共线性并改善泛化；通常不惩罚截距。"),
        ("p", "（3）当 λ=0 时，岭回归退化为普通最小二乘，系数不收缩，共线性问题仍存在；当 λ→+∞ 时，各斜率系数趋近于 0，模型方差很小但偏差很大，容易欠拟合。实际应通过交叉验证选择折中的 λ。"),
    ])

    add_answer_after(find_paragraph(doc, "请根据贝叶斯定理"), [
        ("p", "未归一化后验为 P(x|C₁)P(C₁)=0.3×0.7=0.21，P(x|C₂)P(C₂)=0.8×0.3=0.24；证据 P(x)=0.21+0.24=0.45。"),
        ("m", "P(C₁|x)=0.21/0.45=0.4667"),
        ("m", "P(C₂|x)=0.24/0.45=0.5333"),
        ("p", "因为 P(C₂|x)>P(C₁|x)，按最大后验准则将该样本判为 C₂。"),
    ])

    add_answer_after(find_paragraph(doc, "（1） 简述朴素贝叶斯"), [
        ("p", "（1）基本假设：给定类别 C 后，各特征之间条件独立，即 P(x₁,…,x_d|C)=∏P(xⱼ|C)。分类时比较各类别的先验概率与条件似然乘积。"),
        ("p", "（2）优点是模型简单、训练和预测快、所需样本较少，适合高维稀疏数据；缺点是现实特征往往相关，独立性假设过强，概率校准可能较差。离散特征还可能出现零概率，通常用拉普拉斯平滑处理。"),
        ("p", "（3）常见变体包括高斯朴素贝叶斯（连续特征）、多项式朴素贝叶斯（词频/计数）、伯努利朴素贝叶斯（二值特征）和补集朴素贝叶斯（不平衡文本分类）。"),
    ])

    normalize_fonts(doc)
    doc.save(out)


def build_second(src: Path, out: Path):
    doc = Document(src)
    normalize_fonts(doc)
    add_student_line(doc)

    add_answer_after(find_paragraph(doc, "请分析哪些样本"), [
        ("p", "初始分布 D₁(i)=0.2。h₁ 将 C 和 E 分错，因此加权错误率 ε₁=0.2+0.2=0.4。"),
        ("m", "α₁=(1/2)ln[(1−ε₁)/ε₁]=(1/2)ln(0.6/0.4)=0.2027"),
        ("p", "更新时 D₂(i)∝D₁(i)exp[−α₁yᵢh₁(xᵢ)]。正确样本 A、B、D 乘 e^(−α₁)，错误样本 C、E 乘 e^(α₁)；归一化因子 Z₁=0.9798。"),
        ("m", "D₂(A)=D₂(B)=D₂(D)=1/6≈0.1667"),
        ("m", "D₂(C)=D₂(E)=1/4=0.2500"),
        ("p", "C、E 的权重上升。下一轮弱学习器会更重视这两个难分样本，因为 AdaBoost 通过提高误分类样本的权重，促使后续学习器纠正前一轮错误。"),
    ])

    add_answer_after(find_paragraph(doc, "(3) 结合计算结果"), [
        ("p", "N 个同方差、两两相关的学习器取平均时，集成方差为 Var(T̄)=σ²[ρ+(1−ρ)/N]，其中 σ²=1.5、ρ=0.1。"),
        ("m", "N=30: Var(T̄)=1.5×[0.1+0.9/30]=0.195"),
        ("m", "N=120: Var(T̄)=1.5×[0.1+0.9/120]=0.16125"),
        ("p", "Bagging 通过对多个有差异的学习器取平均，使不相关的随机误差相互抵消。N 增大时，独立部分按 1/N 衰减；ρ 越低，可被平均掉的部分越多。当 N→∞ 时方差下限为 σ²ρ=0.15，所以只增加高度相关的学习器收益有限。"),
    ])

    add_answer_after(find_paragraph(doc, "(1)求特征值"), [
        ("p", "先中心化。均值向量 μ=(3,2,5)ᵀ。采用样本协方差（除以 n−1）时，协方差矩阵为 diag(2.50,0.10,0.06)。"),
        ("p", "（1）特征值依次为 λ₁=2.50、λ₂=0.10、λ₃=0.06；一组单位特征向量为 v₁=(1,0,0)ᵀ、v₂=(0,1,0)ᵀ、v₃=(0,0,1)ᵀ（特征向量取相反符号也等价）。"),
        ("p", "（2）第一主成分方向为 v₁。总方差为 2.66，三者方差贡献率分别为 93.98%、3.76%、2.26%。"),
        ("m", "z₁=v₁ᵀ(x−μ)=(1,0,0)·(1,−0.4,−0.2)=1"),
        ("p", "（3）因此样本在第一主成分上的中心化投影坐标为 1；若选取 −v₁，则结果为 −1，表示方向相反但信息相同。"),
        ("p", "（4）只保留第一主成分时损失的方差为 λ₂+λ₃=0.16，占总方差约 6.02%。它表示第二、第三主成分方向上的变化被舍弃，即降维造成的重构信息损失。"),
    ])

    add_answer_after(find_paragraph(doc, "(2) 同时计算欧氏"), [
        ("p", "令 Δ=x₁−x₂=(−3,1,−2)ᵀ。协方差矩阵的逆为："),
        ("m", "S⁻¹=[[7/48,−1/16,−1/24],[−1/16,5/16,−1/8],[−1/24,−1/8,7/12]]"),
        ("m", "d_M=√(ΔᵀS⁻¹Δ)=√(13/3)≈2.0817"),
        ("m", "d_E=√(ΔᵀΔ)=√14≈3.7417"),
        ("p", "欧氏距离对各方向一视同仁；马氏距离用协方差对尺度和相关性进行校正。在数据方差大的方向，同样的差异会被降权；在方差小的方向会被放大。因此它能捕捉特征尺度、方差以及特征间相关结构，通常更适合衡量同一分布内样本的相似性。"),
    ])

    add_answer_after(find_paragraph(doc, "执行两次完整的 K-Means"), [
        ("p", "初始化 μ₁=2、μ₂=8。第 1 次分配：C₁={1,2,3}，C₂={7,8,15}；更新中心为 μ₁=(1+2+3)/3=2，μ₂=(7+8+15)/3=10。"),
        ("p", "第 2 次用中心 2 和 10 重新分配，仍有 C₁={1,2,3}、C₂={7,8,15}，中心仍为 2 和 10，因此两步后已收敛。"),
        ("p", "若初始化为 μ₁=4、μ₂=15，第 1 次得到 C₁={1,2,3,7,8}、C₂={15}，新中心为 4.2 和 15；第 2 次分配不变并收敛。结果与前一种初始化不同。原因是 K-Means 最小化非凸目标，只保证收敛到局部最优，初始中心会改变分配路径；实践中常使用 K-Means++ 和多次随机重启。"),
    ])

    add_answer_after(find_paragraph(doc, "求两成分的责任度"), [
        ("p", "在 x=1 处，两成分的密度分别为 N(1|−1,1)=0.053991，N(1|2,4)=0.176033。乘以混合权重后得到 a₁=0.3×0.053991=0.016197，a₂=0.7×0.176033=0.123223。"),
        ("m", "γ₁=a₁/(a₁+a₂)=0.1162,   γ₂=a₂/(a₁+a₂)=0.8838"),
        ("m", "γ₁/γ₂=a₁/a₂≈0.1314"),
        ("p", "因此成分 2 对该样本的解释更大。若两个方差增大，高斯曲线会变平、成分重叠加剧，均值距离对责任度的区分作用减弱；在方差都很大且量级相近时，责任度会更接近混合权重。此现象说明 GMM 的软分配对方差估计和成分重叠较敏感：协方差膨胀会模糊簇边界，异常值也可能被宽方差成分吸收。"),
    ])

    normalize_fonts(doc)
    doc.save(out)


def main():
    if len(sys.argv) != 5:
        raise SystemExit("usage: build_answers.py src1 out1 src2 out2")
    build_first(Path(sys.argv[1]), Path(sys.argv[2]))
    build_second(Path(sys.argv[3]), Path(sys.argv[4]))


if __name__ == "__main__":
    main()
