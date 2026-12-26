# -*- coding: utf-8 -*-
"""构建本机私人历年上海八上语文原卷加练索引库（user_data/private_raw_sh_8a_chinese.db）。

严格隔离原则（与数学/物理/化学/英语私人池完全一致）：
1. 仅写入本机 user_data/private_raw_sh_8a_chinese.db 及 user_data/private_raw_cn_imgs/，
   严禁入 Git、严禁入公发 packs/*.db、严禁打进对外安装包；
2. 覆盖用户硬盘上的全部 11 套 2025–2026 上海统编新教材八上语文期末真题（10 套配完整精品解析版），
   严格跳过卷头与注意事项（0 废卡），按「大板块 + 独立小节（一）（二）（三）」精准切分整篇阅读与默写/综合/写作，
   跨页自动合并为同一张题卡（绝不割裂文章、绝不产生无头残片）；
3. 接入通用解析器 jingpin_sol_parser.py，每张题卡配齐干净标准答案 + 逐题分步解析！
"""
from __future__ import annotations

import collections
import json
import os
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from chinese_8a_kps import CHINESE_8A_KPS
from jingpin_sol_parser import extract_qnums_from_stem, format_group_solution, parse_solution_pdf

RAW_DIRS = [
    Path(r"D:\BaiduNetdiskDownload\8上历年期末真题"),
]
USER_DATA_DIR = ROOT / "dist_desktop" / "LearnBox" / "user_data"
OUT_DB = USER_DATA_DIR / "private_raw_sh_8a_chinese.db"
OUT_IMG_DIR = USER_DATA_DIR / "private_raw_cn_imgs"
BUILD_VER = datetime.now().strftime("%Y%m%d%H%M%S")

BAN_WORDS = ["昆虫记", "桃花源记", "小石潭记", "岳阳楼记", "醉翁亭记", "出师表", "水浒传"]


def _norm_key(fn: str) -> str:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|答案版?|五四制)\s*[）)]", "", s)
    s = re.sub(r"(原卷版?|解析版?|答案版?|五四制)", "", s)
    return re.sub(r"[\s_\-－—（）()]+", "", s)


def _clean_exam_name(fn: str) -> Tuple[str, str]:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|五四制)\s*[）)]", "", s)
    m_yr = re.search(r"(20\d{2})\s*[-－—]\s*(20\d{2})", s)
    yr = m_yr.group(2) if m_yr else "2025"
    s = re.sub(r"20\d{2}[-－—]20\d{2}学年度?(第一学期|八年级上学期)?", "", s)
    s = re.sub(r"20\d{2}学年(第一学期)?", "", s)
    s = re.sub(r"(初中)?八年级(上学期)?(期末)?(素质评)?(语文)?(试题|试卷).*", "", s)
    s = s.replace("上海市", "上海").strip(" -_：:")
    return yr, (s[:24] or "上海区校期末")


