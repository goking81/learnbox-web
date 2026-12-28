# -*- coding: utf-8 -*-
"""图片处理工具：
1. 手机拍照 EXIF 自动旋正与合理缩放（避免 1200 万像素原图拖慢视觉模型与公网传输）
2. 沿用并优化原 qcrop.py 逻辑：按解析版蓝色【答案】标题行切分纯题图与解析图
3. 发给视觉模型前在内存叠画 0~100 纵横坐标标尺与轻淡辅助网格（大幅降低多题竖卷坐标漂移）
4. 按相对坐标裁图 + 像素行投影自动避字防腰斩 + 空白框异常检测
"""
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps


def _image_pixels_l(im: Image.Image) -> List[int]:
    """兼容 Pillow 新旧版本获取灰度像素列表。"""
    if hasattr(im, "get_flattened_data"):
        return list(im.get_flattened_data())
    return list(im.getdata())


def _projection_aspect_hint(im: Image.Image) -> Tuple[int, int, float, float]:
    """用文字行水平/垂直投影方差法 10ms 判别文字是水平排布还是竖排躺倒。

    返回 (orig_w, orig_h, row_var, col_var)。
    文字正常水平排布时 row_var >> col_var；横躺 90°/270° 时 col_var >> row_var。
    """
    gray = im.convert("L")
    w, h = gray.size
    scale = 360.0 / max(1, max(w, h))
    sw, sh = max(40, int(w * scale)), max(40, int(h * scale))
    sm = gray.resize((sw, sh), Image.Resampling.BILINEAR)
    px = _image_pixels_l(sm)
    mean_v = sum(px) / max(1, len(px))
    thr = mean_v * 0.82
    x0, x1 = int(sw * 0.08), int(sw * 0.92)
    y0, y1 = int(sh * 0.08), int(sh * 0.92)
    span_x = max(1, x1 - x0)
    span_y = max(1, y1 - y0)

    row_cnt = []
    for y in range(y0, y1):
        off = y * sw
        c = 0
        for x in range(x0, x1):
            if px[off + x] < thr:
                c += 1
        row_cnt.append(c / span_x)

    col_cnt = []
    for x in range(x0, x1):
        c = 0
        for y in range(y0, y1):
            if px[y * sw + x] < thr:
                c += 1
        col_cnt.append(c / span_y)

    def _var(arr: List[float]) -> float:
        if not arr:
            return 0.0
        m = sum(arr) / len(arr)
        return sum((v - m) ** 2 for v in arr) / len(arr)

    return w, h, _var(row_cnt), _var(col_cnt)


