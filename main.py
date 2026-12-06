import json
from pathlib import Path
from src.text_generator import load_knowledge_points, generate_multi_modal_content
from src.image_generator import generate_image
from src.audio_generator import generate_audio

if __name__ == "__main__":
    print("=== 多模态教学资源智能创作系统 启动 ===")
    kps = load_knowledge_points()
    root = Path(__file__).resolve().parent
    output_dir = root / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)

    resource_index = []

    for kp in kps:
        print(f"\n正在处理知识点：[{kp['id']}] {kp['name']}")

        # 1. 文本生成（返回字典）
        content_dict = generate_multi_modal_content(kp)
        case = content_dict["lesson_plan"]
        exercise = content_dict["exercise"]
        audio_script = content_dict["audio_script"]
        img_prompt = content_dict["image_prompt"]

        # 2. 绘制图像（传入 kp_name 和 img_prompt）
        print("  -> 生成 AI 示意图...")
        img_path = generate_image(kp['id'], img_prompt, kp['name'])

        # 3. 生成语音（传入口语化讲稿）
        print("  -> 合成 AI 语音讲解...")
        audio_path = generate_audio(kp['id'], audio_script)

        # 4. 组装完整的 Markdown 教案
        final_file = output_dir / f"{kp['id']}_完整教案.md"
        with open(final_file, "w", encoding="utf-8") as f:
            f.write(f"# {kp['name']} 多模态智能教案\n\n")
            f.write(f"**所属章节**：{kp.get('lessonType', '新授课')} | **重难点**：{kp.get('keyPoint', '')}\n\n")
            f.write(f"## 一、 教学内容\n{case}\n\n")
            f.write(f"## 二、 随堂练习\n{exercise}\n\n")
            f.write(f"## 三、 多媒体资源\n")
            # 使用相对路径引用，方便在 Markdown 预览里直接看
            rel_img = f"images/{Path(img_path).name}"
            f.write(f"![示意图]({rel_img})\n\n")
            f.write(f"- **语音讲解文件**：[点击播放](audio/{Path(audio_path).name})\n")

        # 5. 记录到资源索引
        resource_index.append({
            "kp_id": kp['id'],
            "kp_name": kp['name'],
            "markdown": str(final_file.name),
            "image": str(Path(img_path).name),
            "audio": str(Path(audio_path).name)
        })
        print(f"✅ {kp['id']} 处理完毕")

    # 保存资源索引，方便后续前端和评估调用
    index_path = output_dir / "resources.json"
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(resource_index, f, ensure_ascii=False, indent=2)

    print("\n=== 所有知识点处理完毕，请查看 outputs 文件夹与 resources.json ===")