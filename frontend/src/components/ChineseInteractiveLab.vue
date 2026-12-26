<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  demoKey: { type: String, required: true },
})

/* ==================== 1. poem_dictation_lab: 18 首官方必背古诗词挖空默写 & 易错字诊所 ==================== */
const pdIdx = ref(0)
const pdHide = ref(true)
const pdPoems = [
  { title: '雁门太守行', author: '唐·李贺', hot: '🔥 7/11 套', prompt: '从听觉和视觉铺写阴寒惨烈战地气氛的句子：', ans: '角声满天秋色里，塞上燕脂凝夜紫。', trap: '燕脂（非“胭脂”！）、凝（两点水）', full: '黑云压城城欲摧，甲光向日金鳞开。角声满天秋色里，塞上燕脂凝夜紫。半卷红旗临易水，霜重鼓寒声不起。报君黄金台上意，提携玉龙为君死。' },
  { title: '春望', author: '唐·杜甫', hot: '🔥 7/11 套', prompt: '细节刻画诗人忧国思亲、日益苍老的尾联：', ans: '白头搔更短，浑欲不胜簪。', trap: '簪（竹字头，非“插”）、搔（提手旁）', full: '国破山河在，城春草木深。感时花溅泪，恨别鸟惊心。烽火连三月，家书抵万金。白头搔更短，浑欲不胜簪。' },
  { title: '赤壁', author: '唐·杜牧', hot: '🔥 6/11 套', prompt: '借旧物引出对前朝兴亡感慨的首二句：', ans: '折戟沉沙铁未销，自将磨洗认前朝。', trap: '戟（戈字旁）、销（金字旁，非“消”！）', full: '折戟沉沙铁未销，自将磨洗认前朝。东风不与周郎便，铜雀春深锁二乔。' },
  { title: '饮酒（其五）', author: '东晋·陶渊明', hot: '🔥 5/11 套', prompt: '写采菊抬头偶遇南山、物我合一的千古名句：', ans: '采菊东篱下，悠然见南山。', trap: '篱（竹字头）、见南山（非“望南山”！）', full: '结庐在人境，而无车马喧。问君何能尔，心远地自偏。采菊东篱下，悠然见南山。山气日夕佳，飞鸟相与还。此中有真意，欲辨已忘言。' },
  { title: '如梦令', author: '宋·李清照', hot: '🔥 5/11 套', prompt: '写尽兴晚归误入莲池、惊起水鸟的句子：', ans: '兴尽晚回舟，误入藕花深处。争渡，争渡，惊起一滩鸥鹭。', trap: '藕（草字头）、鸥鹭（均为鸟字边/底）', full: '常记溪亭日暮，沉醉不知归路。兴尽晚回舟，误入藕花深处。争渡，争渡，惊起一滩鸥鹭。' },
  { title: '渔家傲', author: '宋·李清照', hot: '高频词作', prompt: '感叹路途漫长、空有才华难施展的句子：', ans: '我报路长嗟日暮，学诗谩有惊人句。', trap: '嗟（口字旁）、谩（言字旁，非“漫”！）', full: '天接云涛连晓雾，星河欲转千帆舞。仿佛梦魂归帝所，闻天语，殷勤问我归何处。我报路长嗟日暮，学诗谩有惊人句。九万里风鹏正举。风休住，蓬舟吹取三山去！' },
  { title: '使至塞上', author: '唐·王维', hot: '山水名篇', prompt: '以“直”“圆”构图展现边塞雄浑壮美的名句：', ans: '大漠孤烟直，长河落日圆。', trap: '燕然（非“雁然”）、征蓬（草字头）', full: '单车欲问边，属国过居延。征蓬出汉塞，归雁入胡天。大漠孤烟直，长河落日圆。萧关逢候骑，都护在燕然。' },
  { title: '黄鹤楼', author: '唐·崔颢', hot: '山水名篇', prompt: '登楼远眺汉阳明丽春景的颈联：', ans: '晴川历历汉阳树，芳草萋萋鹦鹉洲。', trap: '萋萋（草字头，非“凄凄”！）、鹦鹉洲（三点水）', full: '昔人已乘黄鹤去，此地空余黄鹤楼。黄鹤一去不复返，白云千载空悠悠。晴川历历汉阳树，芳草萋萋鹦鹉洲。日暮乡关何处是？烟波江上使人愁。' },
  { title: '野望 / 龟虽寿 / 赠从弟', author: '第三单元必背', hot: '防冷门字', prompt: '三大最易失分冷门字集中核对：', ans: '徙倚欲何依 / 老骥伏枥 / 岂不罹凝寒', trap: '徙倚（非徒倚）、枥（木字旁）、罹（四字头+惟）', full: '《野望》东皋薄暮望，徙倚欲何依。树树皆秋色，山山唯落晖。｜《龟虽寿》老骥伏枥，志在千里；烈士暮年，壮心不已。｜《赠从弟》岂不罹凝寒？松柏有本性。' },
]
const pdCur = computed(() => pdPoems[pdIdx.value])

