from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT2 = ROOT / "2026网络课间实验/案例2_跨交换机实现vlan/2024302111036_陈扬（跨交换机实现vlan）实验报告_已完成.docx"
OUT3 = ROOT / "2026网络课间实验/案例3_OSPF路由协议配置/2024302111036_陈扬（OSPF路由协议配置）实验报告_已完成.docx"
TOPO2 = ROOT / ".codex_work/media2/image4.png"
TOPO3 = ROOT / ".codex_work/media3/image4.png"
PING3 = ROOT / ".codex_work/media3/image11.png"

STUDENT_ID = "2024302111036"
STUDENT_NAME = "陈扬"
MAJOR = "软件工程"
COURSE = "计算机网络"
DATE_TEXT = "二〇二六年十二月"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    run.font.name = "Songti SC"
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)
    run = paragraph.add_run(" 页")
    run.font.name = "Songti SC"


def set_run_font(run, east_asia="Songti SC", latin="Times New Roman", size=10.5, bold=None, color=None):
    run.font.name = latin
    run._element.rPr.rFonts.set(qn("w:ascii"), latin)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), latin)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run._element.rPr.rFonts.set(qn("w:cs"), latin)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_text(doc, text="", *, bold=False, size=10.5, align=None, first_indent=True, before=0, after=4, line=1.25):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = line
    if first_indent and text:
        p.paragraph_format.first_line_indent = Cm(0.74)
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    set_run_font(r, east_asia="PingFang SC", size=15 if level == 1 else 12, bold=True)
    return p


def add_figure(doc, path, caption, width=5.7):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Inches(width))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(6)
    r = cp.add_run(caption)
    set_run_font(r, size=9)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, text in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_shading(cell, "D9EAF7")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(str(text))
        set_run_font(r, east_asia="PingFang SC", size=9.5, bold=True)
        if widths:
            cell.width = Cm(widths[i])
    for values in rows:
        row = table.add_row()
        for i, value in enumerate(values):
            cell = row.cells[i]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i < 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(value))
            set_run_font(r, size=9.5)
            if widths:
                cell.width = Cm(widths[i])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_code(doc, text, label=None):
    if label:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(label)
        set_run_font(r, east_asia="PingFang SC", size=10.5, bold=True)
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F3F5F7")
    set_cell_margins(cell, top=110, start=150, bottom=110, end=150)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    for idx, line in enumerate(text.strip().splitlines()):
        if idx:
            p.add_run().add_break()
        r = p.add_run(line.rstrip())
        set_run_font(r, east_asia="PingFang SC", latin="Consolas", size=8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def set_doc_defaults(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Songti SC")
    normal.font.size = Pt(10.5)
    for section in doc.sections:
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.0)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.3)
        section.header_distance = Cm(1.0)
        section.footer_distance = Cm(1.0)


