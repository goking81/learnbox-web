# -*- coding: utf-8 -*-
"""BYOK（客户自备接口）AI 客户端：兼容任意 OpenAI 协议（本地 Qwen 4.0 / vLLM / Ollama / DeepSeek / 通义 / 豆包 / Gemini 兼容端点）。"""
import base64
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx

from image_ops import make_ruler_annotated_jpeg, normalize_ai_box, snap_and_check_box


def _normalize_base_url(base_url: str) -> str:
    u = (base_url or "").strip().rstrip("/")
    if not u:
        return ""
    for suffix in ("/chat/completions", "/completions", "/models"):
        if u.endswith(suffix):
            u = u[: -len(suffix)].rstrip("/")
    return u


def _headers(api_key: str) -> Dict[str, str]:
    h = {"Content-Type": "application/json"}
    key = (api_key or "").strip()
    if key:
        h["Authorization"] = f"Bearer {key}"
    return h


def check_guard(texts: List[str], forbidden_rules: List[str]) -> Tuple[bool, List[str]]:
    """系统级超纲护栏：检查生成文案是否命中禁用的超纲知识点。"""
    merged = "\n".join(str(t or "") for t in texts).lower()
    hits = []
    for rule in forbidden_rules or []:
        r = str(rule or "").strip()
        if not r:
            continue
        if re.fullmatch(r"[a-z]+", r.lower()):
            if re.search(rf"(?<![a-z]){re.escape(r.lower())}(?![a-z])", merged):
                hits.append(r)
        else:
            if r.lower() in merged:
                hits.append(r)
    return (len(hits) == 0), hits


def _repair_json_escapes(s: str) -> str:
    """修复大模型在 JSON 字符串中常见未双写的 LaTeX 反斜杠（如 \\sqrt、\\frac、\\times）。"""
    # 先把被误当成换页符/制表符的 \frac、\times、\beta、\neq、\right 等前导反斜杠补齐双写
    s = re.sub(r'(?<!\\)\\(frac|sqrt|times|div|pm|le|ge|leq|geq|neq|approx|pi|cdot|angle|triangle|perp|parallel|circ|text|left|right|quad)', r'\\\\\1', s)
    # 再修复其余非法单反斜杠转义（合法 JSON 转义仅 " \ / b f n r t u）
    s = re.sub(r'(?<!\\)\\(?!["\\/bfnrtu])', r'\\\\', s)
    return s


def _recover_partial_items(text: str) -> Any:
    """若因输出过长在末尾截断，抢救 items 数组中已经完整闭合的错题对象，避免整页归零。"""
    m = re.search(r'"items"\s*:\s*\[', text)
    if not m:
        return None
    title_m = re.search(r'"exam_title"\s*:\s*"([^"]*)"', text)
    exam_title = title_m.group(1) if title_m else "数学练习"
    idx = m.end()
    n = len(text)
    items = []
    while idx < n:
        while idx < n and text[idx] in " \t\r\n,":
            idx += 1
        if idx >= n or text[idx] != "{":
            break
        depth = 0
        in_str = False
        esc = False
        end = -1
        for k in range(idx, n):
            ch = text[k]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = k
                        break
        if end == -1:
            break
        chunk = text[idx : end + 1]
        for cand in (chunk, _repair_json_escapes(chunk)):
            try:
                obj = json.loads(cand)
                if isinstance(obj, dict):
                    items.append(obj)
                break
            except Exception:
                continue
        idx = end + 1
    if items:
        return {"exam_title": exam_title, "items": items}
    return None


def _translate_http_error(status: int, body: str) -> str:
    """将常见云端/本地 OpenAI 兼容接口错误翻译为家长看得懂的中文原因与处理建议。"""
    low = (body or "").lower()
    if status in (401, 403):
        return f"API 密钥无效、已过期或无权限访问该模型（HTTP {status}），请前往「家长与 API」核对 API Key 与模型名。"
    if status == 402 or any(k in low for k in ("insufficient_quota", "insufficient balance", "arrearage", "exceeded your current quota", "余额不足", "欠费")):
        return f"当前 API 账户余额不足或免费额度已用完（HTTP {status}），请前往模型服务商后台充值后再试。"
    if status == 429 or "rate_limit" in low or "too many requests" in low:
        return "接口触发调用频率限流（HTTP 429），请等待 10–20 秒后点击重试。"
    if status == 404 or "model_not_found" in low or "does not exist" in low:
        return "未找到配置的视觉模型名称（HTTP 404），请在「家长与 API」点击「拉取模型列表」重新选择。"
    if status == 413 or any(k in low for k in ("context_length", "maximum context", "too large", "payload too large", "image size")):
        return "单页照片体积或上下文超过接口上限，建议把试卷拆成上下两半重拍后再传。"
    if status >= 500:
        return f"模型服务商服务端暂时异常（HTTP {status}），请稍等片刻后重试。"
    snippet = (body or "").strip().replace("\n", " ")[:180]
    return f"视觉接口返回异常（HTTP {status}）：{snippet or '请检查 API 地址与模型配置'}"


def _translate_network_error(exc: Exception) -> str:
    if isinstance(exc, httpx.TimeoutException):
        return "单页识别等待超时（超过 180 秒），可能本地或云端模型负载较高，建议稍后单页重试或拆成半页重拍。"
    if isinstance(exc, httpx.ConnectError):
        return "无法连接到您配置的 API 地址，请检查网络、本地模型服务是否已启动，或前往「家长与 API」测试连通性。"
    return str(exc)