/* ==================== 2. poem_appreciation_lab: 古诗词三步鉴赏仪 ==================== */
const paIdx = ref(0)
const paCases = [
  { name: '《春望》破/深', line: '国破山河在，城春草木深。', step1: '释字：“破”写国都沦陷残破，“深”写春草繁密无人修剪。', step2: '手法：以春天草木繁盛的乐景反衬国破人稀的哀情（对比/反衬）。', step3: '情感：抒发安史之乱中沉痛的忧国伤时之情。' },
  { name: '《雁门太守行》设色', line: '黑云压城城欲摧，甲光向日金鳞开。', step1: '意象：“黑云”喻敌军压境，“金鳞”喻日光映照下的守军铠甲。', step2: '手法：比喻 + 夸张 + 黑金浓烈色彩对比。', step3: '情感：渲染战局危急，凸显将士严阵以待、英勇无畏的昂扬斗志。' },
  { name: '《赤壁》以小见大', line: '东风不与周郎便，铜雀春深锁二乔。', step1: '句意：假设赤壁之战若无东风相助，东吴二乔也将被锁入铜雀台。', step2: '手法：咏史怀古 + 以小见大（二乔命运映照东吴存亡）+ 假设议论。', step3: '情感：强调机遇重要，更曲折抒发诗人怀才不遇的抑郁不平。' },
  { name: '《饮酒》炼字“见”', line: '采菊东篱下，悠然见南山。', step1: '释字：“见”为无意间偶见（非刻意远“望”）。', step2: '画面：采菊抬头之际南山自然映入眼帘，物我合一、浑然天成。', step3: '情感：表现诗人远离尘嚣、淡泊闲适的归隐之乐。' },
]

/* ==================== 3. classical_vocab_lab: 文言实词一词多义 & 使动通假矩阵 ==================== */
const cvIdx = ref(0)
const cvWords = [
  { word: '绝', tag: '高频多义', meanings: ['① 隔绝/断绝：沿溯阻绝（《三峡》）', '② 消失/停止：哀转久绝（《三峡》）/ 猿则百叫无绝', '③ 绝妙/独一无二：奇山异水，天下独绝（《与朱元思书》）'] },
  { word: '拂', tag: '易混双义', meanings: ['① 违背：行拂乱其所为（《生于忧患》）', '② 通“弼”，辅佐：入则无法家拂士（《生于忧患》）——⚠ 两处绝不混译！'] },
  { word: '许', tag: '高频迁移', meanings: ['① 赞同/答应：杂然相许（《愚公移山》）', '② 左右/大约（表约数）：自富阳至桐庐一百许里（《与朱元思书》）'] },
  { word: '去', tag: '古今异义', meanings: ['① 离开（古义高频！）：委而去之（《得道多助》）/ 其妻请去（课外晏子）', '② 距离：相去甚远（课外高频迁移）'] },
  { word: '固', tag: '高频迁移', meanings: ['① 顽固：汝心之固，固不可彻（《愚公移山》）', '② 巩固：固国不以山溪之险（《得道多助》）', '③ 坚决/本来：固辞不受（课外常见“坚决推辞”）'] },
  { word: '淫/移/屈', tag: '使动三连', meanings: ['① 富贵不能淫：使……迷惑（《富贵不能淫》）', '② 贫贱不能移：使……动摇（《富贵不能淫》）', '③ 威武不能屈：使……屈服（《富贵不能淫》）——⚠ 漏译“使”字直接扣分！'] },
  { word: '曾/衡/反/惠', tag: '必背通假', meanings: ['① 曾益其所不能（曾=增，增加）', '② 衡于虑（衡=横，梗塞不顺）', '③ 始一反焉 / 窥谷忘反（反=返，返回）', '④ 汝之不惠（惠=慧，聪明）；亡以应（亡=无，没有）'] },
]

