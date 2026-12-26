# -*- coding: utf-8 -*-
"""上海沪教新教材（五四学制）2024 八年级上英语 · 100% 原创版权清白重构母题库（第二部分：模块三 + 模块四，7 考点共 28 题）。

模块三（8.1 / 8.2 / 8.3 / 8.4）：
- 8.1（4 套双栏语篇：2 套语篇语法选择 + 2 套选词填空，全部 mode='passage'！）
- 8.2（4 套双栏语篇：3 套阅读理解单选 + 1 套信息匹配 A–F，全部 mode='passage'！）
- 8.3（4 套双栏语篇：4 套阅读回答问题含开放压轴问，全部 mode='passage'！）
- 8.4（4 题离线精听策略训练：数字时间、转折陷阱、人物地点推断、短文听写技巧）
模块四（9.1 / 9.2 / 9.3）：
- 期末三大主题写作审题、提纲与金句升级训练（12 题）
"""
from __future__ import annotations

import json
from typing import Any, Dict, List

from english_8a_q_part1 import mk_eng_q3, mk_eng_q5


def mk_passage_q(
    qid: str,
    kp: str,
    kp_name: str,
    section: str,
    num: int,
    exam: str,
    passage_type: str,
    passage_title: str,
    paragraphs: List[Dict[str, str]],
    sub_questions: List[Dict[str, Any]],
    deductions: List[tuple],
    scholar_tips: str,
    word_bank: List[str] | None = None,
    extra_kps: List[tuple] | None = None,
) -> Dict[str, Any]:
    """双栏语篇台专用题型（mode='passage'）：左栏固定原文+隐藏语法雷达+证据句联动高亮，右栏多题联动解析。"""
    kps_used = [{"kp": kp, "name": kp_name}]
    seen = {kp}
    for ek, en in (extra_kps or []):
        if ek not in seen:
            seen.add(ek)
            kps_used.append({"kp": ek, "name": en})
    for sq in sub_questions:
        sk = sq.get("kp")
        sn = sq.get("kp_name")
        if sk and sk not in seen:
            seen.add(sk)
            kps_used.append({"kp": sk, "name": sn or sk})

    # 生成纯文本 stem_txt（用于搜索、相似度检测及纸质打印降级展示）
    import re
    clean_paras = []
    for p in paragraphs:
        txt = re.sub(r"\[(g|s3|e\d+):([^\]]+)\]", r"\2", p["text"])
        clean_paras.append(txt)
    q_lines = [f"【{passage_type}】{passage_title}", "\n".join(clean_paras)]
    if word_bank:
        q_lines.append("词库：" + "  ".join(word_bank))
    for sq in sub_questions:
        opt_str = ("  ".join(sq.get("options", []))) if sq.get("options") else ""
        q_lines.append(f"{sq['label']} {sq['prompt']}" + (f"\n  {opt_str}" if opt_str else ""))
    stem_txt = "\n".join(q_lines)

    ans_txt = "；".join(f"{sq['label']} {sq['answer']}" for sq in sub_questions)
    ana_txt = "\n".join(f"{sq['label']}（{sq['answer']}）：{sq['explain']}" for sq in sub_questions)

    rich = {
        "mode": "passage",
        "passage_type": passage_type,
        "passage_title": passage_title,
        "word_bank": word_bank or [],
        "paragraphs": paragraphs,
        "sub_questions": sub_questions,
        "deductions": [
            {
                "stage": stg,
                "from_tags": list(ft),
                "kp": dkp or kp,
                "kp_name": dkn or kp_name,
                "action": act,
                "yields": yld,
            }
            for stg, ft, dkp, dkn, act, yld in deductions
        ],
        "kps_used": kps_used,
        "key_point": f"{passage_type} · 语篇上下文 + 证据句精准定位",
        "pitfalls": "切忌脱离上下文单看某一句！开启「语法雷达」盯紧三单/时态与 U1–U6 连词，每选一题必须能在左文标出证据句。",
        "scholar_tips": scholar_tips,
    }
    return {
        "qid": qid,
        "curriculum_key": "sh-hujiao-8a",
        "subject": "英语",
        "kp": kp,
        "kp_name": kp_name,
        "year": "2025",
        "exam": exam,
        "section": section,
        "pos": section,
        "num": num,
        "stem_txt": stem_txt,
        "analysis_txt": ana_txt,
        "answer_txt": ans_txt,
        "svg_code": "",
        "rich_json": json.dumps(rich, ensure_ascii=False),
    }