def _detect_heading(line: str, major_part: str) -> Tuple[str, str, str] | None:
    """识别试卷大标题与小节标题。返回 (kind, sec_hint, next_major) 或 None。
    kind:
      - 'STOP': 遇到参考答案/评分标准停止
      - 'MAJOR': 一、二、三、四、五大标题（如 一、古诗文 / 二、现代文阅读 / 三、综合运用 / 四、写作）
      - 'SUB': （一）（二）（三）（四）独立阅读/默写小节
    """
    s = line.strip()
    if len(s) < 2 or len(s) > 72:
        return None
    if any(k in s for k in ("参考答案", "答案及解析", "评分标准")):
        return ("STOP", "", major_part)

    # 独立写作/文言/现代文无编号大标题（如南模中学：文言文阅读（29分）/ 现代文阅读（31分）/ 写作（40分））
    if re.match(r"^(写作|作文|习作)\s*[（(]?\s*\d*\s*分?", s):
        return ("MAJOR", "期末写作", "writing")
    if re.match(r"^文言文阅读\s*[（(]", s):
        return ("MAJOR", "文言文阅读", "classical")
    if re.match(r"^现代文阅读\s*[（(]", s):
        return ("MAJOR", "现代文阅读", "modern")

    # 一、/ 二、/ 三、/ 四、/ 五、（兼容空格如「一 默写6分」「三 现代文阅读24分」）
    if re.match(r"^[一二三四五六][、\.\s]", s):
        if any(k in s for k in ("写作", "作文", "习作")):
            return ("MAJOR", "期末写作", "writing")
        if any(k in s for k in ("综合", "整本书", "名著", "基础与运用", "积累与运用")):
            return ("MAJOR", "名著与综合", "comprehensive")
        if "默写" in s:
            return ("MAJOR", "古诗文默写", "classical")
        if "现代文" in s:
            return ("MAJOR", "现代文阅读", "modern")
        if any(k in s for k in ("古诗文", "文言")):
            return ("MAJOR", "文言文阅读", "classical")
        if "阅读" in s:
            return ("MAJOR", "阅读", "reading")
        # 类似南模中学「二、（16 分）」紧跟在文言文阅读后
        if re.match(r"^[一二三四五六]、\s*[（(]", s):
            return ("SUB", "文言文阅读" if major_part == "classical" else "现代文阅读", major_part)
        return None

    # 小节：（一）（二）（三）（四）
    if re.match(r"^[（(][一二三四五六][)）]", s):
        if "默写" in s:
            return ("SUB", "古诗文默写", major_part)
        if any(k in s for k in ("古诗", "诗歌", "诗词")):
            return ("SUB", "古诗鉴赏", major_part)
        if "文言" in s:
            return ("SUB", "文言文阅读", major_part)
        if any(k in s for k in ("实用类", "说明文", "文学类", "记叙文", "现代文")):
            return ("SUB", "现代文阅读", "modern")
        if major_part == "modern":
            return ("SUB", "现代文阅读", major_part)
        if major_part == "classical":
            return ("SUB", "文言文阅读", major_part)
        if major_part == "comprehensive":
            return ("SUB", "名著与综合", major_part)
        return ("SUB", "阅读", major_part)

    return None