def _extract_json(raw: str) -> Tuple[Any, bool]:
    """解析模型 JSON 输出，返回 (解析结果, 是否触发了截断抢救)。"""
    text = (raw or "").strip()
    if not text:
        raise ValueError("模型返回正文为空（可能因思考过程耗尽单次输出上限）")
    # 剥离思考标签（完整或未闭合的 <think>...</think>）
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    if "<think>" in text.lower() and "{" not in text.split("<think>")[0]:
        after_think = re.sub(r"^[\s\S]*?<think>", "", text, flags=re.IGNORECASE)
        if '"items"' in after_think:
            text = after_think
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if m:
        text = m.group(1).strip()
    else:
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE).strip()

    # 1. 尝试直接解析最外层 JSON 对象或数组（含反斜杠自动修复）
    for start_ch, end_ch in (("{", "}"), ("[", "]")):
        i = text.find(start_ch)
        j = text.rfind(end_ch)
        if i != -1 and j > i:
            sub = text[i : j + 1]
            for cand in (sub, _repair_json_escapes(sub)):
                try:
                    return json.loads(cand), False
                except Exception:
                    pass

    # 2. 尝试抢救被 max_tokens 截断的半成品 items 列表
    recovered = _recover_partial_items(text)
    if recovered is not None:
        return recovered, True

    for cand in (text, _repair_json_escapes(text)):
        try:
            return json.loads(cand), False
        except Exception:
            pass
    snippet = text[:120].replace("\n", " ")
    raise ValueError(f"模型未按约定 JSON 格式返回（开头片段：{snippet or '空'}），建议单页重试或更换视觉模型。")


async def fetch_models(base_url: str, api_key: str) -> Dict[str, Any]:
    url = _normalize_base_url(base_url)
    if not url:
        return {"ok": False, "models": [], "message": "请先填写 API Base URL"}
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{url}/models", headers=_headers(api_key))
        if resp.status_code >= 400:
            return {"ok": False, "models": [], "message": f"HTTP {resp.status_code}: {resp.text[:200]}"}
        data = resp.json()
        raw_list = data.get("data") if isinstance(data, dict) else data
        models = [str(m.get("id")) for m in (raw_list or []) if isinstance(m, dict) and m.get("id")]
        return {"ok": True, "base_url": url, "models": models, "message": f"成功拉取 {len(models)} 个可用模型"}
    except Exception as exc:
        return {"ok": False, "models": [], "message": f"拉取失败：{exc}"}