ENGLISH_Q_PART2: List[Dict[str, Any]] = [
    # ===================== 8.1 语篇语法选择与选词填空（4 套双栏语篇）=====================
    mk_passage_q(
        "E14_Q01", "8.1", "语篇语法选择与选词填空（新卷型核心）", "语篇语法选择", 57,
        "2025 沪教八上 · 语篇语法新题型（U1 节水主题）",
        "语篇语法选择",
        "A Drop Counts on Campus",
        [
            {
                "id": "p1",
                "text": "[e1:Every drop of fresh water (1) ______ precious, yet many teenagers forget to turn off the tap tightly.] Last month, our school started a Green Water Week. [e2:[g:While] our class (2) ______ a short video about city water pipes, our monitor noticed a leaking tap near the playground.]",
            },
            {
                "id": "p2",
                "text": "[e3:[g:Although] the repair worker was very busy that afternoon, he still came [g:to fix] it quickly (3) ______ we wouldn't waste another bucket of water.] [e4:Our principal told us that [g:if] every student (4) ______ one cup of water a day, the whole school [s3:will save] over 300 litres every week!]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "Every drop of fresh water (1) ______ precious...",
                "options": ["A. is", "B. are", "C. was", "D. were"],
                "answer": "A", "evidence_id": "e1", "kp": "0.1", "kp_name": "动词三单 -s/-es 与五大核心时态一致",
                "explain": "本句陈述客观真理（一般现在时），核心主语是单数 Every drop（每一滴），故 be 动词用单数 is。",
                "pitfall": "看到后面有复数 teenagers 就误选 are，忽略了本句主语是 Every drop！",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "While our class (2) ______ a short video...",
                "options": ["A. films", "B. was filming", "C. will film", "D. film"],
                "answer": "B", "evidence_id": "e2", "kp": "1.1", "kp_name": "Unit 1 时间状语从句 (I)：when / while / as / before / after",
                "explain": "上下文由 Last month / noticed 锁定过去背景，While 引导延续性动作，用过去进行时 was filming。",
                "pitfall": "忽略上下文 Last month 和 noticed 的过去时锚点，误选一般现在时 films。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "...he still came to fix it quickly (3) ______ we wouldn't waste...",
                "options": ["A. so that", "B. because of", "C. although", "D. unless"],
                "answer": "A", "evidence_id": "e3", "kp": "3.1", "kp_name": "Unit 3 动词不定式（to do / 疑问词+to do / 省 to 句型）",
                "explain": "快速修好水龙头的目的是“以便我们不再浪费水”，后接含情态动词 wouldn't 的完整从句，选 so that（以便）。",
                "pitfall": "误选 because of（其后不能接句子）或 although（逻辑相反）。",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "...if every student (4) ______ one cup of water a day, the whole school will save...",
                "options": ["A. save", "B. saves", "C. will save", "D. saved"],
                "answer": "B", "evidence_id": "e4", "kp": "6.1", "kp_name": "Unit 6 条件状语从句（if / unless 主将从现）",
                "explain": "if 条件句遵循主将从现（主句 will save），从句用一般现在时；every student 为单数，save 必须加 -s 变 saves！",
                "pitfall": "双杀陷阱：选 will save 违背主将从现，选 save 忘了 every student 是三单！",
            },
        ],
        [
            ("第 1 步 · 先扫首句定全文时态基调", ["语篇全局"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "首句客观真理用一般现在时，第二句 Last month 切换为过去叙事，末句校长展望用主将从现。",
             "三段时态边界清晰不串台"),
            ("第 2 步 · 开启语法雷达盯连词与三单", ["语法雷达"], "6.1", "Unit 6 条件状语从句（if / unless 主将从现）",
             "抓住 While（进行时）、Although（无 but）、if（主将从现 + 三单 saves）。",
             "4 空全中：A / B / A / B"),
        ],
        "上海新卷把语法藏进了短文！先花 15 秒扫一遍全文动词（Last month / noticed / will save）画清时态线，再逐空套三单与从句规则。",
    ),

    mk_passage_q(
        "E14_Q02", "8.1", "语篇语法选择与选词填空（新卷型核心）", "语篇语法选择", 58,
        "2025 沪教八上 · 语篇语法新题型（U2 & U6 智能生活主题）",
        "语篇语法选择",
        "My Smart Study Buddy in 2050",
        [
            {
                "id": "p1",
                "text": "Do you imagine having a personal study robot in 2050? [e1:[s3:Everyone] in my class (1) ______ excited whenever we talk about future tech.] [e2:I hope to design a small desk robot that helps students find (2) ______ in seconds.]",
            },
            {
                "id": "p2",
                "text": "[e3:It won't simply give away the final answer (3) ______ the student tries at least twice first.] [e4:Instead, it will let the learner (4) ______ step by step and remind them to take a break every thirty minutes.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "Everyone in my class (1) ______ excited...",
                "options": ["A. feel", "B. feels", "C. felt", "D. feeling"],
                "answer": "B", "evidence_id": "e1", "kp": "0.1", "kp_name": "动词三单 -s/-es 与五大核心时态一致",
                "explain": "后文 whenever we talk 为一般现在时；复合不定代词 Everyone 作主语永远视作第三人称单数，故 feel → feels。",
                "pitfall": "把 Everyone 当成复数选了 feel！",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "...helps students find (2) ______ in seconds.",
                "options": ["A. useful something", "B. something useful", "C. anything useful", "D. useful anything"],
                "answer": "B", "evidence_id": "e2", "kp": "2.1", "kp_name": "Unit 2 复合不定代词与不定代词辨析",
                "explain": "本句为肯定句用 something，且形容词修饰复合不定代词必须后置，选 something useful。",
                "pitfall": "按中文语序选了 useful something。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "It won't simply give away the final answer (3) ______ the student tries at least twice first.",
                "options": ["A. because", "B. unless", "C. though", "D. while"],
                "answer": "B", "evidence_id": "e3", "kp": "6.1", "kp_name": "Unit 6 条件状语从句（if / unless 主将从现）",
                "explain": "“除非学生自己先试至少两次，否则它不会直接甩答案”，主句否定 won't + 从句肯定 tries，用 unless（= if ... not）。",
                "pitfall": "误选 because 导致句意变成“因为学生先试两次，它就不给答案”，逻辑全错！",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "Instead, it will let the learner (4) ______ step by step...",
                "options": ["A. think", "B. to think", "C. thinking", "D. thinks"],
                "answer": "A", "evidence_id": "e4", "kp": "3.1", "kp_name": "Unit 3 动词不定式（to do / 疑问词+to do / 省 to 句型）",
                "explain": "使役动词 let sb. do sth. 固定接省 to 的动词原形，故填 think。",
                "pitfall": "受后面 remind them to take 干扰，多加了 to 选了 to think。",
            },
        ],
        [
            ("第 1 步 · 抓主谓与代词铁律", ["条件定位"], "2.1", "Unit 2 复合不定代词与不定代词辨析",
             "Everyone → 三单 feels；肯定句形容词后置 → something useful。",
             "前两空 B / B"),
            ("第 2 步 · 抓条件从句与使役动词", ["语篇连贯"], "3.1", "Unit 3 动词不定式（to do / 疑问词+to do / 省 to 句型）",
             "won't ... unless（除非……否则不）；let sb. do（省 to 原形 think）。",
             "后两空 B / A"),
        ],
        "语篇语法考来考去就是 U1–U6 的六把钥匙：三单、复合不定代词后置、省 to 不定式、四大状语从句。每次做题点开语法雷达对照看，越看越通透！",
    ),

    mk_passage_q(
        "E14_Q03", "8.1", "语篇语法选择与选词填空（新卷型核心）", "选词填空（五选四）", 59,
        "2025 沪教八上 · 选词填空（U5 团队接力主题）",
        "选词填空",
        "The Baton We Almost Dropped",
        [
            {
                "id": "p1",
                "text": "Last Friday, our class joined the 4×100m relay race. [e1:At first, I felt quite (1) ______ [g:because] I was the last runner and feared letting everyone down.]",
            },
            {
                "id": "p2",
                "text": "[e2:During the practice, our PE captain smiled and asked us to (2) ______ passing the baton smoothly instead of only running fast.] [e3:[g:Although] the wind blew hard on race day, we shouted loudly to (3) ______ each other along the track.]",
            },
            {
                "id": "p3",
                "text": "[e4:In the end, we finished second—not first—yet we learned a (4) ______ lesson about trust and teamwork.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "At first, I felt quite (1) ______ because I was the last runner...",
                "options": ["A. nervous", "B. focus on", "C. encourage", "D. valuable", "E. quietly"],
                "answer": "A", "evidence_id": "e1", "kp": "7.5", "kp_name": "词性转换与构词法（Word Building）",
                "explain": "感官系动词 felt + 副词 quite 后面必须填【形容词】描述心情；后文 feared letting everyone down 印证心情是紧张的 nervous。",
                "pitfall": "没先标词性，把副词 quietly 或另一个形容词 valuable 乱套。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "...asked us to (2) ______ passing the baton smoothly...",
                "options": ["A. nervous", "B. focus on", "C. encourage", "D. valuable", "E. quietly"],
                "answer": "B", "evidence_id": "e2", "kp": "3.1", "kp_name": "Unit 3 动词不定式（to do / 疑问词+to do / 省 to 句型）",
                "explain": "ask sb. to 后需要【动词原形】，且空后紧跟动名词 passing，只有短语 focus on（专注于 doing）语法和语义双满分！",
                "pitfall": "误选同样是动词的 encourage，但 encourage 后不能直接接 passing the baton！",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "...we shouted loudly to (3) ______ each other along the track.",
                "options": ["A. nervous", "B. focus on", "C. encourage", "D. valuable", "E. quietly"],
                "answer": "C", "evidence_id": "e3", "kp": "8.1", "kp_name": "语篇语法选择与选词填空（新卷型核心）",
                "explain": "目的状语 to 后接【动词原形】，宾语是 each other（彼此），大声呐喊是为了“鼓励彼此”→ encourage。",
                "pitfall": "如果第 (2) 题误用掉 encourage，这里就会卡壳。",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "...we learned a (4) ______ lesson about trust and teamwork.",
                "options": ["A. nervous", "B. focus on", "C. encourage", "D. valuable", "E. quietly"],
                "answer": "D", "evidence_id": "e4", "kp": "8.1", "kp_name": "语篇语法选择与选词填空（新卷型核心）",
                "explain": "冠词 a 与名词 lesson 之间缺【形容词】修饰“一堂宝贵的课”，选 valuable（干扰项 E. quietly 为副词，直接排除）。",
                "pitfall": "忽略词性匹配，把剩余的副词 quietly 硬塞进名词前。",
            },
        ],
        [
            ("第 1 步 · 先给词库标词性（选词填空铁律）", ["词库分类"], "8.1", "语篇语法选择与选词填空（新卷型核心）",
             "A. nervous (adj.) | B. focus on (v.+prep.) | C. encourage (v.) | D. valuable (adj.) | E. quietly (adv.)。",
             "5 个词立刻分成 3 组，缩小一半候选！"),
            ("第 2 步 · 按空判词性 + 查固定搭配", ["空位定词性"], "8.1", "语篇语法选择与选词填空（新卷型核心）",
             "(1) felt quite + adj. → A；(2) to + v. + doing → B；(3) to + v. + each other → C；(4) a + adj. + lesson → D。",
             "4 空全中：A / B / C / D（排除 E）"),
        ],
        "上海卷选词填空（65% 必考）拿满分只有一招：动笔前先在 5 个选项旁写上 n./v./adj./adv.，再看空位前后词性对号入座，正确率立涨 50%！",
        word_bank=["A. nervous (adj.)", "B. focus on (v. phr.)", "C. encourage (v.)", "D. valuable (adj.)", "E. quietly (adv.)"],
    ),

    mk_passage_q(
        "E14_Q04", "8.1", "语篇语法选择与选词填空（新卷型核心）", "选词填空（五选四）", 60,
        "2025 沪教八上 · 选词填空（U4 今昔对比主题）",
        "选词填空",
        "From Paper Tickets to Smart Passes",
        [
            {
                "id": "p1",
                "text": "Twenty years ago, taking the bus in Shanghai was quite different. [e1:Passengers [s3:had] to prepare exact coins or buy paper tickets from a conductor, which took (1) ______ time during rush hours.]",
            },
            {
                "id": "p2",
                "text": "[e2:Today, public transport is far more (2) ______.] [e3:With a simple tap of a transit card or a phone QR code, anyone can get on the metro (3) ______.] [e4:[g:Although] the old paper tickets have disappeared from daily buses, some collectors still (4) ______ them as warm memories of the city's past.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "...which took (1) ______ time during rush hours.",
                "options": ["A. convenient", "B. extra", "C. smoothly", "D. treasure", "E. pollute"],
                "answer": "B", "evidence_id": "e1", "kp": "8.1", "kp_name": "语篇语法选择与选词填空（新卷型核心）",
                "explain": "名词 time 前需要【形容词】修饰；早高峰准备零钱和买纸票会花费“额外的”时间，选 extra（convenient 不修饰 time）。",
                "pitfall": "分不清 extra 和 convenient 的搭配对象。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "Today, public transport is far more (2) ______.",
                "options": ["A. convenient", "B. extra", "C. smoothly", "D. treasure", "E. pollute"],
                "answer": "A", "evidence_id": "e2", "kp": "8.1", "kp_name": "语篇语法选择与选词填空（新卷型核心）",
                "explain": "is far more + 多音节【形容词】构成比较级，表示如今公共交通“方便得多”，选 convenient。",
                "pitfall": "忽略 more 后面需要多音节形容词原级。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "...anyone can get on the metro (3) ______.",
                "options": ["A. convenient", "B. extra", "C. smoothly", "D. treasure", "E. pollute"],
                "answer": "C", "evidence_id": "e3", "kp": "7.5", "kp_name": "词性转换与构词法（Word Building）",
                "explain": "句末修饰动词短语 get on the metro，必须填【副词】，选 smoothly（顺畅地）。",
                "pitfall": "看不出句尾副词修饰动词的功能。",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "...some collectors still (4) ______ them as warm memories...",
                "options": ["A. convenient", "B. extra", "C. smoothly", "D. treasure", "E. pollute"],
                "answer": "D", "evidence_id": "e4", "kp": "8.1", "kp_name": "语篇语法选择与选词填空（新卷型核心）",
                "explain": "主语 some collectors（复数）+ still 后缺【谓语动词原形】；把老车票当作温暖回忆“珍藏”，选 treasure（动词：珍视），排除语义相反的 pollute（污染）。",
                "pitfall": "只知道 treasure 是名词“宝藏”，不知道它作动词意为“珍视/珍藏”！",
            },
        ],
        [
            ("第 1 步 · 词库词性分组", ["词性标签"], "8.1", "语篇语法选择与选词填空（新卷型核心）",
             "adj.: convenient / extra；adv.: smoothly；v.: treasure / pollute。",
             "词性一划，每空二选一"),
            ("第 2 步 · 熟词生义与语境锁死", ["语境核对"], "8.1", "语篇语法选择与选词填空（新卷型核心）",
             "(1) extra time；(2) more convenient；(3) get on smoothly；(4) treasure them as memories（熟词生义！）。",
             "4 空全中：B / A / C / D"),
        ],
        "上海八上选词填空很喜欢考“一词多性”（如 treasure 作动词“珍藏”、book 作动词“预订”、water 作动词“浇水”），遇到名词位都满时立刻想想它能不能当动词用！",
        word_bank=["A. convenient (adj.)", "B. extra (adj.)", "C. smoothly (adv.)", "D. treasure (v.)", "E. pollute (v.)"],
    ),

    # ===================== 8.2 阅读理解（细节定位·词义推断·信息匹配 A–F，4 套双栏语篇）=====================
    mk_passage_q(
        "E15_Q01", "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）", "阅读理解（单选）", 61,
        "2025 沪教八上 · 阅读理解（U2 数字阅读习惯）",
        "阅读理解",
        "Paper Pages or Glowing Screens?",
        [
            {
                "id": "p1",
                "text": "Walk into any Shanghai metro car today and you will see passengers reading on phones or e-readers. [e1:A recent survey of 800 middle school students in Shanghai showed that 62% prefer paper books for bedtime stories, [g:while] 74% use digital apps to look up new words during homework.]",
            },
            {
                "id": "p2",
                "text": "[e2:Paper books have clear advantages. Without pop-up messages, readers can focus deeply and remember plot details better.] [e3:However, e-readers are super portable—one slim device can hold over 2,000 books in a backpack without adding heavy weight.]",
            },
            {
                "id": "p3",
                "text": "[e4:Dr. Zhou, a reading researcher, advises teenagers not to treat the two formats as rivals. \"Use digital tools for quick searching, and pick up a paper book [g:when] you want calm, deep thinking,\" she [s3:says].]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "According to the survey, why do 74% of the students use digital apps?",
                "options": [
                    "A. To read bedtime stories.",
                    "B. To look up new words during homework.",
                    "C. To chat with friends on the metro.",
                    "D. To buy cheaper paper books.",
                ],
                "answer": "B", "evidence_id": "e1", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "定位第 1 段数字 74%：74% use digital apps to look up new words during homework（做作业时查生词），与 B 完全一致。",
                "pitfall": "张冠李戴把 62% 对应的 bedtime stories 错选成 A！",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "What does the underlined word \"portable\" in Paragraph 2 most probably mean?",
                "options": [
                    "A. Easy to carry around.",
                    "B. Very expensive to repair.",
                    "C. Harmful to eyesight.",
                    "D. Hard to turn on.",
                ],
                "answer": "A", "evidence_id": "e3", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "破折号后直接解释词义：one slim device can hold over 2,000 books in a backpack without adding heavy weight（轻薄便携不占重量）→ Easy to carry around。",
                "pitfall": "遇到生词 portable 直接慌神瞎蒙，没看紧跟其后的破折号同位解释！",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "Why do paper books help readers remember plot details better?",
                "options": [
                    "A. Because they are heavier than e-readers.",
                    "B. Because they have no pop-up messages to distract readers.",
                    "C. Because they can look up words automatically.",
                    "D. Because they cost less money.",
                ],
                "answer": "B", "evidence_id": "e2", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "定位第 2 段：Without pop-up messages, readers can focus deeply and remember plot details better，对应 B。",
                "pitfall": "凭借生活常识主观脑补 D（价格便宜），原文根本没提价格！",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "What is Dr. Zhou's main suggestion to teenagers?",
                "options": [
                    "A. Stop using e-readers completely.",
                    "B. Only read paper books on the metro.",
                    "C. Combine both formats based on different reading needs.",
                    "D. Ask schools to ban digital dictionaries.",
                ],
                "answer": "C", "evidence_id": "e4", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "定位第 3 段周博士的话：不要把两者当对手，快查用数字工具、深度思考读纸书 → 根据需求结合使用（Combine both formats）。",
                "pitfall": "误选过于绝对的 A（Stop ... completely）或 B（Only ...），阅读主旨题最忌极端词！",
            },
        ],
        [
            ("第 1 步 · 数字/人名关键词回文定位", ["细节定位"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "用 74%、portable 后破折号、remember plot details、Dr. Zhou 四个定位锚，每题 10 秒锁定原句。",
             "4 题证据句 e1–e4 全部精准高亮"),
            ("第 2 步 · 排掉极端词与无中生有项", ["干扰项排雷"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "排除无中生有（cost less）与绝对词（completely / Only），选同义转述项。",
             "4 题全中：B / A / B / C"),
        ],
        "阅读理解猜词题有“三把万能钥匙”：看生词后面的破折号（—）、括号（()）或 or / such as 举例，答案 90% 就藏在后面那一句话里！",
    ),

    mk_passage_q(
        "E15_Q02", "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）", "阅读理解（单选）", 62,
        "2025 沪教八上 · 阅读理解（U3 好奇心与少年发明家）",
        "阅读理解",
        "The Boy Who Listened to Raindrops",
        [
            {
                "id": "p1",
                "text": "[e1:Fourteen-year-old Chen Yu never thought a noisy rainy night would lead to an invention. One evening, he couldn't sleep [g:because] rainwater kept dripping loudly onto the metal window box outside.]",
            },
            {
                "id": "p2",
                "text": "[e2:Instead of complaining, Chen asked a curious question: \"Can these falling drops generate tiny amounts of electricity?\"] Over the next three weekends, he tested sponges, rubber mats, and recycled plastic sheets in his balcony lab. [e3:His first four models failed completely, yet he wrote down every test result neatly in a notebook.]",
            },
            {
                "id": "p3",
                "text": "[e4:On his fifth try, a small piezo sensor under a flexible plastic sheet lit up three LED bulbs during a heavy shower. Now he wants [g:to improve] the device so community gardens can power small path lights for free.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "What sparked Chen Yu's idea for the invention?",
                "options": [
                    "A. A science movie he watched at school.",
                    "B. Rainwater dripping loudly onto a metal window box at night.",
                    "C. A broken LED lamp in his bedroom.",
                    "D. His physics teacher's homework.",
                ],
                "answer": "B", "evidence_id": "e1", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "第 1 段明确交代：雨夜雨水滴落在金属窗台箱上的响声让他睡不着，由此萌生了发明灵感，选 B。",
                "pitfall": "误把第 3 段才出现的 LED bulbs 当成灵感来源。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "Which word best describes Chen Yu when he heard the noisy rain?",
                "options": ["A. Impatient", "B. Curious", "C. Careless", "D. Shy"],
                "answer": "B", "evidence_id": "e2", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "第 2 段：Instead of complaining, Chen asked a curious question（没有抱怨，而是提出一个充满好奇心的问题），选 B。",
                "pitfall": "看到 couldn't sleep 就主观以为他不耐烦（Impatient），忽略了 Instead of complaining。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "How many failed tries did Chen Yu have before his device lit up the LED bulbs?",
                "options": ["A. Three", "B. Four", "C. Five", "D. Six"],
                "answer": "B", "evidence_id": "e3", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "审题看清问的是 failed tries（失败次数）：第 2 段写明 His first four models failed completely，第 5 次成功，故失败次数为 4 次（B）。",
                "pitfall": "看到 On his fifth try 不看清题目问的是“失败了几次”就选了 Five！",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "What is Chen Yu's next goal for his invention?",
                "options": [
                    "A. To sell the notebooks online.",
                    "B. To stop rainwater from hitting metal windows.",
                    "C. To help power small path lights in community gardens.",
                    "D. To build a bigger balcony lab.",
                ],
                "answer": "C", "evidence_id": "e4", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "末句明确说明：improve the device so community gardens can power small path lights for free，选 C。",
                "pitfall": "误选细节片面的 B。",
            },
        ],
        [
            ("第 1 步 · 避开数字题“偷换问法”", ["审题标重点"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "第 (3) 题问 failed tries（4 次），不是第几次成功（fifth）！",
             "精准避坑选 B"),
            ("第 2 步 · 人物性格题找原文动作证据", ["性格推断"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "asked a curious question + wrote down every test result neatly → Curious & patient。",
             "4 题全中：B / B / B / C"),
        ],
        "做人物故事阅读时，数字题一定要圈出问题里的形容词（failed / total / successful），性格题一定要回原文找动作证据，绝不靠自己脑补！",
    ),

    mk_passage_q(
        "E15_Q03", "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）", "阅读理解（单选）", 63,
        "2025 沪教八上 · 阅读理解（U6 2050 绿色交通）",
        "阅读理解",
        "Smart Streets of 2050",
        [
            {
                "id": "p1",
                "text": "What will commuting to school look like in 2050? [e1:Urban planners predict that driverless electric pods will replace most private petrol cars, making city air much cleaner and streets far quieter.]",
            },
            {
                "id": "p2",
                "text": "[e2:Even bike lanes are getting smarter. Solar tiles built into the road surface will collect sunlight during the day and glow gently at night, guiding cyclists safely home.] [e3:Special sensors along the lanes will also warn riders [g:if] a pedestrian steps out suddenly.]",
            },
            {
                "id": "p3",
                "text": "[e4:Still, experts remind us that technology alone cannot solve traffic jams. [g:Unless] citizens choose shared transport and follow road rules, even the smartest street will become crowded again.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "What benefit will driverless electric pods bring to cities in 2050?",
                "options": [
                    "A. Cleaner air and quieter streets.",
                    "B. Wider petrol stations.",
                    "C. Free bicycles for every student.",
                    "D. Faster underground subways.",
                ],
                "answer": "A", "evidence_id": "e1", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "第 1 段原句：making city air much cleaner and streets far quieter，直接对应 A。",
                "pitfall": "没回文核对而误选 C 或 D。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "How will solar tiles on bike lanes help cyclists at night?",
                "options": [
                    "A. By warming up their bikes.",
                    "B. By glowing gently to guide them safely.",
                    "C. By stopping pedestrians from crossing.",
                    "D. By charging their school tablets.",
                ],
                "answer": "B", "evidence_id": "e2", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "第 2 段：glow gently at night, guiding cyclists safely home，对应 B。",
                "pitfall": "混淆太阳能地砖（glow gently）与传感器（warn riders）的不同功能。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "What will the sensors along the bike lanes do when a pedestrian steps out suddenly?",
                "options": [
                    "A. Turn off the road lights.",
                    "B. Take a photo of the pedestrian.",
                    "C. Warn the cyclists.",
                    "D. Call the police automatically.",
                ],
                "answer": "C", "evidence_id": "e3", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "第 2 段末句：warn riders if a pedestrian steps out suddenly（提醒骑车人），riders 同义替换为 cyclists，选 C。",
                "pitfall": "不认识同义替换 riders = cyclists。",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "What is the main message of the last paragraph?",
                "options": [
                    "A. Smart streets will never have traffic jams.",
                    "B. Shared transport is too slow for 2050.",
                    "C. Technology must work together with citizens' good habits.",
                    "D. Experts do not support electric pods.",
                ],
                "answer": "C", "evidence_id": "e4", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "末段 Still 转折点题：单靠科技解决不了堵车，除非市民选择共享出行并遵守交规 → 科技必须与好习惯配合，选 C。",
                "pitfall": "忽略末段开头转折词 Still，以为全文都在一味吹捧高科技。",
            },
        ],
        [
            ("第 1 步 · 识别高频同义替换", ["同义映射"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "riders ↔ cyclists；technology alone cannot solve + Unless citizens choose... ↔ work together with citizens' good habits。",
             "精准命中主旨与细节"),
            ("第 2 步 · 盯紧末段转折词 Still / However", ["段落主旨"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "科普说明文的作者态度与主旨，90% 藏在末段 Still / However 后面！",
             "4 题全中：A / B / C / C"),
        ],
        "科普类阅读最常考两件事：① 同义替换（riders → cyclists）；② 末段转折词（Still / However / Yet）后面的理性观点，永远别选极端选项！",
    ),

    mk_passage_q(
        "E15_Q04", "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）", "信息匹配（五选四）", 64,
        "2025 沪教八上 · 信息匹配新题型（校园社团匹配）",
        "信息匹配",
        "Match Four Students to the Best School Clubs",
        [
            {
                "id": "p1",
                "text": "Below are five weekend clubs at Sunshine Middle School:\n[e1:[A] Eco-Water Lab: Test pond water samples and design mini rainwater filters every Saturday morning.]\n[e2:[B] Oral English Theatre: Practise everyday dialogues and act out short teamwork plays on stage.]",
            },
            {
                "id": "p2",
                "text": "[e3:[C] Shanghai Heritage Walk: Visit old shikumen lanes, interview local seniors, and compare old photos with today's city.]\n[e4:[D] Future Makers Club: Build simple 2050 smart-home models using safe sensors and 3D-printed parts.]\n[E] Chess Masters: Improve quiet thinking skills through classic board games.",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "Mei loves protecting rivers and wants to learn how to filter dirty water with simple tools.",
                "options": ["A. Eco-Water Lab", "B. Oral English Theatre", "C. Shanghai Heritage Walk", "D. Future Makers Club", "E. Chess Masters"],
                "answer": "A", "evidence_id": "e1", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "关键词匹配：protecting rivers + filter dirty water ↔ Eco-Water Lab（Test pond water samples / rainwater filters），选 A。",
                "pitfall": "盲目只看一个词而不核对全部需求。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "Jason is shy when speaking English and hopes to practise real-life dialogues with teammates.",
                "options": ["A. Eco-Water Lab", "B. Oral English Theatre", "C. Shanghai Heritage Walk", "D. Future Makers Club", "E. Chess Masters"],
                "answer": "B", "evidence_id": "e2", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "关键词匹配：speaking English + real-life dialogues + teammates ↔ Oral English Theatre（everyday dialogues / teamwork plays），选 B。",
                "pitfall": "误选安静下棋的 E。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "Grace is doing a project on how Shanghai's streets changed over the past forty years.",
                "options": ["A. Eco-Water Lab", "B. Oral English Theatre", "C. Shanghai Heritage Walk", "D. Future Makers Club", "E. Chess Masters"],
                "answer": "C", "evidence_id": "e3", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "关键词匹配：Shanghai's streets changed over forty years ↔ Shanghai Heritage Walk（old shikumen lanes / compare old photos with today），选 C。",
                "pitfall": "看到 city/home 就误选了讲未来 2050 的 D。",
            },
            {
                "id": 4, "label": "第 (4) 题", "prompt": "Kevin dreams of designing smart lamps and automatic doors for homes in 2050.",
                "options": ["A. Eco-Water Lab", "B. Oral English Theatre", "C. Shanghai Heritage Walk", "D. Future Makers Club", "E. Chess Masters"],
                "answer": "D", "evidence_id": "e4", "kp": "8.2", "kp_name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
                "explain": "关键词匹配：smart lamps / homes in 2050 ↔ Future Makers Club（2050 smart-home models / sensors），选 D。",
                "pitfall": "信息匹配最怕粗心串行涂错字母。",
            },
        ],
        [
            ("第 1 步 · 划出每人 2 个核心需求词", ["双向对焦"], "8.2", "阅读理解（细节定位·词义推断·信息匹配 A–F）",
             "Mei(filter water) / Jason(dialogues) / Grace(past 40 years) / Kevin(2050 smart-home)。",
             "一对一秒配 A / B / C / D"),
        ],
        "信息匹配是整张卷子最稳的“白送分”：先圈出每个人的 2 个需求关键词，再去左文找同义对应，配完一个划掉一个选项绝不看串行！",
    ),

    # ===================== 8.3 阅读回答问题（含开放压轴问，4 套双栏语篇）=====================
    mk_passage_q(
        "E16_Q01", "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）", "阅读回答问题", 65,
        "2025 沪教八上 · 阅读回答问题（U5 团队合作 + 开放压轴问）",
        "阅读回答问题",
        "The Shared Umbrella Bridge",
        [
            {
                "id": "p1",
                "text": "[e1:Last Tuesday afternoon, an unexpected downpour hit Huaihai Middle School just as the dismissal bell rang.] Many eighth-graders rushed to the gate without umbrellas and stood anxiously under the narrow roof.",
            },
            {
                "id": "p2",
                "text": "[e2:Seeing the crowd, Class 8B's monitor, Lin Hao, quickly ran back to the classroom and brought out twelve shared yellow umbrellas from their class locker.] [e3:He asked six classmates to stand in a line from the gate to the bus stop, forming a bright \"umbrella bridge\" so younger students could walk safely to the buses without getting wet.]",
            },
            {
                "id": "p3",
                "text": "[e4:Twenty minutes later, the rain slowed down. Although Lin Hao and his teammates got their shoes soaked, everyone smiled proudly when parents clapped and thanked them.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "Did the downpour hit the school before the dismissal bell rang? (一般疑问句)",
                "options": [],
                "answer": "No, it didn't.",
                "evidence_id": "e1", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e1：just as the dismissal bell rang（正好在放学铃响时），并非铃响之前（before），故作否定简答 No, it didn't.（问 Did，答 didn't！）。",
                "pitfall": "没看清题目偷换了 before，错答 Yes, it did；或写成 No, it wasn't（助动词不一致）。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "Where did Lin Hao get the twelve shared yellow umbrellas?",
                "options": [],
                "answer": "From their class locker. / He got them from their class locker.",
                "evidence_id": "e2", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e2：from their class locker。问 Where 时简答务必带齐介词 From，若写完整句动词用过去式 got。",
                "pitfall": "简答漏掉介词 From 直接写 their class locker，上海中考/期末阅卷扣 0.5–1 分！",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "Why did Lin Hao and his classmates form an \"umbrella bridge\"?",
                "options": [],
                "answer": "Because they wanted younger students to walk safely to the buses without getting wet. / To help younger students walk safely to the buses without getting wet.",
                "evidence_id": "e3", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e3：so younger students could walk safely to the buses without getting wet。问 Why 可用 Because + 完整句 或 To + 动词原形 作答。",
                "pitfall": "直接照抄原文 so 开头（不能用 So ... 直接回答 Why！）。",
            },
            {
                "id": 4, "label": "第 (4) 题 ★开放压轴问", "prompt": "What do you think of Lin Hao and his teammates? Give one reason. (2 分)",
                "options": [],
                "answer": "I think they are very helpful and teamwork-spirited, because they worked together in the heavy rain to keep younger students dry even though their own shoes got soaked.",
                "evidence_id": "e4", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "开放压轴 2 分模板 = 明确评价词（helpful / warm-hearted / responsible）+ because 结合原文具体事例（撑伞桥护送低年级同学、鞋子湿透依然开心）。",
                "pitfall": "只写一个词 Good / Helpful 没给理由，只拿 1 分甚至 0 分；或者写理由时漏掉三单/过去时拼写错扣语法分。",
            },
        ],
        [
            ("第 1 步 · 核对 4 类问法的答句格式", ["格式定分"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "Did 问 → Yes/No, it didn't；Where 问 → 带介词 From...；Why 问 → Because.../To...（禁 So 开头！）。",
             "前 3 题格式零扣分"),
            ("第 2 步 · 开放压轴问套用“观点 + because 理由”公式", ["开放压轴模板"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "I think they are + 形容词, because + 原文具体行动（严查时态与拼写）。",
             "稳拿 2 分满分"),
        ],
        "阅读回答问题丢分 80% 不在看不懂，而在“答非所问格式错”：问 Where 带介词、问 Why 用 Because/To 禁抄 so、压轴开放问必写「观点 + because + 理由」！",
    ),

    mk_passage_q(
        "E16_Q02", "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）", "阅读回答问题", 66,
        "2025 沪教八上 · 阅读回答问题（U2 数字断网挑战）",
        "阅读回答问题",
        "A 48-Hour Screen-Free Weekend",
        [
            {
                "id": "p1",
                "text": "[e1:To help students reduce eye strain, Sunshine Middle School invited eighth-graders to try a 48-hour screen-free weekend last month.] Over 120 families signed up willingly.",
            },
            {
                "id": "p2",
                "text": "[e2:On Saturday morning, fourteen-year-old Leo felt bored at first [g:because] he couldn't check his game updates or short videos.] [e3:However, after lunch, he helped his grandfather repair an old wooden birdcage and played badminton with his neighbours for two hours.]",
            },
            {
                "id": "p3",
                "text": "[e4:\"Time actually felt slower and richer without a phone in my hand,\" Leo wrote in his reflection. \"I plan [g:to keep] every Sunday afternoon screen-free from now on.\"]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "Why did Sunshine Middle School organize the screen-free weekend?",
                "options": [],
                "answer": "To help students reduce eye strain.",
                "evidence_id": "e1", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位首句：To help students reduce eye strain（为了帮学生缓解视疲劳），直接用 To do 精准作答。",
                "pitfall": "直接抄一整段无关句子导致重点模糊。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "How did Leo feel on Saturday morning at first?",
                "options": [],
                "answer": "He felt bored. / Bored.",
                "evidence_id": "e2", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e2：felt bored at first，答 He felt bored.（注意过去时 felt）。",
                "pitfall": "拼错成 boring（修饰事物）而非 bored（修饰人感到无聊）。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "How long did Leo play badminton with his neighbours?",
                "options": [],
                "answer": "For two hours.",
                "evidence_id": "e3", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e3：for two hours。问 How long 简答必带介词 For，写 For two hours。",
                "pitfall": "漏掉介词 For 或抄错成 48 hours（那是整个活动的时长）。",
            },
            {
                "id": 4, "label": "第 (4) 题 ★开放压轴问", "prompt": "Would you like to join a screen-free weekend? Why or why not? (2 分)",
                "options": [],
                "answer": "Yes, I'd love to, because it can give my eyes a rest and let me spend more quality time doing sports or chatting with my family.",
                "evidence_id": "e4", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "先正面表态（Yes, I'd love to / No, I wouldn't），再用 because 给出 1–2 条贴合主题的健康理由，语法无误即拿满分。",
                "pitfall": "只答 Yes 没写 Why，或者句子里漏掉主语。",
            },
        ],
        [
            ("第 1 步 · 精准核对问句人称与词形", ["细节与词形"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "人感到无聊用 bored；How long 简答带 For；问学校目的直接答 To help...。",
             "前 3 题干净拿满"),
            ("第 2 步 · 开放问正面表态 + because", ["满分句型"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "Yes, I'd love to, because it helps me rest my eyes and enjoy real-life hobbies.",
             "开放压轴稳拿 2 分"),
        ],
        "问 Would you like to ...? 的开放题，记住黄金万能开头：「Yes, I'd love to, because it can help me ... and ...」，既符合英语习惯又绝对不超纲！",
    ),

    mk_passage_q(
        "E16_Q03", "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）", "阅读回答问题", 67,
        "2025 沪教八上 · 阅读回答问题（U1 屋顶雨水收集）",
        "阅读回答问题",
        "Rainwater Gardens on the Roof",
        [
            {
                "id": "p1",
                "text": "[e1:In a crowded neighbourhood in Pudong, residents turned an empty flat roof into a green rainwater garden two years ago.]",
            },
            {
                "id": "p2",
                "text": "[e2:Whenever it rains, wide pipes lead rainwater from the roof into three large underground tanks instead of letting it run into the street drains.] [e3:After simple sand-and-gravel filtering, volunteers use the stored water to clean the yard and water over 60 potted plants.]",
            },
            {
                "id": "p3",
                "text": "[e4:Not only does the garden save nearly 40% of the building's outdoor water bill, but it also keeps the top-floor apartments three degrees cooler in July.]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "When did the residents build the rooftop rainwater garden?",
                "options": [],
                "answer": "Two years ago.",
                "evidence_id": "e1", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位首句：two years ago，直接简答 Two years ago.（注意句首大写与句号）。",
                "pitfall": "误答地点 in Pudong（看错了 When 和 Where！）。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "How many underground tanks store the rainwater?",
                "options": [],
                "answer": "Three. / Three large underground tanks.",
                "evidence_id": "e2", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e2：into three large underground tanks，答 Three. 简洁明了。",
                "pitfall": "看错数字写成 60（那是盆栽植物数）或 40%。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "What do volunteers use the filtered rainwater to do?",
                "options": [],
                "answer": "They use it to clean the yard and water over 60 potted plants.",
                "evidence_id": "e3", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e3：to clean the yard and water over 60 potted plants，两个用途必须答全！",
                "pitfall": "只答了浇花漏了扫洗院子（clean the yard），扣一半分！",
            },
            {
                "id": 4, "label": "第 (4) 题 ★开放压轴问", "prompt": "What other small action can you take at home to save water? (2 分)",
                "options": [],
                "answer": "I can turn off the tap while brushing my teeth and reuse the water from washing vegetables to water my balcony plants.",
                "evidence_id": "e4", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "结合 Unit 1 节水主题给出 1–2 个具体可行的居家节水行动（关水龙头/淘米洗菜水浇花/淋浴代替泡澡），且顺手用上 while 或 to do！",
                "pitfall": "写得太虚（如 I will save water），没有给出具体动作（action）。",
            },
        ],
        [
            ("第 1 步 · 警惕并列信息只答一半", ["信息完整性"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "原文有 and 连接两个用途（clean the yard AND water potted plants），必须成双抄全。",
             "第 (3) 题不丢半分"),
            ("第 2 步 · 开放建议题写“具体动作”", ["具体落地"], "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板",
             "用具体动词短语（turn off the tap while brushing teeth / reuse water to water plants）直接得分。",
             "开放压轴稳拿 2 分"),
        ],
        "凡是阅读回答问题原文里出现「A and B」两个并列点，千万别只抄 A 忘了 B——那是阅卷老师最爱设的 1 分/半分解题点！",
    ),

    mk_passage_q(
        "E16_Q04", "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）", "阅读回答问题", 68,
        "2025 沪教八上 · 阅读回答问题（U4 老手艺与新传承）",
        "阅读回答问题",
        "Paper-Cutting Meets Digital Design",
        [
            {
                "id": "p1",
                "text": "[e1:For over fifty years, Master Wu [s3:loved] cutting traditional red lanterns and zodiac animals out of thin paper by hand.] [e2:Ten years ago, however, very few young people visited his tiny shop, and he worried the art might disappear.]",
            },
            {
                "id": "p2",
                "text": "[e3:Everything changed [g:when] his granddaughter, an art student, scanned his hand-cut patterns into her computer and turned them into cute phone stickers and glowing bookmarks.]",
            },
            {
                "id": "p3",
                "text": "[e4:Today, over 300 students sign up for Master Wu's weekend workshops every term. \"Old crafts do not fade [g:if] we invite young ideas in,\" Master Wu [s3:smiles].]",
            },
        ],
        [
            {
                "id": 1, "label": "第 (1) 题", "prompt": "What did Master Wu cut out of thin paper by hand?",
                "options": [],
                "answer": "Traditional red lanterns and zodiac animals.",
                "evidence_id": "e1", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e1：traditional red lanterns and zodiac animals，并列两项写全。",
                "pitfall": "漏掉后半项 zodiac animals。",
            },
            {
                "id": 2, "label": "第 (2) 题", "prompt": "Why did Master Wu worry ten years ago?",
                "options": [],
                "answer": "Because very few young people visited his tiny shop and he worried the art might disappear.",
                "evidence_id": "e2", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "定位 e2：很少有年轻人逛他的小店，担心这门手艺消失，用 Because 引导回答。",
                "pitfall": "没用 Because 开头或漏掉动词过去式 visited。",
            },
            {
                "id": 3, "label": "第 (3) 题", "prompt": "How did Master Wu's granddaughter help save his craft?",
                "options": [],
                "answer": "By scanning his hand-cut patterns into her computer and turning them into phone stickers and glowing bookmarks.",
                "evidence_id": "e3", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "问 How（通过什么方式），用 By + doing ... 或 She scanned ... and turned ... 完整回答均可。",
                "pitfall": "用 By 开头却忘了把后面的动词 scan/turn 改成动名词 scanning/turning！",
            },
            {
                "id": 4, "label": "第 (4) 题 ★开放压轴问", "prompt": "Do you agree with Master Wu's words in the last paragraph? Why? (2 分)",
                "options": [],
                "answer": "Yes, I agree with him, because combining traditional crafts with modern technology makes old culture more interesting and closer to young people.",
                "evidence_id": "e4", "kp": "8.3", "kp_name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
                "explain": "先明确回答 Yes, I agree with him，再用 because 解释传统手艺结合现代创意（phone stickers/bookmarks）能吸引年轻人，逻辑闭环！",
                "pitfall": "只抄吴师傅的原话没有用自己的语言说明理由。",
            },
        ],
        [
            ("第 1 步 · 问 How 答法二选一零语法错", ["问法精准"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "答方式要么「By + doing」，要么直接用完整句「She scanned ... and turned ...」（完整句更不容易漏改 -ing！）。",
             "前 3 题稳拿满分"),
            ("第 2 步 · 观点赞同题模板化输出", ["开放压轴"], "8.3", "阅读回答问题（细节作答 + 开放压轴问满分模板）",
             "Yes, I agree with him, because combining ... with ... makes ... more interesting.",
             "开放问轻松 2 分"),
        ],
        "答 How 提问时如果怕忘改 By + doing，直接写完整主谓句「She scanned ... and turned ...」最保险，既清晰又零语法失误！",
    ),

    # ===================== 8.4 听力理解策略（4 题）=====================
    mk_eng_q3(
        "E17_Q01", "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）", "听力策略（时间计算）", 69,
        "2025 沪教八上 · 听力数字时间加减陷阱",
        "【听力原文回放】\nW: Hurry up, Tom! The science museum closes at 5:00 p.m., and it takes 20 minutes to get there.\nM: Relax, Mom. It's only 3:45 p.m. now. We still have plenty of time.\nQuestion: What time is it now?\nA. 3:45 p.m.   B. 4:40 p.m.   C. 5:00 p.m.   D. 4:05 p.m.",
        "A",
        "对话出现三个数字（5:00 / 20 minutes / 3:45），问题精准锁在 What time is it NOW?",
        "听力时间题最爱放 3 个数字搅局：5:00 是闭馆时间，20 分钟是路程，3:45 才是现在的时刻（It's only 3:45 p.m. now）。",
        "选 A（3:45 p.m.）",
        "刚听到第一个数字 5:00 就急着勾选 C，或盲目拿 5:00 减 20 分钟算出 4:40（那是“最晚出发时间”，不是现在的时间）！",
        "听力放音前 5 秒先划选项，听见多个时间立刻在草稿纸写标签：「闭 5:00 / 路 20m / 现 3:45」，等问句一出秒对号！",
    ),
    mk_eng_q3(
        "E17_Q02", "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）", "听力策略（转折反转）", 70,
        "2025 沪教八上 · 听力 but/however 观点反转",
        "【听力原文回放】\nM: Are we going to practise the English play in the music room after school?\nW: We planned to use the music room, 【but】 Grade 9 is rehearsing there today, so Miss Li moved us to the school library.\nQuestion: Where will they practise the English play today?\nA. In the music room.   B. In the school library.   C. In the playground.   D. In Class 9.",
        "B",
        "前提 music room（原计划）+ 转折词 but + 真正落地地点 school library",
        "听力经典“先扬后抑/计划变更”陷阱：听见 but / however / actually / instead 时立刻竖起耳朵，真正答案 95% 在转折词后面！",
        "选 B（In the school library.）",
        "听到 music room 出现了两次，没听到 but 后面的变动就选了 A！",
        "听力铁律：「出现频率最高的不一定是答案，but / however 后面的新计划才是老大！」",
    ),
    mk_eng_q3(
        "E17_Q03", "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）", "听力策略（地点与人物推断）", 71,
        "2025 沪教八上 · 听力场景关键词推断",
        "【听力原文回放】\nW: Excuse me, I'd like to return these two books about future robots and borrow a magazine on water science.\nM: Sure. Please scan your student card here. Remember you can keep the magazine for two weeks.\nQuestion: Where does this dialogue most probably take place?\nA. In a bookstore.   B. In a library.   C. In a hospital.   D. At a bus stop.",
        "B",
        "场景特征词：return books / borrow a magazine / scan student card / keep for two weeks",
        "虽然对话从头到尾没说出 library 这个词，但 return / borrow / keep for two weeks（借还与借期）明确指向图书馆而非书店（bookstore 是买书 pay/price）。",
        "选 B（In a library.）",
        "听到 books 就条件反射选了 A（bookstore），忽略了是 borrow/return（免费借还）而不是 buy（买）！",
        "秒分图书馆与书店：library 听见 borrow / return / student card；bookstore 听见 buy / yuan / discount！",
    ),
    mk_eng_q5(
        "E17_Q04", "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）", "听力策略（短文填词复查）", 72,
        "2025 沪教八上 · 听短文填词“听前预测 + 听后三查”",
        "【听短文填词策略实战】\n预读题卡：Our Green Week starts on (1) ______ 15th. Every student should bring a (2) ______ bottle to school and save at least (3) ______ cups of water daily.\n【原文节选】Our Green Week starts on November 15th. Every student should bring a reusable bottle to school and save at least five cups of water daily.\n请写出三空标准答案并说明听后复查重点。",
        "(1) November; (2) reusable; (3) five / 5",
        [
            "第 (1) 空后接日期 15th → 听前即可预测必填【月份（首字母大写！）】",
            "第 (2) 空在 a 与 bottle 之间 → 听前预测必填【形容词】修饰水瓶",
            "第 (3) 空在 at least 与复数 cups 之间 → 听前预测必填【大于 1 的基数词】",
        ],
        [
            ("第 1 步 · 听前 10 秒预判词性", ["条件 1", "条件 2", "条件 3"], "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）",
             "未放音先标号：(1) 月份大写，(2) 形容词，(3) 数字，听时像雷达一样精准抓词。",
             "听音命中率飙升"),
            ("第 2 步 · 听后 5 秒三查防冤枉分", ["条件 1", "条件 2"], "8.4", "听力理解策略（预读预测·数字时间·转折陷阱）",
             "一查月份/星期首字母大写（November 绝不小写）；二查名词单复数与动词三单；三查拼写无缺字母（reusable）。",
             "(1) November (2) reusable (3) five"),
        ],
        "上海听力填词满分闭环：听前 10 秒标词性 → 听时先记缩写（Nov. / 5）→ 停顿 5 秒补全拼写与大写/单复数！",
        "听对了词却因为 november 没大写、或把数字拼错丢掉整空分！",
        "第一遍来不及拼全长词别停笔发呆，先写首三字母（Nov / reu）接着听下一句，第二遍再补全！",
    ),

    # ===================== 9.1 期末写作 ①：畅想未来（2050/2055）与数字生活（4 题）=====================
    mk_eng_q5(
        "E18_Q01", "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板", "期末写作审题", 73,
        "2025 沪教八上 · 写作 ① 审题四要素（Life in 2050）",
        "【上海 2025–2026 期末高频真题型】Write at least 60 words on the topic \"My Ideal Life in 2050\"（畅想 2050 年的理想生活）。\n以下哪项审题规划【完全符合】上海八上满分要求且 0 超纲？\nA. 全文用一般过去时回忆 2050 年，写 50 词左右。\nB. 主体用一般将来时（will do）分学习/生活/交通三点展开，顺手嵌入 if 主将从现与 although 句型，写 75–85 词。\nC. 全篇盲目堆砌九年级高阶超纲长难句，不管拼写与时态对错。\nD. 只写 1 句话“未来很好”，其余全抄阅读理解原文。",
        "B",
        [
            "题目时间 2050 锁定主导时态：一般将来时（will do / there will be）",
            "词数底线：至少 60 词，拿高分黄金区间为 75–90 词，三段结构清晰",
            "加分语法：严锁八上核心句型（if 主将从现 + although/because + It is adj. to do）",
        ],
        [
            ("第 1 步 · 锁定主体时态与词数", ["条件 1", "条件 2"], "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板",
             "畅想 2050 必须以 will do / there will be 为主线；词数 75–85 词最稳，既不缺字又不因写太长增加语法错。",
             "排除 A（时态和词数全错）"),
            ("第 2 步 · 嵌入八上高分句型", ["条件 3"], "6.1", "Unit 6 条件状语从句（if / unless 主将从现）",
             "用好八上 if / although / to do 即可稳拿内容与语言一类卷，绝不盲目堆砌易错长难句。",
             "选 B"),
        ],
        "上海八上 2050 未来生活作文三段铁律：开头引出向往 + 中间两到三个切面（学习/居家/环保交通）+ 结尾 if 主将从现表决心！",
        "最容易掉档的错误：写着写着把 will 丢了全变成一般现在时，或 there will be 误写成 there will have！",
        "绝对警报：「将来会有」永远是「There will be ...」，打死不能写成 There will have！",
    ),
    mk_eng_q3(
        "E18_Q02", "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板", "作文金句升级", 74,
        "2025 沪教八上 · 未来主题基础句升级",
        "【作文句子升级】把平淡基础句“In 2050, smart robots will help us. Life will be easy.”升级为上海期末一类卷亮眼句（要求用上 Unit 6 或 Unit 3 语法，且 0 语法错误），最合适的是：\nA. In 2050, smart robots will help us do housework so that we will have more free time to explore our hobbies.\nB. In 2050, smart robots help us doing housework, and there will have easy life.\nC. Because smart robots will help us, so our life will become very easily.\nD. If smart robots will help us, we are having an easy life.",
        "A",
        "逐项排雷：B 错用 help doing 和 there will have；C 错用 Because...so 和 become easily；D 错用 if + will",
        "A 项精准运用 help sb. do sth. + so that 目的状语从句 + 不定式 to explore，语法零失误且内容丰满地道。",
        "选 A",
        "作文里最怕自己“凭感觉造长句”踩进 Because...so、there will have、if+will 三大雷区！",
        "背下这句万能升级模板直接套用：「... will help us do ..., so that we can have more time to ...」！",
    ),
    mk_eng_q3(
        "E18_Q03", "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板", "数字生活辩证句", 75,
        "2025 沪教八上 · 数字生活正反观点金句",
        "【数字生活主题写作用句】写“虽然智能手机带来很多便利，但我们应该合理控制屏幕时间”时，下列哪句最地道、零超纲且稳拿高分？\nA. Although smartphones bring us great convenience, but we should control our screen time wisely.\nB. Although smartphones bring us great convenience, we should still control our screen time wisely.\nC. Smartphones bring us convenient, though we should controlling our screen time.\nD. Smartphones brings us great convenience, so we shouldn't control screen time.",
        "B",
        "Unit 4 让步句型（although 不与 but 连用）+ 词性正确（名词 convenience）+ 主谓一致（smartphones bring）",
        "B 项无 but 冲突、smartphones 复数配 bring、great convenience 词性准确、should control 原形无误，是标准一类卷金句。",
        "选 B",
        "A 踩 although+but 雷；C 踩词性 convenient 和 should controlling 雷；D 踩复数主语加 s 雷！",
        "写科技/数字/AI 类作文，只要亮出「Although ... brings us great convenience, we should use it wisely.」立刻显高级！",
    ),
    mk_eng_q5(
        "E18_Q04", "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板", "作文结尾升华", 76,
        "2025 沪教八上 · 2050 结尾主将从现点睛",
        "请用括号内给出的条件连词，把下面这句“2050 未来生活”作文结尾译成一类卷满分收尾句：\n如果从现在开始努力学习，我相信我们的梦想在 2050 年一定会实现。(if, come true)",
        "If we study hard from now on, I believe our dreams will surely come true in 2050.",
        [
            "条件从句：If we study hard from now on（主将从现，绝不加 will！）",
            "主句：I believe our dreams will surely come true in 2050（将来时 will come true）",
        ],
        [
            ("第 1 步 · 套用主将从现收尾骨架", ["条件 1"], "6.1", "Unit 6 条件状语从句（if / unless 主将从现）",
             "写稳条件前半句：If we study hard from now on,",
             "从句无 will 零失误"),
            ("第 2 步 · 衔接梦想成真亮眼短语", ["条件 2"], "9.1", "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板",
             "用高频加分短语 come true：I believe our dreams will surely come true in 2050.",
             "满分万能收尾句完成！"),
        ],
        "未来/梦想主题万能压轴收尾：If we study hard from now on, I believe our dreams will surely come true in 2050.",
        "把 come true 错拼成 comes true（will 后要原形）或把 from now on 错写成 from now。",
        "把这句结尾背进脑子，无论题目考 2050、2055 还是 My Dream Job，结尾 5 秒默写拿满分！",
    ),

    # ===================== 9.2 期末写作 ②：团队合作与难忘经历记叙文（4 题）=====================
    mk_eng_q5(
        "E19_Q01", "9.2", "期末写作 ②：团队合作与难忘经历记叙文模板", "记叙文时态护栏", 77,
        "2025 沪教八上 · 写作 ② 记叙文时态一致急救",
        "【记叙文常见丢分诊所】下面是一位八年级同学写《一次难忘的团队合作》的片段，请找出并改正其中的 3 处典型扣分错：\n\"Last month, our team joins a science model contest. Everyone feel nervous at first, and we didn't knew how to start.\"",
        "joins → joined; feel → felt; knew → know",
        [
            "时间锚点 Last month 锁死全文主体为【一般过去时】",
            "句 1 joins（误用一般现在时）与句 2 feel（既漏过去时又漏三单）均时态串台",
            "句 3 didn't knew（过去助动词 didn't 后动词必须现原形！）",
        ],
        [
            ("第 1 步 · 统一拉回一般过去时", ["条件 1", "条件 2"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "讲上个月的经历，joins → joined，feel → felt。",
             "修正 2 处时态串台"),
            ("第 2 步 · 助动词照妖镜体检", ["条件 3"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "didn't 后面动词恢复原形：didn't knew → didn't know。",
             "3 处全改：joined / felt / know"),
        ],
        "记叙文（Last term / An Unforgettable Experience）动笔前在草稿纸顶行写两个大字「过去」，完稿后逐句只查所有动词！",
        "上海八上记叙文 70% 的语言扣分全来自“前面写过去式，写到第三句突然跳回一般现在时”！",
        "交卷前 10 秒专查动词：叙事主体全过去（was/were/did），结尾感悟切回现在（Now I understand that...）！",
    ),
    mk_eng_q3(
        "E19_Q02", "9.2", "期末写作 ②：团队合作与难忘经历记叙文模板", "叙事过渡词", 78,
        "2025 沪教八上 · 记叙文四段黄金连接词",
        "【记叙文行文逻辑】写一次难忘的团队项目经历时，为了让故事起承转合清晰流畅，最地道的“遇到困难 → 转机合作 → 最终收获”连接词组合是：\nA. At first ... → However, ... → Finally, ...\nB. Because ... → So ... → But ...\nC. Yesterday ... → Tomorrow ... → Everyday ...\nD. First ... → And ... → And ...",
        "A",
        "叙事黄金三阶：起（At first 遇困）→ 转（However / Soon 协作破局）→ 合（Finally / In the end 收获成长）",
        "At first / However / Finally 是阅卷老师一眼就能看到的清晰逻辑路标，彻底告别满篇 and 流水账。",
        "选 A",
        "整篇作文从头到尾用 and ... and ... and ... 连接，层次不清只能拿二类卷。",
        "记叙文三段路标背死：「At first, we faced a big challenge. → However, we didn't give up and worked together. → Finally, we made it!」",
    ),
    mk_eng_q3(
        "E19_Q03", "9.2", "期末写作 ②：团队合作与难忘经历记叙文模板", "团队主题金句", 79,
        "2025 沪教八上 · Unit 5 团队精神高分感悟句",
        "【团队合作作文结尾感悟】以下哪句最适合作为 Unit 5 团队合作记叙文的收尾升华句（兼顾谚语感与八上语法）？\nA. Many hands make light work. Through this experience, I truly understood the power of teamwork.\nB. Teamwork is very good and I like it very much.\nC. Because we worked together, so we are very happy today.\nD. Nobody can wins the match alone without help.",
        "A",
        "A 项融合经典谚语 Many hands make light work（众人拾柴火焰高）+ Through this experience, I truly understood...",
        "B 项过于口语平淡；C 项犯 because...so 禁忌；D 项情态动词 can 后误加 s（can wins ✕）。A 项地道精准，直接拉高印象分。",
        "选 A",
        "结尾胡乱拼长句反而出现 can wins 或 because...so 等硬伤。",
        "团队类作文两大必背谚语：① Many hands make light work.（众人拾柴火焰高）；② Teamwork makes the dream work.（协作圆梦）！",
    ),
    mk_eng_q5(
        "E19_Q04", "9.2", "期末写作 ②：团队合作与难忘经历记叙文模板", "叙事细节扩写", 80,
        "2025 沪教八上 · 记叙文“分工合作”高分扩写",
        "请用八上时间状语从句（while）把“分工合作”的中文构思译成一句高分叙事句，用于团队作文主体段：\n正当我在画海报的时候，我的搭档正在认真检查每一个英语句子。(while)",
        "While I was drawing the poster, my partner was carefully checking every English sentence.",
        [
            "两个延续性动作同时发生：While + 过去进行时, 另一过去进行时",
            "人称与 be 动词：I 配 was drawing，my partner（单数）配 was checking",
        ],
        [
            ("第 1 步 · 搭 While 双进行时框架", ["条件 1"], "1.1", "Unit 1 时间状语从句 (I)：when / while / as / before / after",
             "While + 主语1 + was/were doing, + 主语2 + was/were doing，瞬间展示画面感与语法功底。",
             "骨架确立"),
            ("第 2 步 · 核对细节与副词位置", ["条件 2"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "While I was drawing the poster, my partner was carefully checking every English sentence.",
             "满分细节句诞生！"),
        ],
        "记叙文主体段只要插进一句「While I was ..., my teammate was ...」，既有具体画面又亮出 Unit 1 核心语法！",
        "忘记 my partner 后用 was（漏写 be 动词直接写 checking）或忘记 every 后接单数 sentence。",
        "写“合作画面”必用 While 双进行时：一个在画/找资料，另一个在写/检查，画面感直接拿一类卷！",
    ),

    # ===================== 9.3 期末写作 ③：今昔对比与建议信 / 节水倡议书（4 题）=====================
    mk_eng_q3(
        "E20_Q01", "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板", "今昔对比时态", 81,
        "2025 沪教八上 · Unit 4 今昔对比双时态模板",
        "【今昔对比写作用句】写上海弄堂/校园的“今昔变化”时，最标准地展现「过去 vs 现在」双时态对比的高分句是：\nA. In the past, people used to wait in long lines for bus tickets, while today they can pay with a single scan.\nB. In the past, people use to wait in long lines, and today they paid with a scan.\nC. Ten years ago, our school has a small library, and now it had a digital one.\nD. Although the street was narrow in the past, but now it is very wide.",
        "A",
        "过去（In the past + used to / 过去式）对比现在（while today + 一般现在时/can do）",
        "A 项精准使用 used to do（过去常常）搭配对比连词 while（而现在）与一般现在时 can pay，时态界限如刀切般清晰！",
        "选 A",
        "B/C 均把过去时和现在时写反；D 踩了 although...but 雷区！",
        "今昔对比万能黄金句型：「In the past, ... used to ..., while today ... can ...」——一套下去稳拿语法亮点分！",
    ),
    mk_eng_q3(
        "E20_Q02", "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板", "倡议书提建议句型", 82,
        "2025 沪教八上 · 节水倡议书 / 建议信三连句型",
        "【节水倡议书 / 建议信】为了避免通篇反复用“We should ... We should ... We should ...”，下列哪组句型最适合用来分层写出三条建议？\nA. First, we should ... / Second, it is a good idea to ... / Finally, why not ...?\nB. First, we should ... / Second, we should ... / Third, we should ...\nC. First, do ... / Second, don't ... / Third, stop ...\nD. First, I think ... / Second, I think ... / Third, I think ...",
        "A",
        "三条建议用三种不同高级提建议句型（we should / It is a good idea to / Why not + 原形）",
        "A 项既有 First/Second/Finally 清晰条理，又在一篇文章里自然展示了 3 种提建议句型，阅卷老师给分极爽快！",
        "选 A",
        "全文清一色 We should 或生硬祈使句，语言单调缺乏句式变化。",
        "建议信/倡议书“三连绝招”背死：① First, we can/should ...；② Besides, it is a good idea to ...；③ Finally, why not ...?！",
    ),
    mk_eng_q5(
        "E20_Q03", "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板", "倡议书号召结尾", 83,
        "2025 沪教八上 · 节水倡议书结尾号召句",
        "请用括号提示短语，写一句适合放在《节约用水倡议书》末尾的高分号召句：\n让我们从今天开始行动起来！只要每个人尽自己的一份力，我们的城市就会变得更绿、更美。(take action, if)",
        "Let's take action from today! If everyone plays a part, our city will become greener and more beautiful.",
        [
            "祈使句号召：Let's take action from today!（让我们从今天起行动吧！）",
            "条件从句 + 三单：If everyone plays a part（everyone 三单必须用 plays！）",
            "主句将来时 + 比较级：our city will become greener and more beautiful",
        ],
        [
            ("第 1 步 · 响亮祈使号召开头", ["条件 1"], "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板",
             "用 Let's take action from today! 瞬间点题号召。",
             "前句完成"),
            ("第 2 步 · 接入 if 主将从现 + 三单检验", ["条件 2", "条件 3"], "6.1", "Unit 6 条件状语从句（if / unless 主将从现）",
             "If everyone plays a part, our city will become greener and more beautiful.（盯死 plays 的 -s！）。",
             "满分倡议结尾完成！"),
        ],
        "环保/节水/校园倡议书通用压轴结尾：Let's take action now! If everyone plays a part, our world will become greener and better.",
        "主语 everyone 漏写 plays 的 -s，或把 more beautiful 错写成 beautifuller。",
        "记住高分短语「play a part（尽一份力）」和「take action（采取行动）」，环保/志愿/校园倡议全能套！",
        extra_kps=[("6.1", "Unit 6 条件状语从句（if / unless 主将从现）"), ("0.1", "动词三单 -s/-es 与五大核心时态一致")],
    ),
    mk_eng_q5(
        "E20_Q04", "9.3", "期末写作 ③：今昔对比与建议信 / 节水倡议书模板", "考场 10 秒终检", 84,
        "2025 沪教八上 · 交卷前 10 秒终极防丢分清单",
        "【考场实战自检】写完 80 词期末英文作文后，花 10 秒做终检时，下面这位同学的句子里藏着 3 个上海初二最高频扣分点，请一一揪出改正：\n\"Every student have a duty to save water. Because fresh water is limited, so we mustn't to waste it.\"",
        "have → has; 删去 so（或删去 Because）; 删去 mustn't 后的 to（mustn't waste）",
        [
            "主语 Every student 为第三人称单数 → have 必须变 has",
            "Because 与 so 在同一句中不能连用（二选一，删掉 so！）",
            "情态动词 mustn't 后面接动词原形，绝不加 to（mustn't waste）",
        ],
        [
            ("第 1 步 · 查三单主谓一致", ["条件 1"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "Every student 为单数，把 have 改为 has。",
             "第 1 处：have → has"),
            ("第 2 步 · 查连词禁连红线", ["条件 2"], "5.1", "Unit 5 原因状语从句（because / since / as 与 because of）",
             "删掉 so，保留 Because fresh water is limited, we ...",
             "第 2 处：删 so"),
            ("第 3 步 · 查情态动词后现原形", ["条件 3"], "0.1", "动词三单 -s/-es 与五大核心时态一致",
             "mustn't 后去 to，改为 mustn't waste it。",
             "第 3 处：mustn't to waste → mustn't waste"),
        ],
        "考场交卷前 10 秒“四扫体检”：① 扫三单 -s/has；② 扫全篇时态一致；③ 扫 although/but 与 because/so 不连用；④ 扫 can/should/will/must/did 后用原形！",
        "很多同学内容写得很好，却因为这 3 类低级语法小错被扣掉 2–3 分，白白掉出高分段！",
        "记住：不追求写晦涩超纲难句，只要把这 4 项扫得干干净净，上海八上期末作文稳进一类卷！",
        extra_kps=[("0.1", "动词三单 -s/-es 与五大核心时态一致"), ("5.1", "Unit 5 原因状语从句（because / since / as 与 because of）")],
    ),
]