/* ==================== 4. reading_formula_lab: 现代文主观题阅卷采分点拼装台 ==================== */
const rfIdx = ref(0)
const rfStep = ref(3)
const rfTemplates = [
  {
    name: '说明文 · “能否删去”',
    q: '加点词“大约 / 主要 / 几乎 / 通常 / 之一”能否删去？（3 分）',
    parts: [
      { score: '0.5 分', label: '① 明确表态', text: '不能删去。' },
      { score: '1.0 分', label: '② 定性解词', text: '“XX”表【范围/估计/时间/程度】限制，说明了……（结合原句语义，点出存在特例）。' },
      { score: '1.0 分', label: '③ 删后变化', text: '若删去，句意变成过于绝对的“全部/恰好/唯一”，与客观事实不符。' },
      { score: '0.5 分', label: '④ 扣语言特点', text: '体现了说明文语言的【准确性和严密性】。' },
    ],
  },
  {
    name: '说明文 · 说明方法作用',
    q: '画线句运用了什么说明方法？有何作用？（3 分）',
    parts: [
      { score: '1.0 分', label: '① 准确命名（禁写记叙术语！）', text: '列数字 / 举例子 / 作比较（✕对比）/ 打比方（✕比喻）/ 分类别（写全句中全部方法！）。' },
      { score: '1.0 分', label: '② 专属效应词', text: '准确具体 / 具体有力 / 突出强调 / 生动形象 / 条理清晰地说明了……' },
      { score: '1.0 分', label: '③ 扣本段特征', text: '回该段首句（中心句）抄出说明对象的具体特点！' },
    ],
  },
  {
    name: '记叙文 · 人物描写赏析',
    q: '从人物描写角度赏析画线句。（3 分）',
    parts: [
      { score: '1.0 分', label: '① 判定描写 + 抓动词', text: '运用【动作/语言/神态/外貌/心理】描写，抓住“捏、挑、摩挲”等精准词语；' },
      { score: '1.0 分', label: '② 还原画面状态', text: '生动细致地刻画出人物当时……的神情/专注状态；' },
      { score: '1.0 分', label: '③ 落脚品质情感', text: '表现了人物……的性格品质（或内心情感）。' },
    ],
  },
  {
    name: '记叙文 · 环境描写作用',
    q: '第 X 段自然环境描写有何作用？（3 分）',
    parts: [
      { score: '1.0 分', label: '① 气氛渲染', text: '交代时间地点背景，渲染了……（阴冷压抑 / 宁静祥和）的气氛；' },
      { score: '1.0 分', label: '② 烘托人物', text: '烘托了人物此刻……的心情（若景喜人悲则答“以乐景衬哀情/反衬”）；' },
      { score: '1.0 分', label: '③ 情节铺垫', text: '为下文……情节发展作铺垫（或推动情节）。' },
    ],
  },
  {
    name: '记叙文 · 标题含义与作用',
    q: '结合全文分析标题的含义或妙处。（3–4 分）',
    parts: [
      { score: '1.5 分', label: '① 表层含义', text: '指文中具体的物件、场景或事件（如冬夜弄堂口那盏照明灯）；' },
      { score: '1.5 分', label: '② 深层象征', text: '象征人物……的温暖品质/精神力量，揭示或暗示主旨；' },
      { score: '1.0 分', label: '③ 结构与效果', text: '作为贯穿全文的线索（使文章形散神聚）/ 设悬念吸引阅读兴趣。' },
    ],
  },
  {
    name: '记叙文 · 句段结构作用',
    q: '分析第 X 段在文中的作用。（4 分）',
    parts: [
      { score: '2.0 分', label: '① 内容上', text: '写了什么具体事件/细节，表现了人物……的情感或深化了……的主旨；' },
      { score: '2.0 分', label: '② 结构上（看位置！）', text: '开头=开篇点题+引出下文+设悬念｜中间=承上（具体事）启下（具体事）｜结尾=总结全文+照应标题/开头！' },
    ],
  },
]

