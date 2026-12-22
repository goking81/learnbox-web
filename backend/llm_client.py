# -*- coding: utf-8 -*-
"""BYOK（客户自备接口）AI 客户端：兼容任意 OpenAI 协议（本地 Qwen 4.0 / vLLM / Ollama / DeepSeek / 通义 / 豆包 / Gemini 兼容端点）。"""
import base64
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx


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


async def analyze_exam_image(
    base_url: str,
    api_key: str,
    vision_model: str,
    image_path: Path,
    kp_catalog: List[Dict[str, str]],
    forbidden_rules: List[str],
    grade_label: str = "上海沪教版八年级上数学",
) -> Dict[str, Any]:
    """调用客户自备视觉模型识别试卷照片中的错题，返回结构化 JSON。"""
    url = _normalize_base_url(base_url)
    if not url or not vision_model:
        raise ValueError("尚未配置视觉模型 API，请先在「家长与 API」页填入您的模型地址和名称。")

    img_bytes = image_path.read_bytes()
    b64 = base64.b64encode(img_bytes).decode("ascii")
    kp_lines = "\n".join(f"- {k['kp']} {k['name']}" for k in kp_catalog[:45])
    ban_str = "、".join(forbidden_rules) if forbidden_rules else "无"

    prompt = f"""你是经验丰富的{grade_label}教研老师。请仔细查看这张学生试卷/练习照片，找出所有做错或空着的题目（注意红笔打叉、圈改、订正痕迹或空白未写题）。

【严格约束】
1. 解法与步骤必须严格限定在{grade_label}已学范围内，严禁使用以下超纲工具：{ban_str}。
2. 考点 kp 必须尽量从下方考点列表中选择精确编号：
{kp_lines}
3. box 为每道错题在图片中的归一化边界框 [x, y, w, h]（0~1 之间小数，左上角为原点），方便系统裁出单题图。
4. 数学公式请使用简洁无反斜杠写法（前端会自动渲染成印刷级竖分式与完整顶线根号）：分数写 (分子)/(分母) 或 1/2，根号写 √(表达式) 或 √27、3√3，幂次写 x² 或 10^8，乘除用 ×、÷，不等号用 ≤、≥、≠、±。请勿在 JSON 中使用裸反斜杠 \\。
5. 文字务必精炼：每题 wrong_txt / why_txt / fix_txt 各用 1~2 句说透，steps 控制在 3~5 步以内，避免冗长。
6. 若某题批改痕迹模糊不确定是否做错，confidence 填 0.6~0.78。

请直接输出一个严格合法的 JSON 对象（不要输出多余解释或长篇草稿），格式如下：
{{
  "exam_title": "从卷头识别出的试卷名，认不出则填 数学练习",
  "items": [
    {{
      "qno": "第 7 题（填空）",
      "kp": "19.1",
      "kaofa": "一句话概括本题具体考法",
      "kaofa_kw": ["关键词1", "关键词2"],
      "student_ans": "学生卷面作答，空着写 未作答",
      "correct_ans": "标准答案",
      "wrong_txt": "具体错在哪一步、漏了什么",
      "why_txt": "背后真正的错因（概念/审题/漏条件/计算）",
      "fix_txt": "可执行的改进动作（1）… 2）…）",
      "steps": ["第1步…", "第2步…", "检验…"],
      "teach": true,
      "confidence": 0.92,
      "box": {{"x": 0.04, "y": 0.12, "w": 0.92, "h": 0.18}}
    }}
  ]
}}"""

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
        "max_tokens": 8192,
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

    # 策略链：① 8192 + 关冗长思维链 → ② 8192 标准 OpenAI 请求 → ③ 4096 兼容旧小模型上限
    raw, reasoning, finish = "", "", ""
    parsed = None
    was_partial = False
    attempts: List[Dict[str, Any]] = [
        {"chat_template_kwargs": {"enable_thinking": False}, "max_tokens": 8192},
        {"max_tokens": 8192},
        {"max_tokens": 4096},
    ]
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
                parsed = {"exam_title": "数学练习", "items": parsed}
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
            # 认证、余额不足、限流、模型不存在等确定性错误无需重试，立即给出人话原因
            if st in (401, 402, 403, 404, 429) or any(k in rb for k in ("insufficient_quota", "insufficient balance", "arrearage")):
                raise
            # HTTP 400/422 可能是端点不支持 chat_template_kwargs 或 max_tokens=8192 超出该小模型上限 -> 自动尝试下一档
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

    # 逐题执行超纲护栏检查
    for it in parsed.get("items") or []:
        ok, hits = check_guard(
            [it.get("wrong_txt"), it.get("why_txt"), it.get("fix_txt")] + list(it.get("steps") or []),
            forbidden_rules,
        )
        it["guard_passed"] = ok
        it["guard_hits"] = hits
    parsed["truncated"] = bool(was_partial or finish == "length")
    if parsed["truncated"]:
        cnt = len(parsed.get("items") or [])
        parsed["warning"] = f"本页错题较多，输出接近单次长度上限，已自动抢救出前 {cnt} 道题；若有遗漏请将本页拆成上下两半重拍。"
    else:
        parsed["warning"] = ""
    return parsed
