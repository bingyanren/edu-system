from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pathlib import Path


def generate_ppt(kp_id, kp_name, lesson_plan, exercise, img_path=None):
    root = Path(__file__).resolve().parent.parent
    ppt_dir = root / "outputs" / "ppt"
    ppt_dir.mkdir(parents=True, exist_ok=True)
    ppt_path = ppt_dir / f"{kp_id}_教学课件.pptx"

    prs = Presentation()

    # 提取教案文本（限制长度）
    short_plan = lesson_plan[:200] + "..." if len(lesson_plan) > 200 else lesson_plan

    # ================= 第 1 页：封面 =================
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = f"{kp_name}"
    title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)
    subtitle.text = "基于生成式AI的多模态教学课件\n\n智能备课工作台 自动生成"

    # ================= 第 2 页：教学目标 =================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "一、 教学目标与重难点"
    tf = slide.placeholders[1].text_frame
    tf.text = "🎯 知识与技能：掌握本节核心物理概念。"
    tf.add_paragraph().text = "🔬 过程与方法：通过探究实验，培养科学思维。"
    tf.add_paragraph().text = "💡 情感态度：体会物理与日常生活的紧密联系。"
    for p in tf.paragraphs:
        p.font.size = Pt(20)
        p.space_after = Pt(10)

    # ================= 第 3 页：教学案例 =================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "二、 教学案例与情景导入"
    tf = slide.placeholders[1].text_frame
    tf.text = short_plan
    tf.paragraphs[0].font.size = Pt(18)
    tf.paragraphs[0].space_after = Pt(10)

    # ================= 第 4 页：物理示意图 =================
    if img_path and Path(img_path).exists():
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = "三、 物理示意图分析"
        left = Inches(2.5)
        top = Inches(1.8)
        height = Inches(5.0)
        slide.shapes.add_picture(str(img_path), left, top, height=height)

    # ================= 第 5 页：随堂练习 (修复出框) =================
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = "四、 随堂练习与解析"

    # 动态调整文本框位置，让文字有更大空间
    tf = slide.placeholders[1].text_frame
    tf.text = exercise

    # 智能缩放字号：根据字数长度动态设定字体大小
    ex_len = len(exercise)
    if ex_len < 150:
        font_size = Pt(18)  # 字少就大点
    elif ex_len < 300:
        font_size = Pt(14)  # 中等
    else:
        font_size = Pt(11)  # 字多就缩小，绝对不出框

    for p in tf.paragraphs:
        p.font.size = font_size
        p.space_after = Pt(5)

    # 统一给所有标题加上颜色
    for slide in prs.slides:
        if slide.shapes.title:
            slide.shapes.title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 102, 204)
            slide.shapes.title.text_frame.paragraphs[0].font.bold = True
            slide.shapes.title.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT

    prs.save(ppt_path)
    return str(ppt_path)