/* ==================== 5. red_classic_lab: 名著《红岩》(100%) + 《红星照耀中国》人物图谱 ==================== */
const rcBook = ref('hongyan') // hongyan | hongxing
const rcPick = ref(0)
const rcData = {
  hongyan: [
    { name: '🔥 江姐（江竹筠）', role: '川东地下党核心', plots: '城墙见丈夫头颅强忍悲痛继续工作；叛徒甫志高出卖被捕；竹签钉十指高喊“竹签子是竹子做的，共产党员的意志是钢铁！”；狱中绣五星红旗。', spirit: '坚贞不屈、沉着刚毅、大义凛然、对胜利充满信念。' },
    { name: '⛰️ 许云峰', role: '重庆地下党工委书记', plots: '沙坪书店识破隐患果断转移；茶园挺身掩护李敬原从容被捕；潮湿地牢用双手和铁镣挖穿石壁为战友留越狱通道；临刑痛斥徐鹏飞。', spirit: '机智敏锐、舍己为人、视死如归、大智大勇。' },
    { name: '📜 成岗', role: '《挺进报》秘密印刷者', plots: '家中秘密印《挺进报》；被捕后在魔窟坚持出狱中《挺进报》；拒绝自白，挥笔写下气壮山河的《我的“自白”书》。', spirit: '忠于信仰、宁折不弯、革命乐观主义精神。' },
    { name: '🕊️ 小萝卜头（宋振中）', role: '年龄最小的烈士', plots: '8 个月随母入狱；在黄显声教导下用铅笔头刻苦学习；借自由活动秘密传递情报；捉到小虫子又放飞向往自由。', spirit: '纯真善良、勤奋好学、机智勇敢、渴望光明自由。' },
    { name: '🎭 华子良', role: '十五年装疯联络员', plots: '忍辱负重在白公馆装疯卖傻十五年，赢得特务信任后借买菜机会作为秘密联络员，最终将狱中越狱计划传给地下党。', spirit: '忍辱负重、深谋远虑、坚韧隐忍的斗争智慧。' },
    { name: '⚡ 刘思扬 vs 甫志高', role: '正反人物鲜明对比', plots: '刘思扬出身豪门却散尽家财投身革命、识破敌人诱降；叛徒甫志高贪生怕死出卖江姐与许云峰。', spirit: '正反对比凸显真信仰不靠出身而靠生死考验！' },
  ],
  hongxing: [
    { name: '⭐ 毛泽东', role: '中共中央核心领袖', plots: '住简陋窑洞、穿打补丁衣服、爱吃辣椒、博览群书、精力过人，与斯诺深夜长谈中国革命前途。', spirit: '生活简朴、平易近人、深谋远虑、极富战略远见。' },
    { name: '🌿 周恩来', role: '红军领袖与外交风范', plots: '首次见斯诺用流利英语问候并亲自为其规划 92 天采访行程；温和冷静、极重细节。', spirit: '温文尔雅、平易近人、头脑冷静、细心周密。' },
    { name: '🔥 彭德怀', role: '红军前敌总指挥', plots: '穿着缴获降落伞改制的背心，把棉衣披在小号手身上，爱和士兵同吃同住、性格爽朗率直。', spirit: '率直坦荡、吃苦耐劳、爱护部下、疾恶如仇。' },
    { name: '🐎 朱德', role: '“红军之父”总司令', plots: '温和谦逊、沉默寡言，长征途中常常把自己的马让给疲惫或受伤的普通战士骑。', spirit: '温和质朴、与战士同甘共苦、身先士卒。' },
    { name: '🎺 “红小鬼”', role: '苏区少年战士群像', plots: '严查路条连彭德怀也不放行、刻苦识字学习、拒绝特殊照顾，满怀革命自豪感。', spirit: '乐观坚韧、严守纪律、自尊自强、朝气蓬勃。' },
  ],
}
const rcCurList = computed(() => rcData[rcBook.value])
const rcCurHero = computed(() => rcCurList.value[rcPick.value] || rcCurList.value[0])

/* ==================== 6. practical_news_lab: 新闻标题压缩与非连四大排雷台 ==================== */
const pnTab = ref(0)
const pnTraps = [
  { name: '雷区 1 · 以偏概全', orig: '原文：约 68% 的受访初中生希望增加纸质共读课。', fake: '错项：所有初中生都喜欢纸质共读课。', fix: '圈出「所有/全部/仅/一定」，回原文核对百分比与限定词！' },
  { name: '雷区 2 · 混淆时态', orig: '原文：预计明年试点校将扩大至 50 所。', fake: '错项：目前全市试点校已经达到 50 所。', fix: '把「预计/将要/有望」（未然）偷换成「已经/目前」（已然）是上海卷最爱！' },
  { name: '雷区 3 · 强加因果', orig: '原文：户外光照可降低近视风险约 30%—40%。', fake: '错项：只要每天晒太阳 2 小时，就绝对不会近视。', fix: '降低风险 ≠ 绝对不近视；见到「只要……就绝对」立刻判错！' },
  { name: '雷区 4 · 拟新闻标题', orig: '导语：10月18日上午，上海首座零碳校园雨水科普馆在浦东正式开馆，将面向中小学生免费开放。', fake: '压缩公式：主体 + 核心事件（限 18 字以内）', fix: '满分标题：上海首座零碳校园雨水科普馆开馆（15 字，干净利落！）' },
]

