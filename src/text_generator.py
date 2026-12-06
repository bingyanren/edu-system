import json
import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# 1. 加载根目录下的 .env 文件
root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")

# 2. 从环境变量读取 API Key
api_key = os.getenv("ZHIPU_API_KEY")
if not api_key:
    raise ValueError("未找到 ZHIPU_API_KEY，请检查根目录下的 .env 文件")

# 3. 初始化客户端
client = OpenAI(
    api_key=api_key,
    base_url="https://open.bigmodel.cn/api/paas/v4/"
)


def load_knowledge_points():
    """读取最新的知识点 JSON 数据"""
    json_path = root / "data" / "ch10_浮力.json"
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    points = []
    for section in data["sections"]:
        points.extend(section["points"])
    return points


def generate_multi_modal_content(kp):
    """
    调用大模型生成结构化教学资源。
    返回一个字典，包含教案、练习、讲解稿、图像Prompt等。
    """
    print(f"    [AI 正在思考中...] 正在为【{kp['name']}】生成教案与练习题...")

    prompt = f"""
你是一位资深的初中物理教师。请根据以下知识点信息，设计一份完整的教案和配套练习。
知识点名称：{kp['name']}
知识点内容：{kp['content']}
教学目标：{', '.join(kp.get('objectives', []))}
重难点：{kp.get('keyPoint', '')} / {kp.get('difficultPoint', '')}

请严格输出一个 JSON 格式的内容（不要输出任何 markdown 标记，只要大括号包围的 JSON），格式如下：
{{
  "lesson_plan": "这里写一段包含情境导入、探究实验或生活应用的完整教学案例，字数300字左右，段落之间用\\n\\n换行",
  "exercise": "直接给出两道题的纯文本，题干、选项和解析之间用换行隔开，绝对不要使用任何JSON的大括号或键名",
  "audio_script": "这里写一段用于语音讲解的口语化讲稿，约200字，要像老师在当面讲课",
  "image_prompt": "这里写一段用于生成物理示意图的详细中文描述，包含画面主要元素、需要标注的箭头和文字说明"
}}
"""
    try:
        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
        )

        ai_text = response.choices[0].message.content.strip()

        # 清理可能出现的 markdown 格式符号
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]
        ai_text = ai_text.strip()

        # 解析 JSON
        result = json.loads(ai_text)

        return {
            "lesson_plan": result.get("lesson_plan", "AI 未生成教案"),
            "exercise": result.get("exercise", "AI 未生成练习"),
            "audio_script": result.get("audio_script", "AI 未生成讲解稿"),
            "image_prompt": result.get("image_prompt", f"绘制{kp['name']}的示意图")
        }

    except json.JSONDecodeError:
        print("    [警告] AI 返回的不是标准 JSON，尝试降级处理...")
        return {
            "lesson_plan": ai_text,
            "exercise": "AI 未能生成结构化练习",
            "audio_script": "AI 未能生成结构化讲解稿",
            "image_prompt": f"绘制{kp['name']}的物理示意图"
        }
    except Exception as e:
        print(f"    [错误] AI 生成失败：{e}")
        return {
            "lesson_plan": f"生成失败：{e}",
            "exercise": "",
            "audio_script": "",
            "image_prompt": ""
        }