async def test_connection(base_url: str, api_key: str, model: str) -> Dict[str, Any]:
    url = _normalize_base_url(base_url)
    if not url:
        return {"ok": False, "latency_ms": 0, "message": "请先填写 API Base URL（例如 http://127.0.0.1:8000/v1）"}
    if not model.strip():
        return {"ok": False, "latency_ms": 0, "message": "请填写要测试的模型名称（可先点「拉取模型列表」选择）"}

    t0 = time.perf_counter()
    endpoint = f"{url}/chat/completions"
    payload = {
        "model": model.strip(),
        "messages": [{"role": "user", "content": "请只回复 OK"}],
        "max_tokens": 64,
        "temperature": 0,
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(endpoint, headers=_headers(api_key), json=payload)
        ms = int((time.perf_counter() - t0) * 1000)
        if resp.status_code >= 400:
            detail = resp.text[:260]
            return {"ok": False, "latency_ms": ms, "message": f"HTTP {resp.status_code}: {detail}"}
        data = resp.json()
        reply = ""
        choices = data.get("choices") or []
        if choices:
            msg = choices[0].get("message") or {}
            reply = str(msg.get("content") or msg.get("reasoning_content") or "").strip()[:60]
        return {
            "ok": True,
            "latency_ms": ms,
            "message": f"连接成功（{ms}ms），模型回复：{reply or 'OK'}",
        }
    except Exception as exc:
        ms = int((time.perf_counter() - t0) * 1000)
        return {"ok": False, "latency_ms": ms, "message": f"连接失败：{exc}"}


def _build_exam_prompt(
    kp_catalog: List[Dict[str, str]],
    forbidden_rules: List[str],
    grade_label: str,
    subject: str = "数学",
    single_question: bool = False,
) -> str:
    kp_lines = "\n".join(f"- {k['kp']} {k['name']}" for k in kp_catalog[:45])
    ban_str = "、".join(forbidden_rules) if forbidden_rules else "无"
    is_phy = subject == "物理"
    is_chem = subject == "化学"
    is_eng = subject == "英语"
    is_cn = subject == "语文"
    default_title = "物理练习" if is_phy else ("化学练习" if is_chem else ("英语练习" if is_eng else ("语文练习" if is_cn else "数学练习")))
    if is_phy:
        fig_desc = "光路图/透镜图/受力示意图/实验装置图/刻度尺或天平读数图/s-t 图像"
        fmt_rule = "5. 物理公式与单位请写规范且简洁无反斜杠：速度写 v = s / t、1 m/s = 3.6 km/h，重力写 G = mg，单位清晰带空格（如 9.8 N/kg、3×10^8 m/s、26.6 g、4.66 cm）。请勿在 JSON 中使用裸反斜杠 \\。"
        sample_item = """    {{
      "qno": "第 12 题（实验探究）",
      "kp": "4.5",
      "stem_txt": "某小组探究凸透镜成像规律，已知凸透镜焦距 f = 10 cm，将蜡烛放在 25 cm 刻度处、凸透镜固定在 50 cm 刻度处，光屏上成倒立、______的实像。",
      "has_figure": true,
      "kaofa": "凸透镜光具座刻度换算物距与成像规律判断",
      "kaofa_kw": ["凸透镜", "物距", "实像"],
      "student_ans": "放大",
      "steps": ["第1步：计算物距 u = 50 cm − 25 cm = 25 cm", "第2步：因 f = 10 cm，2f = 20 cm，满足 u > 2f", "第3步：由凸透镜成像规律得倒立、缩小的实像，故正确答案为 缩小"],
      "correct_ans": "缩小",
      "wrong_txt": "把刻度值直接当成物距或记混 u>2f 成像性质",
      "why_txt": "未先算 u = 50 − 25 = 25 cm > 2f=20 cm，应成倒立缩小实像",
      "fix_txt": "（1）先算 |透镜刻度−蜡烛刻度| 得物距 u；（2）对照 2f 判定大小",
      "teach": true,
      "confidence": 0.92,
      "box_100": [4, 22, 96, 38]
    }}"""
    elif is_chem:
        fig_desc = "化学实验装置图/气体发生与收集装置图/多功能瓶图/压强传感器曲线图/量筒或过滤蒸发示意图"
        fmt_rule = "5. 化学式与反应表达请使用规范且无反斜杠写法：化学式下标用 Unicode 下标（如 O₂、CO₂、H₂O₂、MnO₂、CaCO₃、Fe₃O₄、P₂O₅、KClO₃），文字表达式用 —点燃→、—MnO₂→、—加热→ 表示反应条件；严禁超纲要求配平计算或质量守恒推导，请勿在 JSON 中使用裸反斜杠 \\。"
        sample_item = """    {{
      "qno": "二（3）题（实验探究）",
      "kp": "3.2",
      "stem_txt": "用红磷燃烧测定空气中氧气体积分数，冷却后打开止水夹，发现进入集气瓶的水明显小于原空气体积的 1/5，可能的原因是______（写一条即可）。",
      "has_figure": true,
      "kaofa": "红磷测定空气中氧气含量的系统误差分析（结果偏小）",
      "kaofa_kw": ["红磷", "氧气含量", "偏小", "气密性"],
      "student_ans": "止水夹未夹紧",
      "steps": ["第1步：明确题干问的是进入水量 < 1/5（结果偏小）", "第2步：说明瓶内气压降幅不够大：红磷不足、漏气或未冷却至室温", "第3步：排除止水夹未夹紧（那是气体逸出导致结果偏大），故正确答案为 红磷量不足（或装置漏气 / 未冷却至室温）"],
      "correct_ans": "红磷量不足（或装置漏气 / 未冷却至室温就打开止水夹）",
      "wrong_txt": "把导致结果偏大的原因（止水夹未夹紧）当成了偏小的原因",
      "why_txt": "止水夹未夹紧会导致瓶内气体受热逸出，冷却后倒吸水量偏多（> 1/5）",
      "fix_txt": "（1）记住偏小看“氧气没耗完/漏进空气/温度未降”；（2）偏大看“气体提前跑出去了”",
      "teach": true,
      "confidence": 0.92,
      "box_100": [4, 22, 96, 38]
    }}"""
    elif is_eng:
        fig_desc = "阅读短文配图/海报表格/信息匹配卡片/情景对话图"
        fmt_rule = "5. 英文拼写与标点请保持原卷准确无粘词，挖空用 ______ 表示；若是语篇题请在 stem_txt 保留该空所在完整上下句，若是句型转换/翻译请保留括号要求词，请勿在 JSON 中使用裸反斜杠 \\。"
        sample_item = """    {{
      "qno": "第 36 题（句型转换）",
      "kp": "7.1",
      "stem_txt": "Tom goes to the science club every Friday afternoon. (改为否定句)\\nTom ______ ______ to the science club every Friday afternoon.",
      "has_figure": false,
      "kaofa": "一般现在时第三人称单数改否定句（助动词 doesn't + 动词原形）",
      "kaofa_kw": ["句型转换", "否定句", "三单", "doesn't"],
      "student_ans": "doesn't goes",
      "steps": ["第1步：判断主语 Tom 为第三人称单数，谓语 goes 为一般现在时实义动词", "第2步：改否定句在动词前加助动词 doesn't", "第3步：将 goes 还原为原形 go，故正确答案为 doesn't go"],
      "correct_ans": "doesn't go",
      "wrong_txt": "加了助动词 doesn't 后忘记把 goes 还原为动词原形 go",
      "why_txt": "does/doesn't 已经承担了第三人称单数变化，后面的实义动词必须恢复原形",
      "fix_txt": "（1）先查主语三单和时态选 doesn't；（2）默念口诀：does 照妖镜一出现，动词尾巴 -s/-es 立刻现原形",
      "teach": true,
      "confidence": 0.94,
      "box_100": [4, 22, 96, 34]
    }}"""
    elif is_cn:
        fig_desc = "古诗文原文块/现代文阅读选段/非连续性文本图表/名著插图/宣传海报"
        fmt_rule = "5. 语文古诗文默写错别字必须精准标出（如“燕脂”非“胭脂”、“销”非“消”）；现代文主观题 steps 必须按上海阅卷采分点分点拆解（手法+文本内容+人物情感/主旨），严禁超纲套用八下/九年级篇目或高中术语，请勿在 JSON 中使用裸反斜杠 \\。"
        sample_item = """    {{
      "qno": "第 3 题（古诗文默写）",
      "kp": "1.1",
      "stem_txt": "默写：角声满天秋色里，________________。（李贺《雁门太守行》）",
      "has_figure": false,
      "kaofa": "八上必背古诗词默写与高频易错字（燕脂）",
      "kaofa_kw": ["默写", "雁门太守行", "燕脂", "易错字"],
      "student_ans": "塞上胭脂凝夜紫",
      "steps": ["第1步：定位李贺《雁门太守行》颔联下句", "第2步：核对易错字“燕脂”（非胭脂）、“凝”（两点水）", "第3步：通读确认字形完全无误，故正确答案为 塞上燕脂凝夜紫"],
      "correct_ans": "塞上燕脂凝夜紫",
      "wrong_txt": "把通假写法“燕脂”误写成现代常用词“胭脂”",
      "why_txt": "李贺原诗与上海统编八上教材均作“燕脂”（无月字旁），按上海阅卷错一字该空不得分",
      "fix_txt": "（1）记住边塞战地用“燕脂”；（2）联记同诗“提携玉龙为君死”防错字",
      "teach": true,
      "confidence": 0.95,
      "box_100": [4, 18, 96, 28]
    }}"""
    else:
        fig_desc = "几何图形/示意图"
        fmt_rule = "5. 数学公式请使用简洁无反斜杠写法（前端会自动渲染成印刷级竖分式与完整顶线根号）：分数写 (分子)/(分母) 或 1/2，根号写 √(表达式) 或 √27、3√3，幂次写 x² 或 10^8，乘除用 ×、÷，不等号用 ≤、≥、≠、±。请勿在 JSON 中使用裸反斜杠 \\。"
        sample_item = """    {{
      "qno": "第 15 题（填空）",
      "kp": "21.6",
      "stem_txt": "已知实数 m、n 分别满足 m² - 3m - 2 = 0，n² - 3n - 2 = 0，且 m ≠ n，则 1/m + 1/n = ______。",
      "has_figure": false,
      "kaofa": "一句话概括本题具体考法",
      "kaofa_kw": ["关键词1", "关键词2"],
      "student_ans": "学生卷面作答，空着写 未作答",
      "steps": ["第1步：逐步严谨推演与计算…", "第2步：检验正负双解/增根/判别式 Δ≥0…", "第3步：综上，正确答案为 -3/2"],
      "correct_ans": "必须严格抄录 steps 最终验算结论，如 -3/2",
      "wrong_txt": "具体错在哪一步、漏了什么",
      "why_txt": "背后真正的错因（概念/审题/漏条件/计算）",
      "fix_txt": "可执行的改进动作（1）…（2）…",
      "teach": true,
      "confidence": 0.92,
      "box_100": [4, 22, 96, 36]
    }}"""
    if single_question:
        return f"""你是经验丰富的{grade_label}教研老师。这张图片是家长/学生已经手动框选裁剪好的 **1 道独立错题**（包含印刷题干、配图及学生作答痕迹）。请专心精读这道题并输出 1 条精准错题解析。

【严格约束】
1. 解法与步骤必须严格限定在{grade_label}已学范围内，严禁使用以下超纲工具：{ban_str}。
2. 考点 kp 必须尽量从下方考点列表中选择精确编号：
{kp_lines}
3. **单题模式说明**：整张图片就是本题，无需做多题定位，items 数组请只返回 **1 个对象**，`box_100` 固定填 `[0, 0, 100, 100]`。题号 `qno` 能看清就如实填写（如「第 18 题（解答）」），看不清则填「单题精拍」。
4. **纯净印刷题干 stem_txt（必填！）与 has_figure**：
   - stem_txt 必须完整、准确抄录本题的**印刷题干原文**（去掉学生手写答案、草稿和红笔批改；有图题保留“如图…”即可）。
   - **选择题必抄选项**：若本题为选择题，必须在 stem_txt 末尾换行完整抄录原卷 A/B/C/D 四个选项（如 `A. ...  B. ...  C. ...  D. ...`），切勿省略选项！同时仔细辨认几何/代数中的撇号与角标（如 `A'`、`BC'`、`A'B`、`C'` 切勿看混；若原卷印刷有错被老师划掉更正了字母，请以更正后的正确字母为准）。
   - has_figure：若本题包含必须看图才能做题的{fig_desc}填 true；纯文字概念/计算题填 false。
{fmt_rule}
6. **先推演后填答案 + 选择题强制选项核验（极重要！）**：
   - 必须按 JSON 顺序先在 `steps` 中写出严谨推导与检验（验正负双解、分式增根、判别式 Δ≥0、取值范围如 0°<θ<60° 等），再严格抄录 `steps` 最终验算无误的结论填入 `correct_ans`（`correct_ans` 为必填非空字段，严禁留空！）。
   - **选择题铁律**：若本题为选择题，`correct_ans` **必须明确带正确选项字母及对应选项值**（如 `D（(52/3)° 或 (116/3)°）` 或 `D`）。填入前必须反向比对：你的算式结果是否与 A/B/C/D 某一项完全吻合？若与四个选项都不匹配，说明读图字母（如 BC' 与 A'B）或分类讨论有误，必须立刻推翻重算直到命中正确选项，严禁编造不在选项中的数值！
7. 文字精炼直击要害：wrong_txt / why_txt / fix_txt 各用 1~2 句说透，steps 控制在 3~5 步以内。

请直接输出一个严格合法的 JSON 对象（不要输出多余解释），格式如下：
{{
  "exam_title": "{default_title}",
  "items": [
{sample_item}
  ]
}}"""

    return f"""你是经验丰富的{grade_label}教研老师。请仔细查看这张学生试卷/练习照片，找出所有做错或空着的题目（注意红笔打叉、圈改、订正痕迹或空白未写题）。

【严格约束】
1. 解法与步骤必须严格限定在{grade_label}已学范围内，严禁使用以下超纲工具：{ban_str}。
2. 考点 kp 必须尽量从下方考点列表中选择精确编号：
{kp_lines}
3. **精准读尺定位 box_100 = [x1, y1, x2, y2]**（极重要！）：
   - 图片四周已画好 0~100 标尺刻度（左右红色为 Y 刻度 0~100，上下蓝色为 X 刻度 0~100，图内每 10 格有极淡辅助线）。
   - 请直接对照四周刻度读出每道错题的左上角 (x1, y1) 与右下角 (x2, y2) 四个 0~100 整数。
   - **必须从本题“印刷题号（如 15. / 19.）顶端的上方留白”框到“本题对应配图及手写区底端”**！
   - **严禁只框红叉或手写过程而漏掉上方印刷题干，也绝不要把下面下一题的题号和题干框进来，更不要框到页底空白处！**
   - 若同一道大题含 (1)(2) 小问且共用同一大题干与配图，请合并成一道错题（或在每小问的 box_100 里框住完整大题干与配图）。
4. **纯净印刷题干 stem_txt（必填！）与 has_figure**：
   - stem_txt 必须完整抄录本题的**印刷题干原文**（去掉学生手写答案、草稿和红笔批改，以便生成零红叉 A4 空白重做卷；有图题保留“如图…”即可）。
   - **选择题必抄选项**：若本题为选择题，必须在 stem_txt 末尾换行完整抄录原卷 A/B/C/D 四个选项，切勿省略；同时仔细辨认几何撇号与角标（如 `A'`、`BC'`、`A'B` 切勿看混）。
   - has_figure：若本题包含必须看图才能做题的{fig_desc}填 true；纯文字概念/计算题填 false。
{fmt_rule}
6. **先推演后填答案 + 选择题强制选项核验（极重要！）**：
   - 必须按 JSON 顺序先在 `steps` 中写出严谨推导与检验（验正负双解、分式增根、判别式 Δ≥0、取值范围等），再严格抄录 `steps` 最终验算无误的结论填入 `correct_ans`（`correct_ans` 为必填非空字段，严禁留空！）。
   - **选择题铁律**：选择题的 `correct_ans` **必须带正确选项字母及选项值**（如 `D（...）`）；若算出的结果与 A/B/C/D 都不匹配，必须立刻重新读图验算，严禁输出不在选项中的数值！
7. 文字务必精炼：每题 wrong_txt / why_txt / fix_txt 各用 1~2 句说透，steps 控制在 3~5 步以内，避免冗长。
8. 若某题批改痕迹模糊不确定是否做错，confidence 填 0.6~0.78。

请直接输出一个严格合法的 JSON 对象（不要输出多余解释或长篇草稿），格式如下：
{{
  "exam_title": "从卷头识别出的试卷名，认不出则填 {default_title}",
  "items": [
{sample_item}
  ]
}}"""


_STEP_ANS_RE = re.compile(
    r"(?:修正[：:]\s*)?(?:综上[，,]?\s*|故|因此|所以)?(?:正确|标准|最终)?答案(?:应)?(?:为|是|[：:])\s*([^\n。；;]+)"
)
_STEP_CHOICE_RE = re.compile(r"(?:故选|因此选|所以选|应选)\s*([A-Da-d])(?:\b|[^A-Za-z])")


def _norm_ans_cmp(s: str) -> str:
    s = (s or "").strip()
    s = re.sub(r"[\s。，,;；\.]+$", "", s)
    return s.replace(" ", "").replace("（", "(").replace("）", ")").replace("−", "-").lower()


def _reconcile_answer_with_steps(item: Dict[str, Any]) -> None:
    """自动核对 correct_ans 与 steps 最终推导结论的一致性，防止模型“先猜错答案、后算对步骤”造成上下矛盾。"""
    steps = [str(s or "").strip() for s in (item.get("steps") or []) if str(s or "").strip()]
    if not steps:
        return
    cur_ans = str(item.get("correct_ans") or "").strip()
    tail = "\n".join(steps[-2:])
    concl = ""
    matches = list(_STEP_ANS_RE.finditer(tail))
    if matches:
        # 取最后一次明确结论（如包含“修正：正确答案为 ...”时优先采用最终修正句）
        concl = matches[-1].group(1).strip().strip("。；;，, ")
    else:
        m2 = _STEP_CHOICE_RE.search(tail)
        if m2:
            concl = m2.group(1).upper()

    if not concl and not cur_ans:
        # 当模型漏填 correct_ans 时，尝试从最后一步末尾的“得/为/=”兜底提取答案，避免界面显示“待补充”
        last_line = steps[-1]
        m_fb = re.search(r"(?:绝对值之和为|之和为|值为|解为|结果为|得|等于)\s*([^\n。；;，,]{1,42})[。；;]?$", last_line)
        if m_fb:
            cand = m_fb.group(1).strip().strip("。；;，, ")
            if "=" in cand:
                cand = cand.split("=")[-1].strip()
            if cand and len(cand) <= 40:
                concl = cand

    if not concl or len(concl) > 60:
        return
    na, nc = _norm_ans_cmp(cur_ans), _norm_ans_cmp(concl)
    if not nc:
        return
    # 若 concl 已完整包含在 cur_ans 中（如 cur_ans="B (4个)" vs concl="B"），则无需改动；
    # 若两者矛盾，或步骤最终结论比 cur_ans 更完整（如步骤含“或”双解而 cur_ans 漏了第二解），则自动用推演结论校正！
    has_more_sols = (na in nc) and len(nc) > len(na) and any(sep in concl for sep in ("或", "和", "、", ","))
    if not na or has_more_sols or (na != nc and nc not in na and na not in nc):
        item["correct_ans"] = concl


_CHOICE_OPT_SPLIT_RE = re.compile(r"(?:^|[\n\s；;])([A-D])\s*[.．、:：]\s*")
_CHOICE_ANS_LETTER_RE = re.compile(r"^\s*(?:选\s*)?([A-D])(?:\s*$|\s*[（(【\[\s.．、,:：\-—])", re.IGNORECASE)
_CHOICE_ANS_ANY_RE = re.compile(r"(?:正确选项|答案为|答案是|故选|应选|选)\s*([A-D])(?:\b|[^A-Za-z])", re.IGNORECASE)


def _parse_choice_options(stem_txt: str) -> Dict[str, str]:
    """从题干文本中提取 A/B/C/D 四个选项内容（若存在）。"""
    txt = str(stem_txt or "")
    hits = list(_CHOICE_OPT_SPLIT_RE.finditer(txt))
    if len(hits) < 3:
        return {}
    opts: Dict[str, str] = {}
    for idx, m in enumerate(hits):
        letter = m.group(1).upper()
        start = m.end()
        end = hits[idx + 1].start() if idx + 1 < len(hits) else len(txt)
        val = txt[start:end].strip().strip("；;，, ")
        if val:
            opts[letter] = val
    return opts if len(opts) >= 3 else {}


def _is_choice_item(item: Dict[str, Any], parsed_opts: Dict[str, str]) -> bool:
    qno = str(item.get("qno") or "")
    if "选择" in qno or "单选" in qno:
        return True
    if len(parsed_opts) >= 3:
        return True
    st_ans = str(item.get("student_ans") or "").strip().upper()
    stem = str(item.get("stem_txt") or "")
    if st_ans in ("A", "B", "C", "D") and ("（" in stem or "(" in stem) and ("）" in stem or ")" in stem):
        return True
    return False


def _extract_choice_letter(ans: str) -> str:
    s = str(ans or "").strip()
    if not s:
        return ""
    m = _CHOICE_ANS_LETTER_RE.match(s)
    if m:
        return m.group(1).upper()
    m2 = _CHOICE_ANS_ANY_RE.search(s)
    if m2:
        return m2.group(1).upper()
    return ""


def _check_and_normalize_choice_answer(item: Dict[str, Any]) -> None:
    """选择题选项一致性自检：
    1. 尝试把仅填数值的答案自动匹配回原题选项字母（如 "(52/3)° 或 (116/3)°" → "D（(52/3)° 或 (116/3)°）"）；
    2. 若选择题答案既无 A/B/C/D 字母又未命中选项，标记 choice_mismatch=True 触发快慢自适应深度思考重算。
    """
    opts = _parse_choice_options(str(item.get("stem_txt") or ""))
    is_choice = _is_choice_item(item, opts)
    item["choice_mismatch"] = False
    item["answer_warning"] = ""
    if not is_choice:
        return

    cur_ans = str(item.get("correct_ans") or "").strip()
    letter = _extract_choice_letter(cur_ans)
    if letter and (not opts or letter in opts):
        # 已有明确选项字母且在选项集合中；若只写了单字母且题干解析出了对应值，补全显示更直观
        if len(cur_ans) == 1 and letter in opts and len(opts[letter]) <= 36:
            item["correct_ans"] = f"{letter}（{opts[letter]}）"
        return

    # 没有选项字母时，尝试按归一化文本反查是否唯一命中某个选项（精确匹配优先，防止 A=(52/3)° 子串撞上 D=(52/3)°或(116/3)°）
    if cur_ans and opts:
        n_ans = _norm_ans_cmp(re.sub(r"^[a-zA-Zθxy]\s*=\s*", "", cur_ans))
        exact_m = []
        fuzzy_m = []
        for k, v in opts.items():
            nv = _norm_ans_cmp(re.sub(r"^[a-zA-Zθxy]\s*=\s*", "", v))
            if not nv or not n_ans:
                continue
            if n_ans == nv:
                exact_m.append((k, v))
            elif len(n_ans) >= 2 and (n_ans in nv or nv in n_ans):
                fuzzy_m.append((k, v))
        chosen = exact_m if len(exact_m) == 1 else (fuzzy_m if len(fuzzy_m) == 1 else [])
        if chosen:
            k, v = chosen[0]
            item["correct_ans"] = f"{k}（{v}）"
            return

    # 选择题未命中任何 A/B/C/D 选项 → 标红告警并触发自动深度思考重算
    item["choice_mismatch"] = True
    item["answer_warning"] = "选择题答案未命中 A/B/C/D 选项（可能是读图或推理偏差），建议点击「🧠 深度重算」或对照原卷微调。"
    try:
        item["confidence"] = min(float(item.get("confidence", 0.9)), 0.65)
    except Exception:
        item["confidence"] = 0.65


_MESSY_STEP_RE = re.compile(r"(?:不在选项中|错[。，,]\s*应为|较难直接求|定值[？?]|重新校验|推翻重算|矛盾[）)]?或重新)")


def _needs_deep_think_retry(parsed: Dict[str, Any]) -> bool:
    items = parsed.get("items") or []
    if not items:
        return False
    for it in items:
        if it.get("choice_mismatch"):
            return True
        ans = str(it.get("correct_ans") or "").strip()
        if not ans or ans in ("待补充", "未知", "无法确定"):
            return True
        steps_txt = "\n".join(str(s or "") for s in (it.get("steps") or []))
        if _MESSY_STEP_RE.search(steps_txt):
            return True
    return False


def _postprocess_exam_result(
    parsed: Dict[str, Any],
    was_partial: bool,
    finish: str,
    image_path: Path,
    forbidden_rules: List[str],
    single_question: bool = False,
    deep_thought: bool = False,
) -> Dict[str, Any]:
    """统一执行答案与步骤一致性校验、选择题选项自检、八上超纲护栏校验、标尺坐标归一化、像素防腰斩与空白图告警。"""
    for it in parsed.get("items") or []:
        _reconcile_answer_with_steps(it)
        _check_and_normalize_choice_answer(it)
        ok, hits = check_guard(
            [it.get("wrong_txt"), it.get("why_txt"), it.get("fix_txt")] + list(it.get("steps") or []),
            forbidden_rules,
        )
        it["guard_passed"] = ok
        it["guard_hits"] = hits
        it["stem_txt"] = str(it.get("stem_txt") or "").strip()
        it["has_figure"] = bool(it.get("has_figure", False))
        it["deep_thought"] = bool(deep_thought)
        try:
            it["confidence"] = float(it.get("confidence", 0.9))
        except Exception:
            it["confidence"] = 0.9
        if single_question:
            # 单题模式：用户已在手机/平板上手工精准框选裁切，直接保留整张单题图，绝不再自动改框
            it["box"] = {"x": 0.0, "y": 0.0, "w": 1.0, "h": 1.0}
            it["crop_warning"] = ""
        else:
            norm_box = normalize_ai_box(it.get("box"), it.get("box_100"))
            snapped_box, crop_warn = snap_and_check_box(image_path, norm_box, auto_snap=True)
            it["box"] = snapped_box
            it["crop_warning"] = crop_warn
    parsed["truncated"] = bool(was_partial or finish == "length")
    if parsed["truncated"]:
        cnt = len(parsed.get("items") or [])
        parsed["warning"] = f"本页错题较多，输出接近单次长度上限，已自动抢救出前 {cnt} 道题；若有遗漏请将本页拆成上下两半重拍。"
    else:
        parsed["warning"] = ""
    return parsed


async def fetch_promo_quota(
    server_url: str,
    device_id: str,
    license_token: str = "",
) -> Dict[str, Any]:
    """查询本设备在官方推广体验网关的实时剩余免费识卷页数（自动兼容系统代理抖动与直连回退）。"""
    base = (server_url or "").strip().rstrip("/")
    if not base or not device_id:
        return {"ok": False, "can_use": False, "reason": "未配置官方体验网关地址"}
    headers = {"User-Agent": "LearnBox-Client/1.3"}
    if license_token:
        headers["X-LearnBox-Token"] = license_token

    last_err = ""
    # 先走系统网络（支持代理），遇代理断开/TLS 抖动自动回退直连再试一次
    for trust_env in (True, False):
        try:
            async with httpx.AsyncClient(timeout=10.0, trust_env=trust_env) as client:
                resp = await client.get(f"{base}/v1/vision/quota", params={"device_id": device_id}, headers=headers)
            data = resp.json() if resp.content else {}
            if resp.status_code == 200 and isinstance(data, dict):
                return data
            return {
                "ok": False,
                "can_use": False,
                "reason": data.get("error") or f"官方体验网关查询失败（HTTP {resp.status_code}）",
            }
        except Exception as exc:
            last_err = type(exc).__name__
            continue
    return {
        "ok": False,
        "offline": True,
        "can_use": False,
        "reason": f"暂无法连接官方体验网关（{last_err or '网络波动'}），请稍后点「刷新额度」重试，或切换使用自己的 API。",
    }


def _compact_single_jpeg(image_path: Path, max_side: int = 1400) -> bytes:
    """单题裁切图轻量化：若原图已紧凑直接原样发送，否则无损比例缩至 max_side 内加速视觉编码与传输。"""
    raw = image_path.read_bytes()
    try:
        from PIL import Image
        import io
        with Image.open(io.BytesIO(raw)) as im:
            w, h = im.size
            if max(w, h) <= max_side and len(raw) <= 320_000 and (im.format or "").upper() == "JPEG":
                return raw
            im = im.convert("RGB")
            if max(w, h) > max_side:
                scale = max_side / float(max(w, h))
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=88, optimize=True)
            out = buf.getvalue()
            return out if len(out) < len(raw) or max(w, h) > max_side else raw
    except Exception:
        return raw


