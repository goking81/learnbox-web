# -*- coding: utf-8 -*-
"""BYOK（客户自备接口）AI 客户端：兼容任意 OpenAI 协议（本地 Qwen 4.0 / vLLM / Ollama / DeepSeek / 通义 / 豆包 / Gemini 兼容端点）。"""
import base64
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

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


def _extract_json(raw: str) -> Any:
    text = (raw or "").strip()
    # 剥离思考标签（部分 Qwen/DeepSeek 推理模型可能输出 <think>...</think>）
    text = re.sub(r"<think>[\s\S]*?</think>", "", text, flags=re.IGNORECASE).strip()
    m = re.search(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    if m:
        text = m.group(1).strip()
    # 找最外层 JSON 对象或数组
    for start_ch, end_ch in (("{", "}"), ("[", "]")):
        i = text.find(start_ch)
        j = text.rfind(end_ch)
        if i != -1 and j > i:
            try:
                return json.loads(text[i : j + 1])
            except Exception:
                pass
    return json.loads(text)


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
4. 数学公式请使用统一规范格式：分数写成 \\frac{{分子}}{{分母}}（如 \\frac{{1}}{{2}}），根号写成 \\sqrt{{被开方数}}（如 \\sqrt{{27}}、3\\sqrt{{3}}），幂次写成 10^{{8}} 或 x²，乘除用 ×、÷，不等号用 ≤、≥、≠、±。
5. 若某题批改痕迹模糊不确定是否做错，confidence 填 0.6~0.78，并在 note 注明请家长确认。

请严格只输出一个 JSON 对象（不要加多余解释），格式如下：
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

    payload = {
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
        "temperature": 0.2,
        "max_tokens": 3500,
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(f"{url}/chat/completions", headers=_headers(api_key), json=payload)
    if resp.status_code >= 400:
        raise RuntimeError(f"视觉接口返回 HTTP {resp.status_code}: {resp.text[:300]}")

    data = resp.json()
    raw = str((((data.get("choices") or [{}])[0]).get("message") or {}).get("content") or "")
    parsed = _extract_json(raw)
    if not isinstance(parsed, dict):
        raise ValueError("模型未返回合法 JSON 对象")

    # 逐题执行超纲护栏检查
    for it in parsed.get("items") or []:
        ok, hits = check_guard(
            [it.get("wrong_txt"), it.get("why_txt"), it.get("fix_txt")] + list(it.get("steps") or []),
            forbidden_rules,
        )
        it["guard_passed"] = ok
        it["guard_hits"] = hits
    return parsed