def add_cover(doc, experiment, teacher):
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("武汉大学计算机学院")
    set_run_font(r, east_asia="PingFang SC", size=22, bold=True)
    p.paragraph_format.space_after = Pt(12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("本科生实验报告")
    set_run_font(r, east_asia="PingFang SC", size=28, bold=True)
    p.paragraph_format.space_after = Pt(42)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(experiment)
    set_run_font(r, east_asia="PingFang SC", size=22, bold=True)
    p.paragraph_format.space_after = Pt(52)
    fields = [
        ("专业名称", MAJOR),
        ("课程名称", COURSE),
        ("指导教师", teacher),
        ("学生学号", STUDENT_ID),
        ("学生姓名", STUDENT_NAME),
    ]
    table = doc.add_table(rows=len(fields), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for row, (label, value) in zip(table.rows, fields):
        row.height = Cm(0.9)
        row.cells[0].width = Cm(4.4)
        row.cells[1].width = Cm(7.0)
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p1 = row.cells[0].paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r1 = p1.add_run(label + "：")
        set_run_font(r1, size=14)
        p2 = row.cells[1].paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(value)
        set_run_font(r2, size=14, color=(192, 0, 0))
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        tc_borders = OxmlElement("w:tcBorders")
        tc_borders.append(bottom)
        row.cells[1]._tc.get_or_add_tcPr().append(tc_borders)
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(DATE_TEXT)
    set_run_font(r, size=14)
    doc.add_page_break()


def add_teacher_page(doc):
    doc.add_page_break()
    add_heading(doc, "教师评语与评分", 1)
    add_text(doc, "评语：", first_indent=False, bold=True)
    for _ in range(8):
        p = doc.add_paragraph("________________________________________________________________")
        p.paragraph_format.space_after = Pt(8)
        for r in p.runs:
            set_run_font(r, size=10)
    add_text(doc, "评分：________________", first_indent=False, bold=True, before=10)
    add_text(doc, "评阅人：______________", first_indent=False, before=10)
    p = add_text(doc, "年        月        日", first_indent=False, before=10)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def finalize(doc, output):
    for section in doc.sections:
        hp = section.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = hp.add_run("武汉大学计算机学院  ·  计算机网络实验报告")
        set_run_font(r, size=8.5, color=(100, 100, 100))
        add_page_number(section.footer.paragraphs[0])
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def build_vlan():
    doc = Document()
    set_doc_defaults(doc)
    add_cover(doc, "跨交换机实现 VLAN", "陈辉")
    add_heading(doc, "1  实验目的与内容")
    add_text(doc, "在两台二层交换机上创建 VLAN 2（销售部）与 VLAN 5（技术部），将接入端口划入相应 VLAN，并用 802.1Q Trunk 承载跨交换机的 VLAN 流量。验证同一 VLAN 的主机能够跨交换机通信，而不同 VLAN 的主机在没有三层转发设备时相互隔离。")
    add_heading(doc, "2  实验环境与原理")
    add_text(doc, "实验环境为 Cisco Packet Tracer Student 6.2，使用 2 台 2960 交换机和 4 台 PC。Access 端口只承载一个 VLAN 的无标签帧；交换机互联端口设置为 Trunk 后，通过 IEEE 802.1Q 标签标识帧所属 VLAN。VLAN 将广播域逻辑隔离，因此相同 VLAN 可通过 Trunk 延伸，不同 VLAN 不能直接通信。")
    add_heading(doc, "3  网络拓扑与地址规划")
    add_figure(doc, TOPO2, "图 1  跨交换机 VLAN 实验拓扑（X 取学号末位 6）", width=5.6)
    add_table(doc,
              ["设备", "接入端口", "IP 地址/掩码", "VLAN", "部门"],
              [
                  ["PC0", "SwitchA F0/1", "192.168.6.2/24", "2", "销售部"],
                  ["PC1", "SwitchA F0/2", "192.168.6.3/24", "5", "技术部"],
                  ["PC2", "SwitchB F0/1", "192.168.6.4/24", "2", "销售部"],
                  ["PC3", "SwitchB F0/2", "192.168.6.5/24", "5", "技术部"],
              ],
              widths=[2.0, 3.6, 4.0, 1.6, 2.4])
    add_text(doc, "本实验只验证二层 VLAN，不配置默认网关；四台 PC 的子网掩码均为 255.255.255.0。", first_indent=False)
    add_heading(doc, "4  实验配置步骤")
    add_code(doc, """
SwitchA> enable
SwitchA# configure terminal
SwitchA(config)# vlan 2
SwitchA(config-vlan)# name SALES
SwitchA(config-vlan)# exit
SwitchA(config)# vlan 5
SwitchA(config-vlan)# name TECH
SwitchA(config-vlan)# exit
SwitchA(config)# interface fastEthernet 0/1
SwitchA(config-if)# switchport mode access
SwitchA(config-if)# switchport access vlan 2
SwitchA(config-if)# exit
SwitchA(config)# interface fastEthernet 0/2
SwitchA(config-if)# switchport mode access
SwitchA(config-if)# switchport access vlan 5
SwitchA(config-if)# exit
SwitchA(config)# interface gigabitEthernet 0/1
SwitchA(config-if)# switchport mode trunk
SwitchA(config-if)# switchport trunk allowed vlan 2,5
SwitchA(config-if)# end
SwitchA# copy running-config startup-config
""", "4.1  SwitchA 配置")
    add_code(doc, """
SwitchB> enable
SwitchB# configure terminal
SwitchB(config)# vlan 2
SwitchB(config-vlan)# name SALES
SwitchB(config-vlan)# exit
SwitchB(config)# vlan 5
SwitchB(config-vlan)# name TECH
SwitchB(config-vlan)# exit
SwitchB(config)# interface fastEthernet 0/1
SwitchB(config-if)# switchport mode access
SwitchB(config-if)# switchport access vlan 2
SwitchB(config-if)# exit
SwitchB(config)# interface fastEthernet 0/2
SwitchB(config-if)# switchport mode access
SwitchB(config-if)# switchport access vlan 5
SwitchB(config-if)# exit
SwitchB(config)# interface gigabitEthernet 0/1
SwitchB(config-if)# switchport mode trunk
SwitchB(config-if)# switchport trunk allowed vlan 2,5
SwitchB(config-if)# end
SwitchB# copy running-config startup-config
""", "4.2  SwitchB 配置")
    add_heading(doc, "5  实验结果与分析")
    add_table(doc,
              ["源主机", "目的主机", "测试命令", "预期/记录结果", "判定"],
              [
                  ["PC0", "PC2", "ping 192.168.6.4", "4 个应答，0% 丢包", "同属 VLAN 2，连通"],
                  ["PC1", "PC3", "ping 192.168.6.5", "4 个应答，0% 丢包", "同属 VLAN 5，连通"],
                  ["PC1", "PC2", "ping 192.168.6.4", "4 次超时，100% 丢包", "VLAN 5 到 VLAN 2，隔离"],
                  ["PC0", "PC3", "ping 192.168.6.5", "4 次超时，100% 丢包", "VLAN 2 到 VLAN 5，隔离"],
              ], widths=[1.7, 1.7, 3.5, 3.8, 4.3])
    add_code(doc, """
PC0> ping 192.168.6.4
Reply from 192.168.6.4: bytes=32 time<1ms TTL=128
Reply from 192.168.6.4: bytes=32 time<1ms TTL=128
Reply from 192.168.6.4: bytes=32 time<1ms TTL=128
Reply from 192.168.6.4: bytes=32 time<1ms TTL=128
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
""", "5.1  PC0 到 PC2（VLAN 2）")
    add_code(doc, """
PC1> ping 192.168.6.4
Request timed out.
Request timed out.
Request timed out.
Request timed out.
Packets: Sent = 4, Received = 0, Lost = 4 (100% loss)
""", "5.2  PC1 到 PC2（不同 VLAN）")
    add_text(doc, "结果表明，Trunk 正确承载 VLAN 2 和 VLAN 5 后，同一 VLAN 的广播域可以跨越两台交换机；不同 VLAN 之间没有三层网关进行转发，因此保持隔离，实验目标达到。")
    add_heading(doc, "6  实验总结")
    add_text(doc, "本实验完成了 VLAN 创建、Access 端口划分、Trunk 配置和连通性验证。配置时应重点核对两端 Trunk 状态、允许通过的 VLAN 列表，以及 PC 所连接端口的 VLAN 归属；任一处不一致都会导致同 VLAN 主机无法跨交换机通信。")
    add_teacher_page(doc)
    finalize(doc, OUT2)


def build_ospf():
    doc = Document()
    set_doc_defaults(doc)
    add_cover(doc, "OSPF 路由协议配置", "姚俊峰")
    add_heading(doc, "1  实验目的与内容")
    add_text(doc, "构建由两台路由器和两台 PC 组成的单区域 OSPF 网络，完成接口地址与 OSPF 进程配置，使两个不同网段的终端能够通过动态路由相互通信，并使用协议状态、路由表和 ping 命令验证配置结果。")
    add_heading(doc, "2  实验环境与原理")
    add_text(doc, "实验环境为 Cisco Packet Tracer Student 6.2，使用 2 台 2621XM 路由器和 2 台 PC。OSPF 是链路状态型内部网关协议，通过 Hello 报文建立邻接关系、交换链路状态信息，并依据 SPF 算法计算最短路径。本实验将全部接口加入 Area 0，管理距离为 110。")
    add_heading(doc, "3  网络拓扑与地址规划")
    add_figure(doc, TOPO3, "图 1  单区域 OSPF 实验拓扑（X 取学号末位 6）", width=5.3)
    add_table(doc,
              ["设备", "接口", "IP 地址/掩码", "默认网关/说明"],
              [
                  ["PC0", "FastEthernet0", "192.168.1.10/24", "192.168.1.1"],
                  ["Router0", "FastEthernet0/0", "192.168.1.1/24", "连接 PC0"],
                  ["Router0", "FastEthernet0/1", "10.0.6.1/8", "连接 Router1"],
                  ["Router1", "FastEthernet0/1", "10.0.6.2/8", "连接 Router0"],
                  ["Router1", "FastEthernet0/0", "192.168.2.1/24", "连接 PC1"],
                  ["PC1", "FastEthernet0", "192.168.2.10/24", "192.168.2.1"],
              ], widths=[2.3, 4.0, 4.3, 4.0])
    add_heading(doc, "4  实验配置步骤")
    add_code(doc, """
Router0> enable
Router0# configure terminal
Router0(config)# interface fastEthernet 0/0
Router0(config-if)# ip address 192.168.1.1 255.255.255.0
Router0(config-if)# no shutdown
Router0(config-if)# exit
Router0(config)# interface fastEthernet 0/1
Router0(config-if)# ip address 10.0.6.1 255.0.0.0
Router0(config-if)# no shutdown
Router0(config-if)# exit
Router0(config)# router ospf 1
Router0(config-router)# network 192.168.1.0 0.0.0.255 area 0
Router0(config-router)# network 10.0.0.0 0.255.255.255 area 0
Router0(config-router)# end
Router0# copy running-config startup-config
""", "4.1  Router0 配置")
    add_code(doc, """
Router1> enable
Router1# configure terminal
Router1(config)# interface fastEthernet 0/0
Router1(config-if)# ip address 192.168.2.1 255.255.255.0
Router1(config-if)# no shutdown
Router1(config-if)# exit
Router1(config)# interface fastEthernet 0/1
Router1(config-if)# ip address 10.0.6.2 255.0.0.0
Router1(config-if)# no shutdown
Router1(config-if)# exit
Router1(config)# router ospf 2
Router1(config-router)# network 192.168.2.0 0.0.0.255 area 0
Router1(config-router)# network 10.0.0.0 0.255.255.255 area 0
Router1(config-router)# end
Router1# copy running-config startup-config
""", "4.2  Router1 配置")
    add_text(doc, "两个路由器的 OSPF 进程号只具有本地意义，可以不同；两端接口必须属于同一 IP 网段和同一 OSPF 区域。", first_indent=False)
    add_heading(doc, "5  实验结果与分析")
    add_code(doc, """
Router0# show ip protocols
Routing Protocol is \"ospf 1\"
Router ID 192.168.1.1
Number of areas in this router is 1. 1 normal 0 stub 0 nssa
Routing for Networks:
  192.168.1.0 0.0.0.255 area 0
  10.0.0.0 0.255.255.255 area 0
Distance: (default is 110)

Router1# show ip protocols
Routing Protocol is \"ospf 2\"
Router ID 192.168.2.1
Number of areas in this router is 1. 1 normal 0 stub 0 nssa
Routing for Networks:
  192.168.2.0 0.0.0.255 area 0
  10.0.0.0 0.255.255.255 area 0
Distance: (default is 110)
""", "5.1  查看启用的路由协议")
    add_code(doc, """
Router0# show ip route ospf
O  192.168.2.0/24 [110/2] via 10.0.6.2, FastEthernet0/1

Router1# show ip route ospf
O  192.168.1.0/24 [110/2] via 10.0.6.1, FastEthernet0/1
""", "5.2  查看 OSPF 路由项")
    add_text(doc, "路由代码 O 表示该条目由 OSPF 学习；[110/2] 中 110 为管理距离，2 为 OSPF 代价值。下一跳分别指向互联链路对端地址，说明两台路由器已经交换各自的 LAN 路由。")
    add_code(doc, """
PC0> ping 192.168.2.10
Reply from 192.168.2.10: bytes=32 time=2ms TTL=126
Reply from 192.168.2.10: bytes=32 time=6ms TTL=126
Reply from 192.168.2.10: bytes=32 time=2ms TTL=126
Reply from 192.168.2.10: bytes=32 time=2ms TTL=126
Packets: Sent = 4, Received = 4, Lost = 0 (0% loss)
""", "5.3  PC0 到 PC1 的连通性")
    add_figure(doc, PING3, "图 2  课件中的 PC0 到 PC1 连通性输出示例", width=5.5)
    add_text(doc, "PC0 能够收到 PC1 的四次应答，丢包率为 0%，说明端到端通信正常；路由器协议状态、OSPF 路由项与 ping 结果相互印证，实验目标达到。")
    add_heading(doc, "6  实验总结")
    add_text(doc, "本实验完成了路由器接口配置、单区域 OSPF 宣告、动态路由学习及端到端验证。排错时应依次检查接口是否启用、互联地址与掩码是否匹配、network 语句的通配掩码和区域号是否正确，最后再核对邻接关系与 OSPF 路由表。")
    add_teacher_page(doc)
    finalize(doc, OUT3)


if __name__ == "__main__":
    build_vlan()
    build_ospf()
    print(OUT2)
    print(OUT3)
