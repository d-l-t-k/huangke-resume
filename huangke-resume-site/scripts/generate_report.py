"""生成黄科个人简历网站实验报告 Word 文档。"""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
SHOT = ROOT / "screenshots"
OUTPUT = ROOT.parent / "黄科-个人简历网站实验报告.docx"

doc = Document()

# ---------- 页面设置 ----------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.5)
section.bottom_margin = Cm(2.5)
section.left_margin = Cm(2.5)
section.right_margin = Cm(2.5)

# ---------- 字体样式 ----------
def set_run_font(run, chinese="宋体", western="Times New Roman", size=12, bold=False, color=(0, 0, 0)):
    run.font.name = western
    run._element.rPr.rFonts.set(qn("w:eastAsia"), chinese)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)


styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
normal.font.size = Pt(12)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.space_after = Pt(0)

for name, size in [("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)]:
    style = styles[name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.space_before = Pt(12 if name == "Heading 1" else 9)
    style.paragraph_format.space_after = Pt(6 if name == "Heading 1" else 4)

title_style = styles["Title"]
title_style.font.name = "Times New Roman"
title_style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
title_style.font.size = Pt(22)
title_style.font.bold = True
title_style.font.color.rgb = RGBColor(0, 0, 0)


def para(text="", size=12, bold=False, align=None, indent=True, chinese="宋体", color=(0, 0, 0), after=0):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    if indent:
        p.paragraph_format.first_line_indent = Pt(size * 2)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(after)
    if text:
        run = p.add_run(text)
        set_run_font(run, chinese=chinese, size=size, bold=bold, color=color)
    return p


def h1(text):
    p = doc.add_heading(text, level=1)
    p.paragraph_format.first_line_indent = Pt(0)
    return p


def h2(text):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.first_line_indent = Pt(0)
    return p


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text, bold=False, size=10.5, align=WD_ALIGN_PARAGRAPH.LEFT, header=False):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(str(text))
    set_run_font(run, size=size, bold=bold or header)
    if header:
        set_cell_shading(cell, "E8F1F8")


def set_table_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def make_table(rows, cols, widths=None, header=True):
    table = doc.add_table(rows=rows, cols=cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Cm(width)
    for r_idx, row in enumerate(table.rows):
        set_table_row_cant_split(row)
        if header and r_idx == 0:
            set_repeat_header(row)
    return table


def add_code(code, caption=None):
    if caption:
        p = para(caption, size=10.5, bold=True, indent=False, after=3)
    table = make_table(1, 1, widths=[16])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F4F7FA")
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    p = cell.paragraphs[0]
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(0)
    lines = code.strip("\n").splitlines()
    for idx, line in enumerate(lines):
        if idx:
            p.add_run().add_break()
        run = p.add_run(line)
        set_run_font(run, chinese="宋体", western="Consolas", size=9)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_figure(filename, caption, width=15.2):
    path = SHOT / filename
    if not path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(6)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width))
    cap = para(caption, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=8)
    cap.runs[0].font.size = Pt(10.5)


def add_bullets(items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(item)
        set_run_font(run, size=12)


def add_page_number(footer_paragraph):
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, size=10.5)


# ---------- 封面 ----------
for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("大连海洋大学")
set_run_font(run, chinese="黑体", size=18, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
run = p.add_run("个人简历网站设计与实现")
set_run_font(run, chinese="黑体", size=26, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run("期末作业实验报告")
set_run_font(run, chinese="黑体", size=18, bold=True)

for _ in range(4):
    doc.add_paragraph()

cover_table = make_table(6, 2, widths=[4.2, 9.5])
cover_data = [
    ("姓名", "黄科"),
    ("学院", "信息工程学院"),
    ("专业年级", "2025级数据科学与大数据技术专业"),
    ("班级 / 学号", "班级：__________    学号：__________"),
    ("指导教师", "__________"),
    ("完成日期", "2026年12月23日"),
]
for i, (k, v) in enumerate(cover_data):
    set_cell_text(cover_table.cell(i, 0), k, header=True, align=WD_ALIGN_PARAGRAPH.CENTER)
    set_cell_text(cover_table.cell(i, 1), v)

doc.add_page_break()

# ---------- 目录 ----------
h1("目录")
toc_p = doc.add_paragraph()
toc_p.paragraph_format.first_line_indent = Pt(0)
toc_run = toc_p.add_run()
fld_begin = OxmlElement("w:fldChar")
fld_begin.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = r'TOC \o "1-2" \h \z \u'
fld_sep = OxmlElement("w:fldChar")
fld_sep.set(qn("w:fldCharType"), "separate")
fld_text = OxmlElement("w:t")
fld_text.text = "打开文档后可右键“更新域”生成目录页码。"
fld_end = OxmlElement("w:fldChar")
fld_end.set(qn("w:fldCharType"), "end")
toc_run._r.append(fld_begin)
toc_run._r.append(instr)
toc_run._r.append(fld_sep)
toc_run._r.append(fld_text)
toc_run._r.append(fld_end)
set_run_font(toc_run, size=11)

settings = doc.settings.element
update_fields = OxmlElement("w:updateFields")
update_fields.set(qn("w:val"), "true")
compat = settings.find(qn("w:compat"))
if compat is not None:
    compat.addprevious(update_fields)
else:
    settings.append(update_fields)

doc.add_page_break()

# ---------- 一、基本信息 ----------
h1("一、实验基本信息")
info_table = make_table(8, 4, widths=[2.7, 5.3, 2.7, 5.3])
info_rows = [
    ("姓名", "黄科", "年龄", "19岁"),
    ("学校", "大连海洋大学", "学院", "信息工程学院"),
    ("专业", "数据科学与大数据技术", "年级", "2025级本科"),
    ("学生职务", "院级科研部副部长", "所在城市", "辽宁大连"),
    ("实验名称", "个人简历网站设计与实现", "实验类型", "前端设计综合实践"),
    ("开发工具", "VS Code / Chrome / Edge", "开发技术", "HTML5、CSS3、原生 JavaScript"),
    ("运行方式", "直接打开 index.html 或使用静态服务器", "提交内容", "源代码压缩包、运行截图、实验报告"),
    ("指导教师", "__________", "实验成绩", "__________"),
]
for r, row_data in enumerate(info_rows):
    for c, value in enumerate(row_data):
        is_label = c % 2 == 0
        set_cell_text(
            info_table.cell(r, c),
            value,
            header=is_label,
            align=WD_ALIGN_PARAGRAPH.CENTER if is_label else WD_ALIGN_PARAGRAPH.LEFT,
        )

para("")
para("说明：竞赛获奖名称、时间、队员和指导教师信息来自本人提供的证书图片；实习单位、岗位细节和联系方式属于课程作业演示内容，提交前可替换为真实信息。", size=10.5)

# ---------- 二、实验目的 ----------
h1("二、实验目的")
para("本次实验要求完成一个内容完整、界面美观、具有一定交互能力的个人简历网站，并结合实现过程撰写实验报告。网站围绕个人基本信息、教育背景、专业技能、竞赛项目、获奖证书、校园经历和联系方式等模块展开，重点训练网页结构设计、CSS 布局、响应式适配和 JavaScript 交互实现能力。")
add_bullets([
    "掌握 HTML5 语义化标签在个人作品集网站中的使用方法，形成清晰的页面结构。",
    "掌握 CSS 变量、Flex、Grid、过渡动画、媒体查询和打印样式等技术，提高页面视觉表现与多终端适配能力。",
    "使用原生 JavaScript 实现导航高亮、滚动动画、证书筛选、图片预览、表单校验和主题切换等功能。",
    "学会整理图片、样式、脚本和截图等项目资源，形成结构清楚、可压缩提交、可重复运行的前端项目。",
    "通过实验报告梳理实现思路、关键代码和测试结果，说明网站中使用的前端技术及解决的问题。",
])

# ---------- 三、实验环境 ----------
h1("三、实验环境与技术选型")
env_table = make_table(6, 3, widths=[3.2, 5.2, 7.6])
env_rows = [
    ("类别", "环境或技术", "用途说明"),
    ("操作系统", "Windows", "项目开发、文件整理与本地运行。"),
    ("浏览器", "Google Chrome / Microsoft Edge", "页面调试、控制台检查和运行截图。"),
    ("代码编辑器", "Visual Studio Code", "编写 HTML、CSS 和 JavaScript 文件。"),
    ("核心技术", "HTML5、CSS3、JavaScript ES6", "不依赖前端框架和构建工具，便于阅读、运行和提交。"),
    ("辅助工具", "Playwright、Python、python-docx", "自动生成运行截图和 Word 实验报告，不属于网站运行依赖。"),
]
for r, row_data in enumerate(env_rows):
    for c, value in enumerate(row_data):
        set_cell_text(env_table.cell(r, c), value, header=(r == 0), align=WD_ALIGN_PARAGRAPH.CENTER if r == 0 or c == 0 else WD_ALIGN_PARAGRAPH.LEFT)

para("")
para("网站没有引入重型 UI 框架，也没有依赖远程接口。这样处理有两个好处：一是源代码压缩包解压后可以直接打开，降低老师运行成本；二是实验报告中的 HTML、CSS 和 JavaScript 知识点能够直接对应到原生代码，避免只展示框架调用而缺少基础实现过程。")

# ---------- 四、需求分析 ----------
h1("四、需求分析与信息架构")
h2("4.1 内容需求")
para("根据作业要求，网站需要包含丰富的个人展示元素。结合已有证书和学生工作经历，本站将内容划分为七个核心模块：")
add_bullets([
    "首页：姓名、专业、一句话定位、联系方式、关键数据和证件照。",
    "关于我：基本信息、个人简介、教育背景和近期学习目标。",
    "专业技能：编程语言、数据处理、数学建模、前端基础和工具关键词。",
    "重点项目：大数据应用分析、统计建模、创新创业三个项目案例。",
    "竞赛获奖：五张证书组成证书墙，支持分类筛选和大图预览。",
    "实践经历：课程演示实习、院级科研部工作和综合能力标签。",
    "联系我：联系方式、邮箱复制和前端留言表单校验。",
])

h2("4.2 交互与体验需求")
para("为了避免网站只是静态文字堆叠，页面加入了导航高亮、移动端菜单、打字效果、数字增长、技能进度条、滚动显现、证书筛选、证书弹窗、主题切换、邮箱复制、返回顶部和表单校验等交互。动画均控制在较轻量范围内，并通过减少动态效果媒体查询照顾系统的无障碍设置。")

h2("4.3 非功能需求")
add_bullets([
    "响应式：在桌面端、平板和手机宽度下均能正常阅读和操作。",
    "可维护性：HTML、CSS、JavaScript 和图片分目录存放，颜色统一使用 CSS 变量管理。",
    "可访问性：提供语义化标签、图片替代文本、表单标签、键盘关闭弹窗和跳转主内容链接。",
    "可提交性：所有资源均为本地相对路径，不依赖会过期的网络图片地址。",
    "可打印性：提供打印样式，可直接通过浏览器打印为 PDF 简历。",
])

# ---------- 五、设计思路 ----------
h1("五、视觉与结构设计")
para("网站采用“深海蓝 + 数据青”的视觉方案。深蓝色与大连海洋大学的海洋特征相呼应，青色和蓝绿色用于强调数据、科技和年轻感，奖项区域少量使用金色，以区分证书成果。整体使用圆角卡片、半透明背景、细边框、柔和阴影和网格留白，形成统一的作品集风格。")

design_table = make_table(6, 3, widths=[3.0, 4.2, 8.8])
design_rows = [
    ("设计要素", "具体方案", "设计目的"),
    ("主色调", "深海蓝 #07111f、数据青 #38bdf8、青绿 #2dd4bf", "体现海洋、数据科学和科技感。"),
    ("文字层级", "大标题 42—68px，板块标题 30—44px，正文 14—17px", "保证首屏冲击力和长文阅读清晰度。"),
    ("卡片组件", "18—26px 圆角、半透明背景、细边框和柔和阴影", "统一信息容器，增强页面层次感。"),
    ("布局方式", "桌面端多列 Grid，窄屏切换为单列", "兼顾信息密度与移动端阅读。"),
    ("奖项强调", "省级二等奖使用青绿色标签，校级奖项使用金色标签", "让重要成果在证书墙中更容易被识别。"),
]
for r, row_data in enumerate(design_rows):
    for c, value in enumerate(row_data):
        set_cell_text(design_table.cell(r, c), value, header=(r == 0), align=WD_ALIGN_PARAGRAPH.CENTER if r == 0 or c == 0 else WD_ALIGN_PARAGRAPH.LEFT)

para("")
para("页面采用单页滚动结构，顶部固定导航通过锚点连接各板块。相比多个独立 HTML 页面，单页作品集更适合课程作业展示：老师打开一个入口即可浏览全部内容，导航和滚动动画也能保持连续的浏览体验。")

# ---------- 六、关键技术 ----------
h1("六、关键技术实现分析")

h2("6.1 HTML5 语义化结构")
para("页面使用 header、nav、main、section、article、footer 等语义化标签组织内容。每个板块设置唯一 id，既方便锚点跳转，也方便 JavaScript 进行滚动监听。证书列表使用 button 元素承载点击行为，使键盘用户可以通过 Tab 和回车操作。")
add_code("""<header class="site-header" id="siteHeader">
  <nav class="main-nav" aria-label="主导航">
    <a href="#projects" class="nav-link">项目</a>
    <a href="#awards" class="nav-link">获奖</a>
  </nav>
</header>

<main id="main">
  <section class="section" id="projects">
    <article class="project-card">
      <h3>贝学智伴——水产养殖数智化学伴与学情分析平台</h3>
    </article>
  </section>
</main>""", "代码 6-1 语义化页面结构节选")

para("在表单部分，每个输入框都通过 label 与 id 关联，并使用 aria-live 提示表单状态；证书弹窗设置 role=\"dialog\" 和 aria-modal，打开后可通过关闭按钮、遮罩或 Esc 键退出。这些属性不会显著改变视觉效果，但能提升页面的可访问性和规范程度。")

h2("6.2 CSS 变量与主题管理")
para("CSS 中把背景、文字、边框、主色、阴影、圆角和动画曲线集中定义在 :root 中。浅色主题通过 [data-theme=\"light\"] 覆盖同名变量，JavaScript 只需修改根元素属性并保存用户选择，不需要为两套主题分别编写大量组件样式。")
add_code(""":root {
  --bg: #07111f;
  --surface: rgba(15, 31, 52, 0.78);
  --text: #eaf2ff;
  --primary: #38bdf8;
  --primary-2: #2dd4bf;
  --radius-lg: 26px;
}

[data-theme="light"] {
  --bg: #eef6fb;
  --surface: rgba(255, 255, 255, 0.86);
  --text: #102033;
}""", "代码 6-2 CSS 主题变量节选")

h2("6.3 Flex、Grid 与响应式适配")
para("首屏、关于我、技能卡片、项目案例、获奖网格和联系区域均使用 Grid 或 Flex 布局。Grid 适合控制多列卡片和整体版面，Flex 适合导航、按钮、标签和图标等一维排列。页面设置了 1024px、820px 和 560px 三个主要断点，在平板和手机上逐步降低列数、隐藏横向导航并显示汉堡菜单。")
add_code(""".hero-grid {
  display: grid;
  grid-template-columns: 1.12fr 0.88fr;
  gap: 64px;
  align-items: center;
}

.award-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
  gap: 22px;
}

@media (max-width: 820px) {
  .main-nav { display: none; }
  .menu-btn { display: flex; }
  .hero-grid,
  .skills-grid,
  .experience-grid { grid-template-columns: 1fr; }
}""", "代码 6-3 响应式网格布局节选")

para("获奖证书图片使用固定比例容器和 object-fit 属性，在不拉伸图片的前提下保持卡片整齐。打印样式通过 @media print 隐藏导航、动画、表单和悬浮按钮，只保留简历正文、奖项信息和项目内容，使页面可以直接输出为 A4 PDF。")

h2("6.4 JavaScript 滚动动画与数字增长")
para("页面中的内容块初始为透明并向下偏移，当进入视口后由 IntersectionObserver 添加 visible 类，再由 CSS transition 完成显现。相比监听 scroll 事件并反复计算元素位置，IntersectionObserver 由浏览器异步触发，代码更简洁，性能也更稳定。")
add_code("""const observer = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      observer.unobserve(entry.target);
    }
  });
}, { threshold: 0.12 });

document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));""", "代码 6-4 滚动显现实现节选")

para("首页获奖数量使用 requestAnimationFrame 实现数字递增。动画只在统计区域进入视口后执行一次，避免页面刚打开时用户还未滚动到该区域就已经结束。")

h2("6.5 证书筛选与弹窗预览")
para("证书卡片通过 data-category 保存分类，筛选按钮通过 data-filter 传递筛选条件。点击按钮时，程序遍历证书卡片并切换 hidden 类。点击证书后，脚本读取卡片上的 data-image、data-title 和 data-meta，将图片和说明写入模态框。")
add_code("""filterBtns.forEach((btn) => {
  btn.addEventListener('click', () => {
    const filter = btn.dataset.filter;
    awardCards.forEach((card) => {
      const visible = filter === 'all' || card.dataset.category === filter;
      card.classList.toggle('hidden', !visible);
    });
  });
});""", "代码 6-5 证书分类筛选节选")

para("弹窗关闭同时支持右上角按钮、遮罩点击和 Esc 键。关闭后焦点返回到原证书卡片，避免键盘用户在弹窗关闭后丢失操作位置。")

h2("6.6 表单校验与本地偏好保存")
para("留言表单不连接后端服务器，因此重点实现前端校验和状态提示。提交时读取姓名、邮箱、主题和留言内容，使用正则表达式检查邮箱格式，并对最短字符数进行判断。校验失败时在对应字段下方显示错误信息并添加红色边框；校验通过后显示静态演示提示。")
add_code("""const emailPattern = /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/;

if (!emailPattern.test(email)) {
  setError('userEmail', '请输入正确的邮箱地址');
  valid = false;
}

if (message.length < 10) {
  setError('userMessage', '留言内容至少需要10个字符');
  valid = false;
}""", "代码 6-6 表单校验规则节选")

para("深色与浅色主题选择保存在 localStorage 中，用户刷新页面或再次打开网站时仍能保留偏好。邮箱复制功能优先使用 navigator.clipboard API，并保留 document.execCommand 作为旧浏览器降级方案。")

h2("6.7 Canvas 粒子背景")
para("首屏使用原生 Canvas 绘制轻量粒子网络。粒子具有位置、速度和半径，浏览器每一帧更新坐标并在距离较近的粒子之间绘制连线。鼠标进入首屏区域时，附近粒子会产生轻微避让效果。为控制性能，脚本根据页面宽度限制粒子数量，并在系统开启“减少动态效果”时停止动画。")

h2("6.8 素材与目录组织")
para("项目将样式、脚本、图片和截图分开存放。头像和证书图片均使用英文文件名，避免中文路径在部分静态服务器或部署平台上出现编码问题。HTML 中全部使用相对路径，例如 assets/images/award-bigdata.jpg，因此整个文件夹复制到其他电脑后仍可正常显示。")
add_code("""huangke-resume-site/
├─ index.html
├─ css/style.css
├─ js/main.js
├─ assets/images/
├─ screenshots/
├─ scripts/
└─ README.md""", "代码 6-7 项目目录结构")

# ---------- 七、运行效果 ----------
h1("七、网站运行效果")
para("以下截图由本机 Chrome 浏览器自动截取，覆盖桌面端主要板块、证书弹窗、表单校验和移动端菜单。完整截图同时保存在源代码压缩包的 screenshots 文件夹中。")

add_figure("desktop-home.png", "图1 桌面端首页效果")
add_figure("desktop-about.png", "图2 “关于我”板块效果")
add_figure("desktop-skills.png", "图3 专业技能与进度条效果")
add_figure("desktop-projects.png", "图4 重点项目案例效果")
add_figure("desktop-awards.png", "图5 竞赛获奖证书墙")
add_figure("desktop-award-modal.png", "图6 证书大图预览弹窗")
add_figure("desktop-experience.png", "图7 实践与校园经历时间线")
add_figure("desktop-contact.png", "图8 联系方式与留言表单")
add_figure("desktop-form-validation.png", "图9 表单校验提示效果")

mobile_table = make_table(1, 2, widths=[8, 8], header=False)
for idx, (img, cap) in enumerate([("mobile-home.png", "图10 手机端首页"), ("mobile-menu.png", "图11 手机端导航菜单")]):
    cell = mobile_table.cell(0, idx)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(SHOT / img), width=Cm(6.4))
    cap_p = cell.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap_p.add_run(cap)
    set_run_font(cap_run, size=10.5)

# ---------- 八、测试 ----------
h1("八、测试结果与问题处理")
para("开发完成后，使用 Node.js 对 JavaScript 进行语法检查，并通过 Playwright 调用 Chrome 自动打开页面、滚动板块、点击证书和提交空表单，生成运行截图。主要测试项如下：")

test_table = make_table(9, 4, widths=[3.2, 4.8, 4.0, 4.0])
test_rows = [
    ("测试项", "测试方法", "预期结果", "结果"),
    ("页面打开", "直接双击 index.html", "页面样式和图片正常加载", "通过"),
    ("导航跳转", "点击顶部各导航链接", "平滑滚动到对应板块，导航高亮变化", "通过"),
    ("移动端菜单", "缩小窗口并点击汉堡按钮", "菜单展开，点击链接后自动关闭", "通过"),
    ("证书筛选", "点击数据、建模、创新创业分类", "只显示对应类别证书", "通过"),
    ("证书预览", "点击证书卡片并按 Esc", "弹窗显示大图，可正常关闭", "通过"),
    ("表单校验", "空表单或错误邮箱提交", "显示字段错误提示，不显示成功状态", "通过"),
    ("主题切换", "点击右上角主题按钮并刷新", "主题切换成功且偏好被保存", "通过"),
    ("响应式布局", "分别使用 1440px 和 390px 视口截图", "桌面端多列、手机端单列，无横向溢出", "通过"),
]
for r, row_data in enumerate(test_rows):
    for c, value in enumerate(row_data):
        set_cell_text(test_table.cell(r, c), value, header=(r == 0), align=WD_ALIGN_PARAGRAPH.CENTER if r == 0 or c in (0, 3) else WD_ALIGN_PARAGRAPH.LEFT)

para("")
h2("8.1 开发中处理的主要问题")
add_bullets([
    "证书原图比例不一致：使用固定比例缩略图容器和 object-fit: cover，保证卡片高度统一；弹窗中使用 contain 完整显示证书内容。",
    "手机端导航空间不足：在 820px 以下隐藏横向菜单，改为汉堡按钮和纵向下拉菜单。",
    "滚动动画可能导致截图或低性能设备内容不可见：通过 IntersectionObserver 触发动画，并在减少动态效果模式下直接显示内容。",
    "锚点跳转被固定导航遮挡：设置 scroll-padding-top，并在自动截图脚本中结合导航高度计算滚动位置。",
    "本地图片路径问题：全部改为相对路径并统一英文文件名，避免部署后出现图片丢失。",
])

# ---------- 九、部署 ----------
h1("九、部署方案与访问二维码")
para("本网站为纯静态网站，可以部署到 GitHub Pages、Gitee Pages、Vercel、Netlify 或云服务器静态托管服务。以 GitHub Pages 为例，基本步骤为：新建公开仓库，上传 index.html、css、js、assets 等文件，在仓库 Settings 的 Pages 中选择主分支和根目录，等待平台生成访问地址。部署成功后，将网址生成二维码并粘贴到下方位置。")

deploy_table = make_table(2, 2, widths=[8, 8])
set_cell_text(deploy_table.cell(0, 0), "线上访问地址", header=True, align=WD_ALIGN_PARAGRAPH.CENTER)
set_cell_text(deploy_table.cell(0, 1), "部署后填写：https://________________________")
set_cell_text(deploy_table.cell(1, 0), "访问二维码", header=True, align=WD_ALIGN_PARAGRAPH.CENTER)
qr_cell = deploy_table.cell(1, 1)
qr_p = qr_cell.paragraphs[0]
qr_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
qr_run = qr_p.add_run("\n【部署成功后在此粘贴二维码图片】\n")
set_run_font(qr_run, size=10.5, color=(110, 110, 110))
qr_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

para("")
para("当前报告不虚构尚未生成的线上地址和二维码。若后续完成平台登录与部署，可将生成的公开链接替换到上表，并使用任意二维码生成工具生成图片。")

# ---------- 十、总结 ----------
h1("十、实验总结")
para("通过本次实验，我完成了一个包含个人信息、项目案例、竞赛证书、实践经历和联系表单的响应式简历网站。与简单使用模板相比，本次实现过程中需要同时考虑内容组织、视觉风格、图片比例、导航结构、手机适配、交互反馈和代码目录，使我对 HTML、CSS 和 JavaScript 的配合方式有了更完整的认识。")
para("在 HTML 方面，我进一步理解了语义化标签、表单关联和无障碍属性；在 CSS 方面，练习了变量、Grid、Flex、媒体查询、动画和打印样式；在 JavaScript 方面，掌握了 DOM 操作、事件监听、IntersectionObserver、本地存储、正则校验和模态框控制等常用逻辑。")
para("网站仍有可以继续完善的地方，例如补充真实实习数据、增加项目详情子页面、接入表单后端、增加访问统计和部署到公开平台。后续如果获得更多项目作品，可以将当前单页结构扩展为“首页 + 项目详情页”的作品集网站，并通过 Git 管理版本和部署记录。")

# ---------- 参考资料 ----------
h1("十一、参考资料")
refs = [
    "MDN Web Docs：HTML 语义化元素，https://developer.mozilla.org/zh-CN/docs/Glossary/Semantics",
    "MDN Web Docs：CSS Grid 布局，https://developer.mozilla.org/zh-CN/docs/Web/CSS/CSS_grid_layout",
    "MDN Web Docs：IntersectionObserver，https://developer.mozilla.org/zh-CN/docs/Web/API/IntersectionObserver",
    "MDN Web Docs：Window.localStorage，https://developer.mozilla.org/zh-CN/docs/Web/API/Window/localStorage",
    "MDN Web Docs：表单数据校验，https://developer.mozilla.org/zh-CN/docs/Learn/Forms/Form_validation",
]
for ref in refs:
    p = para(ref, size=10.5, indent=False)
    p.paragraph_format.left_indent = Pt(12)
    p.paragraph_format.first_line_indent = Pt(-12)

# 页脚页码
add_page_number(section.footer.paragraphs[0])

doc.save(OUTPUT)
print(f"REPORT_OK {OUTPUT}")
