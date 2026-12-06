import streamlit as st
import os
import io
import zipfile
from pathlib import Path
from src.text_generator import load_knowledge_points, generate_multi_modal_content
from src.image_generator import generate_image
from src.audio_generator import generate_audio
from src.ppt_generator import generate_ppt

# 设置网页
st.set_page_config(page_title="多模态教学资源智能创作系统", page_icon="🎓", layout="wide")
st.title("🎓 基于生成式AI的多模态教学资源智能创作系统")
st.markdown("### 智能备课工作台，一键生成教案、配图、语音与PPT")
st.divider()

# 加载知识点数据
kps = load_knowledge_points()

# ================= 左侧侧边栏 =================
with st.sidebar:
    st.header("⚙️ 智能备课工作台")

    # 1. 模式选择
    mode = st.radio("选择备课模式", ["📚 教材同步", "✨ 自定义知识点"], horizontal=True)
    st.divider()

    selected_kp = None
    if mode == "📚 教材同步":
        st.info("系统已自动加载物理第十章《浮力》的全部知识点。")
        kp_options = {f"[{kp['id']}] {kp['name']}": kp for kp in kps}
        selected_label = st.selectbox("选择要备课的知识点", list(kp_options.keys()))
        selected_kp = kp_options[selected_label]
    else:
        st.success("请自由输入任意知识点，AI 将为您量身定制。")
        custom_name = st.text_input("知识点名称", placeholder="例如：牛顿第一定律、欧姆定律...")
        custom_content = st.text_area("知识点简要内容 (可选)", placeholder="请输入该知识点的核心概念...")
        if custom_name:
            selected_kp = {
                "id": "CUSTOM01",
                "name": custom_name,
                "content": custom_content if custom_content else "由AI自动扩展生成",  # 这里改了兜底词
                "keyPoint": "AI 自动提取",
                "difficultPoint": "AI 自动提取"
            }

    st.divider()
    st.subheader("📦 生成选项")

    # 2. 按钮区
    generate_btn = st.button("🚀 开始生成当前知识点", use_container_width=True, disabled=(selected_kp is None))
    chapter_btn = st.button("📚 一键生成整章资源包", use_container_width=True)

# ================= 右侧主界面 =================

# ---- 分支 A：单点生成逻辑 ----
if generate_btn and selected_kp:
    with st.spinner(f"AI 正在为【{selected_kp['name']}】备课，请稍候（约需15秒）..."):

        content_dict = generate_multi_modal_content(selected_kp)
        st.success(f"✅ 【{selected_kp['name']}】资源生成完毕！")

        # 网页展示
        tabs = st.tabs(["📖 智能教案", "✏️ 随堂练习", "🖼️ 示意图", "🔊 语音讲解"])

        with tabs[0]:
            st.markdown("### 📝 教学案例")
            st.info(content_dict["lesson_plan"])
        with tabs[1]:
            st.markdown("### 📝 随堂练习与解析")
            st.warning(content_dict["exercise"])

        img_path = ""
        with tabs[2]:
            st.markdown("### 🖼️ AI 物理示意图")
            # 【关键修复】如果没有输入内容，就把大模型生成的教案前100字传给画图函数
            card_content = selected_kp.get('content', '')
            if card_content == "由AI自动扩展生成" or not card_content:
                card_content = content_dict["lesson_plan"][:100] + "..."

            img_path = generate_image(
                selected_kp['id'],
                content_dict["image_prompt"],
                selected_kp['name'],
                card_content
            )
            if os.path.exists(img_path):
                st.image(img_path, use_container_width=True)
            else:
                st.error("图片生成失败")

        audio_path = ""
        with tabs[3]:
            st.markdown("### 🔊 AI 语音讲解")
            audio_path = generate_audio(selected_kp['id'], content_dict["audio_script"])
            if os.path.exists(audio_path):
                st.audio(audio_path, format="audio/mp3")
            else:
                st.error("音频生成失败")

        # 打包下载
        st.divider()
        st.subheader("📦 下载资源包")
        with st.spinner("正在排版 PPT 并打包..."):
            ppt_path = generate_ppt(selected_kp['id'], selected_kp['name'], content_dict['lesson_plan'],
                                    content_dict['exercise'], img_path)

            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
                md_content = f"# {selected_kp['name']}\n\n## 教案\n{content_dict['lesson_plan']}\n\n## 练习\n{content_dict['exercise']}"
                zip_file.writestr(f"教案.md", md_content)
                if os.path.exists(img_path): zip_file.write(img_path, arcname=f"示意图{os.path.splitext(img_path)[1]}")
                if os.path.exists(audio_path): zip_file.write(audio_path, arcname=f"讲解.mp3")
                if os.path.exists(ppt_path): zip_file.write(ppt_path, arcname=f"课件.pptx")

            st.download_button(
                label="📥 点击下载【单节课资源包.zip】",
                data=zip_buffer.getvalue(),
                file_name=f"{selected_kp['name']}_资源包.zip",
                mime="application/zip",
                type="primary"
            )

# ---- 分支 B：整章一键生成逻辑 ----
elif chapter_btn:
    with st.spinner("AI 正在为您生成整章（全部知识点）的完整资源包，可能需要 1-2 分钟，请稍候..."):
        chapter_zip_buffer = io.BytesIO()

        with zipfile.ZipFile(chapter_zip_buffer, "w", zipfile.ZIP_DEFLATED) as chapter_zip:
            progress_bar = st.progress(0)

            for i, kp in enumerate(kps):
                progress_bar.progress((i + 1) / len(kps), text=f"正在生成：{kp['name']} ({i + 1}/{len(kps)})")

                # 生成四件套
                c_dict = generate_multi_modal_content(kp)

                # 【关键修复】同理，获取教案内容传给图片
                card_content = kp.get('content', '')
                if not card_content:
                    card_content = c_dict["lesson_plan"][:100] + "..."

                i_path = generate_image(
                    kp['id'],
                    c_dict["image_prompt"],
                    kp['name'],
                    card_content
                )
                a_path = generate_audio(kp['id'], c_dict["audio_script"])
                p_path = generate_ppt(kp['id'], kp['name'], c_dict['lesson_plan'], c_dict['exercise'], i_path)

                # 按知识点文件夹分类存入 ZIP
                folder_name = f"[{kp['id']}]_{kp['name']}"
                chapter_zip.writestr(f"{folder_name}/教案.md",
                                     f"# {kp['name']}\n\n## 教案\n{c_dict['lesson_plan']}\n\n## 练习\n{c_dict['exercise']}")
                if os.path.exists(i_path): chapter_zip.write(i_path,
                                                             arcname=f"{folder_name}/示意图{os.path.splitext(i_path)[1]}")
                if os.path.exists(a_path): chapter_zip.write(a_path, arcname=f"{folder_name}/讲解.mp3")
                if os.path.exists(p_path): chapter_zip.write(p_path, arcname=f"{folder_name}/课件.pptx")

        st.success("✅ 整章资源包生成完毕！")
        st.download_button(
            label="📥 点击下载【整章完整教学资源包.zip】",
            data=chapter_zip_buffer.getvalue(),
            file_name="第十章_浮力_完整资源包.zip",
            mime="application/zip",
            type="primary"
        )

else:
    st.info("👈 请在左侧侧边栏选择模式，然后点击生成。")