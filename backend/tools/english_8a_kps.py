# -*- coding: utf-8 -*-
"""上海沪教新教材（五四学制）2024 · 八年级上英语 20 大核心考点完整精讲库。

权威对齐：
- 教材：《义务教育教科书（五·四学制）英语 八年级 上册》（上海教育出版社 束定芳主编，2024 新版，Unit 1–6）
  严格锁定上海官方八上语法与能力框架：五大基础时态与三单主谓一致 + U1/U2 时间状语从句与不定代词 + U3 动词不定式 + U4 让步状语从句 + U5 原因状语从句 + U6 条件状语从句 + 词汇与句型综合运用 + 语篇阅读与听力 + 6 大主题期末写作。
- 考频：基于 2025–2026 上海各区校 20 套八上期末英语真题（原卷+解析）实测覆盖率分层（通用面向全上海八上学生，0 遗漏、0 超纲）。
"""
from __future__ import annotations

import json
from typing import Any, Dict, List


def _meta(demo: str, cov: int, tot: int = 20) -> str:
    return json.dumps(
        {"demo": demo, "new_covers": cov, "new_total": tot, "all_covers": cov, "all_total": tot},
        ensure_ascii=False,
    )


ENGLISH_8A_KPS: List[Dict[str, Any]] = [
    # ===================== 模块一：新教材 U1–U6 核心语法与高频基础（8 考点）=====================
    {
        "kp": "0.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "动词三单 -s/-es 与五大核心时态一致",
        "covers": 20,
        "level": "必考",
        "sort_order": 100,
        "one_liner": "动笔写动词前必扫两眼：① 先看时间标志词定五大时态；② 若是一般现在时，一眼盯死主语是不是第三人称单数（he/she/it/单数名词/不定代词）必须加 -s/-es！",
        "theory": (
            "1. 第三人称单数（三单）铁律：在【一般现在时】肯定句中，当主语为 he/she/it、单个人名（Tom）、单数可数名词（the robot）、不可数名词（water）、复合不定代词（everyone/nobody/something）或动名词短语时，谓语实义动词必须加 -s/-es（be 用 is，have 变 has，go 与 do 变 goes 与 does，study 变 studies）。\n"
            "2. 八上五大核心时态与高频时间标志词：\n"
            "   - 一般现在时（do / does）：every day, always, usually, often, sometimes, on Sundays, 客观真理（Water boils at 100℃）；\n"
            "   - 一般过去时（did / was / were）：yesterday, last week/year, ... ago, in 2020, just now, 叙事文章中前后动词保持过去时一致！\n"
            "   - 一般将来时（will do / be going to do）：tomorrow, next week, in 2050, in ten years, soon；\n"
            "   - 现在进行时（am/is/are + doing）：now, right now, at the moment, Look!, Listen!；\n"
            "   - 过去进行时（was/were + doing）：at 8 p.m. yesterday, at that time, while/when 引导的过去背景动作。\n"
            "3. 动词“照妖镜”铁律：助动词 do/does/did 与情态动词 can/must/should/will/may 后面，实义动词【一律恢复原形】！"
        ),
        "formulas": (
            "三单变形：一般 +s；s/x/sh/ch/o 结尾 +es（watches/goes/does）；辅音+y 变 i+es（studies/flies）；have→has\n"
            "语篇时态一致：先扫前后两句动词——全文讲过去经历（went/saw）则中间空绝不混一般现在时！"
        ),
        "pitfalls": (
            "① 最冤枉失分：主语是 everyone / nobody / a smart robot / water 时漏加 -s（如把 checks 写成 check、has 写成 have）；\n"
            "② 并列动词顾头不顾尾：He gets up early and catch(✕ → catches) the bus；\n"
            "③ 助动词/情态动词后重复变三单或过去式：doesn't goes(✕ → doesn't go)、didn't saw(✕ → didn't see)、will becomes(✕ → will become)；\n"
            "④ 记叙文或翻译句子写着写着前一句用过去式、下一句突然跳回一般现在时！"
        ),
        "exam_freq": "2025–2026 上海 20 套八上期末英语卷 20/20 套（100% 满贯必考！），贯穿语篇语法、词形变换、句型转换、翻译与作文全部题型。",
        "ask_style": "在整篇语篇语法选择、用动词适当形式填空、句型转换、中译英及期末作文阅卷中直接扣分。",
        "solve_order": "一圈时间词或上下文动词定【时态】→ 二圈主语判【单复数/三单】→ 三查前面有没有【does/did/will/can/to】决定要不要现原形！",
        "mindset": "每写完一个动词强迫自己花 1 秒钟做「三单+时态双检」：一问“昨天还是每天还是明天？”，二问“主语是一个他/她/它吗？”，立刻少丢 6–10 分！",
        "raw_fill": _meta("tense_s_scanner", 20),
    },
    {
        "kp": "1.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 1 时间状语从句 (I)：when / while / as / before / after",
        "covers": 17,
        "level": "必考",
        "sort_order": 101,
        "one_liner": "when 后既可接瞬间动作也可接延续动作；while 后必须接【延续性动词】且常配进行时（was/were doing）！",
        "theory": (
            "1. when（当……时）：后接瞬间动词（arrived, rang, knocked）或延续动词均可。经典句型：过去进行时 + when + 一般过去时（I was reading when the phone rang.）。\n"
            "2. while（在……期间 / 正当……时）：后【必须接延续性动词】（read, watch, walk, cook），常与进行时连用；也可表示两个延续动作同时进行（While Mom was cooking, Dad was washing dishes.）。\n"
            "3. as（一边……一边…… / 随着……）：强调两个动作紧随或同步变化（As time goes by, ... / She sang as she walked.）。\n"
            "4. before（在……之前）与 after（在……之后）：先理清两个动作发生的【先后时间轴】，再选连词，绝不看错先后顺序。"
        ),
        "formulas": (
            "经典搭配 1：was/were doing ... when + 瞬间过去式（正做某事，突然……）\n"
            "经典搭配 2：While + was/were doing, + 另一延续进行时或瞬间过去式\n"
            "高频主将从现：When/Before/After 引导表将来的从句时，主句用 will do，从句用【一般现在时】！"
        ),
        "pitfalls": (
            "① 在 while 后面误接瞬间动词（如 while he arrived home ✕ → 用 when）；\n"
            "② 表将来时在 when/after 从句里误用 will（When he will come ✕ → When he comes，主语三单别忘 +s！）；\n"
            "③ before 与 after 逻辑搞反：先发生的动作放 after 后，后发生的动作放 before 后。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 17/20 套（85% 必考），为新教材 Unit 1 Water 官方语法核心。",
        "ask_style": "语篇语法选择辨析 when/while/before/after，或动词填空考查“过去进行时 + when + 一般过去时”与“主将从现”。",
        "solve_order": "先看动作先后定 before/after，若同时发生看从句动词是不是进行时/延续动词 → 瞬间必选 when，两延续并行优选 while，再检主将从现！",
        "mindset": "一句话秒分 when 和 while：「瞬间动作只能 when，两个正在最爱 while，表将来从句绝不加 will！」",
        "raw_fill": _meta("clause_connector_lab", 17),
    },
    {
        "kp": "1.2",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 2 时间状语从句 (II)：until / as soon as / since",
        "covers": 15,
        "level": "高频",
        "sort_order": 102,
        "one_liner": "not ... until 译为“直到……才……”（搭配瞬间动词）；as soon as“一……就……”严守主将从现！",
        "theory": (
            "1. until / till（直到……为止）：\n"
            "   - 肯定句 + until：主句用【延续性动词】（wait, stay, work），意为“一直做到……为止”（We waited until the rain stopped.）；\n"
            "   - 否定句 not ... until：主句常为【瞬间动词】（leave, go to bed, wake up, start），意为“直到……才……”（He didn't go to bed until he finished his homework.）。\n"
            "2. as soon as（一……就……）：强调两个动作紧接着发生。① 表过去连续动作：主从均用一般过去时；② 表将来动作：严格遵循【主将从现】（I will call you as soon as I arrive in Shanghai.）。\n"
            "3. since（自从……以来）：后接过去时间点或一般过去时从句（since 2020 / since he moved here）。"
        ),
        "formulas": (
            "not ... until = 直到……才……（didn't + 原形 ... until + 过去式）\n"
            "as soon as（将来）：主句 will do + as soon as + 从句 do/does（三单别忘 +s！）"
        ),
        "pitfalls": (
            "① 看到中文“直到昨晚 11 点他才睡觉”漏写否定 didn't（错写成 He went to bed until 11 p.m. ✕ → He didn't go to bed until 11 p.m.）；\n"
            "② as soon as / until 从句表将来时误加 will（I will tell her as soon as she will come ✕ → comes）；\n"
            "③ 忘记 didn't 后面动词现原形（didn't went ✕ → didn't go）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 15/20 套（75% 高频），与 Unit 2 Digital life 及句型转换/翻译高度联动。",
        "ask_style": "语篇选择填 until/as soon as、中译英考“直到……才”和“一……就”、合并句子与同义句转换。",
        "solve_order": "见“直到……才”先写 not/didn't...until → 见“一……就”锁 as soon as → 立刻检查表将来时从句去 will 且看主语三单！",
        "mindset": "黄金翻译公式背死：「直到……才 = didn't/don't ... until」；「一……就 = 主 will + as soon as + 现（三单+s）」！",
        "raw_fill": _meta("clause_connector_lab", 15),
    },
    {
        "kp": "2.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 2 复合不定代词与不定代词辨析",
        "covers": 17,
        "level": "必考",
        "sort_order": 201,
        "one_liner": "复合不定代词两大铁律：① 形容词必须【后置】（something interesting）；② 作主语谓语永远用【单数】（Everyone is/likes）！",
        "theory": (
            "1. 复合不定代词四大家族：some-（肯定句/表请求建议的疑问句 Would you like something...?）、any-（否定句/一般疑问句/肯定句表“任何”）、no-（本身表否定，绝不再加 not）、every-（每一个）。\n"
            "2. 两大必考语法规则：\n"
            "   - **形容词后置**：something important, anything new, nothing wrong, someone helpful（绝不写成 important something！）；\n"
            "   - **作主语用单数谓语**：Everything goes well. / Nobody knows the answer. / Everyone has a dream.（三单 -s 高频易忘位！）。\n"
            "3. 数量不定代词高频辨析：\n"
            "   - 两者：both（两者都，复数）、either（两者任一，单数）、neither（两者都不，单数）；\n"
            "   - 三者及以上：all（全都）、none（全都不，答 How many/much）、no one/nobody（没人，答 Who）；\n"
            "   - “另一个”：another（三者及以上另一个+单数）、the other（两者中另一个）、other+复数、others（泛指其他人）、the others（特指其余全部）。"
        ),
        "formulas": (
            "词序铁律：复合不定代词 + 形容词（something interesting / anything else）\n"
            "主谓一致：Everyone / Someone / Nobody / Everything + is / was / has / V-s\n"
            "两者 vs 三者：both / either / neither（= 2） ｜ all / any / none（≥ 3）"
        ),
        "pitfalls": (
            "① 把形容词放到复合不定代词前面（new anything ✕ → anything new）；\n"
            "② 在礼貌请求句 Would you like ...? / Could you give me ...? 中错选 anything（期望得到肯定回答必须用【something】！）；\n"
            "③ 复合不定代词作主语忘记加三单 -s（Everyone like ✕ → Everyone likes；Nobody know ✕ → Nobody knows）；\n"
            "④ 两者都不用 none 错代 neither（两者都不必须用 neither！）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 17/20 套（85% 必考），为新教材 Unit 2 官方核心语法。",
        "ask_style": "语篇语法选择考 some-/any-/no- 辨析、形容词位置、both/neither/all/none 及 one/the other/another 搭配。",
        "solve_order": "先看句型（肯定/否定/礼貌请求）→ 再查修饰形容词放后面 → 查主语是复合不定代词必加三单 -s → 查数量先数清是 2 个还是 ≥3 个！",
        "mindset": "记住两句口诀：「不定代词爱单身（谓语单数），形容词乖乖站后面」；「两只手 both/neither，三个人以上 all/none」！",
        "raw_fill": _meta("indefinite_pronoun_lab", 17),
    },
    {
        "kp": "3.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 3 动词不定式（to do / 疑问词+to do / 省 to 句型）",
        "covers": 19,
        "level": "必考",
        "sort_order": 301,
        "one_liner": "高频动词后接 to do 还是 doing 须分类背死；使役感官动词 make/let/see/hear 后必须【省 to】；表目的用 to do / in order to do！",
        "theory": (
            "1. 必接 to do 作宾语（八上最高频）：want, decide, plan, hope, wish, expect, refuse, agree, promise, manage, afford, choose, learn, fail + to do；否定形式为【not to do】（decide not to go）。\n"
            "2. 接 sb. to do 作宾补：tell, ask, advise, encourage, allow, invite, remind, teach, expect, warn + sb. (not) to do sth.。\n"
            "3. **省 to 不定式（必考大坑！）**：make / let / have sb. do sth.；感官动词 see / watch / hear / notice sb. do sth.（强调全过程）；help sb. (to) do sth.；had better (not) do sth.；Why not do sth.?\n"
            "4. 疑问词 + to do：what to do / how to solve it / where to go / when to start（注意：what to do 有宾语 what，how to do it 不能省 it！）。\n"
            "5. 作目的状语与形式主语：To save water, we should ... / It is + adj. + (for/of sb.) + to do sth.。\n"
            "6. 对比易混接 doing 的动词：enjoy, finish, mind, practice, avoid, suggest, keep, consider, look forward to + doing；以及双义动词 stop/remember/forget to do（去做未做的）vs doing（做过/正在做的）。"
        ),
        "formulas": (
            "否定铁律：not 永远放在 to 前面 → tell sb. not to do / decide not to do\n"
            "It 形式主语：It is important for us to protect water.（形容事用 for，形容人品 kind/clever/polite 用 of！）"
        ),
        "pitfalls": (
            "① make/let 后错加 to（make him to laugh ✕ → make him laugh）；\n"
            "② 否定位置放错（tell him to not play ✕ → tell him not to play）；\n"
            "③ 混淆 stop to do（停下来去做另一件事）与 stop doing（停止正在做的事）；\n"
            "④ 看到 look forward to / be used to（习惯于）里面的 to 就误填动词原形——这里的 to 是介词，必须接【doing】！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 19/20 套（95% 超级必考！），几乎每卷语篇填空与词形变换必考 2–3 空！",
        "ask_style": "语篇填空括号给动词考填 to do / doing / do（省 to）、句型转换合并为“疑问词+to do”或“It is + adj. + to do”。",
        "solve_order": "先盯紧空格前面的“领头动词” → 判它属于「接 to do 组」「省 to 使役感官组」还是「接 doing 组」→ 若在句首或表“为了……”直接上 To do！",
        "mindset": "省 to 口诀背牢：「一感(feel)二听(hear/listen to)三让(make/let/have)四看(see/watch/notice/look at)，主动句里把 to 删」！",
        "raw_fill": _meta("infinitive_pattern_lab", 19),
    },
    {
        "kp": "4.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 4 让步状语从句（although / though / even though）",
        "covers": 17,
        "level": "必考",
        "sort_order": 401,
        "one_liner": "铁律：英语中 although / though（虽然）绝对不能与 but（但是）同时出现在同一句话里，二选一！（可与 yet / still 连用）",
        "theory": (
            "1. 核心连词：although / though（虽然，尽管）、even though / even if（即使），引导让步状语从句，表示“前后语义转折让步”。\n"
            "2. **中式英语头号死穴**：中文习惯说“虽然……但是……”，但英语里 although/though 与 but 绝对互斥，**有 although 就不能有 but，有 but 就不能有 although**！\n"
            "3. 句型互换：Although it rained heavily, they kept playing. = It rained heavily, but they kept playing.。\n"
            "4. 注意与 however（副词，前后常带逗号）和 despite / in spite of（介词，后接名词或动名词短语，不接句子）的区别。"
        ),
        "formulas": (
            "正确结构 A：Although/Though + 从句, + 主句.（句中绝无 but！）\n"
            "正确结构 B：分句 1, but + 分句 2.（句首绝无 although！）"
        ),
        "pitfalls": (
            "① 翻译和作文中高频写出 Although he is young, but he knows a lot.(✕)——直接扣语法分！\n"
            "② 语篇填空看到逗号后已经有 but，还往句首错填 Although；\n"
            "③ 混淆让步（although，语义相反）与原因（because，语义因果）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 17/20 套（85% 必考），为 Unit 4 Then and now 官方核心语法与高分作文加分句型。",
        "ask_style": "语篇连词选择、句型转换（but 句改写为 Although 句）、中译英及期末作文对比段加分句。",
        "solve_order": "先读前后两句语义是「相反让步」还是「因果」→ 若相反，立刻扫一眼句中是否已有 but → 没 but 填 Although/Though，有 but 绝不填 Although！",
        "mindset": "防中式英语死命令：「Although 和 but 是死对头，同一句话有你没我！」作文里写出一句干净的 Although 句，老师立加印象分！",
        "raw_fill": _meta("clause_connector_lab", 17),
    },
    {
        "kp": "5.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 5 原因状语从句（because / since / as 与 because of）",
        "covers": 16,
        "level": "必考",
        "sort_order": 501,
        "one_liner": "because 绝对不能与 so 同时连用！because 后接完整句子（主+谓），because of 后只接名词/代词/doing 短语！",
        "theory": (
            "1. 原因连词三兄弟：\n"
            "   - because（因为）：语气最强，直接回答 Why 提问；\n"
            "   - since（既然，由于）：常放句首，表示双方已知的明显理由（Since everyone is here, let's begin.）；\n"
            "   - as（由于，鉴于）：语气较弱，附带说明原因。\n"
            "2. **互斥铁律**：英语中 **because 与 so 绝对不能同时出现**，二选一！（Because it was late, we went home. = It was late, so we went home.）。\n"
            "3. **because vs because of 黄金辨析**：because 是连词，后接【完整句子（有主语有动词）】；because of 是介词短语，后接【名词、代词或动名词短语】（because of the heavy rain / because it rained heavily）。"
        ),
        "formulas": (
            "互斥公式：Because + 原因句, + 结果句.  ⇔  原因句, so + 结果句.\n"
            "结构分辨：because + 句子（主+谓） ｜ because of + 名词短语"
        ),
        "pitfalls": (
            "① 翻译/作文写成 Because the team worked hard, so they won.(✕)——去掉 so！\n"
            "② 回答 Why 提问时错用 since 或 as（回答 Why 必须用 because）；\n"
            "③ 把 because of 后面接完整句子（because of it rained ✕），或把 because 后面直接接名词（because the bad weather ✕）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 16/20 套（80% 必考），为 Unit 5 Teamwork 核心语法，并常在回答问题 Why 题中直接考查。",
        "ask_style": "语篇连词选择、because 与 because of / so 同义句转换、阅读回答问题 Why 规范作答。",
        "solve_order": "先看后面是「完整句子」还是「名词短语」分清 because / because of → 再查全句有没有 so → 回答 Why 句首直接写 Because + 完整句！",
        "mindset": "双互斥打包记住：「Although 不见 but，Because 不见 so；有 of 接名词，无 of 接句子！」",
        "raw_fill": _meta("clause_connector_lab", 16),
    },
    {
        "kp": "6.1",
        "chapter": "模块一 · 新教材核心语法（U1–U6）",
        "name": "Unit 6 条件状语从句（if / unless 主将从现）",
        "covers": 18,
        "level": "必考",
        "sort_order": 601,
        "one_liner": "if（如果）和 unless（= if ... not，除非）引导条件从句严守「主将从现 / 主情从现 / 主祈从现」——从句绝不用 will，但主语三单千万别忘加 -s！",
        "theory": (
            "1. 三大黄金时态口诀：\n"
            "   - **主将从现**：主句用一般将来时（will do），if/unless 从句用【一般现在时】（If it rains tomorrow, we will stay at home.）；\n"
            "   - **主情从现**：主句含情态动词（can/may/must/should），从句用一般现在时（You can improve if you practice daily.）；\n"
            "   - **主祈从现**：主句是祈使句，从句用一般现在时（Turn off the tap if you don't use water.）。\n"
            "2. **unless = if ... not（除非 / 如果不）**：unless 本身已含否定意义，其后从句一般用肯定形式（You will fail unless you work hard. = You will fail if you don't work hard.）。\n"
            "3. 零条件句（客观科学真理）：主从句都用一般现在时（If you heat ice, it melts.）。"
        ),
        "formulas": (
            "主句 will do / can do / 祈使句  +  if / unless  +  从句 do / does（三单加 -s！）\n"
            "同义转换：if ... don't / doesn't do  ⇔  unless ... do / does"
        ),
        "pitfalls": (
            "① 头号高频错：看到 tomorrow / next week 就往 if 从句里写 will（If it will rain tomorrow ✕ → If it rains tomorrow）；\n"
            "② 知道去 will 了，却忘了把动词变三单（If it rain tomorrow ✕ → If it rains；If he work hard ✕ → If he works hard）；\n"
            "③ if...not 改 unless 时忘记去掉 don't/doesn't，或去 doesn't 后忘记把动词恢复三单 -s（if he doesn't hurry → unless he hurries！）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 18/20 套（90% 超级必考！），既是 Unit 6 核心语法，也是句型转换与未来生活作文的头号加分句！",
        "ask_style": "语篇填空考动词时态（主将从现）、if/unless 辨析、if...not 与 unless 同义句转换、中译英与作文结尾升华句。",
        "solve_order": "先圈出 if / unless 划出从句括号 → 从句动词立刻划掉 will → 查从句主语是否三单（加 -s/-es！）→ 主句按语境配 will / can / 祈使句！",
        "mindset": "if/unless 改写终极陷阱：删掉 doesn't 变 unless 时，别忘了把 doesn't 之前“吸走的 -s”还给实义动词（doesn't study → unless he studies）！",
        "raw_fill": _meta("clause_connector_lab", 18),
    },
    # ===================== 模块二：词汇与句型综合运用（5 考点，面向全上海八上四大高失分题型）=====================
    {
        "kp": "7.1",
        "chapter": "模块二 · 词汇与句型综合运用",
        "name": "句型转换（改否定·一般疑问·划线提问·感叹句）",
        "covers": 12,
        "level": "高频",
        "sort_order": 701,
        "one_liner": "改否定/疑问先查「be 动 / 情态 / 助动」，没有就请 do/does/did 照妖镜——does/did 一出场，实义动词立刻现原形！",
        "theory": (
            "1. 改否定句与一般疑问句「三看顺序」：\n"
            "   - 一看句中有无 be 动词（am/is/are/was/were）或情态动词（can/will/must/should）：有则直接加 not 或提前到句首；\n"
            "   - 二看若全句只有实义动词：根据时态和主语请出【do / does / did】，构成 don't/doesn't/didn't + **动词原形**，或 Do/Does/Did + 主语 + **动词原形**；\n"
            "   - 三查词形联动：some 变 any，already 变 yet，too 变 either，both 变 neither。\n"
            "2. 对划线部分提问 = **【特殊疑问词 + 一般疑问句语序】**：\n"
            "   - 频率（twice a week）→ How often；时长（for two hours）→ How long；将来多久后（in 10 years）→ How soon；距离 → How far；价格/不可数 → How much；方式 → How；原因 → Why。\n"
            "3. 感叹句「去主谓、看末尾」两秒法：\n"
            "   - 先把句尾「主语+谓语」（如 it is / they are）划掉；\n"
            "   - 看剩下的最后一个中心词：是【名词】用 **What**（单数可数加 a/an：What an exciting film it is!；复数/不可数不加 a/an：What useful advice it is!）；是【形容词/副词】用 **How**（How fast the train runs!）。"
        ),
        "formulas": (
            "照妖镜口诀：does / doesn't / did / didn't + 动词原形（绝不留 -s / -ed！）\n"
            "感叹句口诀：划掉主谓看尾巴——名用 What（单可数加 a/an，复数不可数光秃秃），形副直接用 How！"
        ),
        "pitfalls": (
            "① 头号粗心坑：改否定/疑问请出 doesn't / didn't 后，忘记把后面的动词还原原形（doesn't goes ✕、Did he went ✕）；\n"
            "② 特殊陷阱动词 have（实义“有/吃/上”）：一般现在时改否定是 doesn't have（不是 hasn't！），过去式 had 改否定是 didn't have！\n"
            "③ 过去式不规则动词（put / cut / read / cost / hurt）同形伪装：He read a book yesterday. 主语三单却没加 s → 说明 read 是过去式，改否定必须用【didn't read】而非 doesn't read！\n"
            "④ 感叹句看到不可数名词（news / advice / information / weather / fun）误加 a/an（What a good news ✕ → What good news!）。"
        ),
        "exam_freq": "2025–2026 上海期末卷及《复习宝典专题04》高频必考（8/20 套 + 宝典 51 题专项），单题 2 分错一词全扣！",
        "ask_style": "按括号要求改否定句、一般疑问句、对划线部分提问、改为感叹句（严格限每空一词）。",
        "solve_order": "先圈原句谓语判时态与三单 → 检查有无 be/情态 → 请 do/does/did 并把动词打回原形 → 复查 some→any 与句首大写、句末标点！",
        "mindset": "每做完一道句型转换，用手指点住 does/did 默念：「照妖镜来了，后面的动词脱掉 -s/-ed 了吗？」，正确率立刻拉满！",
        "raw_fill": _meta("sentence_transform_lab", 12),
    },
    {
        "kp": "7.2",
        "chapter": "模块二 · 词汇与句型综合运用",
        "name": "句型转换（同义句转换与合并状语从句）",
        "covers": 12,
        "level": "高频",
        "sort_order": 702,
        "one_liner": "掌握上海八上 8 组高频同义句黄金模板（too...to / so...that / enough to、if...not / unless、spend / take / cost / pay、not...until、although / but）即可秒杀改写压轴！",
        "theory": (
            "1. 「太……而不能」三剑客互换：\n"
            "   - so + adj. + that + 否定从句 ⇔ too + adj. + (for sb.) + to do ⇔ not + 反义 adj. + enough + to do\n"
            "   （例：The box is so heavy that he can't carry it. = The box is too heavy for him to carry. = The box isn't light enough for him to carry.）\n"
            "2. 「花费」四动词互换：\n"
            "   - 人 spend 时间/钱 (in) doing / on sth. ⇔ It takes 人 时间 to do sth. ⇔ 物 cost 人 钱 ⇔ 人 pay 钱 for 物（注意过去式 spent / took / cost / paid！）。\n"
            "3. 「为了/目的」互换：so that + 从句 ⇔ in order to do / to do。\n"
            "4. 合并状语从句 4 大高频：\n"
            "   - if ... not ⇔ unless（去 doesn't 记得把动词还回三单 -s！）；\n"
            "   - 句1, but 句2 ⇔ Although 句1, 句2（去 but！）；\n"
            "   - 句1, so 句2 ⇔ Because 句1, 句2（去 so！）；\n"
            "   - 疑问词 + sb. should/can do ⇔ 疑问词 + to do（如 how I can use it → how to use it）。"
        ),
        "formulas": (
            "too...to ⇔ so...that(否定) ⇔ not + 反义词 + enough to\n"
            "人 spend ... doing  ⇔  It takes/took 人 时间 to do\n"
            "if ... doesn't do  ⇔  unless ... does（归还三单 -s！）"
        ),
        "pitfalls": (
            "① too...to 改写时结尾多写了代词 it（The box is too heavy to carry it ✕ → 删掉 it！）；\n"
            "② not ... enough to 忘记把形容词换成【反义词】（too young → not old enough；too heavy → not light enough）；\n"
            "③ It takes/took sb. time to do 忘记保持与原句 spent 相同的【过去时 took】！"
        ),
        "exam_freq": "上海八上期末句型转换板块核心拉分题（每套含句型转换卷必考 2–3 题，每题 2 分）。",
        "ask_style": "保持句意基本不变（Keep the sentence meaning the same）每空限填一词，或两句合并为一句。",
        "solve_order": "先识别原句触发词（too/so/spend/if not/but/so）→ 套对应同义骨架 → 严格核对空数（每空一词）+ 时态一致 + 三单一致！",
        "mindset": "改写完把新句子默读一遍，重点检查三件事：① 原句过去式新句有没有保持过去式？② 空数对不对？③ 删掉 doesn't 后三单还回去了吗？",
        "raw_fill": _meta("sentence_transform_lab", 12),
    },
    {
        "kp": "7.3",
        "chapter": "模块二 · 词汇与句型综合运用",
        "name": "情景对话与补全对话（六大上海高频场景）",
        "covers": 18,
        "level": "必考",
        "sort_order": 703,
        "one_liner": "补全对话别硬猜！紧抓三把万能钥匙：① 看下文答句反推问句；② 见 Yes/No 锁定一般疑问句；③ 背熟 6 大生活场景地道回应句（道歉/感谢/建议/投诉/打电话/谈观点）！",
        "theory": (
            "1. 2025–2026 上海新八上英语 **90%（18/20 套）必考补全对话**（常为 5 选 5 或 6 选 5 选句补全，紧扣课本 Speaking 场景）。\n"
            "2. 上海八上 6 大必考情景功能句库：\n"
            "   - **提建议与回应**：Why not ...? / Shall we ...? / What about doing ...? → Good idea! / Sounds great! / I'd love to, but ...\n"
            "   - **感谢与道歉**：Thank you so much. → You're welcome. / My pleasure. / Don't mention it.；I'm sorry for ... → Never mind. / It doesn't matter. / That's all right.\n"
            "   - **产品投诉与求助（U2 课本核心）**：What's wrong with ...? / Can I help you? / There is something wrong with ... / Could I exchange it or get a refund?\n"
            "   - **谈论经历与观点（U3/U5/U6）**：How was your trip? / What do you think of ...? → I think it's ... / I couldn't agree more. / I'm afraid I disagree.\n"
            "   - **打电话用语**：May I speak to ...? → Speaking. / Hold on, please. / Who's calling?\n"
            "   - **祝贺与安慰**：Congratulations! / Good luck! / What a pity! / Take it easy."
        ),
        "formulas": (
            "解题三锚点：① 下句开头有 Yes/No/Sure → 上空必为一般疑问句或请求句；\n"
            "② 下句答时间/地点/原因/方式 → 上空必为对应特殊疑问句（When/Where/Why/How）；\n"
            "③ 标点符号定位：空格后是问号 ? 直接在选项里只筛问句！"
        ),
        "pitfalls": (
            "① 混用「答谢」与「答歉」：别人说 I'm sorry 错回 You're welcome（应回 Never mind / It doesn't matter）；别人说 Thank you 错回 It doesn't matter（应回 My pleasure / You're welcome）；\n"
            "② 中式直译回应：别人夸你 Your English is great! 错选 No, no, it's poor（地道英语应答 Thank you! / Thanks a lot!）；\n"
            "③ 只看上句不看下句——补全对话 70% 的线索藏在空格【后面那一句】里！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 18/20 套（90% 绝对必考！），通常 5–10 分，属于最容易短时间提满分的题型！",
        "ask_style": "给出一段 4–6 轮校园/数字产品投诉/团队合作/未来畅想对话，从 A–E（或 A–F 多余 1 项）中选出最合适句子补全对话。",
        "solve_order": "一扫全篇标点把所有带问号 ? 的空先挑出来 → 二盯每空下一句的关键词（Yes/No/Because/Sure/同词复现）→ 三每选完划掉该选项，最后通读一遍查语气连贯！",
        "mindset": "补全对话黄金法则：「上句看话题，下句定答案，问号缩一半，用完划掉绝不乱」！",
        "raw_fill": _meta("dialogue_builder_lab", 18),
    },
    {
        "kp": "7.4",
        "chapter": "模块二 · 词汇与句型综合运用",
        "name": "中译英与句子翻译四步搭句法",
        "covers": 10,
        "level": "高频",
        "sort_order": 704,
        "one_liner": "翻译句子绝不按中文语序逐字硬翻！严格走四步：「① 抓主谓宾骨架 → ② 定三单与时态 → ③ 时间地点放句尾 → ④ 精准套用括号指定词」！",
        "theory": (
            "1. 2025–2026 上海新八上英语 **50%（10/20 套）必考带提示词的中译英**（如：很有可能每个人将能探索最深的海洋 (likely) / 我对人工智能的未来感到乐观 (positive)）。\n"
            "2. 四步搭句法（彻底告别中式英语）：\n"
            "   - **第 1 步·抽骨架**：先找「谁（主语）+ 干什么/怎么样（谓语）+ 什么（宾语/表语）」；\n"
            "   - **第 2 步·套提示词**：立刻想清括号给定词的核心搭配（如 likely → It is likely that ... / be likely to do；positive → feel positive about；responsible → be responsible for；depend → depend on；instead → instead of）；\n"
            "   - **第 3 步·查时态与三单**：有“将/会”用 will，有“过去/昨天/曾经”用过去式，有“经常/每天”查主语三单加 -s/-es！\n"
            "   - **第 4 步·调语序**：英语中方式、地点、时间状语通常放句尾（顺序：方式 → 地点 → 时间），且切忌漏掉冠词 a/an/the 与复数 -s！"
        ),
        "formulas": (
            "上海八上 U1–U6 高频翻译神句型：\n"
            "1. It is + adj. + (for sb.) + to do sth.（做某事对某人来说是……的）\n"
            "2. sb. be likely to do / It is likely that ...（很可能……）\n"
            "3. be responsible for / depend on / be curious about / feel positive about / play an important role in\n"
            "4. not only ... but also ... / so ... that ... / as soon as ... / If ..., ... will ..."
        ),
        "pitfalls": (
            "① 中文“我非常喜欢它”按中文顺序错译成 I very like it(✕ → I like it very much)；\n"
            "② 漏掉 be 动词：形容词不能直接作谓语！“他对未来乐观”绝不能写成 He positive about...(✕ → He is/feels positive about...)；\n"
            "③ 漏掉第三人称单数 -s 或复数 -s，或者忘了把括号里的动词按时态/不定式变形；\n"
            "④ 漏用括号给定的提示词（漏用括号词哪怕翻译对也扣大半甚至 0 分！）。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 10/20 套（50% 高频），通常 3–5 句共 6–10 分，是最能体现基本功的拉分项！",
        "ask_style": "给出中文句子 + 括号内 1 个核心词或短语（均出自 Unit 1–6 重点词组），要求完整译成规范英文句子。",
        "solve_order": "先圈括号提示词写出它的固定搭配 → 再找中文主语和动词定骨架 → 放时间地点到末尾 → 停 3 秒专查「be 动词、三单 -s、时态、冠词复数、标点」！",
        "mindset": "翻译写完必做「五项体检」：① 括号词用了吗？② 形容词前有 be/系动词吗？③ 三单加 -s 了吗？④ 时态对吗？⑤ 句首大写+句号了吗？",
        "raw_fill": _meta("translation_lego_lab", 10),
    },
    {
        "kp": "7.5",
        "chapter": "模块二 · 词汇与句型综合运用",
        "name": "词性转换与构词法（Word Building）",
        "covers": 12,
        "level": "高频",
        "sort_order": 705,
        "one_liner": "用所给词适当形式填空，先看空格前后的「位置密码」定词性（名/动/形/副），再套八上 U1–U6 必背构词前后缀变形！",
        "theory": (
            "1. 四大位置密码一秒定词性：\n"
            "   - **填名词**：冠词 a/an/the、形容词性物主代词（my/our/their）、形容词、介词后面（注意根据 many/several/some 或谓语判断要不要变**复数**！）；\n"
            "   - **填形容词**：be/feel/become/look/seem 等系动词后作表语，或名词前作定语，或 make/keep + 宾语 + adj.；\n"
            "   - **填副词（-ly）**：修饰实义动词（speak clearly）、修饰形容词（truly amazing）或放句首逗号前修饰全句（Luckily, ... / Suddenly, ...）；\n"
            "   - **填动词**：句中缺谓语（查时态+三单），或接在 to/enjoy/make 等结构后（查不定式/动名词）。\n"
            "2. 八上 U1–U6 高频构词后缀链：\n"
            "   - 动→名：invent→invention/inventor, protect→protection, pollute→pollution, educate→education, discuss→discussion, develop→development, argue→argument, succeed→success；\n"
            "   - 名/动→形：care→careful/careless, use→useful/useless, harm→harmful, help→helpful, comfort→comfortable, power→powerful, science→scientific, curiosity→curious, value→valuable；\n"
            "   - 否定前缀：un-(unusual/unhappy/uncomfortable), im-(impossible/impolite), dis-(disappear/disagree), in-(inconvenient/incorrect)。"
        ),
        "formulas": (
            "冠/形/介 + 名词（查复数！） ｜ 系动词 + 形容词 ｜ 动/形/句首 + 副词(-ly)\n"
            "反义检查：读句意有转折/消极语境时，警惕加否定前缀 un-/im-/dis-/in- 或后缀 -less！"
        ),
        "pitfalls": (
            "① 只变了词性却忘了语义取反（如语境说“没手机很不方便”，convenient 要变 inconvenient 而不是 convenience）；\n"
            "② 填名词忘了变复数（one of the greatest inventors，one of + 复数必加 s！）；\n"
            "③ 拼写易错词：true→truly（去 e 加 ly）、possible→possibly、comfortable→comfortably、happy→happily、succeed→success→successful→successfully！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 10/20 套 + 宝典 60 题专项，且已融入语篇短文填空，是 6–8 分必拿板块！",
        "ask_style": "单句或短文括号内给出原词，根据语境填入正确词形（名/形/副/动词时态/比较级/反义词）。",
        "solve_order": "先看空格前后词确定「要什么词性」→ 再读全句语义确定「肯定还是反义」→ 最后检查「名词单复数 / 动词三单时态 / 拼写去 e 变 i」！",
        "mindset": "遇到词形变换括号给形容词，80% 是考「变副词(-ly)」「变名词」「变比较级/最高级」或「加否定前缀 un-/im-/in-」四选一！",
        "raw_fill": _meta("tense_s_scanner", 12),
    },
    # ===================== 模块三：新中考语篇阅读与听力策略（4 考点）=====================
    {
        "kp": "8.1",
        "chapter": "模块三 · 新中考语篇阅读与听力",
        "name": "语篇语法选择与选词填空（新卷型核心）",
        "covers": 15,
        "level": "必考",
        "sort_order": 801,
        "one_liner": "2025 上海新卷把语法融进短文！选词填空先给方框词贴「名/动/形/副」标签再对空入座；语篇语法先定全文主时态再逐空查 U1–U6 语法！",
        "theory": (
            "1. 语篇语法选择（55% 新卷已采用，10 空左右）：把原先的单项选择融进一篇完整短文。核心考点 90% 落在：① 全文时态与三单一致；② U1/4/5/6 四大状语从句连词；③ U2 不定代词；④ U3 动词不定式；⑤ 冠词/介词/比较级。\n"
            "2. 选词填空（65% 卷必考，方框给 5–6 词选 4–5 空，每词限用一次）：\n"
            "   - **第一步（绝不跳步！）**：动笔先给方框里每个选项标词性（n. / v. / adj. / adv. / prep.），动词顺便标清原形/过去式/ing；\n"
            "   - **第二步**：回到短文看每空前后结构，确定该空需要什么词性，立刻把候选范围从 5 个缩到 1–2 个；\n"
            "   - **第三步**：结合上下文语义拍板，用完一个划掉一个！"
        ),
        "formulas": (
            "选词填空铁律：先标方框词性 → 再判空格词性 → 范围缩到 1~2 词再比语义 → 用完划掉防重复！\n"
            "语篇语法雷达：红扫三单时态 + 紫扫 U1–U6 从句/不定式/不定代词！"
        ),
        "pitfalls": (
            "① 不标词性凭感觉硬翻译，结果把名词塞进需要形容词的空里；\n"
            "② 语篇语法只盯空格那半句，没看前一句的过去式（yesterday / in 1990），导致整篇时态选错；\n"
            "③ 选词填空多出 1 个干扰词时没逐个核对，导致最后两空连环错位。"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷中，语篇语法占 55%（11/20）、选词填空占 65%（13/20），合计覆盖超 85% 新卷！",
        "ask_style": "左文右题：一篇 150–220 词的科技/校园/环保短文挖 8–10 空，或方框给 A–E/F 词汇补全短文。",
        "solve_order": "先花 15 秒扫首尾句定话题与主时态 → 选词题给方框标词性 → 逐空先定语法/词性再定语义 → 复读全篇核对通顺！",
        "mindset": "学会用本工作台的「左文右题双栏语篇台」+「🔍 隐藏语法雷达」，练上 5 篇就能养成一眼看穿语篇出题点的学霸眼光！",
        "raw_fill": _meta("tense_s_scanner", 15),
    },
    {
        "kp": "8.2",
        "chapter": "模块三 · 新中考语篇阅读与听力",
        "name": "阅读理解（细节定位·词义推断·信息匹配 A–F）",
        "covers": 20,
        "level": "必考",
        "sort_order": 802,
        "one_liner": "阅读理解严禁凭生活常识脑补！答案 100% 在原文里有证据句——先读题干圈定位词，回原文划证据句，警惕“偷换概念/绝对词/张冠李戴”！",
        "theory": (
            "1. **细节理解题（占 60%）**：先看题干圈出人名、数字、专有名词或核心实词 → 回原文扫读定位 → 精读定位句前后各 1 句 → 核对同义替换（如 not cheap = expensive, very few = hardly any）。\n"
            "2. **信息匹配题（30% 新卷流行，如 5 人需求配 A–F 书店/App/社团）**：先划出每人需求的 2 个硬性条件（如“周末有空 + 预算低于 50 元”）→ 逐一去 A–F 里找同时满足两条的唯一匹配项，划掉已选！\n"
            "3. **主旨大意 / 最佳标题 / 文章出处题**：重点读【首段、尾段与每段首句】；警惕以偏概全（只讲了某一段细节）的干扰项。\n"
            "4. **词义猜测题**：看划线词前后是否出现解释同位语、破折号、for example 举例或 but/however 反向提示。"
        ),
        "formulas": (
            "阅读四步铁律：先读题干划定位词 → 带问题回文找证据句 → 比对同义替换 → 排除绝对化词（only / always / never / all）！"
        ),
        "pitfalls": (
            "① 不回原文核对，凭自己平时知道的常识选了原文根本没提的选项；\n"
            "② 信息匹配题只对上 1 个关键词就秒选，忽略了第 2 个硬性限制（如时间冲突或年龄不符）；\n"
            "③ 问“Which is NOT true?”或“EXCEPT”时看漏 NOT，选成了正确项！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷 20/20 套（100% 必考！），分值高达 18–25 分。",
        "ask_style": "A 篇应用文/信息匹配（海报、书店、App 推荐）+ B 篇记叙/科普长文单选（细节、推断、词义、标题、出处）。",
        "solve_order": "先圈题干有没有 NOT/EXCEPT → 划定位词回左栏原文标出证据句 → 对比 4 个选项逐一排除无中生有与张冠李戴！",
        "mindset": "每做一道阅读题问自己一句：「这句话在原文第几段第几行？」——找得到证据句的题，几乎 100% 拿分！",
        "raw_fill": _meta("clause_connector_lab", 20),
    },
    {
        "kp": "8.3",
        "chapter": "模块三 · 新中考语篇阅读与听力",
        "name": "阅读回答问题（细节作答 + 开放压轴问满分模板）",
        "covers": 16,
        "level": "必考",
        "sort_order": 803,
        "one_liner": "前 4 题靠原文精准抄改（人称代词 I→he/she、一般疑问必答 Yes/No、Why 必答 Because）；最后 1 题开放问必须「先亮观点 + 再给 2 条紧扣文章的理由」！",
        "theory": (
            "1. **一般疑问句（Is/Was/Did/Does/Can...?）**：必须先写 `Yes, ...` 或 `No, ...`，且主语用代词、助动词与问句一致（如 Did Tom win? → Yes, he did. / No, he didn't.）。\n"
            "2. **特殊疑问句精确对应**：\n"
            "   - `When / Where`：带对介词（In 2025. / At school.）；\n"
            "   - `Why`：用 `Because + 完整句` 或 `To + 动词原形`；\n"
            "   - `How`：用 `By doing ...`；\n"
            "   - `What`：找准动作或名词，严禁整段照抄废话！\n"
            "3. **人称与时态必改**：原文第一人称 `I / my / we` 在回答关于主人公的问题时，必须转换成第三人称 `he/she / his/her / they`，且动词时态与问句一致（问句用 did → 答句用过去式！）。\n"
            "4. **最后 1 题开放压轴问（3–4 分）**：如 `Would you like to try ...? Why or why not?` 或 `What can we learn from ...?` → 黄金两步结构：**① 明确表态（Yes, I would. / I think...）+ ② 紧扣文章主旨给出 1–2 条具体且语法无错的理由（Because... / First... Besides...）**！"
        ),
        "formulas": (
            "回答问题三必查：① 问句人称/时态匹配了吗？② 介词/Because/By 漏了吗？③ 开放题表态+理由写全了吗？"
        ),
        "pitfalls": (
            "① 原文直接照抄 I was very happy 没改成 He/She was very happy——直接扣 1 分！\n"
            "② 问句是 Did she...? 却忘了写 Yes/No，或答句动词忘了变过去式；\n"
            "③ 开放题只写一句 Yes, I'd like to. 没写原因，白白丢掉一半分数！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷覆盖 16/20 套（80% 必考！），通常 10–12 分，是读写拉开差距的关键阵地！",
        "ask_style": "一篇励志故事/科技发明短文后附 5–6 个问答，含 1 道一般疑问 + 3–4 道细节特殊疑问 + 1 道开放观点题。",
        "solve_order": "一看问句首词定答句格式（Yes/No / Because / By / In）→ 二回文定位精简改人称时态 → 三用「表态 + Because/First...」拿下开放压轴问！",
        "mindset": "开放题绝不写复杂生僻词冒险！用八上最稳的句子「Yes, I'd like to. Because it can help me ... and make my life more convenient.」语法零错误直接满分！",
        "raw_fill": _meta("essay_builder_lab", 16),
    },
    {
        "kp": "8.4",
        "chapter": "模块三 · 新中考语篇阅读与听力",
        "name": "听力理解策略（预读预测·数字时间·转折陷阱）",
        "covers": 20,
        "level": "必考",
        "sort_order": 804,
        "one_liner": "听力决胜在「放音前 30 秒」！先划选项差异词预测问题；听到数字价格做小加减；听到 but / however / actually / in fact 立刻竖起耳朵——真答案全在后面！",
        "theory": (
            "1. 上海八上听力四大题型（共 24–25 分）：A 听句选图（5分）→ B 听对话选答（5–8分）→ C 听短文判断 T/F 或选择（5–6分）→ D 听短文填空/完成表格（8–10分）。\n"
            "2. **放音前预读黄金 30 秒**：看选项一眼反推考点——出现地点（hospital/bank/library）必问 Where；出现职业关系（teacher/doctor/waiter）必问 Who/Relationship；出现时间（8:00/8:15/8:30）必考时间加减！\n"
            "3. **上海听力四大高频陷阱**：\n"
            "   - **转折陷阱**：前面说本来想去 A，后面一句 `but / however / actually / instead` 改成 B → 只认转折后的！\n"
            "   - **数字时间计算**：如原价 15 元买两件（30 元）、会议 8:30 开始提前 15 分钟到（8:15）、昨天晴天今天下雨；\n"
            "   - **否定/委婉拒绝**：`I'd love to, but I have to...` 实际意思是【不去】！\n"
            "   - **D 篇听写拼写与单复数**：每空限填 1 词时，听完务必回查名词复数 `-s`、动词过去式/三单、句首大写！"
        ),
        "formulas": (
            "预读口诀：看选项找不同 → 猜问啥（Who/Where/When/How much/Why）→ 边听边打叉排干扰\n"
            "真答案雷达：but / however / actually / instead / sorry / I'd love to, but ..."
        ),
        "pitfalls": (
            "① 听到第一个出现的选项词就迫不及待选上，漏听了后半句的 but 反转；\n"
            "② 听写填空听到词了却拼错，或忘了加复数 `-s` / 动词 `-ed` / 专有名词大写；\n"
            "③ 有一题没听清一直纠结，结果连带错过下面两道题！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷 20/20 套（100% 必考，占全卷 24–25 分）！",
        "ask_style": "短对话听时间/地点/关系/态度 + 长短文抓细节与每空一词听写填空。",
        "solve_order": "放音前划选项差异词 → 第 1 遍抓主干与转折后信息 → 第 2 遍核对数字/细节并补齐听写拼写单复数！",
        "mindset": "每天用下方「纯离线 Web Speech 精听教练」练 5 分钟（先 1.0× 盲听 2 遍，再开原文看红色转折陷阱），一周听力就能稳稳上 22+！",
        "raw_fill": _meta("listening_coach_lab", 20),
    },
    # ===================== 模块四：期末英语写作模板与金句套餐（3 考点）=====================
    {
        "kp": "9.1",
        "chapter": "模块四 · 期末英语写作模板与金句",
        "name": "期末写作 ①：畅想未来（2050/2055）与数字生活观点模板",
        "covers": 14,
        "level": "必考",
        "sort_order": 901,
        "one_liner": "2025–2026 上海超半数区卷期末考「未来生活 / 数字科技」！套用「开头亮观点 + 主体两点（嵌 Although / to do）+ 结尾升华（嵌 If 主将从现）」三段模板稳拿 13–15/15！",
        "theory": (
            "1. 适用高频真题：《Life in 2050 / 2055 / 2100》《My hometown in 100 years》《My view on digital life / AI》（覆盖 U2 & U6）。\n"
            "2. **直接可套用的三段高分骨架（约 85 词，完美超 60 词线）**：\n"
            "   - **第 1 段·引出+亮态度（2 句）**：With the rapid development of technology, life in [2050] will be quite different from today. Personally, I feel positive and excited about it.\n"
            "   - **第 2 段·主体两点（交通/家居/学习任选 2 项，自然嵌入 U3/U4 语法）**：First of all, smart robots will help us do housework so that we can have more time to relax and stay with our families. Besides, although traffic is heavy now, flying cars powered by clean energy will make travel much faster and greener.\n"
            "   - **第 3 段·结尾升华（自然嵌入 U6 If 主将从现！）**：In a word, digital technology plays an important role in our life. If we use it wisely, our future will become brighter and happier!\n"
            "3. **必背 6 句万能加分金句**：\n"
            "   - ① With the rapid development of technology, ... is changing our daily life.\n"
            "   - ② It is convenient for us to ... with the help of ...\n"
            "   - ③ Although ... has some disadvantages, it brings us more benefits.\n"
            "   - ④ Not only will it save our time, but it will also protect the environment.\n"
            "   - ⑤ Personally, I feel positive about the future.\n"
            "   - ⑥ If we use technology wisely, our life will surely become better."
        ),
        "formulas": (
            "时态铁律：写未来生活主体统一用【一般将来时 will + 动词原形】（绝不写成 will becomes！）\n"
            "写数字生活观点主体统一用【一般现在时】（主语 technology / AI / everyone 别忘三单 +s！）"
        ),
        "pitfalls": (
            "① will 后面加了动词三单或 ing（will becomes ✕ → will become）；\n"
            "② 漏掉题目要求的要点（如题目要求写“你的看法 + 2 个方面 + 影响”，必须逐条打勾覆盖！）；\n"
            "③ 写了 Although ... but 或 Because ... so 中式双连词！"
        ),
        "exam_freq": "2025–2026 上海 20 套期末卷中超过 11 套直接考“Life in 2050/2055/2100”或“数字生活/AI”，绝对第一押题王！",
        "ask_style": "情境征文/论坛发帖，要求至少 60–80 词，写清态度/2 个变化方面及带来的影响。",
        "solve_order": "先圈题目 3 个必答要点 → 套上面三段骨架替换方括号主题词 → 写完用 10 秒专查「will+原形 / 三单 / 词数≥65 / 无双连词」！",
        "mindset": "点开下方「期末作文 6 主题万能模板工坊」，考前把未来生活和数字生活两套模板背熟，考场 12 分钟稳稳写出高分佳作！",
        "raw_fill": _meta("essay_builder_lab", 14),
    },
    {
        "kp": "9.2",
        "chapter": "模块四 · 期末英语写作模板与金句",
        "name": "期末写作 ②：团队合作与难忘经历记叙文模板",
        "covers": 10,
        "level": "高频",
        "sort_order": 902,
        "one_liner": "记叙文（U3 好奇心 / U5 团队合作 / 难忘经历）通篇主时态锁死【一般过去时】，按「起因（时间地点）→ 遇困与合作（Because/Although）→ 成功与感悟（learn to do）」三段写稳拿高分！",
        "theory": (
            "1. 适用高频真题：《My teamwork experience》《My unforgettable experience》《A curiosity-driven experience》（覆盖 U3 & U5）。\n"
            "2. **直接可套用的三段记叙文骨架（约 85 词）**：\n"
            "   - **第 1 段·交代背景（过去时）**：Last term, I had an unforgettable experience when our group prepared for [the school science show]. At first, everyone was excited to take part in it.\n"
            "   - **第 2 段·遇困→转折解决（嵌 U1/U4/U5 语法）**：However, we soon ran into a problem because we had different ideas. Although we felt worried at first, we decided to listen to each other patiently and divide the work fairly. Everyone tried their best to finish their own part on time.\n"
            "   - **第 3 段·结果与感悟（过去时+真理一般现在时）**：Finally, we won first prize! From this experience, I learned that teamwork makes difficult tasks easier. As the saying goes, \"Many hands make light work.\"\n"
            "3. **必背 5 句记叙文加分金句**：\n"
            "   - ① I will never forget the day when ...\n"
            "   - ② Although we faced many difficulties, nobody gave up.\n"
            "   - ③ With the help of my teammates, we managed to solve the problem.\n"
            "   - ④ Not only did I gain confidence, but I also understood the power of teamwork.\n"
            "   - ⑤ Many hands make light work.（众人拾柴火焰高——团队文神仙结尾！）"
        ),
        "formulas": (
            "记叙文时态红线：回忆过去经历，故事段所有动词一律用【过去式】（had / felt / decided / worked / won / learned），绝不中途滑回一般现在时！"
        ),
        "pitfalls": (
            "① 最大丢分点：写着写着第一句用 Last week I went...，第三句突然写成 Then he help me...（既丢过去式又丢三单！）；\n"
            "② 叙事流水账，没有“遇到小困难 → 合作/思考解决”的起伏和最后一句感悟升华！"
        ),
        "exam_freq": "2025–2026 上海期末卷及 U3/U5 单元大考核心写作体裁，紧扣《团队合作》与《难忘经历》。",
        "ask_style": "要求写一次难忘的团队合作/探索经历，包含时间、事件经过、遇到的问题及收获感受（≥60 词）。",
        "solve_order": "先圈过去时间词锁定通篇过去式 → 套「背景→遇困合作→成功感悟」三段骨架 → 逐个动词查过去式拼写！",
        "mindset": "背住这 10 个记叙文黄金过去式：had, went, saw, felt, decided, tried, worked, helped, won, learned —— 整篇不出错就是一类文！",
        "raw_fill": _meta("essay_builder_lab", 10),
    },
    {
        "kp": "9.3",
        "chapter": "模块四 · 期末英语写作模板与金句",
        "name": "期末写作 ③：今昔对比与建议信 / 节水倡议书模板",
        "covers": 10,
        "level": "高频",
        "sort_order": 903,
        "one_liner": "今昔对比用「In the past + 过去式 / Nowadays + 一般现在时」双时态精准对照；建议信与倡议书用「First/Second/Finally + should/It is important to do + 呼吁结尾」！",
        "theory": (
            "1. 适用高频真题：《Changes in my hometown/school/life》（U4 今昔对比）、《Protecting water at school》（U1 倡议书）、《Team rules / Advice to a club leader》（U5 建议信，如松江 2025 真题！）。\n"
            "2. **今昔对比万能骨架（U4）**：\n"
            "   - 开头：Great changes have taken place in [my hometown] over the years.（或 Over the past ten years, [my school] has changed a lot. — 若严守八上纯基础时态可写：Life in [my hometown] today is very different from that in the past.）\n"
            "   - 对比：In the past, roads were narrow and people usually walked or rode bikes. However, nowadays wide roads and clean subways make travel much easier.\n"
            "   - 结尾：Although life is busier now, I feel proud of these wonderful changes!\n"
            "3. **建议信 / 倡议书万能骨架（U1 & U5）**：\n"
            "   - 开头：I am writing to share some useful advice on [saving water / building a great team].\n"
            "   - 两条建议：First, it is important for us to [turn off the tap tightly after washing hands / set clear team rules]. Second, we should [reuse water to water plants / listen to each other politely] because small actions make a big difference.\n"
            "   - 结尾呼吁：Let's take action right now! If everyone plays a part, our [school / club] will become much better."
        ),
        "formulas": (
            "今昔双时态切换：In the past + 过去式 (were/walked/used to)  ⇄  Nowadays + 一般现在时 (are/is/makes)\n"
            "建议信三句式：First, we should do ... / Second, it is important for us to do ... / Why not do ...?"
        ),
        "pitfalls": (
            "① 今昔对比最易犯：写 In the past 忘了切回过去式，写 Nowadays 忘了切回一般现在时（且主语三单别忘 +s！）；\n"
            "② 建议信/倡议书忘写称呼 Dear ... 或落款 Yours, Li Hua（书信格式漏写常扣 1 分！）。"
        ),
        "exam_freq": "对应延安中学《Changes in my ...》、松江区《给戏剧社长的团队规则建议信》与 U1《校园节水倡议书》，均为 2025–2026 上海真题高频体裁！",
        "ask_style": "半命题作文《Changes in my _____》、给校报/社团负责人的建议信、或校园环保倡议书。",
        "solve_order": "先看体裁（信件/倡议书补称呼落款）→ 今昔文严格按过去/现在分段切时态 → 建议文用 First/Second/Finally 清晰分点 + If 主将从现结尾！",
        "mindset": "写建议信和倡议书把「First / Second / In a word / Let's take action now!」四个路标词放显眼位置，阅卷老师 3 秒给高分！",
        "raw_fill": _meta("essay_builder_lab", 10),
    },
]