async def analyze_exam_image_via_promo(
    server_url: str,
    device_id: str,
    license_token: str,
    image_path: Path,
    kp_catalog: List[Dict[str, str]],
    forbidden_rules: List[str],
    grade_label: str = "上海沪教版八年级上数学",
    subject: str = "数学",
    single_question: bool = False,
    deep_think: bool = False,
    _is_auto_retry: bool = False,
) -> Dict[str, Any]:
    """通过 auth.learnbox.cc 官方推广免配置网关代调视觉模型（支持快慢自适应深度思考回退、失败不扣次）。"""
    base = (server_url or "").strip().rstrip("/")
    if not base:
        raise ValueError("官方体验网关地址未配置，请前往「家长与 API」填入您自己的 API。")

    img_bytes = _compact_single_jpeg(image_path, max_side=1400) if single_question else make_ruler_annotated_jpeg(image_path, max_side=1500)
    b64 = base64.b64encode(img_bytes).decode("ascii")
    prompt = _build_exam_prompt(
        kp_catalog, forbidden_rules, grade_label, subject=subject, single_question=single_question
    )

    payload = {
        "device_id": device_id,
        "license_token": license_token or "",
        "prompt": prompt,
        "image_b64": b64,
        "max_tokens": (6144 if single_question else 8192) if deep_think else (2048 if single_question else 8192),
        "single_question": bool(single_question),
        "deep_think": bool(deep_think),
        "is_auto_retry": bool(_is_auto_retry),
    }
    resp = None
    last_exc: Optional[Exception] = None
    for trust_env in (True, False):
        try:
            async with httpx.AsyncClient(timeout=150.0, trust_env=trust_env) as client:
                resp = await client.post(
                    f"{base}/v1/vision/analyze",
                    headers={"Content-Type": "application/json", "User-Agent": "LearnBox-Client/1.3"},
                    json=payload,
                )
            break
        except httpx.TimeoutException as exc:
            raise ConnectionError(
                "官方体验识别通道等待超时（超过 150 秒），建议稍后重试或将本页拆成上下两半重拍。"
            ) from exc
        except (httpx.ConnectError, httpx.ProxyError, httpx.RemoteProtocolError) as exc:
            last_exc = exc
            continue
        except Exception as exc:
            last_exc = exc
            break
    if resp is None:
        raise ConnectionError(
            f"无法连接官方体验识别网关（{base}），请检查网络连接，或前往「家长与 API」填写您自己的 API。"
        ) from last_exc

    data = resp.json() if resp.content else {}
    if resp.status_code >= 400 or not data.get("ok"):
        err = data.get("error") or f"官方体验网关返回异常（HTTP {resp.status_code}）"
        raise RuntimeError(err)

    candidate_text = str(data.get("content") or "").strip() or str(data.get("reasoning") or "").strip()
    finish = str(data.get("finish_reason") or "")
    if not candidate_text:
        raise ValueError("官方体验模型返回空内容，请重试或拆成半页重拍。")

    parsed, was_partial = _extract_json(candidate_text)
    if isinstance(parsed, list):
        parsed = {"exam_title": f"{subject}练习", "items": parsed}
    if not isinstance(parsed, dict) or not isinstance(parsed.get("items"), list):
        raise ValueError("官方体验模型未返回合法的错题列表，请重试。")

    out = _postprocess_exam_result(
        parsed, was_partial, finish, image_path, forbidden_rules,
        single_question=single_question, deep_thought=deep_think,
    )
    if isinstance(data.get("quota"), dict):
        out["promo_quota"] = data["quota"]

    # 快慢自适应（方案 A）：单题快速识别若发现选择题未命中 A/B/C/D 或答案为空，自动免二次扣费升级深度思考重算一次
    if not deep_think and not _is_auto_retry and single_question and _needs_deep_think_retry(out):
        try:
            deep_out = await analyze_exam_image_via_promo(
                server_url=server_url,
                device_id=device_id,
                license_token=license_token,
                image_path=image_path,
                kp_catalog=kp_catalog,
                forbidden_rules=forbidden_rules,
                grade_label=grade_label,
                subject=subject,
                single_question=single_question,
                deep_think=True,
                _is_auto_retry=True,
            )
            if deep_out.get("items") and (not _needs_deep_think_retry(deep_out) or len(deep_out["items"]) >= len(out.get("items") or [])):
                return deep_out
        except Exception:
            pass
    return out


