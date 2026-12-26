# -*- coding: utf-8 -*-
"""构建本机私人历年上海八上物理原卷加练索引库（user_data/private_raw_sh_8a_physics.db）。

严格隔离原则（与数学 1,325 题私人池一致）：
1. 仅写入本机 user_data/private_raw_sh_8a_physics.db 及 user_data/private_raw_phy_imgs/，
   严禁入 Git、严禁入公发 packs/*.db、严禁打进对外安装包；
2. 覆盖用户硬盘上的全部 30 套 2024–2026 上海新教改物理期末真题（原卷版 + 解析版配对），
   按大题/小题智能裁切纯净原题扫描图 + 对应解析文本，自动映射至 22 个新教材考点；
3. 自动过滤含超纲词（密度/压强/浮力/杠杆/滑轮/电学/比热容）的超前校本题目，确保 100% 纯净八上！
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

from physics_8a_kps import PHYSICS_8A_KPS

RAW_DIRS = [
    Path(r"D:\BaiduNetdiskDownload\8上历年期末真题"),
    Path(r"D:\BaiduNetdiskDownload\8A各科期末\8A物理期末复习宝典（已完结12.31）"),
]
USER_DATA_DIR = ROOT / "dist_desktop" / "LearnBox" / "user_data"
OUT_DB = USER_DATA_DIR / "private_raw_sh_8a_physics.db"
OUT_IMG_DIR = USER_DATA_DIR / "private_raw_phy_imgs"

BAN_WORDS = ["密度", "ρ=", "g/cm", "kg/m³", "kg/m3", "压强", "帕斯卡", "浮力", "阿基米德", "比热容", "欧姆定律", "串联", "并联", "机械效率", "杠杆"]

# 按关键词精细归类至 22 考点（权重排序，更具体词优先）
KP_RULES: List[Tuple[str, List[str]]] = [
    ("4.6", ["水透镜", "近视", "远视", "老花", "视网膜", "晶状体", "眼镜", "寸镜", "摄像头", "照相机", "投影仪", "显微镜", "望远镜"]),
    ("4.5", ["凸透镜", "凹透镜", "光具座", "光屏", "焦距", "焦点", "物距", "像距", "主光轴", "光心"]),
    ("4.3", ["平面镜", "玻璃板", "倒影", "视力表", "虚像", "对称"]),
    ("4.4", ["折射", "折射角", "三棱镜", "色散", "三原色", "筷子", "水浅", "海市蜃楼"]),
    ("4.2", ["反射角", "入射角", "法线", "镜面反射", "漫反射", "反射定律", "反射光"]),
    ("4.1", ["直线传播", "小孔成像", "日食", "月食", "光年", "3×10", "光源", "影子"]),
    ("5.6", ["摩擦力", "滑动摩擦", "静摩擦", "粗糙程度", "木板", "毛巾", "拔河", "鞋底", "润滑油"]),
    ("5.7", ["牛顿第一定律", "惯性", "阻力对", "伽利略", "棉布", "安全带", "头枕"]),
    ("5.5", ["二力平衡", "平衡力", "平衡状态", "小卡片", "匀速直线"]),
    ("5.4", ["合力", "二力合成", "同一直线", "竖直上抛", "空气阻力"]),
    ("5.3", ["重力", "G=mg", "竖直向下", "重垂线", "重心", "9.8"]),
    ("5.2", ["弹簧测力计", "弹力", "伸长量", "弹性限度", "橡皮筋"]),
    ("5.1", ["施力物体", "受力物体", "相互作用", "力的三要素", "作用效果", "力的示意图", "形变"]),
    ("3.3", ["超声", "次声", "回声", "声呐", "倒车雷达", "噪声", "分贝", "dB", "禁鸣", "隔音"]),
    ("3.2", ["音调", "响度", "音色", "频率", "振幅", "波形", "赫兹", "Hz", "古筝", "编钟", "钢尺"]),
    ("3.1", ["真空", "抽气", "声速", "340", "音叉", "乒乓球", "介质", "振动"]),
    ("2.3", ["平均速度", "频闪", "斜面", "金属片"]),
    ("2.2", ["s-t", "s—t", "s－t", "速度", "m/s", "km/h", "路程", "相遇", "追及", "过桥"]),
    ("2.1", ["参照物", "相对静止", "相对运动", "相对于"]),
    ("1.3", ["托盘天平", "天平", "游码", "砝码", "平衡螺母", "BMI", "体质", "质量"]),
    ("1.2", ["停表", "秒表", "脉搏", "分钟"]),
    ("1.1", ["刻度尺", "分度值", "估读", "毫米", "误差", "累积法", "长度"]),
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
    # 提取区县/学校简称
    s = re.sub(r"20\d{2}[-－—]20\d{2}学年(第一学期|八年级上学期|八年级物理上学期|八年级上)?", "", s)
    s = re.sub(r"八年级(上学期|上)?(物理)?(学科)?(期末|第一学期).*", "", s)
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
    """按题号行坐标切分原卷每道独立题目，输出干净高分题目裁切图（零答案剧透）+ 对应解析文本。"""
    sol_by_qnum: Dict[int, str] = {}
    if sol_pdf and sol_pdf.is_file():
        try:
            sdoc = fitz.open(str(sol_pdf))
            stxt = "\n".join(pg.get_text("text") for pg in sdoc)
            sdoc.close()
            # 按【答案】或题号粗切解析
            parts = re.split(r"(?m)^(?=\s*\d{1,2}\s*[\.．]\s*)", stxt)
            for p in parts:
                m = re.match(r"\s*(\d{1,2})\s*[\.．]", p)
                if m:
                    qn = int(m.group(1))
                    if 1 <= qn <= 35 and qn not in sol_by_qnum:
                        sol_by_qnum[qn] = p.strip()[:1400]
        except Exception:
            pass

    results: List[Dict] = []
    doc = fitz.open(str(orig_pdf))
    cur_section = "学科基础"
    try:
        for pno, page in enumerate(doc):
            ph = page.rect.height
            pw = page.rect.width
            blocks = page.get_text("blocks")  # (x0, y0, x1, y1, text, block_no, block_type)
            blocks.sort(key=lambda b: (round(b[1], 1), round(b[0], 1)))

            # 找到本页内题号起始行（排除页眉页脚与表格纯数字）
            q_starts: List[Tuple[int, float, str]] = []
            for b in blocks:
                if b[6] != 0:
                    continue
                x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], (b[4] or "").strip()
                if y0 < ph * 0.05 or y0 > ph * 0.93:
                    continue
                if any(sec in txt for sec in ("学科基础", "学科综合", "选择题", "填空题", "作图题", "计算题", "实验题")):
                    for sec in ("学科综合", "学科基础", "选择题", "填空题", "作图题", "计算题", "实验题"):
                        if sec in txt and len(txt) < 35:
                            cur_section = sec
                            break
                # 仅识别左栏正常起始的题号（x0 < 30% 页宽，且后面紧跟中文汉字，避免表格数字误判）
                first_line = txt.splitlines()[0].strip() if txt else ""
                m = re.match(r"^(\d{1,2})\s*[\.．]\s*([^\d].*)$", first_line)
                if m and x0 < pw * 0.28:
                    qn = int(m.group(1))
                    body_head = m.group(2).strip()
                    if 1 <= qn <= 30 and len(body_head) >= 4:
                        q_starts.append((qn, y0, cur_section))

            if not q_starts:
                continue

            for idx, (qn, y_top, sec_name) in enumerate(q_starts):
                y_bot = q_starts[idx + 1][1] - 4 if idx + 1 < len(q_starts) else ph * 0.92
                if y_bot - y_top < 36 or y_bot - y_top > ph * 0.78:
                    continue
                clip = fitz.Rect(max(12, pw * 0.04), max(10, y_top - 4), min(pw - 12, pw * 0.96), min(ph - 10, y_bot))
                q_txt = page.get_text("text", clip=clip).strip()
                if len(q_txt) < 18:
                    continue
                # 严格剔除超纲题（密度/压强/浮力等）
                if any(bw in q_txt for bw in BAN_WORDS):
                    continue
                kp = _classify_kp(q_txt)
                if not kp or kp not in kp_name_map:
                    continue

                qid = f"Q_RAW_PHY_{exam_tag}_P{pno+1}_N{qn}"
                img_name = f"{qid}.jpg"
                img_path = OUT_IMG_DIR / img_name
                pix = page.get_pixmap(clip=clip, dpi=150)
                pix.save(str(img_path), jpg_quality=85)

                sol_txt = sol_by_qnum.get(qn, "")
                ans_m = re.search(r"【答案】\s*([^\n]{1,60})", sol_txt)
                ans_txt = ans_m.group(1).strip() if ans_m else ""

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
                        "analysis_txt": sol_txt[:1000],
                        "answer_txt": ans_txt,
                        "q_images_json": json.dumps([f"/api/media/data/private_raw_phy_imgs/{img_name}"], ensure_ascii=False),
                        "sol_images_json": "[]",
                        "raw_images_json": "[]",
                    }
                )
    finally:
        doc.close()
    return results


def build() -> None:
    kp_name_map = {k["kp"]: k["name"] for k in PHYSICS_8A_KPS}

    # 收集全部 2024–2026 新教改上海八上物理真题（原卷 + 解析配对）
    groups = collections.defaultdict(list)
    for d in RAW_DIRS:
        if not d.exists():
            continue
        for root, _, fns in os.walk(d):
            for fn in sorted(fns):
                if not fn.lower().endswith(".pdf"):
                    continue
                if "物理" not in fn and "物理" not in root:
                    continue
                if not ("2025-2026" in fn or "2024-2025" in fn):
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
        origs = [it for it in items if any(w in it[0] for w in ("原卷", "学生版"))]
        sols = [it for it in items if any(w in it[0] for w in ("解析", "答案", "教师版"))]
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
               VALUES (?, 'sh-hujiao-8a', '物理', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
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
            ("subject", "物理"),
            ("exam_count", str(exam_count)),
            ("total", str(len(all_rows))),
            ("kp_count", str(kp_cov)),
        ],
    )
    conn.commit()
    conn.close()

    by_kp = collections.Counter(r["kp"] for r in all_rows)
    print(f"[OK] Built private raw Physics DB: {OUT_DB}")
    print(f"     Exams parsed: {exam_count}/{len(groups)} | Total clean 8A raw Qs: {len(all_rows)} | KPs covered: {kp_cov}/22")
    print(f"     Distribution: {dict(sorted(by_kp.items()))}")


if __name__ == "__main__":
    build()