/* ==================== 7. comprehensive_task_lab: 综合运用 5 大模板器 ==================== */
const ctTab = ref(0)
const ctItems = [
  { name: '宣传标语', rule: '紧扣主题 + 对偶押韵 + 12–18 字短小有力', sample: '赏非遗雅韵，传匠心薪火。｜承红岩薪火，做时代少年。' },
  { name: '活动栏目对齐', rule: '先数已给示例的字数、标点与词性结构，100% 照格式仿写！', sample: '示例：【寻·诚信典故】【讲·身边信义】→ 补写：【践·诚信之约】【演·诚信短剧】' },
  { name: '邀请函 4 查', rule: '① 称呼顶格写；② 正文含具体时间+地点+活动；③ 敬辞得体（诚挚邀请/敬请莅临）；④ 落款署名在上、日期在下！', sample: '切忌把日期写在单位上面，切忌写“务必准时参加，别迟到”！' },
  { name: '病句 5 雷词', rule: '见「通过…使…」(缺主语) / 「能否…是…」(两面对一面) / 「防止/切忌+不」(否定失当) / 「大约…左右」(重复) 立刻报警！', sample: '改法：删“通过”或“使”；删“能否”；删多余“不”；删“左右”。' },
  { name: '对联仄起平收', rule: '字数同、词性对；上联末字为仄声（三、四声），下联末字为平声（一、二声）！', sample: '上联：寸心守信书香远（yuǎn 三声仄）｜下联：尺素传真墨韵长（cháng 二声平）' },
]

/* ==================== 8. cn_essay_workshop_lab: 600 字全命题记叙文 4 大母题工坊 ==================== */
const ceIdx = ref(0)
const ceCopied = ref(false)
const ceChecks = ref([false, false, false, false])
const ceThemes = [
  {
    name: '① 《另一种温度》',
    tag: '2025 黄浦同源 · 亲情/沉默守望',
    trap: '避坑：别写“发烧送医院/盖被子”老套路！紧扣“另一种”，写严厉、沉默、克制背后的深沉爱意。',
    open: '书桌抽屉最里层，静静躺着半张磨平了棱角的细砂纸。每当指腹轻轻划过它微糙的背面，那个深秋午后的画面便浮现眼前——原来沉默的守护，也有滚烫的温度。',
    climax: '【100 字慢镜头示范】爷爷架起老花镜，干瘦的手背青筋微凸，捏着细砂纸沿着旧木凳破损的边角来回慢推。每磨几下，他便凑近轻轻吹开细碎木屑，再用布满老茧的指腹细细摩挲一遍，确认再无一根扎手的毛刺，才微微舒展了眉头。',
    close: '暮色漫进阳台，旧木凳的边角泛着温润柔光。他从未说过一句动听的关切，却把最妥帖的温柔磨进了日常棱角里——那沉默而笃定的守望，正是生命里另一种直抵心底的温度。',
  },
  {
    name: '② 《直面困境》',
    tag: '2025 普陀同源 · 成长蜕变',
    trap: '避坑：别一笔带过“我努力了就考了第一”！要写活「想逃避的挣扎 → 咬牙迈出第一步 → 具体攻克过程」。',
    open: '窗外冷风拍打着玻璃，桌面上那张画满刺眼红叉的试卷微微卷起边角。那一刻我真想把它塞进抽屉最深处，假装一切从未发生。',
    climax: '【100 字慢镜头示范】深吸一口气，我抽出空白草稿纸，拿直尺沿着辅助线一点点重画图形。一道几何压轴卡了整整二十分钟，橡皮屑滚落满桌，笔尖几度停顿发颤；我强迫自己静下心重读条件①②③，换角度作出垂线的瞬间，全等三角形赫然浮现！',
    close: '窗外雨声渐歇，案头草稿纸在台灯下泛着微光。前路或许仍有风雨，但经此一役我深知：困境从来不是逼退脚步的高墙，而是磨砺锋芒的阶梯——抬头直面，便自有星光。',
  },
  {
    name: '③ 《我是微光》',
    tag: '2025 金山同源 · 善意照亮他人',
    trap: '审题红线：主语必须是「我 → 照亮温暖他人」！绝不能写成“妈妈/老师是我的微光”导致严重偏题！',
    open: '总以为只有耀眼的太阳才配驱散阴霾，直到那个秋雨绵绵的午后，我才懂得：一缕微小的善意，也能在他人心头点亮光亮。',
    climax: '【100 字慢镜头示范】看见新转来的同桌独自缩在后排发呆、课本空白一片，我犹豫两秒，还是把贴满荧光便签的笔记轻轻推过桌缝：“这道易错题我画了步骤，午休我讲给你听吧。”他猛地抬起头，原本躲闪的眸子里倏地亮起一星暖意，郑重地点了点头。',
    close: '放学铃声响起，他已能笑着和前排同学讨论题目。原来不必等待光芒万丈，只要愿意向身旁递出一份真诚与温柔，平凡的我，亦能成为照亮他人的一缕微光。',
  },
  {
    name: '④ 《此中有真意》',
    tag: '2025 立达同源 · 匠心/生活感悟',
    trap: '避坑：必须先把代词“此”落实到 1 件具体可感的人事物（如修表老匠人/外婆的青瓷碗），再悟出“真意”！',
    open: '老弄堂转角“时记”修表铺的木牌已被岁月磨得温润。起初我总觉得陈师傅古板慢吞吞，直到那只停摆的旧表重新响起清脆滴答声，我才读懂其中真意。',
    climax: '【100 字慢镜头示范】陈师傅戴上单眼放大镜，左手稳稳托住机芯，右手捏起发丝般细的镊子，屏息凝神将错位的游丝一点点拨回原位。台灯橘黄的光落在他斑白的鬓角，墙上十几座老座钟滴答交错，他却纹丝不动，整整俯身调校了一个半小时。',
    close: '走出小铺，掌心旧表发出细密而笃定的声响。在这个步履匆匆的时代，总有人甘愿慢下来守住一份本心与念想——静心细品，原来寻常烟火与专注坚守里，便藏着人生最动人的真意。',
  },
]
const ceCur = computed(() => ceThemes[ceIdx.value])