async def analyze_exam_image(
    base_url: str,
    api_key: str,
    vision_model: str,
    image_path: Path,
    kp_catalog: List[Dict[str, str]],
    forbidden_rules: List[str],
    grade_label: str = "上海沪教版八年级上数学",
    subject: str = "数学",
    single_question: bool = False,
    deep_think: bool = False,
    _is_auto_retry: bool = False,
) -> Dict[str, Any]:
    """调用客户自备视觉模型识别试卷照片中的错题，返回结构化 JSON（支持快慢自适应深度思考回退）。"""
    url = _normalize_base_url(base_url)
    if not url or not vision_model:
        raise ValueError("尚未配置视觉模型 API，请先在「家长与 API」页填入您的模型地址和名称。")

    # 单题模式直接发轻量化干净裁切原图（零标尺干扰、速度更快更准）；整页模式叠画 0~100 红蓝标尺辅助多题定位
    img_bytes = _compact_single_jpeg(image_path, max_side=1400) if single_question else make_ruler_annotated_jpeg(image_path)
    b64 = base64.b64encode(img_bytes).decode("ascii")
    prompt = _build_exam_prompt(
        kp_catalog, forbidden_rules, grade_label, subject=subject, single_question=single_question
    )
    default_max_tokens = (6144 if single_question else 8192) if deep_think else (2048 if single_question else 8192)

    base_payload: Dict[str, Any] = {
        "model": vision_model.strip(),
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            }
        ],
        "temperature": 0.15,
        "max_tokens": default_max_tokens,
    }

    async def _call_once(extra: Optional[Dict[str, Any]] = None) -> Tuple[str, str, str]:
        p = dict(base_payload)
        if extra:
            p.update(extra)
        try:
            async with httpx.AsyncClient(timeout=180.0) as client:
                resp = await client.post(f"{url}/chat/completions", headers=_headers(api_key), json=p)
        except Exception as net_exc:
            raise ConnectionError(_translate_network_error(net_exc)) from net_exc
        if resp.status_code >= 400:
            raw_err = resp.text[:400]
            exc = RuntimeError(_translate_http_error(resp.status_code, raw_err))
            exc.http_status = resp.status_code  # type: ignore[attr-defined]
            exc.raw_body = raw_err  # type: ignore[attr-defined]
            raise exc
        data = resp.json()
        ch0 = (data.get("choices") or [{}])[0]
        msg = ch0.get("message") or {}
        content = str(msg.get("content") or "")
        reasoning = str(msg.get("reasoning_content") or msg.get("reasoning") or "")
        finish = str(ch0.get("finish_reason") or "")
        return content, reasoning, finish

    # 策略链：快速模式关思考链 / 深度模式显式开思考链 + 自动降级兼容不同 OpenAI 网关
    raw, reasoning, finish = "", "", ""
    parsed = None
    was_partial = False
    if deep_think:
        attempts: List[Dict[str, Any]] = [
            {"enable_thinking": True, "chat_template_kwargs": {"enable_thinking": True}, "max_tokens": default_max_tokens},
            {"chat_template_kwargs": {"enable_thinking": True}, "max_tokens": default_max_tokens},
            {"max_tokens": default_max_tokens},
        ]
    else:
        attempts = [
            {"enable_thinking": False, "chat_template_kwargs": {"enable_thinking": False}, "max_tokens": default_max_tokens},
            {"chat_template_kwargs": {"enable_thinking": False}, "max_tokens": default_max_tokens},
            {"max_tokens": default_max_tokens},
        ]
        if not single_question:
            attempts.append({"max_tokens": 4096})
    last_err: Optional[Exception] = None
    for idx_try, extra_cfg in enumerate(attempts):
        try:
            raw, reasoning, finish = await _call_once(extra_cfg)
            candidate_text = raw.strip() or reasoning.strip()
            if not candidate_text:
                last_err = ValueError(
                    "单页错题较多，模型输出触及单次长度上限未能返回正文，建议将本页拆成上下两半重拍。"
                    if finish == "length"
                    else f"模型返回空内容（finish_reason={finish or 'unknown'}），请重试。"
                )
                continue
            parsed, was_partial = _extract_json(candidate_text)
            if isinstance(parsed, list):
                parsed = {"exam_title": f"{subject}练习", "items": parsed}
            if isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
                break
            last_err = ValueError("模型未返回包含 items 列表的结构化结果，请重试。")
            parsed = None
        except ConnectionError:
            raise
        except RuntimeError as rt_exc:
            last_err = rt_exc
            st = getattr(rt_exc, "http_status", 0)
            rb = getattr(rt_exc, "raw_body", "").lower()
            if st in (401, 402, 403, 404, 429) or any(k in rb for k in ("insufficient_quota", "insufficient balance", "arrearage")):
                raise
            if idx_try < len(attempts) - 1 and st in (400, 422):
                continue
            raise
        except Exception as exc:
            last_err = exc
            if idx_try == 0:
                continue
            break

    if not isinstance(parsed, dict):
        if finish == "length":
            raise ValueError("本页错题过多，超出模型单次输出上限（8192 tokens），请将本页试卷拆成上下两半分别拍摄。")
        raise ValueError(str(last_err or "模型未返回合法结构化结果，请重试。"))

    out = _postprocess_exam_result(
        parsed, was_partial, finish, image_path, forbidden_rules,
        single_question=single_question, deep_thought=deep_think,
    )
    if not deep_think and not _is_auto_retry and single_question and _needs_deep_think_retry(out):
        try:
            deep_out = await analyze_exam_image(
                base_url=base_url,
                api_key=api_key,
                vision_model=vision_model,
                image_path=image_path,
                kp_catalog=kp_catalog,
                forbidden_rules=forbidden_rules,
                grade_label=grade_label,
                subject=subject,
                single_question=single_question,
                deep_think=True,
                _is_auto_retry=True,
            )
            if deep_out.get("items") and (not _needs_deep_think_retry(deep_out) or len(deep_out["items"]) >= len(out.get("items") or [])):
                return deep_out
        except Exception:
            pass
    return out
