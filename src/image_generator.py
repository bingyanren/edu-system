import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import matplotlib.patches as patches
from pathlib import Path
import textwrap
import os


def generate_image(kp_id, prompt, kp_name="物理知识点", kp_content=""):
    root = Path(__file__).resolve().parent.parent
    img_dir = root / "outputs" / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    img_path = img_dir / f"{kp_id}_示意图.png"

    # ================= 强制读取项目自带的字体 =================
    font_path = Path(__file__).resolve().parent / "simhei.ttf"  # 寻找 src 目录下的字体文件
    if font_path.exists():
        # 加载字体并注册
        fm.fontManager.addfont(str(font_path))
        font_name = fm.FontProperties(fname=str(font_path)).get_name()
        plt.rcParams['font.family'] = font_name
        plt.rcParams['font.sans-serif'] = [font_name]
    else:
        # 兜底设置
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']

    plt.rcParams['axes.unicode_minus'] = False
    # =========================================================

    fig, ax = plt.subplots(figsize=(8, 6), facecolor='white')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')

    # 1. 浮力概念与测量 / 浮力产生的原因
    if "概念" in kp_name or "测量" in kp_name or "原因" in kp_name:
        ax.text(5, 9, kp_name, ha='center', fontsize=20, weight='bold', color='#333333')
        ax.add_patch(patches.Rectangle((2, 2), 6, 4, color='#E0F7FA', alpha=0.8))
        ax.text(2.2, 5.5, '液体', fontsize=12, color='#006064')
        ax.add_patch(patches.Rectangle((4.5, 3), 1, 1, color='#8D6E63'))
        ax.arrow(5, 4, 0, 2, head_width=0.3, head_length=0.4, fc='#D32F2F', ec='#D32F2F', lw=2)
        ax.text(5.3, 5.5, '浮力 F浮', fontsize=14, color='#D32F2F', weight='bold')
        ax.arrow(5, 3, 0, -1.5, head_width=0.3, head_length=0.4, fc='#1976D2', ec='#1976D2', lw=2)
        ax.text(5.3, 2, '重力 G', fontsize=14, color='#1976D2', weight='bold')
        ax.text(5, 1, 'F浮 = G - F示', ha='center', fontsize=16, color='#D32F2F', weight='bold')

    # 2. 阿基米德原理
    elif "阿基米德" in kp_name:
        ax.text(5, 9, '阿基米德原理', ha='center', fontsize=20, weight='bold', color='#333333')
        ax.text(5, 7.5, 'F浮 = G排 = ρ液 g V排', ha='center', fontsize=24, color='#D32F2F', weight='bold')
        ax.text(5, 5.5, '浸在液体中的物体受到向上的浮力，\n浮力的大小等于它排开的液体所受的重力。', ha='center',
                fontsize=16, color='#555555', linespacing=1.5)
        ax.add_patch(patches.Rectangle((1.5, 1.5), 2.5, 2, fill=False, edgecolor='#1976D2', lw=2))
        ax.text(2.75, 2.5, 'V排', ha='center', fontsize=14, color='#1976D2')
        ax.add_patch(patches.Rectangle((6, 1.5), 2.5, 2, fill=False, edgecolor='#388E3C', lw=2))
        ax.text(7.25, 2.5, 'G排', ha='center', fontsize=14, color='#388E3C')

    # 3. 浮沉条件及应用
    elif "浮沉" in kp_name or "应用" in kp_name:
        ax.text(5, 9, '物体浮沉条件及应用', ha='center', fontsize=20, weight='bold', color='#333333')
        ax.plot([1, 9], [5, 5], color='#1976D2', linewidth=4)
        ax.text(9.2, 5, '液面', fontsize=12, color='#1976D2', weight='bold')
        ax.text(1, 7, '上浮: F浮 > G', fontsize=16, color='#388E3C', weight='bold')
        ax.add_patch(patches.Rectangle((6.5, 6.5), 1, 1, color='#8D6E63'))
        ax.text(1, 5, '悬浮: F浮 = G', fontsize=16, color='#F57C00', weight='bold')
        ax.add_patch(patches.Rectangle((6.5, 4.5), 1, 1, color='#8D6E63'))
        ax.text(1, 3, '下沉: F浮 < G', fontsize=16, color='#D32F2F', weight='bold')
        ax.add_patch(patches.Rectangle((6.5, 2.5), 1, 1, color='#8D6E63'))

    # 4. 电路图模板 (欧姆定律等)
    elif "欧姆" in kp_name or "电路" in kp_name or "电学" in kp_name:
        ax.text(5, 9, kp_name, ha='center', fontsize=20, weight='bold', color='#333333')
        ax.text(5, 8, 'I = U / R', ha='center', fontsize=22, color='#D32F2F', weight='bold')

        ax.plot([2, 8, 8, 2, 2], [2, 2, 6, 6, 2], color='black', linewidth=2)
        ax.plot([1.8, 1.8], [3.5, 4.5], color='black', linewidth=3)
        ax.plot([2.2, 2.2], [3.8, 4.2], color='black', linewidth=3)
        ax.text(1.2, 4, '电源 U', fontsize=12)
        ax.add_patch(patches.Rectangle((4.5, 5.8), 1, 0.4, fill=False, edgecolor='blue', lw=2))
        ax.text(5, 6.5, '电阻 R', fontsize=12, color='blue')
        ax.add_patch(patches.Circle((8, 4), 0.4, fill=False, edgecolor='red', lw=2))
        ax.text(8, 4, 'A', ha='center', va='center', fontsize=14, color='red')
        ax.text(8.8, 4, '电流 I', fontsize=12, color='red')
        ax.arrow(5, 2, 1, 0, head_width=0.2, head_length=0.3, fc='#388E3C', ec='#388E3C')
        ax.text(5.5, 1.5, '电流方向', fontsize=10, color='#388E3C')

        ax.text(5, 0.5, '电压一定时，电流与电阻成反比\n电阻一定时，电流与电压成正比', ha='center', fontsize=12,
                color='#555555')

    # 5. 万能兜底 (知识卡片)
    else:
        ax.add_patch(patches.FancyBboxPatch((1, 1), 8, 8, boxstyle="round,pad=0.2",
                                            edgecolor='#2196F3', facecolor='#F3F8FF', linewidth=3))
        ax.text(5, 8.2, kp_name, ha='center', fontsize=24, weight='bold', color='#1565C0')

        if kp_content and kp_content != "由AI自动扩展生成" and "情境导入" not in kp_content:
            display_text = kp_content[:40] + "..." if len(kp_content) > 40 else kp_content
        else:
            display_text = "核心概念已由 AI 生成，请查阅教案获取完整解析。"
        wrapped_text = textwrap.fill(display_text, width=24)

        ax.text(5, 4.5, f"📖 知识概念导引：\n\n{wrapped_text}",
                ha='center', va='center', fontsize=16, color='#333333',
                linespacing=2.0, bbox=dict(boxstyle="round,pad=0.6", fc="white", ec="#BBDEFB"))

    plt.savefig(img_path, format='png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    return str(img_path)