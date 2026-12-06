import asyncio
from pathlib import Path
import edge_tts

def generate_audio(kp_id, text):
    """
    使用 edge-tts 将文本转为高质量、真 MP3 格式的语音讲解。
    注意：传入的 text 最好是 AI 专门生成的 audio_script（口语讲稿）。
    """
    root = Path(__file__).resolve().parent.parent
    audio_dir = root / "outputs" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    audio_path = audio_dir / f"{kp_id}_讲解.mp3"

    # 清理一下文本，让朗读更自然
    clean_text = text.replace("【", "").replace("】", "").replace("\n", "。").replace("*", "")

    async def _generate():
        # zh-CN-XiaoxiaoNeural 是微软晓晓的声音，非常适合教学
        voice = "zh-CN-XiaoxiaoNeural"
        rate = "+10%"  # 稍微加快一点语速，更符合听课节奏
        communicate = edge_tts.Communicate(clean_text, voice, rate=rate)
        await communicate.save(str(audio_path))

    try:
        print(f"    [AI 语音] 正在合成讲解音频...")
        # 运行异步任务
        asyncio.run(_generate())
        return str(audio_path)
    except Exception as e:
        print(f"    [警告] 语音生成失败: {e}")
        return f"语音生成失败: {e}"