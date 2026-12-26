# -*- coding: utf-8 -*-
"""构建本机私人历年上海八上化学原卷加练索引库（user_data/private_raw_sh_8a_chemistry.db）。

严格隔离原则（与数学 1,325 题、物理 409 题私人池完全一致）：
1. 仅写入本机 user_data/private_raw_sh_8a_chemistry.db 及 user_data/private_raw_chem_imgs/，
   严禁入 Git、严禁入公发 packs/*.db、严禁打进对外安装包；
2. 覆盖用户硬盘上的全部 15 套 2025–2026 上海新教材八上化学期末真题（原卷版 + 解析版配对），
   智能兼容「连续题号卷（1..56）」与「四大主题大题卷（一、二、三、四 + (1)(2)(3)）」，
   裁切纯净原题扫描图 + 对应解析文本，自动映射至 18 个官方 8A 化学考点；
3. 自动过滤含超纲词（专题4 水的净化/电解水、专题5 原子结构/周期表/氧化物、专题6 质量守恒/配平计算、九年级酸碱盐）的校本超前题！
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

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from chemistry_8a_kps import CHEMISTRY_8A_KPS
from jingpin_sol_parser import extract_qnums_from_stem, format_group_solution, parse_solution_pdf

RAW_DIRS = [
    Path(r"D:\BaiduNetdiskDownload\8上历年期末真题"),
]
USER_DATA_DIR = ROOT / "dist_desktop" / "LearnBox" / "user_data"
OUT_DB = USER_DATA_DIR / "private_raw_sh_8a_chemistry.db"
OUT_IMG_DIR = USER_DATA_DIR / "private_raw_chem_imgs"

BAN_WORDS = [
    "电解水", "水通电", "硬水和软水", "肥皂水", "自来水厂", "明矾", "自制净水器",
    "质量守恒", "相对原子质量", "相对分子质量", "元素周期表", "原子结构示意图",
    "质子数", "核外电子", "化合价", "离子符号", "金刚石", "石墨", "同素异形体",
    "氧化物", "置换反应", "复分解反应", "金属活动性", "酸碱中和", "pH", "酚酞", "溶解度曲线",
]

# 按关键词精细归类至 18 个官方 8A 化学考点（更具体词权重更高）
KP_RULES: List[Tuple[str, List[str]]] = [
    ("3.8", ["供氧器", "制氧机", "过碳酸钠", "加湿过滤仓", "加湿仓", "空间站", "航天员", "宇航员", "水产育苗"]),
    ("3.7", ["多功能瓶", "多孔隔板", "启普发生器", "分液漏斗", "长颈漏斗", "液封", "随开随停", "控制反应速率", "气密性", "排水法", "向上排空气法", "发生装置", "收集装置", "倒吸"]),
    ("3.6", ["大理石", "石灰石", "稀盐酸", "稀硫酸", "浓盐酸", "碳酸钠", "制取二氧化碳", "制二氧化碳"]),
    ("3.5", ["过氧化氢", "双氧水", "二氧化锰", "氯酸钾", "高锰酸钾", "催化剂", "催化作用", "分离液态空气", "沸点", "制取氧气", "制氧气"]),
    ("3.4", ["澄清石灰水", "变浑浊", "紫色石蕊", "碳酸", "干冰", "高低蜡烛", "阶梯蜡烛", "软塑料瓶", "碳中和", "碳循环", "温室效应", "二氧化碳"]),
    ("3.3", ["火星四射", "四氧化三铁", "蓝紫色火焰", "铁丝", "木炭", "硫", "镁带", "助燃性", "缓慢氧化", "氧化反应", "带火星的木条", "复燃"]),
    ("3.2", ["红磷", "白磷", "五氧化二磷", "白烟", "1/5", "五分之一", "压强传感器", "氧气浓度传感器", "止水夹", "弹簧夹", "铜粉", "注射器", "氧气含量"]),
    ("3.1", ["78%", "21%", "0.94%", "体积分数", "拉瓦锡", "氮气", "稀有气体", "霓虹灯", "保护气", "人造空气"]),
    ("2.6", ["空气质量", "AQI", "PM2.5", "PM10", "二氧化硫", "二氧化氮", "一氧化碳", "臭氧", "空气污染物"]),
    ("2.5", ["蜡烛", "外焰", "内焰", "焰心", "泡腾片", "控制变量", "对照实验", "对比实验", "猜想", "假设", "科学探究"]),
    ("2.4", ["警示标志", "安全标志", "护目镜", "排风", "热烫", "腐蚀品", "易燃", "湿抹布", "招气入鼻", "扇闻"]),
    ("2.3", ["粗盐", "海盐", "精盐", "过滤", "蒸发", "蒸发皿", "滤纸", "滤液", "引流", "玻璃棒", "产率", "晒盐", "一贴", "三靠"]),
    ("2.2", ["电子天平", "去皮", "称量纸", "量筒", "凹液面", "仰视", "俯视", "胶头滴管", "酒精灯", "灯帽", "预热", "瓶塞倒放", "标签"]),
    ("2.1", ["仪器", "锥形瓶", "烧杯", "试管", "集气瓶", "广口瓶", "细口瓶", "滴瓶", "坩埚钳", "陶土网", "铁架台", "药匙", "镊子"]),
    ("1.4", ["纯净物", "混合物", "冰水混合物", "垃圾分类", "可回收", "有害垃圾", "湿垃圾", "干垃圾"]),
    ("1.3", ["元素符号", "化学式", "文字表达式", "化学方程式", "元素组成", "元素名称", "读作"]),
    ("1.2", ["物理性质", "化学性质", "性质决定用途", "挥发性", "稳定性", "导电性", "升华"]),
    ("1.1", ["物理变化", "化学变化", "新物质", "暖宝宝", "热水袋", "发酵", "生锈", "爆炸"]),
]


def _classify_kp(text: str) -> str:
    best_kp = ""
    best_score = 0
    for kp, kws in KP_RULES:
        sc = sum(2 if len(w) >= 3 else 1 for w in kws if w in text)
        if sc > best_score:
            best_score = sc
            best_kp = kp
    return best_kp


def _norm_key(fn: str) -> str:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|答案版?|学生版|教师版|五四制)\s*[）)]", "", s)
    s = re.sub(r"(原卷版?|解析版?|答案版?|学生版|教师版|五四制)", "", s)
    return re.sub(r"[\s_\-－—（）()]+", "", s)


def _clean_exam_name(fn: str) -> Tuple[str, str]:
    s = os.path.splitext(fn)[0]
    s = re.sub(r"^精品解析[：:]", "", s)
    s = re.sub(r"[（(]\s*(原卷版?|解析版?|学生版|教师版|五四制)\s*[）)]", "", s)
    m_yr = re.search(r"(20\d{2})\s*[-－—]\s*(20\d{2})", s)
    yr = m_yr.group(2) if m_yr else "2025"
    s = re.sub(r"20\d{2}[-－—]20\d{2}学年(第一学期|八年级上学期|八年级化学上学期|八年级上)?", "", s)
    s = re.sub(r"20\d{2}学年", "", s)
    s = re.sub(r"八年级(上学期|上)?(1月)?(化学)?(期末|第一学期).*", "", s)
    s = s.replace("上海市", "上海").strip(" -_")
    return yr, (s[:22] or "上海区校期末")


def _extract_questions_from_pdf(
    orig_pdf: Path,
    sol_pdf: Path | None,
    exam_tag: str,
    yr: str,
    exam_label: str,
    kp_name_map: Dict[str, str],
) -> List[Dict]:
    sol_data = parse_solution_pdf(sol_pdf)

    results: List[Dict] = []
    doc = fitz.open(str(orig_pdf))
    cur_section = "情境综合"
    seq_auto = 1
    try:
        for pno, page in enumerate(doc):
            ph = page.rect.height
            pw = page.rect.width
            blocks = page.get_text("blocks")
            blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

            q_starts: List[Tuple[int, float, str]] = []
            for b in blocks:
                if b[6] != 0:
                    continue
                x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], (b[4] or "").strip()
                if y0 < ph * 0.05 or y0 > ph * 0.93:
                    continue
                first_line = txt.splitlines()[0].strip() if txt else ""
                m_sec = re.match(r"^([一二三四五六]、[^\n]{2,26})", first_line)
                if m_sec and x0 < pw * 0.30:
                    cur_section = re.sub(r"[（(].*", "", m_sec.group(1)).strip()[:16]
                # 1. 标准数字题号 1. / 12．
                m = re.match(r"^(\d{1,2})\s*[\.．]\s*([^\d].*)$", first_line)
                if m and x0 < pw * 0.28:
                    qn = int(m.group(1))
                    body_head = m.group(2).strip()
                    if 1 <= qn <= 60 and len(body_head) >= 4:
                        q_starts.append((qn, y0, cur_section))
                        continue
                # 2. 兼容纯主题卷里的 (1) / （1）大题小问
                m2 = re.match(r"^[（(](\d{1,2})[）)]\s*([^\d].*)$", first_line)
                if m2 and x0 < pw * 0.22:
                    qn = int(m2.group(1))
                    body_head = m2.group(2).strip()
                    if 1 <= qn <= 20 and len(body_head) >= 8:
                        q_starts.append((qn, y0, cur_section))

            if not q_starts:
                continue

            # 合并过密起止点（避免同一小题内多行小问切得过碎）
            merged: List[Tuple[int, float, str]] = []
            for item in q_starts:
                if merged and (item[1] - merged[-1][1] < 48):
                    continue
                merged.append(item)

            for idx, (qn, y_top, sec_name) in enumerate(merged):
                y_bot = merged[idx + 1][1] - 4 if idx + 1 < len(merged) else ph * 0.92
                if y_bot - y_top < 42 or y_bot - y_top > ph * 0.80:
                    continue
                clip = fitz.Rect(max(12, pw * 0.04), max(10, y_top - 4), min(pw - 12, pw * 0.96), min(ph - 10, y_bot))
                q_txt = page.get_text("text", clip=clip).strip()
                if len(q_txt) < 20:
                    continue
                # 跳过试卷开头“考生注意/答题纸/2B铅笔”等说明块
                if any(k in q_txt for k in ("答题纸上规定", "2B 铅笔", "2B铅笔", "草稿纸上答题一律无效")):
                    continue
                # 严格剔除专题 4/5/6 及九年级超纲题
                if any(bw in q_txt for bw in BAN_WORDS):
                    continue
                kp = _classify_kp(q_txt)
                if not kp or kp not in kp_name_map:
                    continue

                qid = f"Q_RAW_CHEM_{exam_tag}_P{pno+1}_N{qn}_{seq_auto}"
                seq_auto += 1
                img_name = f"{qid}.jpg"
                img_path = OUT_IMG_DIR / img_name
                pix = page.get_pixmap(clip=clip, dpi=150)
                pix.save(str(img_path), jpg_quality=85)

                # 若切图内同时包含连续多小题（如第 3、4、5 题），全部题号一次配齐纯答案与解析！
                crop_qnums = extract_qnums_from_stem(q_txt)
                if qn not in crop_qnums:
                    crop_qnums = [qn] + crop_qnums
                ans_txt, exp_txt = format_group_solution(crop_qnums, sol_data, is_writing=False)
                if exp_txt and any(bw in exp_txt for bw in BAN_WORDS):
                    exp_txt = ""

                results.append(
                    {
                        "qid": qid,
                        "kp": kp,
                        "kp_name": kp_name_map[kp],
                        "year": yr,
                        "exam": exam_label,
                        "section": sec_name,
                        "pos": sec_name,
                        "num": qn,
                        "stem_txt": q_txt[:600],
                        "analysis_txt": exp_txt[:1800],
                        "answer_txt": ans_txt[:600],
                        "q_images_json": json.dumps([f"/api/media/data/private_raw_chem_imgs/{img_name}"], ensure_ascii=False),
                        "sol_images_json": "[]",
                        "raw_images_json": "[]",
                    }
                )
    finally:
        doc.close()
    return results


def build() -> None:
    kp_name_map = {k["kp"]: k["name"] for k in CHEMISTRY_8A_KPS}

    groups = collections.defaultdict(list)
    for d in RAW_DIRS:
        if not d.exists():
            continue
        for root, _, fns in os.walk(d):
            for fn in sorted(fns):
                if not fn.lower().endswith(".pdf"):
                    continue
                if "化学" not in fn:
                    continue
                groups[_norm_key(fn)].append((fn, Path(root) / fn))

    if OUT_IMG_DIR.exists():
        shutil.rmtree(OUT_IMG_DIR, ignore_errors=True)
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)
    if OUT_DB.exists():
        OUT_DB.unlink()

    all_rows: List[Dict] = []
    seen_qids = set()
    exam_count = 0

    for idx, (k, items) in enumerate(sorted(groups.items()), 1):
        origs = [it for it in items if "原卷" in it[0]]
        sols = [it for it in items if "解析版" in it[0] or ("解析" in it[0] and "原卷" not in it[0])]
        if not origs:
            continue
        orig_fn, orig_fp = origs[0]
        sol_fp = sols[0][1] if sols else None
        yr, label = _clean_exam_name(orig_fn)
        exam_tag = f"E{idx:02d}"
        extracted = _extract_questions_from_pdf(orig_fp, sol_fp, exam_tag, yr, label, kp_name_map)
        if extracted:
            exam_count += 1
        for r in extracted:
            if r["qid"] not in seen_qids:
                seen_qids.add(r["qid"])
                all_rows.append(r)

    conn = sqlite3.connect(str(OUT_DB))
    conn.executescript(
        """
        CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE raw_questions (
            qid TEXT PRIMARY KEY,
            curriculum_key TEXT NOT NULL,
            subject TEXT NOT NULL,
            kp TEXT NOT NULL,
            kp_name TEXT NOT NULL,
            year TEXT,
            exam TEXT,
            section TEXT,
            pos TEXT,
            num INTEGER,
            stem_txt TEXT,
            analysis_txt TEXT,
            answer_txt TEXT,
            q_images_json TEXT,
            sol_images_json TEXT,
            raw_images_json TEXT
        );
        CREATE INDEX idx_raw_q_kp ON raw_questions(kp, year);
        CREATE INDEX idx_raw_q_sec ON raw_questions(section);
        """
    )
    for r in all_rows:
        conn.execute(
            """INSERT INTO raw_questions
               (qid, curriculum_key, subject, kp, kp_name, year, exam, section, pos, num,
                stem_txt, analysis_txt, answer_txt, q_images_json, sol_images_json, raw_images_json)
               VALUES (?, 'sh-hujiao-8a', '化学', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                r["qid"], r["kp"], r["kp_name"], r["year"], r["exam"], r["section"], r["pos"],
                int(r["num"]), r["stem_txt"], r["analysis_txt"], r["answer_txt"],
                r["q_images_json"], r["sol_images_json"], r["raw_images_json"],
            ),
        )

    kp_cov = len({r["kp"] for r in all_rows})
    conn.executemany(
        "INSERT INTO meta (k, v) VALUES (?, ?)",
        [
            ("built_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("subject", "化学"),
            ("exam_count", str(exam_count)),
            ("total", str(len(all_rows))),
            ("kp_count", str(kp_cov)),
        ],
    )
    conn.commit()
    conn.close()

    by_kp = collections.Counter(r["kp"] for r in all_rows)
    print(f"[OK] Built private raw Chemistry DB: {OUT_DB}")
    print(f"     Exams parsed: {exam_count}/{len(groups)} | Total clean 8A raw Qs: {len(all_rows)} | KPs covered: {kp_cov}/18")
    print(f"     Distribution: {dict(sorted(by_kp.items()))}")


if __name__ == "__main__":
    build()