def _classify_card(sec_hint: str, major_part: str, text: str) -> Tuple[str, str]:
    """根据大板块提示 + 完整文本精准判定板块名与 20 考点归属。"""
    t = text or ""

    # 1. 写作（由卷面大标题锁死，不受合并后续页字数影响）
    if sec_hint == "期末写作" or major_part == "writing" or (
        any(w in t for w in ("写一篇600", "不少于600", "600 字左右", "题目作文", "按要求写作"))
        and any(w in t for w in ("写作", "作文", "习作", "600", "记叙文", "文题"))
    ):
        if any(w in t for w in ("困境", "走过", "尝试")):
            return ("期末写作", "4.2")
        if any(w in t for w in ("温度", "真意", "微光", "孝顺", "致意")):
            return ("期末写作", "4.3")
        return ("期末写作", "4.1")

    # 2. 若大板块已明确锁定为「现代文阅读」，直接走现代文细分，绝不被正文里的“古诗/加点词”误抢！
    if major_part == "modern" or sec_hint == "现代文阅读":
        if any(w in t for w in ("说明方法", "列数字", "举例子", "作比较", "打比方")):
            return ("现代文阅读", "2.1")
        if any(w in t for w in ("能否删去", "准确性")):
            return ("现代文阅读", "2.2")
        if any(w in t for w in ("材料一", "材料二", "新闻", "导语", "非连续")):
            return ("现代文阅读", "2.3")
        if any(w in t for w in ("标题", "结尾段", "开头段", "承上启下", "句段作用")):
            return ("现代文阅读", "2.6")
        if any(w in t for w in ("环境描写", "修辞", "赏析")):
            return ("现代文阅读", "2.5")
        return ("现代文阅读", "2.4")

    # 2. 古诗文默写（含“积累与运用”里以默写为主的卷首）
    has_dictation = any(w in t for w in ("默写", "补写出", "填写上句", "填写下句", "_____。（《", "____。（《"))
    has_red_book = any(w in t for w in ("《红岩》", "红岩", "江姐", "许云峰", "成岗", "小萝卜头", "《红星照耀中国》", "红星照耀中国", "斯诺"))
    if has_dictation and not any(w in t for w in ("【甲】", "【材料一】", "①")):
        if has_red_book and sec_hint == "名著与综合":
            return ("名著与综合", "3.1" if "红岩" in t else "3.2")
        return ("古诗文默写", "1.1")

    # 3. 名著与综合
    if sec_hint == "名著与综合" or any(w in t for w in ("整本书阅读", "综合运用", "综合实践", "综合学习", "任务一", "任务二")):
        if any(w in t for w in ("红岩", "江姐", "许云峰", "成岗", "小萝卜头", "华子良")):
            return ("名著与综合", "3.1")
        if any(w in t for w in ("红星照耀中国", "斯诺")):
            return ("名著与综合", "3.2")
        if any(w in t for w in ("病句", "对联", "字音", "错别字", "成语", "标点")):
            return ("名著与综合", "3.4")
        return ("名著与综合", "3.3")

    # 4. 古诗鉴赏（有诗/词鉴赏特征，且不是长篇现代文）
    has_poem_sig = any(w in t for w in ("这首诗", "这首词", "两首诗", "古诗", "颔联", "颈联", "尾联", "首联", "律诗", "绝句", "词牌", "全诗", "本诗"))
    has_classical_prose = any(w in t for w in ("【甲】", "【乙】", "（甲）", "（乙）", "译文", "翻译", "用现代汉语", "加点词", "加点字", "文言文", "曰：", "者，"))
    if (sec_hint == "古诗鉴赏" or has_poem_sig) and not has_classical_prose and "【材料一】" not in t:
        if any(w in t for w in ("黄鹤楼", "使至塞上", "渡荆门", "钱塘湖", "野望")):
            return ("古诗鉴赏", "1.2")
        return ("古诗鉴赏", "1.3")

    # 5. 文言文阅读
    if has_classical_prose or sec_hint == "文言文阅读":
        # 避免把含“加点词能否删去”的现代文说明文误判为文言
        if any(w in t for w in ("说明方法", "说明文", "【材料一】", "自然段", "能否删去")) and "【甲】" not in t and "译文" not in t and "翻译" not in t:
            pass
        else:
            if "【甲】" in t or "（甲）" in t or "【乙】" in t or "对比" in t:
                return ("文言文阅读", "1.6")
            if any(w in t for w in ("富贵不能淫", "生于忧患", "得道多助", "愚公移山", "周亚夫")):
                return ("文言文阅读", "1.5")
            if any(w in t for w in ("三峡", "答谢中书书", "承天寺", "朱元思书")):
                return ("文言文阅读", "1.4")
            return ("文言文阅读", "1.6")

    # 6. 现代文阅读细分
    if any(w in t for w in ("说明方法", "列数字", "举例子", "作比较", "打比方")):
        return ("现代文阅读", "2.1")
    if any(w in t for w in ("能否删去", "准确性")):
        return ("现代文阅读", "2.2")
    if any(w in t for w in ("材料一", "材料二", "新闻", "导语", "非连续")):
        return ("现代文阅读", "2.3")
    if any(w in t for w in ("标题", "结尾段", "开头段", "承上启下", "句段作用")):
        return ("现代文阅读", "2.6")
    if any(w in t for w in ("环境描写", "修辞", "赏析")):
        return ("现代文阅读", "2.5")
    return ("现代文阅读", "2.4")


def _render_crop(page: fitz.Page, y0: float, y1: float, out_path: Path) -> bool:
    pw, ph = page.rect.width, page.rect.height
    y0 = max(22.0, min(ph - 40.0, y0))
    y1 = max(y0 + 36.0, min(ph - 22.0, y1))
    if y1 - y0 < 36.0:
        return False
    clip = fitz.Rect(22.0, y0, pw - 22.0, y1)
    pix = page.get_pixmap(clip=clip, dpi=150, alpha=False)
    if pix.width < 120 or pix.height < 36:
        return False
    pix.save(str(out_path))
    return True


