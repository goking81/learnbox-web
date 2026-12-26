# -*- coding: utf-8 -*-
"""上海沪教新教材（五四学制）2024 · 八年级上英语 12 大高分专项与作文模型（含 36 道原创零超纲典例）。

三大模块全覆盖（通用面向全上海八上学生，同步直击句型转换、情景对话、中译英、三单时态与期末作文）：
- 语法防错与句型专项（E01–E06）：三单时态排雷、四大状语从句、不定代词、动词不定式、句型转换照妖镜、同义句与合并句子
- 交际、翻译与语篇专项（E07–E10）：情景补全对话、中译英四步积木、词性转换与语篇选词、阅读证据定位与回答问题
- 听力与期末作文专项（E11–E12）：纯离线精听陷阱拆解、期末作文 6 主题万能模板与金句套餐
"""
from __future__ import annotations

import json
from typing import Any, Dict, List


def _ex(num: str, stem: str, sol: Dict[str, Any]):
    return {"num": num, "stem": stem}, sol


def _mk_model(
    code: str,
    sort_order: int,
    name: str,
    grp: str,
    demo_key: str,
    demo_title: str,
    demo_hint: str,
    see: str,
    cond: str,
    infer: str,
    chain: str,
    like_txt: str,
    tip: str,
    start_txt: str,
    items: List[tuple],
) -> Dict[str, Any]:
    examples = []
    solutions = {}
    for idx, (ex_obj, sol_obj) in enumerate(items, 1):
        qid = f"{code}_E{idx}"
        examples.append({"qid": qid, "exam": f"上海新八上英语 · {name} 典例 {idx}", "section": ex_obj["num"], "stem": ex_obj["stem"]})
        solutions[qid] = sol_obj
    viz = {
        "mode": "english_lab",
        "demo_key": demo_key,
        "title": demo_title,
        "hint": demo_hint,
    }
    return {
        "code": code,
        "curriculum_key": "sh-hujiao-8a",
        "subject": "英语",
        "sort_order": sort_order,
        "name": name,
        "grp": grp,
        "see": see,
        "cond": cond,
        "infer": infer,
        "chain": chain,
        "like_txt": like_txt,
        "tip": tip,
        "start_txt": start_txt,
        "viz_json": json.dumps(viz, ensure_ascii=False),
        "examples_json": json.dumps(examples, ensure_ascii=False),
        "solutions_json": json.dumps(solutions, ensure_ascii=False),
    }


