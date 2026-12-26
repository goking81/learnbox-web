# -*- coding: utf-8 -*-
"""通用「精品解析（解析版）.pdf」答案与解析精准提取器（支持英语/化学/物理/数学）。

彻底解决两大痛点：
1. 绝不把原题题干重复塞进「查看答案与分步解析」；
2. 同时兼容【单题紧跟【答案】【解析】】与【大题/语篇题组集中给出【答案】1...8.【解析】【1 题详解】...【8 题详解】】两种排版！
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import pymupdf as fitz


def _clean_text(s: str) -> str:
    s = re.sub(r"第\s*\d+\s*页\s*/\s*共\s*\d+\s*页", "", s)
    s = re.sub(r"学科网（北京）股份有限公司", "", s)
    # 清理 PDF 矢量箭头/加号转出的私有区乱码字符（如 \uf02b / \uf0be / \uf0ae）
    s = re.sub(r"[\ue000-\uf8ff]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def _strip_leading_q_header(s: str) -> str:
    """去掉解析末尾混入的下一道大题/小题题干。"""
    # 若后面出现新的一道大题标题（如 二、... / Part 3 / VII. ...），截断于此
    m = re.search(
        r"\n(?:\s*(?:[一二三四五六七八九十]+[、．.]|Part\s*[1-4]|[IVX]{1,4}\s*[\.、]|\d{1,2}\s*[\.．]\s*[^\d\n]{4,}))",
        s,
    )
    if m and m.start() > 15:
        # 避免误截解析内部编号（如 "1. ..." 或 "① ..."）：只有当后面没有紧跟【详解】/【点睛】且像新题干才截
        tail = s[m.start():]
        if not re.match(r"\n\s*(?:【|①|②|③|④|（\d+）|\(\d+\)|\[\d+\])", tail):
            # 若截断点之后还包含【小问 / 【\d+ 题详解】则不能截
            if not re.search(r"【\s*(?:小问|\d+\s*题详解|详解|点睛|分析)", tail[:200]):
                return s[:m.start()].strip()
    return s.strip()


def parse_solution_pdf(sol_pdf: Path | None) -> Dict[str, object]:
    """解析整份解析版 PDF，返回：
    - ans_by_num: {题号int: 纯答案文本}
    - exp_by_num: {题号int: 纯解析文本（不含重复题干！）}
    - writing_sample: 英语写作范文（若有）
    """
    ans_by_num: Dict[int, str] = {}
    exp_by_num: Dict[int, str] = {}
    writing_sample = ""

    if not sol_pdf or not sol_pdf.is_file():
        return {"ans_by_num": ans_by_num, "exp_by_num": exp_by_num, "writing_sample": writing_sample}

    try:
        doc = fitz.open(str(sol_pdf))
        full = "\n".join(pg.get_text("text") for pg in doc)
        doc.close()
    except Exception:
        return {"ans_by_num": ans_by_num, "exp_by_num": exp_by_num, "writing_sample": writing_sample}

    full = _clean_text(full)

    # 先按【答案】定位所有答案+解析块
    ans_positions = [m.start() for m in re.finditer(r"【答案】", full)]
    if not ans_positions:
        # 兜底：部分学校卷（如徐汇中学）末尾附带“答案/参考答案”页
        return _parse_trailing_answer_sheet(full)

    for idx, pos in enumerate(ans_positions):
        prev_start = ans_positions[idx - 1] if idx > 0 else 0
        next_pos = ans_positions[idx + 1] if idx + 1 < len(ans_positions) else len(full)
        before_chunk = full[prev_start:pos]
        block = full[pos:next_pos]

        # 拆出 【答案】... 与 【解析】...
        m_jx = re.search(r"【解析】", block)
        if m_jx:
            raw_ans = block[len("【答案】"):m_jx.start()].strip()
            raw_exp = block[m_jx.end():].strip()
        else:
            # 无【解析】标签（常见于写作范文或简答块）
            raw_ans = block[len("【答案】"):].strip()
            raw_exp = ""

        # 清理 raw_exp 末尾可能黏上的下一题题干（从后往前找最后一个【详解】/【点睛】/故选/故填/。 之后的新题干）
        if raw_exp:
            # 找下一道题干开始位置：若 block 后面还有下一题，before_next 的最后一段通常是下一题题干
            cut = _cut_trailing_next_stem(raw_exp)
            raw_exp = cut.strip()

        # 识别是否为写作范文块
        if any(k in raw_ans.lower() for k in ["例文", "范文", "one possible version", "dear ", "in 2050", "in 2055", "in the future"]) or len(raw_ans) > 260 and ("【详解】" in raw_exp or "审题" in raw_exp or "亮点词汇" in raw_exp):
            writing_sample = f"{raw_ans}\n\n{raw_exp}".strip()[:1800]

        # ---------- 情形 A：题组集中型（【答案】里含多道题号如 1. ... 2. ... 或【解析】含【1 题详解】）----------
        sub_ans = _split_numbered_items(raw_ans)
        sub_exp = _split_ti_xiangjie(raw_exp)

        if len(sub_ans) >= 2 or len(sub_exp) >= 2:
            all_nums = sorted(set(sub_ans.keys()) | set(sub_exp.keys()))
            for qn in all_nums:
                if qn in sub_ans and qn not in ans_by_num:
                    ans_by_num[qn] = sub_ans[qn]
                if qn in sub_exp and qn not in exp_by_num:
                    exp_by_num[qn] = sub_exp[qn]
                elif qn not in exp_by_num and raw_exp:
                    # 整段导语/简析作为兜底
                    exp_by_num[qn] = raw_exp[:800]
            continue

        # ---------- 情形 B：单题/单大题紧跟型 ----------
        qn = _find_preceding_qnum(before_chunk)
        if qn is not None:
            clean_a = _compact_ans(raw_ans)
            clean_e = _clean_single_exp(raw_exp)
            if clean_a and qn not in ans_by_num:
                ans_by_num[qn] = clean_a[:600]
            if clean_e and qn not in exp_by_num:
                exp_by_num[qn] = clean_e[:1400]
        elif sub_ans:
            for qn2, val in sub_ans.items():
                ans_by_num.setdefault(qn2, val)
                if raw_exp:
                    exp_by_num.setdefault(qn2, _clean_single_exp(raw_exp)[:1200])

    return {"ans_by_num": ans_by_num, "exp_by_num": exp_by_num, "writing_sample": writing_sample}


def _cut_trailing_next_stem(exp: str) -> str:
    """在【解析】块末尾切除黏连的下一道题干。"""
    # 若存在【点睛】，通常【点睛】段结束就是本解析终点
    # 查找解析尾部出现的明显新题开头：空行或换行后的 "12. 某..." / "二、..." / "Part 3" / "III."
    lines = exp.splitlines()
    cut_idx = len(lines)
    seen_body = False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        if any(tag in s for tag in ("【详解】", "【小问", "题详解】", "【分析】", "【导语】", "【点睛】")):
            seen_body = True
            continue
        if not seen_body and i < 2:
            continue
        # 明显的下一大题标题
        if re.match(r"^(?:Part\s*[1-4]|[IVX]{1,4}\s*[\.、]|[一二三四五六七八九十]+[、．.])\s*\S", s, re.I):
            cut_idx = i
            break
        # 明显的下一小题题干（例如 "12. 用装置2..." 或 "26. Write..."），但排除解析里列举步骤的短句
        m_q = re.match(r"^(\d{1,2})\s*[\.．]\s*(.+)", s)
        if m_q:
            rest = m_q.group(2)
            # 若此前已经出现过 "故选" / "故填" / "故答案为" / "。" 或【点睛】，极大概率是下一道新题干
            prev_joined = "\n".join(lines[max(0, i - 4):i])
            if (
                any(k in prev_joined for k in ("故选", "故填", "故答案为", "符合题意", "【点睛】", "点评"))
                or any(k in rest for k in ("（", "(", "____", "下列", "某", "如图", "Read", "Choose", "Complete", "Write"))
            ):
                # 排除【12 题详解】前那种情况：若后续几行还有【\d+ 题详解】则不能切
                ahead = "\n".join(lines[i:i + 12])
                if not re.search(r"【\s*\d+\s*题详解\s*】", ahead):
                    cut_idx = i
                    break
    return "\n".join(lines[:cut_idx]).strip()


def _split_numbered_items(raw_ans: str) -> Dict[int, str]:
    """把【答案】里的 "1. C  2. A  3. B" 或多行 "1. 物理变化\\n2. ..." 拆成 {题号: 答案}。"""
    out: Dict[int, str] = {}
    # 兼容同行多个 "21. B  22. F" 或每行一个
    # 先把行内多个 "  22. " 变成换行方便切分
    norm = re.sub(r"(?<=[^\n])\s{2,}(?=\d{1,2}\s*[\.．]\s)", "\n", raw_ans)
    matches = list(re.finditer(r"(?m)^\s*(\d{1,2})\s*[\.．]\s*", norm))
    if len(matches) < 2:
        return out
    for i, m in enumerate(matches):
        qn = int(m.group(1))
        if not (1 <= qn <= 95):
            continue
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(norm)
        val = re.sub(r"\s+", " ", norm[start:end]).strip()
        if val:
            out[qn] = val
    return out


def _split_ti_xiangjie(raw_exp: str) -> Dict[int, str]:
    """把【解析】里的【1 题详解】...【2 题详解】... 拆成 {题号: 详解}。"""
    out: Dict[int, str] = {}
    matches = list(re.finditer(r"【\s*(\d{1,2})\s*题详解\s*】", raw_exp))
    if not matches:
        return out
    for i, m in enumerate(matches):
        qn = int(m.group(1))
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(raw_exp)
        body = raw_exp[start:end].strip()
        if body:
            out[qn] = body[:900]
    return out


def _find_preceding_qnum(before_chunk: str) -> int | None:
    """在【答案】之前的文本段中，找离【答案】最近的一道题号（跳过试卷说明里的 1.2.3.）。"""
    # 只看【答案】前最后 2200 字符
    tail = before_chunk[-2200:]
    # 去掉上一题【解析】部分，只保留上一解析结束后的题干区
    m_last_jx = list(re.finditer(r"【解析】|【点睛】", tail))
    if m_last_jx:
        tail = tail[m_last_jx[-1].end():]
    # 找形如行首 "12. ..." 的题号（排除 "（1）" 或 "①"）
    cands = []
    for m in re.finditer(r"(?m)^\s*(\d{1,2})\s*[\.．]\s*(.+)", tail):
        qn = int(m.group(1))
        line = m.group(2)
        if not (1 <= qn <= 95):
            continue
        # 排除试卷说明
        if any(k in line for k in ("本试卷", "答题纸", "草稿纸", "考试时间", "满分")):
            continue
        cands.append(qn)
    if cands:
        return cands[-1]
    return None


def _compact_ans(s: str) -> str:
    s = re.sub(r"\n\s*", " ", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()


def _clean_single_exp(s: str) -> str:
    s = re.sub(r"^【详解】\s*", "", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def _parse_trailing_answer_sheet(full: str) -> Dict[str, object]:
    """解析非精品解析卷（如徐汇中学自带末尾参考答案页）。"""
    ans_by_num: Dict[int, str] = {}
    exp_by_num: Dict[int, str] = {}
    writing_sample = ""
    # 找末尾参考答案起点（通常是倒数后 35% 出现重复的 II. / III. 或 参考答案）
    m_start = re.search(r"(参考答案|答案及解析|IX\.\s*Writing（示例）)", full)
    tail = full[m_start.start():] if m_start else full[int(len(full) * 0.72):]
    # 提取形如 21. A / 21-25 ABCDE / 44. inventor
    for m in re.finditer(r"(?m)^\s*(\d{1,2})\s*[\.．、)]\s*([^\n]{1,140})", tail):
        qn = int(m.group(1))
        val = m.group(2).strip()
        if 1 <= qn <= 95 and val and not any(k in val for k in ("Choose ", "Complete ", "Rewrite ", "Read ")):
            ans_by_num.setdefault(qn, val)
    m_w = re.search(r"(?:Writing（示例）|参考范文)([\s\S]{40,1500})", tail)
    if m_w:
        writing_sample = m_w.group(1).strip()
    return {"ans_by_num": ans_by_num, "exp_by_num": exp_by_num, "writing_sample": writing_sample}


def extract_qnums_from_stem(stem: str) -> List[int]:
    """从英文/理化题干中提取全部题号（兼容 21. / ____21____ / (21) / 21) 等全部格式）。"""
    found: List[int] = []
    seen = set()
    # 1. 下划线题空 ____21____ 或 ___21___
    for m in re.finditer(r"_{2,}\s*(\d{1,2})\s*_{2,}", stem):
        n = int(m.group(1))
        if 1 <= n <= 95 and n not in seen:
            seen.add(n)
            found.append(n)
    # 2. 括号题空 (21) / （21）
    for m in re.finditer(r"[（(]\s*(\d{1,2})\s*[)）]\s*(?:_{2,}|\s*[A-D]\.)", stem):
        n = int(m.group(1))
        if 1 <= n <= 95 and n not in seen:
            seen.add(n)
            found.append(n)
    # 3. 行首题号 21. / 21． / 21)
    for m in re.finditer(r"(?m)^\s*(\d{1,2})\s*[\.．、)]\s*\S", stem):
        n = int(m.group(1))
        if 1 <= n <= 95 and n not in seen:
            seen.add(n)
            found.append(n)
    return found


def format_group_solution(
    qnums: List[int],
    sol_data: Dict[str, object],
    is_writing: bool = False,
) -> Tuple[str, str]:
    """根据题号列表拼出干净的 (answer_txt, analysis_txt)，绝不重复原题干！"""
    ans_map: Dict[int, str] = sol_data.get("ans_by_num", {})  # type: ignore
    exp_map: Dict[int, str] = sol_data.get("exp_by_num", {})  # type: ignore
    writing: str = str(sol_data.get("writing_sample", "") or "")

    if is_writing and writing:
        return ("参考范文（见下方详析）", writing)

    ans_parts: List[str] = []
    exp_parts: List[str] = []
    seen_exp = set()
    for n in qnums:
        if n in ans_map:
            ans_parts.append(f"{n}. {ans_map[n]}")
        if n in exp_map:
            txt = exp_map[n].strip()
            sig = txt[:80]
            if txt and sig not in seen_exp:
                seen_exp.add(sig)
                exp_parts.append(f"【第 {n} 题解析】\n{txt}")

    ans_txt = "  |  ".join(ans_parts)[:900]
    exp_txt = "\n\n".join(exp_parts)[:2400]
    return ans_txt, exp_txt