def _extract_cn_qnums(stem: str) -> List[int]:
    """语文专用题号提取：优先信任卷面明示的「完成第 14—17 题」范围，
    否则只取行首「数字.」大题号并过滤掉小题里的 (1)/(2) 或 1、2、3、，绝不串号到第 1 题默写！"""
    # 1. 显式范围：完成第14—17题 / 第18-21题 / 8～10题
    m_rng = re.search(r"完成第?\s*(\d{1,2})\s*[-－—~～至]\s*(\d{1,2})\s*题", stem[:300])
    if m_rng:
        a, b = int(m_rng.group(1)), int(m_rng.group(2))
        if 1 <= a <= b <= 40 and (b - a) <= 12:
            return list(range(a, b + 1))

    # 2. 行首「数字.」大题号（不匹配中文顿号 1、 或括号 (1)）
    raw_nums: List[int] = []
    for m in re.finditer(r"(?m)^\s*(\d{1,2})\s*[\.．]\s*\S", stem):
        n = int(m.group(1))
        if 1 <= n <= 40:
            raw_nums.append(n)
    if not raw_nums:
        return extract_qnums_from_stem(stem)

    # 若序列里包含较大题号（如 18, 19, 20, 21）同时也混入了子步骤 1, 2，踢掉远小于主序列起点的 1/2/3
    max_n = max(raw_nums)
    if max_n >= 8:
        # 找最大连续/接近主簇（在 max_n - 8 .. max_n 范围内）
        main_cluster = [n for n in raw_nums if n >= max(4, max_n - 10)]
        if main_cluster:
            raw_nums = main_cluster

    out: List[int] = []
    seen = set()
    for n in raw_nums:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def _is_pure_header_text(txt: str) -> bool:
    """过滤仅含试卷标题/考试时间/注意事项而无真实题干的头部废块。"""
    t = txt.strip()
    if len(t) < 28:
        return True
    # 仅有「一、现代文阅读（28分）」之类单行总标题、没有小题
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    if len(lines) <= 2 and len(t) < 42 and not re.search(r"[1-9][\.\、\s]", t):
        return True
    if ("满分" in t or "分值" in t) and ("分钟" in t or "时间" in t) and not re.search(r"(?:^|\n)\s*[1-9][\.\、]|默写|阅读|写作", t):
        return True
    return False