ENGLISH_8A_MODELS: List[Dict[str, Any]] = [
    # ===================== 板块一：语法防错与句型专项（E01–E06）=====================
    _mk_model(
        code="E01",
        sort_order=1,
        name="三单 -s/-es 与五大核心时态防粗心扫描",
        grp="语法防错与句型专项",
        demo_key="tense_s_scanner",
        demo_title="互动工坊 · 三单 -s/-es 与时态排雷雷达",
        demo_hint="点出每句的时间标志词与主语单复数，把“漏加 s / 时态漂移”彻底清零",
        see="语篇语法填空、动词适当形式填空、句型转换、翻译或作文中凡是出现动词的位置。",
        cond="① 一般现在时 + 第三人称单数主语（he/she/it/单数名/不可数/不定代词）必加 -s/-es；② 全文叙事保持时态统一；③ do/does/did/will/can 后一律现原形！",
        infer="先圈时间词（every day / yesterday / tomorrow / now / at 8 p.m. yesterday）或前后句动词定大时态 → 若为一般现在时立刻查主语是不是“单个他她它” → 最后查动词前有无照妖镜助动词！",
        chain="时间词/上下文定大时态 → 主语单复数判三单 → 查助动词/情态动词现原形 → 写出 0 粗心动词。",
        like_txt="Everyone knows / Water boils / He gets up and catches / Last night she went and bought。",
        tip="三大隐形三单主语最爱骗人：① everyone/nobody/something；② water/information/news 等不可数名词；③ 并列动词的第二个动词（gets up and goes）！",
        start_txt="动笔写任何动词前，拿笔先圈「主语」和「时间词」，强迫自己停 1 秒问：要不要加 -s？是不是过去式？",
        items=[
            _ex("典例 1", "用所给词的适当形式填空：Every morning, a smart robot ______ (check) the plants and ______ (water) them automatically.", {
                "ans": "checks; waters",
                "steps": [
                    "时间标志词 Every morning → 一般现在时；",
                    "主语 a smart robot 为第三人称单数 → 第一个动词 check 变 checks；",
                    "and 连接并列谓语共用同一三单主语，第二个动词 water 绝不能漏加 s → waters！",
                ],
            }),
            _ex("典例 2", "用所给词的适当形式填空：Everyone in our class ______ (hope) that our team will win, and nobody ______ (want) to give up.", {
                "ans": "hopes; wants",
                "steps": [
                    "复合不定代词 Everyone 与 nobody 作主语时，谓语动词永远用第三人称单数形式；",
                    "全句陈述现在普遍情况，用一般现在时 → hopes；wants。",
                ],
            }),
            _ex("典例 3", "单句改错：Yesterday evening, Tom didn't watched TV because he prepares for the English test.", {
                "ans": "didn't watched → didn't watch；prepares → prepared（或 was preparing）",
                "steps": [
                    "didn't 是过去时助动词照妖镜，后面实义动词必须现原形 → didn't watch；",
                    "句首时间词 Yesterday evening 锁定过去背景，后面从句时态必须统一为过去式 prepared 或过去进行时 was preparing！",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E02",
        sort_order=2,
        name="U1/U4/U5/U6 四大状语从句连词分诊与主将从现",
        grp="语法防错与句型专项",
        demo_key="clause_connector_lab",
        demo_title="互动工坊 · 四大状语从句连词分诊台",
        demo_hint="一键检测时间/让步/原因/条件从句连词配对，抓出中式双连词与从句误用 will",
        see="语篇语法选择、连词填空或句型合并题出现 when/while/until/as soon as/although/because/if/unless。",
        cond="① Although 不见 but；② Because 不见 so；③ 时间/条件从句表将来严守「主将从现」（从句绝不加 will，主语三单别忘 +s）；④ unless = if...not。",
        infer="先读前后两句逻辑关系（时间/转折让步/因果/假设条件）定连词大类 → 再查句中是否已有 but/so 排互斥 → 若表将来检查从句去 will 且保三单！",
        chain="判两句逻辑关系 → 排双连词互斥 → 查 while 接延续/进行、if 与 as soon as 守主将从现。",
        like_txt="Although it rained, ... / Because of + 名词 / If it rains tomorrow, we will... / not...until。",
        tip="看到 although...but 或 because...so 立刻枪毙！把 if he doesn't hurry 改成 unless 时，务必归还三单 → unless he hurries！",
        start_txt="拿铅笔把前后两句的中文关系标成「时 / 转 / 因 / 条」四个字，1 秒锁连词！",
        items=[
            _ex("典例 1", "选择填空：______ the digital watch is small, it can record our heart rate and daily steps.\nA. Because  B. Although  C. Unless  D. Until", {
                "ans": "B",
                "steps": [
                    "前句说“手表很小”，后句说“能记录心率和步数”，前后语义呈让步转折关系；",
                    "句中没有 but，直接选用让步连词 Although，选 B。",
                ],
            }),
            _ex("典例 2", "用动词适当形式填空：If our school ______ (build) a rainwater garden next year, we ______ (save) lots of fresh water.", {
                "ans": "builds; will save",
                "steps": [
                    "If 引导条件状语从句，next year 表将来 → 严守「主将从现」；",
                    "从句用一般现在时且主语 our school 是第三人称单数 → builds（绝不写 will build 或 build！）；",
                    "主句用一般将来时 → will save。",
                ],
            }),
            _ex("典例 3", "合并为一句（保持句意不变）：She didn't leave the library. She finished her project. (用 until 合并)", {
                "ans": "She didn't leave the library until she finished her project.",
                "steps": [
                    "not ... until 意为“直到……才……”，刚好衔接瞬间动词 leave（离开）与时间终点 finished；",
                    "全句保持一般过去时一致，直接用 until 连接两句即可。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E03",
        sort_order=3,
        name="Unit 2 不定代词与数量代词辨析",
        grp="语法防错与句型专项",
        demo_key="indefinite_pronoun_lab",
        demo_title="互动工坊 · 不定代词九宫格与数量切换器",
        demo_hint="对比 some-/any-/no-/every- 词序后置规则与 both/neither/all/none 人数差异",
        see="选项出现 something/anything/nothing/everything + 形容词位置，或 both/either/neither/all/none/another/the other。",
        cond="① 形容词必放复合不定代词【后面】；② 复合不定代词作主语谓语必用【单数】；③ 礼貌请求疑问句用 some-；④ 2 个用 both/either/neither，≥3 个用 all/none。",
        infer="先看是不是复合不定代词（查后置形容词 + 单数谓语 + 礼貌请求用 some-），若是数量代词先数清题干说的是“2 个人/物”还是“3 个及以上”！",
        chain="数范围(2 vs ≥3) / 判句型(肯定/否定/礼貌请求) → 查形容词后置与三单谓语 → 秒锁答案。",
        like_txt="something interesting / Would you like something to drink / Neither of the two apps works / one...the other。",
        tip="Neither of the two phones works（两者都不行）后面动词常用单数 works，且绝不能把三者以上的 none 混用于两者！",
        start_txt="看见复合不定代词选项，先划掉所有「形容词在前」的干扰项（如 interesting something），立刻少一半选项！",
        items=[
            _ex("典例 1", "选择填空：— Did you read ______ in today's science newspaper?\n— Yes! An article about smart glasses.\nA. interesting anything  B. anything interesting  C. something interesting  D. interesting something", {
                "ans": "B",
                "steps": [
                    "先用「形容词后置」直接淘汰 A 和 D；",
                    "一般疑问句（非礼貌请求/邀请）中用 anything，故选 B。",
                ],
            }),
            _ex("典例 2", "选择填空：There are two ways to solve this problem, but ______ of them is easy.\nA. all  B. none  C. both  D. neither", {
                "ans": "D",
                "steps": [
                    "题干明确说 two ways（两者），先排除用于三者及以上的 A（all）和 B（none）；",
                    "but 表转折且谓语动词是单数 is（both 需配 are），故“两者都不简单”选 D（neither）。",
                ],
            }),
            _ex("典例 3", "选择填空：This smart pen doesn't work well. Could you show me ______ one?\nA. other  B. the other  C. another  D. others", {
                "ans": "C",
                "steps": [
                    "商店里有不止两支笔（三者及以上），泛指“再看另一支”必须用 another + 单数名词 one；",
                    "the other 指两者中的另一支，other 后接复数，others 后不接名词，故选 C。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E04",
        sort_order=4,
        name="Unit 3 动词不定式（to do / 省 to / 对比 doing）",
        grp="语法防错与句型专项",
        demo_key="infinitive_pattern_lab",
        demo_title="互动工坊 · 动词不定式 to do / doing / 省 to 分拣器",
        demo_hint="点选高频领头动词，一秒看清后面接 to do、doing 还是省 to 原形",
        see="语篇填空或选择括号给动词，空前出现 want/decide/ask/tell/make/let/see/enjoy/finish/mind/stop/remember 或空在句首表目的。",
        cond="① want/decide/plan/ask sb. + (not) to do；② make/let/see/hear sb. + do（省 to）；③ enjoy/finish/mind/avoid/practice/look forward to + doing；④ 句首表目的用 To do。",
        infer="盯死空前领头动词归哪一队 → 查是否需要否定 not（放 to 前面！）→ 若是 stop/remember/forget 结合语境判“还没做(to do)”还是“已做/正在做(doing)”！",
        chain="找领头动词 → 分三队（to do / 省 to / doing）→ 查否定 not 位置与句首目的状语。",
        like_txt="encourage sb. to do / make sb. laugh / stop to rest vs stop talking / It is important for us to save water。",
        tip="特别警惕两个带 to 却接 doing 的大坑：look forward to doing（期待做）、be/get used to doing（习惯于做）！",
        start_txt="做动词填空先不看意思，拿笔圈出空格前面紧挨着的那个动词或介词，90% 一眼定型！",
        items=[
            _ex("典例 1", "用所给词适当形式填空：Our teacher always encourages us ______ (ask) curious questions, and her funny stories often make us ______ (laugh).", {
                "ans": "to ask; laugh",
                "steps": [
                    "第一空：encourage sb. to do sth.（鼓励某人做某事）→ to ask；",
                    "第二空：使役动词 make sb. do sth. 必须省 to → laugh！",
                ],
            }),
            _ex("典例 2", "用所给词适当形式填空：______ (protect) the earth, we decided ______ (not use) disposable plastic bags anymore.", {
                "ans": "To protect; not to use",
                "steps": [
                    "第一空在句首表目的“为了保护地球”，用动词不定式作目的状语（句首大写）→ To protect；",
                    "第二空 decide not to do sth.，否定词 not 必须放在 to 前面 → not to use！",
                ],
            }),
            _ex("典例 3", "选择填空：We are looking forward to ______ our new science teacher next Monday.\nA. meet  B. to meet  C. meeting  D. met", {
                "ans": "C",
                "steps": [
                    "look forward to 中的 to 是介词，介词后面动词必须用动名词 doing 形式；",
                    "千万别被 to 骗去选动词原形 A，正确选 C（meeting）。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E05",
        sort_order=5,
        name="句型转换「照妖镜」五步手术台（否定·疑问·划线·感叹）",
        grp="语法防错与句型专项",
        demo_key="sentence_transform_lab",
        demo_title="互动工坊 · 句型转换「照妖镜」动画手术台",
        demo_hint="演示 doesn't / didn't 弹出并把动词尾巴 -s/-ed 吸走现原形，外加感叹句两秒法",
        see="按括号要求改写句子（改为否定句、一般疑问句、对划线部分提问、改为感叹句），每空限填一词。",
        cond="① 无 be/情态必请 do/does/did；② 照妖镜 does/did 出现后实义动词必现原形；③ 划线提问 = 疑问词 + 一般疑问句；④ 感叹句去主谓看尾词（名 What / 形副 How）。",
        infer="先圈原句谓语判时态+三单（防 read/put/cut 过去式伪装！）→ 决定留原 be/情态还是请 do/does/did → 把实义动词打回原形 → 查 some→any！",
        chain="圈谓语判时态 → 请照妖镜(do/does/did) → 动词去 -s/-ed 现原形 → 核对空数与大小写。",
        like_txt="Tom goes→doesn't go / He read yesterday→didn't read / twice a week→How often / What useful advice。",
        tip="看到动词 read/put/cut/cost/hurt 紧跟在 he/she 后面却没加 s，100% 说明它是【过去式】，改否定/疑问必须请【didn't / Did】！",
        start_txt="拿到句型转换第一秒先在原句谓语下面画双横线，标上「be / 情态 / 现原 / 现三单 / 过去」五选一！",
        items=[
            _ex("典例 1", "改为否定句：My brother usually has some bread for breakfast.\nMy brother ______ usually ______ ______ bread for breakfast.", {
                "ans": "doesn't; have; any",
                "steps": [
                    "has 在此处意为“吃”（实义动词）且为一般现在时三单 → 请出 doesn't；",
                    "doesn't 照妖镜出现，has 必须现原形 → have；",
                    "肯定句的 some 在否定句中改为 any → doesn't; have; any！",
                ],
            }),
            _ex("典例 2", "改为一般疑问句：Tom read a book about future cities last night.\n______ Tom ______ a book about future cities last night?", {
                "ans": "Did; read",
                "steps": [
                    "主语 Tom 为三单但 read 没加 s，且句尾有 last night → 锁定一般过去时！",
                    "请出过去时助动词 Did 放句首，动词 read 保持原形，填 Did; read。",
                ],
            }),
            _ex("典例 3", "改为感叹句：The smart robot gave us very useful advice.\n______ ______ advice the smart robot gave us!", {
                "ans": "What; useful",
                "steps": [
                    "先划掉主谓 the smart robot gave us，剩下 very useful advice；",
                    "中心尾词是名词 advice，故用 What；且 advice 是不可数名词绝不加 a/an，去掉 very 得 What useful！",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E06",
        sort_order=6,
        name="同义句转换与合并状语从句（8 大高频互换模板）",
        grp="语法防错与句型专项",
        demo_key="sentence_transform_lab",
        demo_title="互动工坊 · 高频同义句与合并从句拆解台",
        demo_hint="对比 too...to / so...that / spend-take / if...not-unless 四大常考改写骨架",
        see="题干要求 Keep the sentence meaning the same（保持句意不变）或合并为一句。",
        cond="① too...to ⇔ so...that(否定) ⇔ not 反义 adj. enough to；② 人 spend doing ⇔ It takes/took 人 时间 to do；③ if...not ⇔ unless（还三单 -s！）；④ although 去 but / because 去 so。",
        infer="定位原句标志结构 → 对应套出目标骨架 → 重点核查时态（spent→took）与三单归还（if he doesn't→unless he + V-s）！",
        chain="认原句结构 → 换同义骨架 → 核对时态一致 + 三单归还 + 空数精准。",
        like_txt="He spent 2 hours reading → It took him 2 hours to read / if you don't hurry → unless you hurry。",
        tip="too...to 句型末尾千万别画蛇添足多写一个 it（The question is too hard to answer，不能写 answer it！）。",
        start_txt="先看下句已给出的开头词（如 It ... / Unless ... / The box is too ...），反推考的是 8 大模板里的哪一套！",
        items=[
            _ex("典例 1", "保持句意不变：Lucy spent half an hour writing the water proposal yesterday.\nIt ______ Lucy half an hour ______ ______ the water proposal yesterday.", {
                "ans": "took; to; write",
                "steps": [
                    "原句主语人 + spent（过去式）→ 改写为 It takes/took sb. + 时间 + to do sth.；",
                    "保持过去时一致用 took，后面接不定式 to write，正好 3 空：took; to; write。",
                ],
            }),
            _ex("典例 2", "保持句意不变：If Tom doesn't finish his report today, he will miss the team meeting.\nTom will miss the team meeting ______ he ______ his report today.", {
                "ans": "unless; finishes",
                "steps": [
                    "if ... not 整体替换为 unless；",
                    "核心防坑：去掉 doesn't 后，必须把三单 -es 归还给动词 finish → finishes！",
                ],
            }),
            _ex("典例 3", "保持句意不变：The math problem was so difficult that nobody could work it out.\nThe math problem was ______ difficult for anybody ______ work out.", {
                "ans": "too; to",
                "steps": [
                    "so + adj. + that 否定从句 ⇔ too + adj. + (for sb.) + to do；",
                    "注意句尾原句的 it 已由句首主语 The math problem 承担，新句末尾不写 it，填 too; to。",
                ],
            }),
        ],
    ),
    # ===================== 板块二：交际、翻译与语篇专项（E07–E10）=====================
    _mk_model(
        code="E07",
        sort_order=7,
        name="情景对话与补全对话（90% 必考三锚秒杀法）",
        grp="交际·翻译与语篇专项",
        demo_key="dialogue_builder_lab",
        demo_title="互动工坊 · 上海六大高频情景对话配对工坊",
        demo_hint="实操「标点筛问句 → 看下句答语 → 配 6 大情景功能句」三步秒杀 5 选 5",
        see="Part 2 或 Part 3 出现 A–E / A–F 选句补全对话（2025–2026 上海 90% 期末卷必考！）。",
        cond="① 空格后有问号 ? 先只看选项里的问句；② 下句有 Yes/No/Sure 必配一般疑问/请求句；③ 严格区分答谢（My pleasure）与答歉（Never mind）。",
        infer="先通扫标点，把带问号的空与问句选项配对 → 再盯紧每空「下一句」的关键词复现与代词指代 → 最后把剩余选项代入通读验语气！",
        chain="看标点分陈述/疑问 → 抓下句答语线索(Yes/No/Because/词复现) → 核对中英礼貌习惯 → 划掉已选复读。",
        like_txt="购物投诉换货（U2）、组队分工建议（U5）、谈论未来科技（U6）、打电话与致歉致谢。",
        tip="千万别只看空格前面那句！补全对话 70% 的决定性线索藏在空格【后面】对方的回答里！",
        start_txt="动笔先用圆圈把对话里所有带问号「?」的空格圈出来，和选项里的问句配完，一半题目已经送分！",
        items=[
            _ex("典例 1", "情景选择：— I'm really sorry that I broke your smart water bottle.\n— ______. I can buy a new one.\nA. You're welcome  B. Never mind  C. My pleasure  D. Good idea", {
                "ans": "B",
                "steps": [
                    "上句是道歉（I'm really sorry...），回应道歉须用 Never mind / It doesn't matter / That's all right；",
                    "A（You're welcome）与 C（My pleasure）均用于回应感谢（Thank you），D 回应建议，故选 B。",
                ],
            }),
            _ex("典例 2", "补全对话片段：\nA: ______?\nB: Yes, there is something wrong with the screen of this tablet. It keeps turning off.\n请从选项选出 A 的句子：A. What colour do you like  B. Can I help you  C. How much is it", {
                "ans": "B",
                "steps": [
                    "盯紧下句 B 的开头词「Yes, ...」→ 说明上空必为一般疑问句（排除特殊疑问句 A 和 C）；",
                    "场景为数码产品售后投诉（Unit 2 课本原场景），店员开场白 Can I help you? 完美匹配，选 B。",
                ],
            }),
            _ex("典例 3", "情景选择：— Shall we make a poster about saving water at school?\n— ______. Let's start right now!\nA. That's a great idea  B. Not at all  C. I'm afraid not  D. Take care", {
                "ans": "A",
                "steps": [
                    "上句 Shall we...? 提出建议，下句 Let's start right now! 表示积极赞同；",
                    "A（好主意）语气完全契合，C 表委婉拒绝与下句矛盾，故选 A。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E08",
        sort_order=8,
        name="中译英与句子翻译四步积木搭句法",
        grp="交际·翻译与语篇专项",
        demo_key="translation_lego_lab",
        demo_title="互动工坊 · 中译英「主谓宾→时态→语序→提示词」四步积木台",
        demo_hint="逐块点击组装英文句子，根治漏 be 动词、中式语序和漏三单 -s",
        see="Part 3 写作前给 3–5 句中文 + 括号指定英语单词/短语要求完整翻译（2025–2026 上海 50% 卷必考）。",
        cond="① 必须准确使用括号指定词；② 先搭主谓宾骨架，时间/地点状语移至句尾；③ 形容词前必有 be/系动词；④ 严格核查三单 -s、时态、冠词与复数。",
        infer="先写出括号提示词的固定短语（如 be responsible for / feel positive about / It is likely that）→ 填进主语与宾语 → 调整时间地点到句尾 → 5 项体检防扣分！",
        chain="圈括号短语 → 搭主谓宾骨架 → 移时间地点到句尾 → 五项体检（be动词/三单/时态/冠复/标点）。",
        like_txt="对未来感到乐观(positive)、很可能探索海洋(likely)、保护水资源很重要(important)、一到家就打电话(as soon as)。",
        tip="中文没有“是”字但带形容词的句子（如“他对AI很感兴趣/我很乐观”），英语里【绝对不能漏掉 be/feel 等系动词】！",
        start_txt="先别急着从中文第一个字往后翻！先把括号里那个英文词的固定短语写在草稿纸上，再往两边长出主语和宾语！",
        items=[
            _ex("典例 1", "中译英：我对未来的人工智能感到非常乐观。（positive）", {
                "ans": "I feel very positive about the future of AI.",
                "steps": [
                    "第1步·定提示词短语：feel/be positive about ...（对……感到乐观）；",
                    "第2步·搭骨架：主语 I + 谓语 feel + 表语 very positive + 介词短语 about the future of AI；",
                    "第3步·体检：一般现在时主语 I 用原形 feel，句首大写+句号，满分！",
                ],
            }),
            _ex("典例 2", "中译英：对每个学生来说，在学校节约用水是非常重要的。（important）", {
                "ans": "It is very important for every student to save water at school.",
                "steps": [
                    "第1步·套黄金句型：It is + adj. + for sb. + to do sth.；",
                    "第2步·填入内容：for every student + to save water；",
                    "第3步·调语序：地点状语 at school 放句尾，绝不写成 in school save water！",
                ],
            }),
            _ex("典例 3", "中译英：很有可能机器人将来会帮我们做家务。（likely）", {
                "ans": "It is very likely that robots will help us do housework in the future. / Robots are very likely to help us do housework in the future.",
                "steps": [
                    "第1步·定提示词结构：It is likely that + 句子 或 sb./sth. be likely to do sth.；",
                    "第2步·查时态与搭配：“将来”用 will help + in the future，help sb. (to) do housework；",
                    "第3步·复查复数 robots 与不可数 housework（不加 s）。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E09",
        sort_order=9,
        name="词性转换与语篇选词填空双杀法",
        grp="交际·翻译与语篇专项",
        demo_key="tense_s_scanner",
        demo_title="互动工坊 · 语篇隐藏语法与词性位置密码雷达",
        demo_hint="先定空格词性（名/动/形/副），再检反义词缀与名词单复数",
        see="用括号单词适当形式填空（50% 卷）与方框选词填空（65% 卷），均常融入整篇短文。",
        cond="① 冠/形/介后填名词（查复数）；② 系动词后/名词前填形容词；③ 修饰动词/形容词/全句填副词(-ly)；④ 选词填空必先给方框标词性！",
        infer="先看空格前后“左右护法”定词性 → 再读上下文判褒贬（是否加 un-/im-/in-/-less）→ 最后检查拼写变形与单复数/时态！",
        chain="左右护法定词性 → 语境判肯定/反义 → 拼写单复数终检。",
        like_txt="convenient→inconvenient / true→truly / invent→inventor / discuss→discussion / luck→luckily。",
        tip="方框选词填空 100% 要先用铅笔在 A–E 每个词上方写上 `n. / v. / adj. / adv.`，写完你会发现每空几乎不用猜！",
        start_txt="圈出空格前紧挨着的 a/an/the/my/is/very/to，它们就是泄露词性密码的“卧底”！",
        items=[
            _ex("典例 1", "词形变换：Without digital maps, finding a small shop in a huge city can be quite ______ (convenient).", {
                "ans": "inconvenient",
                "steps": [
                    "be quite 后需填形容词，原词 convenient 本身已是形容词；",
                    "句首 Without（没有数字地图）提示语义取反 → 加否定前缀 in- 得 inconvenient！",
                ],
            }),
            _ex("典例 2", "词形变换：Thomas Edison was one of the greatest ______ (invent) in history, and his ______ (invent) changed the world.", {
                "ans": "inventors; inventions",
                "steps": [
                    "第一空主语是人（Edison），且 one of + 复数名词 → inventors（发明家们）；",
                    "第二空指他的“发明物”（物且多项）→ inventions！",
                ],
            }),
            _ex("典例 3", "词形变换：______(luck), our team solved the technical problem just before the competition started.", {
                "ans": "Luckily",
                "steps": [
                    "空格位于句首且后带逗号，修饰整个句子必须用副词；",
                    "luck → lucky → luckily，句首首字母必须大写 → Luckily！",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E10",
        sort_order=10,
        name="语篇阅读证据定位与回答问题压轴模板",
        grp="交际·翻译与语篇专项",
        demo_key="clause_connector_lab",
        demo_title="互动工坊 · 阅读证据定位与回答问题避坑指南",
        demo_hint="先划题干定位词回文找证据句，回答问题严查人称/时态与开放问两步作答",
        see="Part 3 阅读理解（信息匹配/细节选择）与回答问题（80% 必考，含最后 1 道 3–4 分开放观点题）。",
        cond="① 细节题绝不脑补，必须回原文划出证据句；② 回答问题严查：一般疑问写 Yes/No、Why 写 Because、第一人称 I 改 he/she；③ 开放问 = 明确表态 + 1–2 条紧扣文章理由。",
        infer="细节题圈专有名词/数字回原文定位比对同义替换；回答问题按问句首词定句式，开放问用 U3/U5/U6 最稳句型写出无错高分句！",
        chain="读题圈定位词 → 回原文标证据句 → 回答问题改人称/时态 → 开放题「表态 + Because/First」。",
        like_txt="五人选书店/App 配对、Why did...回答、Would you like to try ...? Why or why not?。",
        tip="回答问题千万别直接整段抄第一人称 `I` 的原话！把 `I / my` 改成 `he/she / his/her` 往往值 1–2 分！",
        start_txt="拿到阅读先别从头逐字精读！先花 20 秒扫 5 道题干圈出定位词，带着“抓贼”的心态回原文扫证据句！",
        items=[
            _ex("典例 1", "阅读定位示范：原文写 \"Although Emma had little time after school, she still kept her curiosity alive by doing 10-minute mini-experiments at home.\" 问：How did Emma keep her curiosity alive?", {
                "ans": "By doing 10-minute mini-experiments at home.",
                "steps": [
                    "问句首词 How 问方式 → 用 By doing ... 结构作答；",
                    "精准定位原文 by doing 10-minute mini-experiments at home，句首大写+句号，简练满分！",
                ],
            }),
            _ex("典例 2", "人称与时态改写示范：原文主人公自述 \"I felt proud because my team never gave up.\" 问：Why did Tom feel proud?", {
                "ans": "Because his team never gave up.",
                "steps": [
                    "Why 提问 → Because 开头；",
                    "核心防坑：把原文第一人称 my 转换成第三人称 his，动词保持过去式 gave up！",
                ],
            }),
            _ex("典例 3", "开放压轴问示范：Would you like to have a robot helper at home in 2050? Why or why not? (3 分)", {
                "ans": "Yes, I would. Because a robot helper can do housework for my family so that we will have more time to relax and stay together.",
                "steps": [
                    "第1步·先明确表态：Yes, I would.（1 分）；",
                    "第2步·紧扣文章主旨用简单无错的八上句型说明理由：Because ... so that ...（2 分），语法零错误稳拿满分！",
                ],
            }),
        ],
    ),
    # ===================== 板块三：听力与期末作文专项（E11–E12）=====================
    _mk_model(
        code="E11",
        sort_order=11,
        name="纯离线语音精听与上海听力四大陷阱拆解",
        grp="听力与期末作文专项",
        demo_key="listening_coach_lab",
        demo_title="互动工坊 · 纯离线 Web Speech 英语精听教练（三档调速）",
        demo_hint="选 0.8×/1.0×/1.15× 离线朗读，考场盲听 2 遍后展开原文看红色转折/数字陷阱！",
        see="Part 1 听力理解（听句选图 / 短对话选择 / 短文判断 / 听短文每空一词填空，共 24–25 分）。",
        cond="① 放音前 30 秒必扫选项差异词预测问题；② 警惕 but/however/actually 反转；③ 价格时间常考简单加减；④ 听写填空必查复数 -s 与过去式。",
        infer="先看选项猜问法（时间/地点/态度/原因）→ 听第 1 遍记转折后核心词与数字草稿 → 听第 2 遍核验并补齐拼写形态！",
        chain="预读猜题 → 盯转折(but/however)排首词干扰 → 算小加减 → 复查听写单复数。",
        like_txt="原价 15 元买两件、8:30 开会提前 15 分钟、I'd love to, but...委婉拒绝、听写填名词复数。",
        tip="如果某道听力题一闪而过没听清，果断先蒙一个最像的，立刻切下一题——绝不能为了 1 分耽误后面 5 分！",
        start_txt="每次发下试卷第一件事不是看阅读，而是立刻利用试音时间把 Part 1 B 篇所有选项的差异词划出来！",
        items=[
            _ex("典例 1", "转折陷阱听力原文：\nM: Shall we go to the Science Museum by bus?\nW: The bus is too slow at this hour. Let's take the underground instead.\nQ: How will they go to the Science Museum?", {
                "ans": "By underground.",
                "steps": [
                    "男方先提 by bus 是经典首词干扰项；",
                    "女方先否定（too slow）再用 instead 转折提出 take the underground，真答案在转折后！",
                ],
            }),
            _ex("典例 2", "时间加减听力原文：\nW: Hurry up! The robot show starts at 9:30.\nM: Don't worry. It's only 9:05 now. We still have 25 minutes.\nQ: What time is it now?", {
                "ans": "9:05.",
                "steps": [
                    "听到两个时间 9:30（演出开始时间）和 9:05（现在时间），需在草稿纸旁标 `start 9:30 / now 9:05`；",
                    "看清问题问的是 now（现在几点）→ 选 9:05，避免错选 9:30！",
                ],
            }),
            _ex("典例 3", "委婉拒绝听力原文：\nM: Would you like to join our hiking trip this Sunday?\nW: I'd love to, but I have to prepare for my piano exam.\nQ: Will the woman go hiking this Sunday?", {
                "ans": "No, she won't.",
                "steps": [
                    "I'd love to 只是英语礼貌缓冲，紧跟的 but I have to... 才是真正的委婉拒绝；",
                    "因此她这周日【不会】去徒步。",
                ],
            }),
        ],
    ),
    _mk_model(
        code="E12",
        sort_order=12,
        name="期末作文 6 大主题万能模板与高分金句套餐",
        grp="听力与期末作文专项",
        demo_key="essay_builder_lab",
        demo_title="互动工坊 · 期末英语作文 6 主题一键搭积木模板 + 金句套餐",
        demo_hint="切换 6 大上海期末押题主题，查看三段直接套用模板、加分金句与考前 10 秒防粗心核查单",
        see="Part 3 期末作文（Writing，60–80 词，14–20 分），涵盖未来生活/今昔变化/数字生活/团队合作/难忘经历/节水倡议。",
        cond="① 审题圈齐全部必答要点（缺 1 点扣 2–3 分）；② 锁死主时态（未来=will，经历=过去式，观点/倡议=一般现在时）；③ 全篇至少自然植入 2 个 U1–U6 高分句型（Although / If 主将从现 / It is...to do / Not only...but also）。",
        infer="30 秒列中文提纲（开头1句 + 主体2点 + 结尾1句）→ 套对应主题万能三段模板 → 塞进 2 句背熟的金句 → 最后 1 分钟专查「三单 -s / 时态一致 / 单词拼写 / 词数 ≥ 65」！",
        chain="审题圈要点 → 定主时态 → 套三段模板+2句金句 → 10 秒防粗心体检（三单/时态/词数/标点）。",
        like_txt="Life in 2050/2055（第一热点）、Changes in my ...、My view on AI/digital life、My teamwork experience、Protecting water。",
        tip="上海初中英语作文想拿一类文（13–15/15 分），不是靠堆生僻难词，而是「要点全 + 零三单/时态低级错 + 2 个自然工整的八上从句金句 + 卷面清爽」！",
        start_txt="点开下方 6 主题模板工坊，挑出最贴近本周复习单元的 2 套模板抄写并默背一遍，期末写作直接降维打击！",
        items=[
            _ex("范文 1（第一热点·未来生活）", "请以 \"Life in 2050\" 为题写一篇不少于 60 词的短文（含态度 + 2 个生活方面变化 + 总结）。", {
                "ans": "Life in 2050\nWith the rapid development of technology, life in 2050 will be quite different from today. Personally, I feel positive and excited about it.\nFirst of all, smart robots will help us do housework so that we can have more time to relax with our families. Besides, although traffic is heavy now, flying cars powered by clean energy will make travel much faster and greener.\nIn a word, if we use technology wisely, our future life will surely become brighter and happier! (85 words)",
                "steps": [
                    "开头 2 句：套用经典引出句 + 亮明积极态度（feel positive and excited）；",
                    "主体 2 点：自然嵌入 so that 目的句 + U4 Although 让步从句（绝无 but！），且通篇主句严守 will + 动词原形；",
                    "结尾升华：压轴嵌入 U6 If 主将从现金句（if we use ..., ... will become ...），85 词工整饱满！",
                ],
            }),
            _ex("范文 2（高频·团队合作经历）", "请以 \"My teamwork experience\" 为题写一篇不少于 60 词的记叙文。", {
                "ans": "My teamwork experience\nLast term, I had an unforgettable experience when our team prepared for the school English drama show.\nAt first, we ran into trouble because we had different ideas about the script. Although we felt worried, we decided to listen to each other patiently and share the tasks fairly. Everyone worked hard and helped one another.\nFinally, our show was a great success! From this experience, I learned that teamwork makes difficult tasks much easier. (78 words)",
                "steps": [
                    "时间锚点 Last term 锁定通篇一般过去时（had / prepared / ran / felt / decided / worked / helped / was / learned），零时态漂移；",
                    "巧妙串联 U1 when + U5 because + U4 although + U3 decide to do 四大八上语法；",
                    "结尾格言式升华（客观道理切回一般现在时 makes，三单 -s 到位！）。",
                ],
            }),
            _ex("范文 3（高频·校园节水/建议信）", "假设你是李华，请给校报写一封 60 词以上的校园节水倡议短文（Protecting water at school）。", {
                "ans": "Protecting water at school\nWater is precious to everyone, so it is important for us to protect water at school.\nFirst of all, we should turn off the tap tightly as soon as we finish washing our hands. Second, if we see a dripping tap, we must report it to the teacher at once. Besides, we can reuse clean rainwater to water the flowers in the school garden.\nLet's take action right now! If everyone plays a part, we will save a large amount of water every day. (86 words)",
                "steps": [
                    "开头点题：套用 U3 形式主语 It is important for us to protect...；",
                    "主体三策：依次嵌入 U2 as soon as + U3 finish doing + U6 if 条件句 + U3 目的状语 to water；",
                    "结尾呼吁：Let's take action + U6 If everyone plays（三单 +s!）... we will save...，满分倡议书！",
                ],
            }),
        ],
    ),
]
