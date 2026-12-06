import os
import json
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
client = OpenAI(
    api_key=os.getenv("ZHIPU_API_KEY"),
    base_url="https://open.bigmodel.cn/api/paas/v4/"
)


def llm_evaluate(kp_name, lesson_plan, exercise):
    print(f"    [AI 教研员] 正在评审【{kp_name}】的教学设计...")

    prompt = f"""
你是一位拥有20年经验的初中物理教研组长。请对以下 AI 生成的教案和练习题进行专业评估。
知识点：{kp_name}

【教案内容】
{lesson_plan}

【随堂练习】
{exercise}

请严格按照以下 JSON 格式输出评估结果（不要输出任何 markdown 标记，只输出 JSON）：
{{
  "score": 85,
  "strengths": "这里写2-3句话，指出该教案在教学逻辑或情境导入上的亮点",
  "weaknesses": "这里写2-3句话，指出该教案在物理严谨性、学情适配或练习梯度上的不足",
  "suggestion": "给出一句具体的修改建议，方便老师优化"
}}
"""
    try:
        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
        ai_text = response.choices[0].message.content.strip()

        # 清理可能存在的 markdown 标记
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]

        return json.loads(ai_text.strip())
    except Exception as e:
        return {"score": 0, "strengths": "评估失败", "weaknesses": str(e), "suggestion": ""}