async function copyCnEssay() {
  const txt = `${ceCur.value.name}\n\n【凤头开头】\n${ceCur.value.open}\n\n${ceCur.value.climax}\n\n【豹尾结尾】\n${ceCur.value.close}`
  try {
    await navigator.clipboard.writeText(txt)
    ceCopied.value = true
    setTimeout(() => { ceCopied.value = false }, 1800)
  } catch {}
}
</script>

<template>
  <div class="rounded-2xl border border-[#e2cbb3] bg-gradient-to-br from-[#fdf9f4] to-white p-4 shadow-xs space-y-3">
    <!-- ==================== 1. 古诗挖空默写 & 易错字红灯诊所 ==================== -->
    <template v-if="demoKey === 'poem_dictation_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#5c2f16]">📜 18 首官方必背古诗词 · 挖空默写 & 易错字红灯诊所</div>
        <button type="button" @click="pdHide = !pdHide"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer transition"
          :class="pdHide ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#8b4c28] border-[#d9bca0]'">
          {{ pdHide ? '🙈 默写挖空态（点此翻看答案）' : '👁 答案已揭晓（点此重新挖空）' }}
        </button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(p, i) in pdPoems" :key="i" type="button" @click="pdIdx = i; pdHide = true"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer transition"
          :class="pdIdx === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">
          {{ p.title }}
        </button>
      </div>
      <div class="p-3.5 rounded-xl bg-[#fcf9f4] border border-dashed border-[#c8a888] space-y-2.5">
        <div class="flex items-center justify-between text-xs">
          <span class="font-extrabold text-[#5c2f16]">《{{ pdCur.title }}》· {{ pdCur.author }}</span>
          <span class="px-2 py-0.5 rounded-full bg-rose-50 border border-rose-200 text-rose-700 font-bold text-[11px]">{{ pdCur.hot }}</span>
        </div>
        <div class="text-xs text-[#6e5645]">理解性默写题：{{ pdCur.prompt }}</div>
        <div @click="pdHide = !pdHide" class="p-3 rounded-xl bg-white border border-[#e6d5c3] text-center font-serif text-base font-bold cursor-pointer select-none">
          <span v-if="pdHide" class="text-[#8b4c28]">________________ ， ________________（点击翻牌核对）</span>
          <span v-else class="text-emerald-800">{{ pdCur.ans }}</span>
        </div>
        <div class="p-2 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 font-semibold">
          🚨 易错字红灯警告：{{ pdCur.trap }}
        </div>
        <details class="text-xs text-[#6e5645]">
          <summary class="cursor-pointer font-semibold text-[#8b4c28]">展开全诗/全词核对诵读</summary>
          <div class="mt-1.5 p-2.5 rounded-lg bg-white border border-[#ebdacc] font-serif leading-relaxed text-[#2b1d12]">{{ pdCur.full }}</div>
        </details>
      </div>
    </template>

    <!-- ==================== 2. 古诗词三步鉴赏仪 ==================== -->
    <template v-else-if="demoKey === 'poem_appreciation_lab'">
      <div class="text-sm font-extrabold text-[#5c2f16]">🎨 古诗词意象、炼字与情感“三步鉴赏仪”</div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(c, i) in paCases" :key="i" type="button" @click="paIdx = i"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="paIdx === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ c.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2 text-xs">
        <div class="text-base font-serif font-extrabold text-[#4a2611]">“{{ paCases[paIdx].line }}”</div>
        <div class="p-2 rounded-lg bg-[#faf3ec] text-[#5c2f16]"><b>第 1 步 · 释字/意象：</b>{{ paCases[paIdx].step1 }}</div>
        <div class="p-2 rounded-lg bg-sky-50 text-sky-900"><b>第 2 步 · 手法/画面：</b>{{ paCases[paIdx].step2 }}</div>
        <div class="p-2 rounded-lg bg-emerald-50 text-emerald-900 font-semibold"><b>第 3 步 · 落脚情感：</b>{{ paCases[paIdx].step3 }}</div>
      </div>
    </template>

    <!-- ==================== 3. 文言实词一词多义 & 通假使动矩阵 ==================== -->
    <template v-else-if="demoKey === 'classical_vocab_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#5c2f16]">📖 课内 9 篇文言高频实词 · 一词多义与迁移卡片</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-[#faf3ec] text-[#8b4c28] font-bold">课内迁移破课外</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(w, i) in cvWords" :key="i" type="button" @click="cvIdx = i"
          class="px-3 py-1.5 rounded-lg text-xs font-extrabold border cursor-pointer"
          :class="cvIdx === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ w.word }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2">
        <div class="flex items-center gap-2">
          <span class="text-lg font-serif font-black text-[#8b4c28]">「{{ cvWords[cvIdx].word }}」</span>
          <span class="text-[11px] px-2 py-0.5 rounded bg-[#faf3ec] text-[#7a3f1e] font-bold">{{ cvWords[cvIdx].tag }}</span>
        </div>
        <div v-for="(m, mi) in cvWords[cvIdx].meanings" :key="mi" class="p-2 rounded-lg bg-[#fdfaf6] border border-[#efe2d3] text-xs text-[#2b1d12]">
          {{ m }}
        </div>
      </div>
    </template>

    <!-- ==================== 4. 现代文主观题阅卷采分点拼装台 ==================== -->
    <template v-else-if="demoKey === 'reading_formula_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#5c2f16]">🧩 现代文主观题“阅卷采分点拼装台”（6 大必考公式）</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 font-bold">专治写一堆却只拿 1 分</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(t, i) in rfTemplates" :key="i" type="button" @click="rfIdx = i; rfStep = t.parts.length"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="rfIdx === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ t.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2">
        <div class="text-xs font-extrabold text-[#4a2611]">典型问法：{{ rfTemplates[rfIdx].q }}</div>
        <div class="grid sm:grid-cols-2 gap-2">
          <div v-for="(p, pi) in rfTemplates[rfIdx].parts" :key="pi" v-show="pi < rfStep"
            class="p-2.5 rounded-xl bg-[#fdfaf6] border border-[#e8d6c4]">
            <div class="flex items-center justify-between text-[11px] font-extrabold text-[#8b4c28]">
              <span>{{ p.label }}</span>
              <span class="px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">{{ p.score }}</span>
            </div>
            <div class="text-xs text-[#2b1d12] mt-1 leading-relaxed">{{ p.text }}</div>
          </div>
        </div>
        <div class="flex items-center justify-between pt-1">
          <button v-if="rfStep < rfTemplates[rfIdx].parts.length" type="button" @click="rfStep++"
            class="px-3 py-1 rounded-lg bg-[#8b4c28] text-white text-xs font-bold cursor-pointer">▶ 拼上下一个采分点</button>
          <span v-else class="text-xs font-bold text-emerald-700">✓ 全部采分点已集齐！</span>
          <button type="button" @click="rfStep = 1" class="text-[11px] text-[#786557] hover:underline cursor-pointer">分步重演</button>
        </div>
      </div>
    </template>

    <!-- ==================== 5. 名著《红岩》+《红星照耀中国》人物关系图谱 ==================== -->
    <template v-else-if="demoKey === 'red_classic_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#5c2f16]">📕 八上必读红色名著人物关系与情节图谱</div>
        <div class="inline-flex p-0.5 rounded-lg border border-[#e2cbb3] bg-white text-xs">
          <button type="button" @click="rcBook = 'hongyan'; rcPick = 0" class="px-2.5 py-1 rounded-md font-bold cursor-pointer"
            :class="rcBook === 'hongyan' ? 'bg-[#8b4c28] text-white' : 'text-[#5c2f16]'">🔥 《红岩》（11/11 必考）</button>
          <button type="button" @click="rcBook = 'hongxing'; rcPick = 0" class="px-2.5 py-1 rounded-md font-bold cursor-pointer"
            :class="rcBook === 'hongxing' ? 'bg-[#8b4c28] text-white' : 'text-[#5c2f16]'">⭐ 《红星照耀中国》</button>
        </div>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(h, i) in rcCurList" :key="i" type="button" @click="rcPick = i"
          class="px-2.5 py-1.5 rounded-lg text-xs font-bold border cursor-pointer"
          :class="rcPick === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ h.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2 text-xs">
        <div class="flex items-center gap-2">
          <span class="text-sm font-extrabold text-[#5c2f16]">{{ rcCurHero.name }}</span>
          <span class="px-2 py-0.5 rounded bg-[#faf3ec] text-[#8b4c28] font-bold">{{ rcCurHero.role }}</span>
        </div>
        <div class="p-2.5 rounded-lg bg-[#fdfaf6] border border-[#efe2d3] text-[#2b1d12] leading-relaxed">
          <b>📌 必背经典情节：</b>{{ rcCurHero.plots }}
        </div>
        <div class="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 font-semibold">
          ✨ 精神品质采分词：{{ rcCurHero.spirit }}
        </div>
      </div>
    </template>

    <!-- ==================== 6. 新闻与非连四大排雷台 ==================== -->
    <template v-else-if="demoKey === 'practical_news_lab'">
      <div class="text-sm font-extrabold text-[#5c2f16]">📰 新闻拟标题 & 非连续性文本四大选项排雷台</div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(t, i) in pnTraps" :key="i" type="button" @click="pnTab = i"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="pnTab === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ t.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2 text-xs">
        <div class="p-2 rounded-lg bg-[#faf3ec] text-[#4a2611]">{{ pnTraps[pnTab].orig }}</div>
        <div class="p-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 font-semibold">{{ pnTraps[pnTab].fake }}</div>
        <div class="p-2 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 font-semibold">💡 {{ pnTraps[pnTab].fix }}</div>
      </div>
    </template>

    <!-- ==================== 7. 综合运用 5 大模板器 ==================== -->
    <template v-else-if="demoKey === 'comprehensive_task_lab'">
      <div class="text-sm font-extrabold text-[#5c2f16]">🧭 上海语文综合运用 5 大情境速解模板器</div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(c, i) in ctItems" :key="i" type="button" @click="ctTab = i"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="ctTab === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ c.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e6d5c3] space-y-2 text-xs">
        <div class="p-2.5 rounded-lg bg-[#faf3ec] text-[#5c2f16] font-bold">📌 铁律：{{ ctItems[ctTab].rule }}</div>
        <div class="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900">✓ 示范：{{ ctItems[ctTab].sample }}</div>
      </div>
    </template>

    <!-- ==================== 8. 600 字全命题记叙文 4 大母题高分工坊 ==================== -->
    <template v-else-if="demoKey === 'cn_essay_workshop_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#5c2f16]">✍️ 上海八上期末 600 字全命题记叙文 · 4 大母题升格工坊</div>
        <button type="button" @click="copyCnEssay"
          class="px-2.5 py-1 rounded-lg bg-[#8b4c28] text-white text-xs font-bold cursor-pointer hover:opacity-90">
          {{ ceCopied ? '✓ 已复制开头/慢镜头/结尾' : '📋 复制本母题范例' }}
        </button>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(t, i) in ceThemes" :key="i" type="button" @click="ceIdx = i; ceCopied = false"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="ceIdx === i ? 'bg-[#8b4c28] text-white border-[#8b4c28]' : 'bg-white text-[#5c2f16] border-[#e5d2be]'">{{ t.name }}</button>
      </div>
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-7 p-3.5 rounded-xl bg-[#fdfbf7] border border-[#e2ceb9] space-y-2 text-xs leading-relaxed">
          <div class="flex items-center justify-between">
            <span class="px-2 py-0.5 rounded bg-[#faf3ec] text-[#8b4c28] font-bold">{{ ceCur.tag }}</span>
          </div>
          <div class="p-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 font-semibold">⚠ {{ ceCur.trap }}</div>
          <div class="p-2.5 rounded-lg bg-white border border-[#efe2d3] font-serif text-[#241a12]"><b>凤头开头：</b>{{ ceCur.open }}</div>
          <div class="p-2.5 rounded-lg bg-[#faf3ec]/70 border border-[#e5cbb0] font-serif text-[#241a12]">{{ ceCur.climax }}</div>
          <div class="p-2.5 rounded-lg bg-emerald-50/70 border border-emerald-200 font-serif text-emerald-950"><b>豹尾扣题：</b>{{ ceCur.close }}</div>
        </div>
        <div class="lg:col-span-5 p-3.5 rounded-xl bg-amber-50/80 border border-amber-200 space-y-2">
          <div class="text-xs font-extrabold text-amber-950">✅ 600 字作文交卷前 15 秒四检清单</div>
          <label v-for="(txt, ci) in [
            '① 写题目了吗？稳稳超过 600 字线 2–3 行（约 650 字）？',
            '② 全文合理分成 5–6 个自然段（高潮慢镜头段约 240 字）？',
            '③ 开头、高潮、结尾至少 3 次自然点题，绝没写反人称？',
            '④ 查清「的/地/得」且全文绝未泄露真实校名与姓名？',
          ]" :key="ci" class="flex items-start gap-1.5 text-[11.5px] text-amber-950 cursor-pointer leading-relaxed">
            <input type="checkbox" v-model="ceChecks[ci]" class="mt-0.5 accent-[#8b4c28]" />
            <span>{{ txt }}</span>
          </label>
        </div>
      </div>
    </template>
  </div>
</template>