def _extract_exam(
    orig_pdf: Path,
    sol_pdf: Path | None,
    exam_tag: str,
    yr: str,
    exam_label: str,
    kp_name_map: Dict[str, str],
) -> List[Dict]:
    sol_data = parse_solution_pdf(sol_pdf if (sol_pdf and sol_pdf.is_file()) else orig_pdf)
    doc = fitz.open(str(orig_pdf))
    results: List[Dict] = []

    started_exam = False
    major_part = "classical"
    cur_sec_hint = "古诗文默写"
    seq = 0
    last_row: Dict | None = None
    stop_exam = False
    pending_major_prefix: List[Tuple[int, float, float, str]] = []  # 挂在下一小节上的大标题

    try:
        for pno, page in enumerate(doc):
            if stop_exam:
                break
            ph = page.rect.height
            blocks = page.get_text("blocks")
            blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

            segments: List[Dict] = []
            cur_seg = None

            for b in blocks:
                x0, y0, x1, y1, txt, *_ = b
                if y0 < 22 or y1 > ph - 22:
                    continue
                t = (txt or "").strip()
                if not t or re.fullmatch(r"第\s*\d+\s*页.*", t):
                    continue
                if any(k in t for k in ("答题纸上规定", "2B铅笔", "草稿纸上答题一律无效", "考生注意", "本考试设试卷和答题纸")):
                    continue

                lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
                det = None
                for ln in lines[:2]:
                    det = _detect_heading(ln, major_part)
                    if det:
                        break

                if det:
                    kind, sec_hint, next_major = det
                    if kind == "STOP":
                        stop_exam = True
                        break
                    started_exam = True
                    major_part = next_major
                    cur_sec_hint = sec_hint
                    # 如果当前块只是一行大标题（如「二、现代文阅读（28分）」），先缓存，待紧随其后的（一）并入
                    if kind == "MAJOR" and len(lines) == 1 and len(t) < 36 and sec_hint not in ("期末写作",):
                        pending_major_prefix = [(pno, y0, y1, t)]
                        cur_seg = None
                        continue

                    y0_use = y0
                    blocks_use = [b]
                    if pending_major_prefix and pending_major_prefix[0][0] == pno:
                        y0_use = min(y0, pending_major_prefix[0][1])
                    pending_major_prefix = []

                    cur_seg = {
                        "sec_hint": cur_sec_hint,
                        "major": major_part,
                        "is_cont": False,
                        "y0": y0_use,
                        "y1": y1,
                        "blocks": blocks_use,
                    }
                    segments.append(cur_seg)
                    continue

                # 还没遇到第一大题标题前的卷头/学校名/考号全部跳过（绝不生成废卡！）
                if not started_exam:
                    continue

                if cur_seg is None:
                    # 如果紧接在一个孤立大标题后面（例如「二、阅读（40分）」后面直接出内容而非（一）），作为新段开始
                    if pending_major_prefix and pending_major_prefix[0][0] == pno:
                        y0_use = min(y0, pending_major_prefix[0][1])
                        pending_major_prefix = []
                        cur_seg = {
                            "sec_hint": cur_sec_hint,
                            "major": major_part,
                            "is_cont": False,
                            "y0": y0_use,
                            "y1": y1,
                            "blocks": [b],
                        }
                    else:
                        cur_seg = {
                            "sec_hint": cur_sec_hint,
                            "major": major_part,
                            "is_cont": True,
                            "y0": y0,
                            "y1": y1,
                            "blocks": [b],
                        }
                    segments.append(cur_seg)
                else:
                    cur_seg["y1"] = max(cur_seg["y1"], y1)
                    cur_seg["blocks"].append(b)

            for seg in segments:
                seg_text = "\n".join((b[4] or "").strip() for b in seg["blocks"]).strip()
                if _is_pure_header_text(seg_text):
                    continue
                if any(bw in seg_text for bw in BAN_WORDS):
                    last_row = None
                    continue

                # 跨页延续段：一律并入上一张卡片（最多允许 6 页，彻底杜绝无头残片卡片！）
                if seg["is_cont"] and last_row is not None:
                    imgs = json.loads(last_row["q_images_json"])
                    if len(imgs) < 6:
                        seq += 1
                        cont_img = f"{last_row['qid']}_C{seq}.png"
                        if _render_crop(page, seg["y0"] - 6.0, seg["y1"] + 8.0, OUT_IMG_DIR / cont_img):
                            imgs.append(f"/api/media/data/private_raw_cn_imgs/{cont_img}?v={BUILD_VER}")
                            last_row["q_images_json"] = json.dumps(imgs, ensure_ascii=False)
                            merged = (last_row["stem_txt"] + "\n" + seg_text)[:3200]
                            last_row["stem_txt"] = merged
                            sec_lbl, kp2 = _classify_card(last_row["_sec_hint"], last_row["_major"], merged)
                            last_row["section"] = f"{sec_lbl}（整篇原卷）"
                            last_row["kp"] = kp2
                            last_row["kp_name"] = kp_name_map.get(kp2, kp2)
                            all_nums = _extract_cn_qnums(merged)
                            a, e = format_group_solution(all_nums, sol_data, is_writing=(sec_lbl == "期末写作"))
                            if a:
                                last_row["answer_txt"] = a
                            if e:
                                last_row["analysis_txt"] = e
                    continue

                sec_lbl, kp = _classify_card(seg["sec_hint"], seg["major"], seg_text)
                qnums = _extract_cn_qnums(seg_text)
                ans_txt, exp_txt = format_group_solution(qnums, sol_data, is_writing=(sec_lbl == "期末写作"))
                first_num = qnums[0] if qnums else (seq + 1)

                seq += 1
                qid = f"RAW_CN_{exam_tag}_P{pno+1}_B{seq}"
                img_name = f"{qid}.png"
                if not _render_crop(page, seg["y0"] - 6.0, seg["y1"] + 8.0, OUT_IMG_DIR / img_name):
                    continue
                row = {
                    "qid": qid,
                    "subject": "语文",
                    "kp": kp,
                    "kp_name": kp_name_map.get(kp, kp),
                    "year": yr,
                    "exam": exam_label,
                    "section": f"{sec_lbl}（整篇原卷）",
                    "num": first_num,
                    "stem_txt": seg_text[:2400],
                    "analysis_txt": exp_txt,
                    "answer_txt": ans_txt,
                    "q_images_json": json.dumps([f"/api/media/data/private_raw_cn_imgs/{img_name}?v={BUILD_VER}"], ensure_ascii=False),
                    "sol_images_json": "[]",
                    "_sec_hint": seg["sec_hint"],
                    "_major": seg["major"],
                }
                results.append(row)
                last_row = row
    finally:
        doc.close()
    return results


