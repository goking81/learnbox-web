# -*- coding: utf-8 -*-
"""图片处理工具：
1. 手机拍照 EXIF 自动旋正与合理缩放（避免 1200 万像素原图拖慢视觉模型与公网传输）
2. 沿用并优化原 qcrop.py 逻辑：按解析版蓝色【答案】标题行切分纯题图与解析图
3. 按相对坐标 (x, y, w, h in 0..1) 裁出单道错题图
"""
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image, ImageChops, ImageOps


def normalize_uploaded_photo(src_path: Path, dst_path: Path, max_side: int = 2000) -> Tuple[int, int]:
    """EXIF 自动旋正 + RGB + 限制最长边，输出高质量 JPEG。"""
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w, h = im.size
        if max(w, h) > max_side:
            scale = max_side / float(max(w, h))
            im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst_path, "JPEG", quality=88, optimize=True)
        return im.size


def crop_box_normalized(src_path: Path, dst_path: Path, box: dict) -> Tuple[int, int]:
    """按归一化坐标 (x, y, w, h ∈ [0, 1]) 从原卷图中裁出单题图。"""
    with Image.open(src_path) as im:
        im = im.convert("RGB")
        W, H = im.size
        x = max(0, min(W - 4, int(float(box.get("x", 0)) * W)))
        y = max(0, min(H - 4, int(float(box.get("y", 0)) * H)))
        bw = max(0.02, float(box.get("w", 1.0)))
        bh = max(0.02, float(box.get("h", 0.25)))
        x2 = max(x + 4, min(W, int((float(box.get("x", 0)) + bw) * W)))
        y2 = max(y + 4, min(H, int((float(box.get("y", 0)) + bh) * H)))
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        out = im.crop((x, y, x2, y2))
        out.save(dst_path, "JPEG", quality=88, optimize=True)
        return out.size


def answer_top(im: Image.Image) -> Optional[int]:
    """寻找解析版题图中左侧【答案】蓝色小标题 y 坐标。"""
    im = im.convert("RGB")
    w, h = im.size
    r, g, b = im.split()
    d = ImageChops.subtract(b, r)
    m1 = d.point(lambda v: 255 if v > 45 else 0)
    m2 = b.point(lambda v: 255 if v > 110 else 0)
    m3 = g.point(lambda v: 255 if v < 200 else 0)
    mask = ImageChops.multiply(ImageChops.multiply(m1, m2), m3)
    xlim = int(w * 0.35)
    data = mask.crop((0, 0, xlim, h)).tobytes()
    need = max(6, int(xlim * 0.018))
    for y in range(h):
        row = data[y * xlim : (y + 1) * xlim]
        if row.count(255) >= need:
            return y
    return None


def heading_top(im: Image.Image, max_up: int = 36) -> Optional[int]:
    y = answer_top(im)
    if y is None:
        return None
    g = im.convert("L")
    w, _ = g.size
    m = g.point(lambda v: 1 if v < 235 else 0)
    data = m.tobytes()
    top = y
    while top > 0 and (y - top) < max_up:
        if 1 in data[(top - 1) * w : top * w]:
            top -= 1
        else:
            break
    return top


def split_question_and_answer(src_path: Path, q_dst: Path, sol_dst: Path) -> Tuple[bool, bool]:
    """将解析版题图切为纯题目图与解析图（缓存已存在则跳过）。"""
    if q_dst.exists():
        return True, sol_dst.exists()
    if not src_path.exists():
        return False, False
    with Image.open(src_path) as raw:
        im = raw.convert("RGB")
        y = heading_top(im)
        q_dst.parent.mkdir(parents=True, exist_ok=True)
        if y is None:
            im.save(q_dst, "JPEG", quality=86, optimize=True)
            return True, False
        q_im = im.crop((0, 0, im.width, max(2, y - 2)))
        q_im.save(q_dst, "JPEG", quality=86, optimize=True)
        sol_im = im.crop((0, max(0, y - 2), im.width, im.height))
        sol_im.save(sol_dst, "JPEG", quality=86, optimize=True)
        return True, True