_WIN_OCR_PS1 = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
if ($null -eq $engine) { exit 2 }
foreach ($p in $args) {
    try {
        $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
        $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        $txt = $res.Text
        $stream.Dispose()
        $cjk = ([regex]::Matches($txt, '[\u4e00-\u9fff]')).Count
        $alnum = ([regex]::Matches($txt, '[0-9A-Za-z]')).Count
        Write-Output "$p`t$cjk`t$alnum"
    } catch {
        Write-Output "$p`t0`t0"
    }
}
"""


def _score_images_with_windows_ocr(paths: List[str], timeout_sec: float = 18.0) -> Optional[Dict[str, int]]:
    """调用 Windows 10/11 原生离线 OCR 批量识别候选方向文本量（0 费用、0 额外依赖、无黑框弹窗）。"""
    if sys.platform != "win32" or not paths:
        return None
    ps_exe = shutil.which("powershell.exe") or shutil.which("powershell")
    if not ps_exe:
        return None
    tmp_ps = None
    try:
        fd, tmp_ps = tempfile.mkstemp(prefix="lbx_ocr_", suffix=".ps1")
        with os.fdopen(fd, "w", encoding="utf-8-sig") as f:
            f.write(_WIN_OCR_PS1)
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.run(
            [ps_exe, "-NoProfile", "-WindowStyle", "Hidden", "-ExecutionPolicy", "Bypass", "-File", tmp_ps, *paths],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_sec,
            creationflags=creationflags,
        )
        if proc.returncode != 0:
            return None
        scores: Dict[str, int] = {}
        for line in (proc.stdout or "").splitlines():
            parts = line.strip().split("\t")
            if len(parts) == 3:
                try:
                    cjk = int(parts[1])
                    alnum = int(parts[2])
                    scores[parts[0]] = cjk * 2 + alnum
                except ValueError:
                    pass
        return scores if scores else None
    except Exception:
        return None
    finally:
        if tmp_ps:
            try:
                os.remove(tmp_ps)
            except OSError:
                pass


def detect_exam_orientations_batch(src_paths: List[Path]) -> List[int]:
    """批量全自动检测试卷照片需要顺时针旋转的角度（0 / 90 / 180 / 270）。

    两阶段融合：
    1. 文字行投影方差法（10ms/页）：快速判断横躺还是竖正，大幅缩小候选方向；
    2. Windows 原生离线中文/英文 OCR 批处理评分（~0.3s/页）：精准区分顺时针 90° vs 逆时针 270° 以及倒立 180°；
    3. 非 Windows 或无 OCR 时自动优雅降级为投影方差法横转竖（+90°）。
    """
    if not src_paths:
        return []

    cand_info: List[Dict[str, Any]] = []
    tmp_dir = tempfile.mkdtemp(prefix="lbx_orient_")
    ocr_files: List[str] = []
    file_map: Dict[str, Tuple[int, int]] = {}  # cand_file -> (idx, deg)

    try:
        for idx, sp in enumerate(src_paths):
            try:
                with Image.open(sp) as raw:
                    im = ImageOps.exif_transpose(raw).convert("RGB")
                w, h, rv, cv = _projection_aspect_hint(im)
                is_landscape_text = (w > h * 1.10 and cv > rv * 1.15)
                is_portrait_text = (h > w * 1.05 and rv > cv * 1.15)
                if is_landscape_text:
                    angles = [90, 270]
                    fallback_deg = 90
                elif is_portrait_text:
                    angles = [0, 180]
                    fallback_deg = 0
                else:
                    angles = [0, 90, 180, 270]
                    fallback_deg = 90 if w > h * 1.2 else 0

                # 生成 ~960px 轻量候选 JPEG 供批量 OCR 一次性评分
                scale = min(1.0, 960.0 / max(1, max(w, h)))
                sm = im.resize((max(80, int(w * scale)), max(80, int(h * scale))), Image.Resampling.BILINEAR)
                for deg in angles:
                    rot = _apply_cw_rotation(sm, deg)
                    cpath = os.path.join(tmp_dir, f"p{idx}_{deg}.jpg")
                    rot.save(cpath, "JPEG", quality=80)
                    ocr_files.append(cpath)
                    file_map[cpath] = (idx, deg)

                cand_info.append({
                    "angles": angles,
                    "fallback": fallback_deg,
                    "is_landscape_text": is_landscape_text,
                    "scores": {},
                })
            except Exception:
                cand_info.append({"angles": [0], "fallback": 0, "is_landscape_text": False, "scores": {}})

        ocr_scores = _score_images_with_windows_ocr(ocr_files)
        if ocr_scores:
            for cpath, sc in ocr_scores.items():
                if cpath in file_map:
                    idx, deg = file_map[cpath]
                    cand_info[idx]["scores"][deg] = sc

        result: List[int] = []
        for info in cand_info:
            sc_map: Dict[int, int] = info["scores"]
            if not sc_map:
                result.append(info["fallback"])
                continue
            if info["is_landscape_text"]:
                # 已确认横躺，直接在 90° 与 270° 之间选识别文字数显著更高者
                s90 = sc_map.get(90, 0)
                s270 = sc_map.get(270, 0)
                if s270 > s90 and (s270 - s90 >= 12 or s270 >= s90 * 1.25):
                    result.append(270)
                else:
                    result.append(90)
            else:
                # 原本竖正或近似方形：只有非 0° 得分显著碾压 0° 才执行自动旋正，防止纯几何图/空白页误转
                s0 = sc_map.get(0, 0)
                best_deg, best_sc = max(sc_map.items(), key=lambda kv: kv[1])
                if best_deg != 0 and best_sc >= max(36, int(s0 * 1.55)):
                    result.append(best_deg)
                else:
                    result.append(0)
        return result
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def _apply_cw_rotation(im: Image.Image, rotate_cw: int) -> Image.Image:
    """按顺时针角度（90/180/270）像素级无损旋转图像。"""
    deg = int(rotate_cw or 0) % 360
    if deg == 90:
        return im.transpose(Image.Transpose.ROTATE_270)
    if deg == 180:
        return im.transpose(Image.Transpose.ROTATE_180)
    if deg == 270:
        return im.transpose(Image.Transpose.ROTATE_90)
    return im


def rotate_box_cw(box: Optional[Dict[str, Any]], rotate_cw: int) -> Dict[str, float]:
    """将归一化坐标框 {x,y,w,h} 同步按顺时针角度旋转，保证旋正后框选坐标依然对应原位置。"""
    b = normalize_ai_box(box)
    deg = int(rotate_cw or 0) % 360
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    if deg == 90:
        nx, ny, nw, nh = 1.0 - (y + h), x, h, w
    elif deg == 180:
        nx, ny, nw, nh = 1.0 - (x + w), 1.0 - (y + h), w, h
    elif deg == 270:
        nx, ny, nw, nh = y, 1.0 - (x + w), h, w
    else:
        return b
    nx = max(0.0, min(0.96, nx))
    ny = max(0.0, min(0.96, ny))
    nw = max(0.04, min(1.0 - nx, nw))
    nh = max(0.03, min(1.0 - ny, nh))
    return {"x": round(nx, 4), "y": round(ny, 4), "w": round(nw, 4), "h": round(nh, 4)}


def normalize_uploaded_photo(
    src_path: Path, dst_path: Path, max_side: int = 2000, rotate_cw: int = 0
) -> Tuple[int, int]:
    """EXIF 自动旋正 + 可选顺时针旋正 + RGB + 限制最长边，输出高质量 JPEG。"""
    with Image.open(src_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        if int(rotate_cw or 0) % 360 != 0:
            im = _apply_cw_rotation(im, rotate_cw)
        w, h = im.size
        if max(w, h) > max_side:
            scale = max_side / float(max(w, h))
            im = im.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst_path, "JPEG", quality=88, optimize=True)
        return im.size


def rotate_image_inplace(img_path: Path, angle_cw: int = 90) -> Tuple[int, int]:
    """原地顺时针旋转已保存的试卷 JPEG（支持 90 / -90 / 180 / 270），返回新 (w, h)。"""
    with Image.open(img_path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = _apply_cw_rotation(im, angle_cw)
        im.save(img_path, "JPEG", quality=90, optimize=True)
        return im.size


def _load_ruler_font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def make_ruler_annotated_jpeg(src_path: Path, max_side: int = 1600) -> bytes:
    """在内存临时副本四周加 0~100 坐标标尺 + 轻淡辅助网格，仅发送给视觉模型定位，不改动磁盘原图。

    坐标系定义：标尺 0 对应内侧试卷图像左上角，100 对应内侧试卷图像右下角。
    """
    with Image.open(src_path) as raw:
        im = ImageOps.exif_transpose(raw).convert("RGB")
        w, h = im.size
        if max(w, h) > max_side:
            scale = max_side / float(max(w, h))
            w = max(200, int(w * scale))
            h = max(200, int(h * scale))
            im = im.resize((w, h), Image.Resampling.LANCZOS)

    pad = 52
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (248, 250, 252, 255))
    canvas.paste(im.convert("RGBA"), (pad, pad))

    overlay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # 在试卷内部画极淡辅助线：每 10 格红/蓝细线，每 5 格极浅虚线，不遮挡文字但给出清晰参照
    for pct in range(5, 100, 5):
        yy = pad + int(round(h * pct / 100.0))
        if pct % 10 == 0:
            od.line([(pad, yy), (pad + w, yy)], fill=(220, 38, 38, 52), width=1)
        else:
            for xx in range(pad, pad + w, 14):
                od.line([(xx, yy), (min(pad + w, xx + 6), yy)], fill=(220, 38, 38, 32), width=1)

    for pct in range(10, 100, 10):
        xx = pad + int(round(w * pct / 100.0))
        od.line([(xx, pad), (xx, pad + h)], fill=(37, 99, 235, 38), width=1)

    composed = Image.alpha_composite(canvas, overlay).convert("RGB")
    draw = ImageDraw.Draw(composed)
    font_big = _load_ruler_font(18)
    font_sm = _load_ruler_font(12)

    # 内框边框
    draw.rectangle([pad - 1, pad - 1, pad + w, pad + h], outline=(71, 85, 105), width=1)

    # 左右两侧 Y 刻度（红色：0 ~ 100）
    for pct in range(0, 101, 5):
        yy = pad + int(round(h * pct / 100.0))
        if pct % 10 == 0:
            draw.line([(pad - 10, yy), (pad, yy)], fill=(185, 28, 28), width=2)
            draw.line([(pad + w, yy), (pad + w + 10, yy)], fill=(185, 28, 28), width=2)
            lbl = str(pct)
            draw.text((4, max(2, yy - 10)), lbl, fill=(185, 28, 28), font=font_big)
            draw.text((pad + w + 12, max(2, yy - 10)), lbl, fill=(185, 28, 28), font=font_big)
        else:
            draw.line([(pad - 6, yy), (pad, yy)], fill=(220, 38, 38), width=1)
            draw.line([(pad + w, yy), (pad + w + 6, yy)], fill=(220, 38, 38), width=1)
            draw.text((12, max(2, yy - 6)), str(pct), fill=(220, 38, 38), font=font_sm)

    # 上下两侧 X 刻度（蓝色：0 ~ 100）
    for pct in range(0, 101, 10):
        xx = pad + int(round(w * pct / 100.0))
        draw.line([(xx, pad - 10), (xx, pad)], fill=(29, 78, 216), width=2)
        draw.line([(xx, pad + h), (xx, pad + h + 10)], fill=(29, 78, 216), width=2)
        lbl = str(pct)
        draw.text((max(2, xx - 11), 8), lbl, fill=(29, 78, 216), font=font_big)
        draw.text((max(2, xx - 11), pad + h + 13), lbl, fill=(29, 78, 216), font=font_big)

    # 角标提示轴向
    draw.text((4, 8), "Y\\X", fill=(51, 65, 85), font=font_sm)

    buf = io.BytesIO()
    composed.save(buf, format="JPEG", quality=86, optimize=True)
    return buf.getvalue()


def normalize_ai_box(raw_box: Any = None, raw_box_100: Any = None) -> Dict[str, float]:
    """统一解析多种视觉模型坐标格式（[x1,y1,x2,y2] 0~100/0~1000/0~1 或 {x,y,w,h}）为标准 {x,y,w,h} ∈ [0,1]。"""
    x1 = y1 = x2 = y2 = None

    def _to_floats(seq):
        out = []
        for v in seq:
            try:
                out.append(float(v))
            except Exception:
                return None
        return out if len(out) == 4 else None

    # 1. 优先解析新格式 box_100: [x1, y1, x2, y2] 或 {x1, y1, x2, y2}
    if raw_box_100 is not None:
        vals = None
        if isinstance(raw_box_100, (list, tuple)):
            vals = _to_floats(raw_box_100)
        elif isinstance(raw_box_100, dict):
            if all(k in raw_box_100 for k in ("x1", "y1", "x2", "y2")):
                vals = _to_floats([raw_box_100["x1"], raw_box_100["y1"], raw_box_100["x2"], raw_box_100["y2"]])
            elif all(k in raw_box_100 for k in ("x", "y", "w", "h")):
                vals = _to_floats([raw_box_100["x"], raw_box_100["y"], raw_box_100["x"] + raw_box_100["w"], raw_box_100["y"] + raw_box_100["h"]])
        if vals:
            mx = max(vals)
            scale = 1000.0 if mx > 105.0 else (100.0 if mx > 1.05 else 1.0)
            a, b, c, d = [v / scale for v in vals]
            # 容错：若模型把 [x, y, w, h] 填进了 box_100（导致 c<=a 或 d<=b），自动按宽高解释
            if c <= a:
                c = a + max(0.08, c)
            if d <= b:
                d = b + max(0.05, d)
            x1, y1, x2, y2 = a, b, c, d

    # 2. 回退解析旧格式 box: {x, y, w, h} 或 [x, y, w, h]
    if x1 is None and raw_box is not None:
        if isinstance(raw_box, dict):
            if all(k in raw_box for k in ("x1", "y1", "x2", "y2")):
                vals = _to_floats([raw_box["x1"], raw_box["y1"], raw_box["x2"], raw_box["y2"]])
                if vals:
                    mx = max(vals)
                    scale = 1000.0 if mx > 105.0 else (100.0 if mx > 1.05 else 1.0)
                    x1, y1, x2, y2 = [v / scale for v in vals]
            else:
                vals = _to_floats([raw_box.get("x", 0.02), raw_box.get("y", 0.05), raw_box.get("w", 0.96), raw_box.get("h", 0.22)])
                if vals:
                    mx = max(vals)
                    scale = 1000.0 if mx > 105.0 else (100.0 if mx > 1.05 else 1.0)
                    x1, y1 = vals[0] / scale, vals[1] / scale
                    x2, y2 = x1 + vals[2] / scale, y1 + vals[3] / scale
        elif isinstance(raw_box, (list, tuple)):
            vals = _to_floats(raw_box)
            if vals:
                mx = max(vals)
                scale = 1000.0 if mx > 105.0 else (100.0 if mx > 1.05 else 1.0)
                a, b, c, d = [v / scale for v in vals]
                if c > a and d > b and (c > 0.5 or d > 0.5):
                    x1, y1, x2, y2 = a, b, c, d
                else:
                    x1, y1, x2, y2 = a, b, a + c, b + d

    if x1 is None:
        return {"x": 0.02, "y": 0.05, "w": 0.96, "h": 0.25}

    x1 = max(0.0, min(0.95, x1))
    y1 = max(0.0, min(0.95, y1))
    x2 = max(x1 + 0.05, min(1.0, x2))
    y2 = max(y1 + 0.04, min(1.0, y2))
    return {
        "x": round(x1, 4),
        "y": round(y1, 4),
        "w": round(x2 - x1, 4),
        "h": round(y2 - y1, 4),
    }


def snap_and_check_box(src_path: Path, box: Dict[str, float], auto_snap: bool = True) -> Tuple[Dict[str, float], str]:
    """对 AI 预测框执行像素级避字防腰斩微扩，并检测是否疑似截空（白纸）。

    - 仅在 auto_snap=True 时微扩；用户手动拖框微调后应传 auto_snap=False 严格尊重手动像素。
    """
    norm = normalize_ai_box(box)
    if not src_path.exists():
        return norm, ""

    with Image.open(src_path) as raw:
        gray = raw.convert("L")
        W, H = gray.size
        if W < 20 or H < 20:
            return norm, ""

        x1 = int(norm["x"] * W)
        y1 = int(norm["y"] * H)
        x2 = int((norm["x"] + norm["w"]) * W)
        y2 = int((norm["y"] + norm["h"]) * H)

        if auto_snap:
            # 1. 安全微扩：左右各扩 1%，上下各扩 1.4%，防止紧贴题号/下划线
            x1 = max(0, x1 - int(0.01 * W))
            x2 = min(W, x2 + int(0.01 * W))
            y1 = max(0, y1 - int(0.014 * H))
            y2 = min(H, y2 + int(0.014 * H))

        x1 = max(0, min(W - 8, x1))
        x2 = max(x1 + 8, min(W, x2))
        y1 = max(0, min(H - 8, y1))
        y2 = max(y1 + 8, min(H, y2))

        # 估计纸面背景亮度（取整页采样 80% 分位，自适应偏黄/阴影拍照图）
        sample_hist = gray.histogram()
        total_px = W * H
        acc = 0
        bg_lum = 215
        target_80 = int(total_px * 0.80)
        for lv, cnt in enumerate(sample_hist):
            acc += cnt
            if acc >= target_80:
                bg_lum = lv
                break
        ink_thresh = max(65, min(195, bg_lum - 38))

        bw_strip = gray.crop((x1, 0, x2, H))
        sw = bw_strip.width
        raw_bytes = bw_strip.tobytes()

        def row_ink_ratio(r: int) -> float:
            if r < 0 or r >= H:
                return 0.0
            row = raw_bytes[r * sw : (r + 1) * sw]
            dark = sum(1 for v in row if v < ink_thresh)
            return dark / float(sw)

        if auto_snap:
            # 2. 防腰斩上边线：若 y1 附近压在文字笔画上，向上搜索连续纯白行间距（最多上扩 7.5% 页高）
            top_hit = any(row_ink_ratio(r) >= 0.008 for r in range(y1, min(H, y1 + 4)))
            if top_hit and y1 > 0:
                max_up = max(0, y1 - int(0.075 * H))
                clean_run = 0
                cur = y1
                while cur > max_up:
                    cur -= 1
                    if row_ink_ratio(cur) < 0.004:
                        clean_run += 1
                        if clean_run >= 5:
                            y1 = max(0, cur)
                            break
                    else:
                        clean_run = 0
                else:
                    y1 = max_up

            # 3. 防腰斩下边线：若 y2 附近压在文字/几何图笔画上，向下搜索白行（最多下扩 5.5% 页高）
            bot_hit = any(row_ink_ratio(r) >= 0.008 for r in range(max(0, y2 - 4), min(H, y2)))
            if bot_hit and y2 < H:
                max_dn = min(H, y2 + int(0.055 * H))
                clean_run = 0
                cur = y2
                while cur < max_dn:
                    if row_ink_ratio(cur) < 0.004:
                        clean_run += 1
                        if clean_run >= 5:
                            y2 = min(H, cur)
                            break
                    else:
                        clean_run = 0
                    cur += 1
                else:
                    y2 = max_dn

        # 4. 空白图 / 异常框检测
        crop_im = gray.crop((x1, y1, x2, y2))
        c_bytes = crop_im.tobytes()
        dark_total = sum(1 for v in c_bytes if v < ink_thresh)
        ink_ratio = dark_total / float(max(1, len(c_bytes)))

        snapped = {
            "x": round(x1 / float(W), 4),
            "y": round(y1 / float(H), 4),
            "w": round((x2 - x1) / float(W), 4),
            "h": round((y2 - y1) / float(H), 4),
        }

        warning = ""
        if ink_ratio < 0.0032:
            warning = "裁图区域几乎为空白（疑似定位偏移），请点「✂️ 框选微调」手动框出原题"
        elif snapped["h"] > 0.72:
            warning = "裁图高度超过整页 72%，建议点「✂️ 框选微调」精简为单题区域"
        elif snapped["h"] < 0.035 or snapped["w"] < 0.12:
            warning = "裁图区域过窄，建议点「✂️ 框选微调」确认是否包含完整题干"

        return snapped, warning


def crop_box_normalized(src_path: Path, dst_path: Path, box: dict) -> Tuple[int, int]:
    """按归一化坐标 (x, y, w, h ∈ [0, 1]) 从原卷图中裁出单题图。"""
    norm = normalize_ai_box(box)
    with Image.open(src_path) as im:
        im = im.convert("RGB")
        W, H = im.size
        x = max(0, min(W - 4, int(norm["x"] * W)))
        y = max(0, min(H - 4, int(norm["y"] * H)))
        x2 = max(x + 4, min(W, int((norm["x"] + norm["w"]) * W)))
        y2 = max(y + 4, min(H, int((norm["y"] + norm["h"]) * H)))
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