def build_private_db() -> None:
    print("=== 构建本机私人 2025–2026 上海八上语文原卷加练库（0 卷头废卡 · 整篇合并 · 完整答案） ===")
    kp_name_map = {k["kp"]: k["name"] for k in CHINESE_8A_KPS}

    orig_map: Dict[str, Path] = {}
    sol_map: Dict[str, Path] = {}
    for d in RAW_DIRS:
        if not d.exists():
            continue
        for p in sorted(d.rglob("*.pdf")):
            if "语文" not in p.name or "2025" not in p.name:
                continue
            key = _norm_key(p.name)
            if "解析版" in p.name or "答案版" in p.name:
                sol_map[key] = p
            else:
                orig_map[key] = p

    print(f"  发现 2025–2026 上海八上语文真题：{len(orig_map)} 套原卷 / {len(sol_map)} 套配对解析版")
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)
    if OUT_IMG_DIR.exists():
        shutil.rmtree(OUT_IMG_DIR)
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)

    all_rows: List[Dict] = []
    for idx, (k, orig_p) in enumerate(sorted(orig_map.items()), 1):
        sol_p = sol_map.get(k)
        yr, exam_lbl = _clean_exam_name(orig_p.name)
        tag = f"L{idx:02d}"
        rows = _extract_exam(orig_p, sol_p, tag, yr, exam_lbl, kp_name_map)
        all_rows.extend(rows)
        has_a = sum(1 for r in rows if r["answer_txt"] or r["analysis_txt"])
        print(f"  [{idx:02d}/{len(orig_map)}] {exam_lbl:<24} -> {len(rows):2d} 篇/块 (有答案解析={has_a:2d}/{len(rows):2d})")

    if OUT_DB.exists():
        OUT_DB.unlink()
    conn = sqlite3.connect(str(OUT_DB))
    conn.executescript(
        """
        CREATE TABLE raw_meta (k TEXT PRIMARY KEY, v TEXT NOT NULL);
        CREATE TABLE raw_questions (
            qid TEXT PRIMARY KEY,
            curriculum_key TEXT NOT NULL DEFAULT 'sh-hujiao-8a',
            subject TEXT NOT NULL DEFAULT '语文',
            kp TEXT NOT NULL,
            kp_name TEXT NOT NULL DEFAULT '',
            year TEXT NOT NULL DEFAULT '',
            exam TEXT NOT NULL DEFAULT '',
            section TEXT NOT NULL DEFAULT '',
            pos TEXT NOT NULL DEFAULT '',
            num INTEGER NOT NULL DEFAULT 0,
            stem_txt TEXT NOT NULL DEFAULT '',
            analysis_txt TEXT NOT NULL DEFAULT '',
            answer_txt TEXT NOT NULL DEFAULT '',
            q_images_json TEXT NOT NULL DEFAULT '[]',
            sol_images_json TEXT NOT NULL DEFAULT '[]',
            raw_images_json TEXT NOT NULL DEFAULT '[]'
        );
        CREATE INDEX idx_raw_cn_kp ON raw_questions(kp);
        """
    )
    for r in all_rows:
        conn.execute(
            """INSERT OR IGNORE INTO raw_questions
            (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num, stem_txt, analysis_txt, answer_txt, q_images_json, sol_images_json, raw_images_json)
            VALUES (?, 'sh-hujiao-8a', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '[]')""",
            (
                r["qid"], r["subject"], r["kp"], r["kp_name"], r["year"], r["exam"],
                r["section"], r["section"], int(r["num"]), r["stem_txt"], r["analysis_txt"],
                r["answer_txt"], r["q_images_json"], r["sol_images_json"],
            ),
        )
    conn.execute("INSERT INTO raw_meta VALUES ('built_at', ?)", (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),))
    conn.execute("INSERT INTO raw_meta VALUES ('exam_count', ?)", (str(len(orig_map)),))
    conn.execute("INSERT INTO raw_meta VALUES ('question_count', ?)", (str(len(all_rows)),))
    conn.commit()
    conn.close()

    tot_ans = sum(1 for r in all_rows if r["answer_txt"] or r["analysis_txt"])
    cnt = collections.Counter(r["kp"] for r in all_rows)
    print(f"\n  [OK] 写入 {OUT_DB}（共 {len(all_rows)} 整篇/板块，含答案解析 {tot_ans}/{len(all_rows)} = {tot_ans*100//max(1,len(all_rows))}%，覆盖 {len(cnt)}/20 考点）")


if __name__ == "__main__":
    build_private_db()
