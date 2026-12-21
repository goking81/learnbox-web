# -*- coding: utf-8 -*-
"""生成学径 LearnBox Windows 应用图标（护眼森林绿圆角徽标 + 白色「学」字）。"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "learnbox.ico"


def build_icon():
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 护眼森林绿圆角底板 + 细微暖金描边
    pad = 12
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=54,
        fill=(31, 111, 84, 255),
        outline=(180, 224, 204, 180),
        width=4,
    )
    # 顶部高光柔角
    draw.rounded_rectangle(
        [pad + 10, pad + 10, size - pad - 10, size // 2],
        radius=44,
        fill=(255, 255, 255, 22),
    )

    # 选择 Windows 内置中文字体
    font = None
    for cand in [
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\simsun.ttc",
    ]:
        if Path(cand).exists():
            try:
                font = ImageFont.truetype(cand, 146)
                break
            except Exception:
                pass
    if font is None:
        font = ImageFont.load_default()

    txt = "学"
    bbox = draw.textbbox((0, 0), txt, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (size - tw) / 2 - bbox[0]
    y = (size - th) / 2 - bbox[1] - 4
    draw.text((x, y), txt, font=font, fill=(255, 255, 255, 255))

    # 右下角小金点（象征知识坐标/盲点清零）
    draw.ellipse([size - 62, size - 62, size - 34, size - 34], fill=(245, 198, 92, 255))

    img.save(OUT, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"✅ 图标已生成：{OUT}")


if __name__ == "__main__":
    build_icon()
