<script setup>
import { ref, computed, onBeforeUnmount } from 'vue'

const props = defineProps({
  demoKey: { type: String, required: true },
})

/* ==================== 1. tense_s_scanner: 三单 -s/-es 与五大时态照妖镜 ==================== */
const tsSubjectIdx = ref(0)
const tsTenseIdx = ref(0)
const tsSubjects = [
  { label: 'Tom (单数)', subj: 'Tom', s3: true, bePres: 'is', bePast: 'was', aux: "doesn't" },
  { label: 'Everyone (复合不定代词)', subj: 'Everyone', s3: true, bePres: 'is', bePast: 'was', aux: "doesn't" },
  { label: 'The smart robot (单数物)', subj: 'The smart robot', s3: true, bePres: 'is', bePast: 'was', aux: "doesn't" },
  { label: 'Our classmates (复数)', subj: 'Our classmates', s3: false, bePres: 'are', bePast: 'were', aux: "don't" },
]
const tsTenses = [
  { name: '一般现在时', marker: 'every evening / usually', rule: '三单主语动词必加 -s/-es！', build: (s) => `${s.subj} usually ${s.s3 ? 'checks' : 'check'} the timetable every evening.`, neg: (s) => `${s.subj} ${s.aux} check (还原原形!) the timetable.` },
  { name: '一般过去时', marker: 'yesterday / last week', rule: '过去式不分单复数；didn\'t 后现原形！', build: (s) => `${s.subj} checked the timetable yesterday.`, neg: (s) => `${s.subj} didn't check (绝不写 checked!) the timetable.` },
  { name: '一般将来时', marker: 'tomorrow / in 2050', rule: 'will 后动词一律原形，绝不加 s！', build: (s) => `${s.subj} will check (绝不写 checks!) the timetable tomorrow.`, neg: (s) => `${s.subj} won't check the timetable tomorrow.` },
  { name: '现在进行时', marker: 'Look! / right now', rule: 'am/is/are + doing，别漏 be 动词！', build: (s) => `Look! ${s.subj} ${s.bePres} checking the timetable now.`, neg: (s) => `${s.subj} ${s.bePres} not checking it now.` },
  { name: '过去进行时', marker: 'at 8 p.m. last night', rule: 'was/were + doing，单 was 复 were！', build: (s) => `${s.subj} ${s.bePast} checking the timetable at 8 p.m. last night.`, neg: (s) => `${s.subj} ${s.bePast} not checking it at that moment.` },
]
const tsCurSub = computed(() => tsSubjects[tsSubjectIdx.value])
const tsCurTense = computed(() => tsTenses[tsTenseIdx.value])

/* ==================== 2. clause_connector_lab: U1/U2/U4/U5/U6 五大状语从句天平 ==================== */
const ccTab = ref(0)
const ccTabs = [
  {
    name: 'U1 when / while',
    badge: '瞬间 vs 延续',
    good: 'I was reading a book WHEN the phone rang. / WHILE Mom was cooking, Dad was washing dishes.',
    bad: '✕ I was reading WHILE the phone rang.（rang 是瞬间动词，禁用 while！）',
    rule: '瞬间动作（rang/arrived/hit）只能配 when；两个延续正在进行的动作最爱配 while！',
  },
  {
    name: 'U2 not...until / as soon as',
    badge: '直到…才 / 一…就',
    good: "He didn't go to bed UNTIL he finished his homework. / I will call you AS SOON AS I arrive.",
    bad: "✕ I will call you as soon as I will arrive.（从句禁用 will！）",
    rule: '瞬间动作“直到……才”必加否定 didn\'t...until；as soon as 表将来严格「主将从现」！',
  },
  {
    name: 'U4 although ✕ but',
    badge: '一山不容二虎',
    good: 'ALTHOUGH the lane was narrow, the neighbours still loved chatting there.',
    bad: '✕ ALTHOUGH the lane was narrow, BUT the neighbours loved it.（绝对禁止共存！）',
    rule: '英语让步句「有 although/though 就绝不写 but」；二选一，留头去尾或去头留尾！',
  },
  {
    name: 'U5 because ✕ so / of',
    badge: '数动词辨词性',
    good: 'The match stopped BECAUSE it rained heavily. = BECAUSE OF the heavy rain.',
    bad: '✕ BECAUSE it rained heavily, SO the match stopped.（禁连 + of 后无动词！）',
    rule: '① because 与 so 绝不同句出现；② 后接完整句子用 because，后接名词短语用 because of！',
  },
  {
    name: 'U6 if / unless',
    badge: '主将从现 + 三单',
    good: 'If the solar car GETS enough light, it WILL RUN well. / You won\'t pass UNLESS you work hard.',
    bad: '✕ If it will rain tomorrow... / ✕ unless you don\'t work hard（双重否定！）',
    rule: 'if / unless 表将来从句用一般现在时（三单必 +s！）；unless 自带“不”，后接肯定！',
  },
]

/* ==================== 3. indefinite_pronoun_lab: 复合不定代词矩阵 ==================== */
const ipPrefix = ref('some')
const ipSuffix = ref('thing')
const ipScene = ref('affirm') // affirm | question | polite | negative
const ipPrefixes = ['some', 'any', 'no', 'every']
const ipSuffixes = ['thing', 'one', 'body']
const ipWord = computed(() => ipPrefix.value + ipSuffix.value)
const ipSceneMap = {
  affirm: { label: '肯定句', rec: 'something / someone', ex: 'I found something amazing in the AI museum. (形容词后置！)' },
  question: { label: '一般疑问句', rec: 'anything / anyone', ex: 'Did you find anything amazing in the AI museum?' },
  polite: { label: '委婉请求 (Would you like)', rec: 'something (例外用 some!)', ex: 'Would you like something warm to drink?' },
  negative: { label: '否定含义 (主语三单)', rec: 'nothing / nobody + 单数动词', ex: 'Nothing is impossible! / Nobody knows the secret.' },
}

/* ==================== 4. infinitive_pattern_lab: 动词不定式三轨分类器 ==================== */
const infTab = ref(0)
const infTabs = [
  { title: '① 带 to 家族（最常见）', verbs: 'want / decide / plan / hope / ask sb. / encourage sb. / remind sb.', formula: '动词 + (sb.) + to do ｜ 否定：not to do（not 永远在 to 前！）', ex: 'The guide reminded us NOT TO TOUCH the ancient model.' },
  { title: '② 省 to 三兄弟（高频陷阱）', verbs: 'make / let / have（使役动词）+ 感官 see / hear / watch', formula: 'let / make / have + 某人 + 动词原形（绝不加 to！）', ex: 'Our teacher let us USE the microscope and made us WRITE down notes.' },
  { title: '③ to do vs doing 意思大变', verbs: 'stop / remember / forget / try', formula: 'to do = 指向“还没做/停下来去做”；doing = 指向“正在做/已经做过”', ex: 'We stopped TO TAKE a rest（停下来去休息）vs stopped talking（停止说话）.' },
]

/* ==================== 5. sentence_transform_lab: 句型转换变形拆解机 ==================== */
const stTab = ref(0)
const stStep = ref(2)
const stCases = [
  {
    name: '改否定 · 助动词吸星大法',
    orig: 'Benny checks his online timetable every Sunday.',
    steps: [
      '① 判动词类型：checks 是实义动词三单（非 be/情态），必须借 doesn\'t',
      '② 助动词吸走 -s：checks 恢复原形 check → Benny doesn\'t check his online timetable every Sunday.',
    ],
    ans: "Benny doesn't check his online timetable every Sunday.",
  },
  {
    name: '改疑问 · 识破“隐身过去式”',
    orig: 'Lucy set up a water-saving club last term.',
    steps: [
      '① 识破陷阱：主语 Lucy 是三单，set 却没加 -s + last term ⇒ 这是过去式 set！',
      '② 句首借 Did（大写）+ 动词还原原形 set → Did Lucy set up a water-saving club last term?',
    ],
    ans: 'Did Lucy set up a water-saving club last term?',
  },
  {
    name: '划线提问 · How 四兄弟',
    orig: 'Our robotics team meets 【twice a week】.',
    steps: [
      '① 匹配疑问词：twice a week 表频率 ⇒ How often（时长 How long / 将来多久 How soon / 距离 How far）',
      '② 接一般疑问语序：How often + does your robotics team meet?',
    ],
    ans: 'How often does your robotics team meet?',
  },
  {
    name: '感叹句 · 划主谓留尾巴',
    orig: 'The AI assistant gave us very helpful advice.',
    steps: [
      '① 划掉主谓（The AI assistant gave us），去掉 very，剩下【helpful advice】',
      '② 末尾中心词是不可数名词 advice ⇒ 选 What 且绝不加 a/an！',
    ],
    ans: 'What helpful advice the AI assistant gave us!',
  },
]

/* ==================== 6. dialogue_builder_lab: 六大情景对话配对教练 ==================== */
const dlgIdx = ref(0)
const dlgPick = ref(-1)
const dlgItems = [
  {
    scene: '场景 1 · 回应致谢 vs 道歉',
    q: '— Thank you so much for helping me fix the e-reader!',
    opts: ['A. Never mind.', "B. It's my pleasure.", "C. I'm sorry to hear that."],
    ans: 1,
    tip: "回应感谢用 You're welcome / It's my pleasure；Never mind 只能用来回应道歉（Sorry）！",
  },
  {
    scene: '场景 2 · Would you mind 反直觉警报',
    q: '— Would you mind if I borrow your dictionary?  — ______. Here you are.',
    opts: ['A. Yes, please.', 'B. Not at all.', 'C. Of course I do.'],
    ans: 1,
    tip: '下句说 Here you are（借给你）= 不介意 = Not at all / Of course not！答 Yes 反而变成“我很介意不借”！',
  },
  {
    scene: '场景 3 · 提建议与赞同',
    q: '— Why not start a book swap in our class?  — ______! Let\'s tell our teacher.',
    opts: ['A. That sounds like a great idea', "B. I'm afraid not", 'C. What a pity'],
    ans: 0,
    tip: '下句紧跟 Let\'s tell our teacher（完全赞同），首选 That sounds like a great idea! / Good idea!',
  },
  {
    scene: '场景 4 · 考前/演讲前安慰',
    q: "— I'm a bit nervous about my speech on future cities tomorrow.",
    opts: ['A. Congratulations!', 'B. Take it easy. You will do great!', 'C. Help yourself.'],
    ans: 1,
    tip: '对方表示紧张（nervous / worried）时，最地道安慰是 Take it easy!（放轻松）。',
  },
]

/* ==================== 7. translation_lego_lab: 中译英四步搭句乐高台 ==================== */
const trIdx = ref(0)
const trStep = ref(4)
const trItems = [
  {
    zh: '昨晚直到完成科学报告，林涛才去睡觉。(not ... until)',
    blocks: [
      { tag: '① 主干骨架', en: "Lin Tao didn't go to bed", note: '“直到…才”先搭否定主干，didn\'t 后 go 还原原形' },
      { tag: '② 挂连词从句', en: 'until he finished his science report', note: 'until 引出终点动作，过去式 finished' },
      { tag: '③ 时间甩句末', en: 'last night.', note: '英文时间状语习惯放句末' },
      { tag: '④ 三秒终检', en: "Lin Tao didn't go to bed until he finished his science report last night.", note: '✓ 过去时一致 ✓ didn\'t+原形 ✓ 句号齐全' },
    ],
  },
  {
    zh: '如果明天不下雨，我们班将去公园采集水样。(if)',
    blocks: [
      { tag: '① 条件从句', en: "If it doesn't rain tomorrow,", note: '天气主语用 it；主将从现禁 won\'t，三单否定 doesn\'t rain！' },
      { tag: '② 将来主句', en: 'our class will go to the park', note: '主句用一般将来时 will go' },
      { tag: '③ 目的不定式', en: 'to collect water samples.', note: '“去采集水样”表目的用 to do' },
      { tag: '④ 三秒终检', en: "If it doesn't rain tomorrow, our class will go to the park to collect water samples.", note: '✓ 主将从现 ✓ it doesn\'t rain ✓ 逗号齐全' },
    ],
  },
  {
    zh: '虽然实验一开始失败了两次，但大家都没有放弃。(although)',
    blocks: [
      { tag: '① 让步从句', en: 'Although the experiment failed twice at first,', note: 'Although 领跑，记住后半句打死不加 but！' },
      { tag: '② 主句动作', en: 'nobody gave up.', note: '“大家都没有”用 nobody 更地道，动词过去式 gave' },
      { tag: '③ 禁连检查', en: '（已清除中式多余的 but）', note: 'Although 与 but 绝不共存' },
      { tag: '④ 三秒终检', en: 'Although the experiment failed twice at first, nobody gave up.', note: '✓ 双过去式 failed/gave ✓ 无 but' },
    ],
  },
]

/* ==================== 8. listening_coach_lab: 纯离线 Web Speech 精听教练 ==================== */
const ttsSupported = typeof window !== 'undefined' && 'speechSynthesis' in window
const lsIdx = ref(0)
const lsAccent = ref('en-GB') // en-GB | en-US
const lsRate = ref(1.0) // 0.8 | 1.0 | 1.15
const lsExamMode = ref(false) // true = 隐藏原文考场连播两遍；false = 精听逐句可点+红标陷阱
const lsPlaying = ref(false)
const lsActiveLine = ref(-1)
const lsChosen = ref('')
const lsFallbackMsg = ref('')

const lsScripts = [
  {
    title: '实战 1 · 时间与数字加减陷阱',
    question: 'Question: What time is it right now?',
    options: ['A. 3:45 p.m.', 'B. 4:40 p.m.', 'C. 5:00 p.m.', 'D. 5:20 p.m.'],
    answer: 'A',
    explain: '听见三个数字立刻记标签：闭馆 5:00 / 路程 20 分钟 / 现在 3:45。问的是 right now，直接选 A！',
    lines: [
      { spk: 'W', text: 'Hurry up, Tom! The science museum closes at 5:00 p.m., and it takes 20 minutes to get there.', traps: ['5:00 p.m.', '20 minutes'] },
      { spk: 'M', text: "Relax, Mom. It's only 3:45 p.m. now. We still have plenty of time.", traps: ['3:45 p.m. now'] },
    ],
  },
  {
    title: '实战 2 · but / however 计划反转陷阱',
    question: 'Question: Where will they practise the English play today?',
    options: ['A. In the music room.', 'B. In the school library.', 'C. In the playground.', 'D. In Class 9.'],
    answer: 'B',
    explain: '原计划是 music room，但听到【but】后立刻转折：九年级占用了音乐室，李老师改到 school library！',
    lines: [
      { spk: 'M', text: 'Are we going to practise the English play in the music room after school?', traps: ['music room'] },
      { spk: 'W', text: 'We planned to use the music room, but Grade 9 is rehearsing there today, so Miss Li moved us to the school library.', traps: ['but', 'school library'] },
    ],
  },
  {
    title: '实战 3 · 场景关键词推断（图书馆 vs 书店）',
    question: 'Question: Where does this conversation most probably take place?',
    options: ['A. In a bookstore.', 'B. In a library.', 'C. In a hospital.', 'D. At a bus stop.'],
    answer: 'B',
    explain: '抓住场景锚点 return / borrow / student card / keep for two weeks（借还与借期），100% 是图书馆！',
    lines: [
      { spk: 'W', text: "Excuse me, I'd like to return these two books about future robots and borrow a magazine on water science.", traps: ['return', 'borrow'] },
      { spk: 'M', text: 'Sure. Please scan your student card here. Remember you can keep the magazine for two weeks.', traps: ['student card', 'two weeks'] },
    ],
  },
]

const lsCurrent = computed(() => lsScripts[lsIdx.value])

function stopSpeech() {
  try {
    if (ttsSupported) window.speechSynthesis.cancel()
  } catch {}
  lsPlaying.value = false
  lsActiveLine.value = -1
}

function pickVoice(lang) {
  if (!ttsSupported) return null
  const voices = window.speechSynthesis.getVoices() || []
  const exact = voices.find((v) => v.lang && v.lang.toLowerCase().startsWith(lang.toLowerCase()))
  if (exact) return exact
  return voices.find((v) => v.lang && v.lang.toLowerCase().startsWith('en')) || null
}

function speakLine(idx) {
  lsFallbackMsg.value = ''
  if (!ttsSupported) {
    lsFallbackMsg.value = '当前浏览器不支持离线 Web Speech 朗读，请直接点击精听原文练习。'
    return
  }
  stopSpeech()
  const line = lsCurrent.value.lines[idx]
  if (!line) return
  try {
    const u = new SpeechSynthesisUtterance(line.text)
    u.lang = lsAccent.value
    u.rate = lsRate.value
    const v = pickVoice(lsAccent.value)
    if (v) u.voice = v
    lsPlaying.value = true
    lsActiveLine.value = idx
    u.onend = () => {
      lsPlaying.value = false
      lsActiveLine.value = -1
    }
    u.onerror = () => {
      lsPlaying.value = false
      lsActiveLine.value = -1
      lsFallbackMsg.value = '本机系统暂未启用英文语音引擎，可切换至精听模式直接对照红标陷阱精读。'
    }
    window.speechSynthesis.speak(u)
  } catch {
    lsPlaying.value = false
    lsFallbackMsg.value = '离线语音初始化失败，请切换至精听原文对照练习。'
  }
}

function playWholeScript() {
  lsFallbackMsg.value = ''
  if (!ttsSupported) {
    lsFallbackMsg.value = '当前浏览器不支持离线 Web Speech 朗读，可直接查看精听原文。'
    return
  }
  stopSpeech()
  const lines = lsCurrent.value.lines
  const rounds = lsExamMode.value ? 2 : 1
  const queue = []
  for (let r = 0; r < rounds; r++) {
    lines.forEach((l, idx) => queue.push({ idx, text: l.text }))
  }
  let pos = 0
  lsPlaying.value = true
  function next() {
    if (pos >= queue.length) {
      lsPlaying.value = false
      lsActiveLine.value = -1
      return
    }
    const item = queue[pos++]
    lsActiveLine.value = item.idx
    try {
      const u = new SpeechSynthesisUtterance(item.text)
      u.lang = lsAccent.value
      u.rate = lsRate.value
      const v = pickVoice(lsAccent.value)
      if (v) u.voice = v
      u.onend = next
      u.onerror = () => {
        lsPlaying.value = false
        lsActiveLine.value = -1
        lsFallbackMsg.value = '本机暂未安装英文离线语音包，已保留精听原文与红标陷阱供直接训练。'
      }
      window.speechSynthesis.speak(u)
    } catch {
      lsPlaying.value = false
    }
  }
  next()
}

function highlightTraps(text, traps) {
  let out = String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  for (const t of traps || []) {
    const safe = t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    out = out.replace(new RegExp(safe, 'gi'), (m) => `<span class="px-1 py-0.5 rounded bg-rose-100 text-rose-700 font-bold border border-rose-300">${m}</span>`)
  }
  return out
}

onBeforeUnmount(stopSpeech)

/* ==================== 9. essay_builder_lab: 6 大上海期末英语作文工坊 ==================== */
const esIdx = ref(0)
const esCopied = ref(false)
const esChecks = ref([false, false, false, false])

const esThemes = [
  {
    name: '① 畅想 2050 未来生活',
    tag: '🔥 50%+ 期末考频',
    tense: '主体一般将来时 (will do / There will be)',
    title: 'My Ideal Life in 2050',
    sample:
      'With the rapid development of technology, I believe life in 2050 will be much greener and smarter.\n\nFirst, there will be helpful AI robots at home to do housework so that families will have more time to chat and relax. Second, students will study on light digital desks, and driverless solar buses will make city streets cleaner and quieter. Although technology will bring great convenience, people will still treasure face-to-face friendship.\n\nIf we study hard and protect the Earth from now on, I believe this wonderful future will surely come true in 2050.',
    goldens: [
      'With the rapid development of technology, I believe life in 2050 will be greener and smarter.',
      'There will be ... so that we can have more free time to explore our hobbies.',
      'If we study hard from now on, our dreams will surely come true in 2050.',
    ],
  },
  {
    name: '② 数字生活正反观点',
    tag: 'Unit 2 高频',
    tense: '一般现在时（注意三单 -s/has）',
    title: 'Smartphones in Our Daily Life',
    sample:
      'Nowadays, smartphones play an important part in our daily life, bringing both convenience and challenges.\n\nOn the one hand, a smartphone helps us look up new words quickly and stay in touch with our family anytime. On the other hand, if a student spends too much time playing games, it harms both eyesight and schoolwork. Although digital tools are very useful, we should control our screen time wisely.\n\nIn short, it is important for teenagers to be the master of technology, not its slave.',
    goldens: [
      'On the one hand, ... helps us ... On the other hand, if we ..., it will ...',
      'Although digital tools bring us great convenience, we should use them wisely.',
      'It is important for teenagers to learn how to balance study and screen time.',
    ],
  },
  {
    name: '③ 团队合作难忘经历',
    tag: 'Unit 5 记叙文',
    tense: '主体一般过去时 + 结尾感悟一般现在时',
    title: 'An Unforgettable Teamwork Experience',
    sample:
      'Last month, my classmates and I joined our school science model contest, which taught me a valuable lesson.\n\nAt first, our cardboard bridge kept falling down, and everyone felt a bit nervous. However, nobody gave up. While I was redrawing the plan, my teammates were cutting stronger supports and testing every corner carefully. After three tries, our bridge finally held ten heavy books!\n\nMany hands make light work. Through this experience, I truly understand that teamwork makes the dream work.',
    goldens: [
      'At first, we faced a big challenge. However, nobody gave up.',
      'While I was ..., my teammates were ... carefully.',
      'Many hands make light work. Through this experience, I truly understand the power of teamwork.',
    ],
  },
  {
    name: '④ 上海今昔变化对比',
    tag: 'Unit 4 对比文',
    tense: '过去 (used to / did) vs 现在 (today + 一般现在时)',
    title: 'Changes Around My Neighbourhood',
    sample:
      'Great changes have—oops, let us keep 8A tense clean: My neighbourhood in Shanghai has—no, look at pure 8A tense:\n\nIn the past, the lanes around my home were narrow, and people used to wait in long lines to buy paper bus tickets. Today, the streets are wide and bright, and green pocket parks stand near every corner. While commuters paid with coins twenty years ago, now everyone can take the metro smoothly with a simple phone scan.\n\nAlthough our city is becoming more modern every day, we still treasure the warm community spirit.',
    goldens: [
      'In the past, people used to ..., while today everyone can ...',
      'Although the city is changing rapidly, we still treasure its warm memories.',
    ],
  },
  {
    name: '⑤ 节约用水倡议书',
    tag: 'Unit 1 倡议书',
    tense: '一般现在时 + 祈使句 + if 主将从现',
    title: 'Save Water, Save Our Future',
    sample:
      'Dear classmates,\nFresh water is precious, yet many people still waste it without noticing. It is time for us to take action right now.\n\nFirst, we should turn off the tap tightly while brushing our teeth. Second, it is a good idea to reuse the water from washing vegetables to water balcony plants. Finally, why not take shorter showers and report leaking taps at school?\n\nLet us start from small habits today! If everyone plays a part, our city will become greener and better.',
    goldens: [
      'First, we should ... / Second, it is a good idea to ... / Finally, why not ...?',
      'Let us take action from today! If everyone plays a part, our world will become greener.',
    ],
  },
  {
    name: '⑥ 校园/学习建议信',
    tag: '高频应用文',
    tense: '一般现在时 + 委婉提建议句型',
    title: 'Advice on Improving English',
    sample:
      'Dear Leo,\nI am sorry to hear that you feel worried about your coming English exam. Here are three practical tips for you.\n\nFirst, why not spend ten minutes every morning reading dialogues aloud so that you feel more confident? Second, it is very helpful to keep a clean mistake notebook and check verbs for third-person singular "-s" and tense consistency. Finally, you can practise listening with short passages before going to bed.\n\nTake it easy! If you keep trying every day, I am sure you will make great progress soon.',
    goldens: [
      'Here are three practical tips for you. First, why not ...?',
      'It is very helpful to ... so that you can ...',
      'Take it easy! If you keep trying every day, you will make great progress soon.',
    ],
  },
]
// 确保第④篇绝对干净无草稿口语
esThemes[3].sample =
  'Twenty years ago, the neighbourhood around my home in Shanghai looked quite different from today.\n\nIn the past, the lanes were narrow, and people used to wait in long lines to buy paper bus tickets. Today, the streets are wide and bright, and green pocket parks stand near every corner. While commuters paid with coins years ago, now everyone can take the metro smoothly with a simple phone scan.\n\nAlthough our city is becoming more modern every day, we still treasure its warm community spirit.'

const esCurrent = computed(() => esThemes[esIdx.value])
const esWordCount = computed(() => esCurrent.value.sample.trim().split(/\s+/).filter(Boolean).length)

async function copyEssay() {
  try {
    await navigator.clipboard.writeText(`${esCurrent.value.title}\n\n${esCurrent.value.sample}`)
    esCopied.value = true
    setTimeout(() => { esCopied.value = false }, 1800)
  } catch {}
}
</script>

<template>
  <div class="rounded-2xl border border-[#cfc9e8] bg-gradient-to-br from-[#faf9fe] to-white p-4 shadow-xs space-y-3">
    <!-- ==================== 1. 三单与五大时态照妖镜 ==================== -->
    <template v-if="demoKey === 'tense_s_scanner'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">🔎 动词三单 -s/-es & 五大核心时态“照妖镜”</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-[#f2f0fa] text-[#574b90] font-bold">互动实验室 · 专治忘加 -s 与时态串台</span>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div class="p-3 rounded-xl bg-white border border-[#e5e1f4] space-y-2">
          <div class="text-[11px] font-bold text-[#667085]">① 点击切换主语（看三单警报）：</div>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="(s, i) in tsSubjects" :key="i" type="button" @click="tsSubjectIdx = i"
              class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer transition"
              :class="tsSubjectIdx === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-[#faf9fe] text-[#4c427a] border-[#dfd9f2]'"
            >{{ s.label }}</button>
          </div>
          <div class="text-[11px] font-bold text-[#667085] pt-1">② 点击切换八上五大核心时态：</div>
          <div class="flex flex-wrap gap-1.5">
            <button
              v-for="(t, i) in tsTenses" :key="i" type="button" @click="tsTenseIdx = i"
              class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer transition"
              :class="tsTenseIdx === i ? 'bg-rose-600 text-white border-rose-600' : 'bg-white text-[#4c427a] border-[#dfd9f2]'"
            >{{ t.name }}</button>
          </div>
        </div>
        <div class="p-3.5 rounded-xl bg-[#272047] text-white space-y-2 flex flex-col justify-center">
          <div class="flex items-center justify-between text-[11px] text-indigo-200">
            <span>时间标志词：<b>{{ tsCurTense.marker }}</b></span>
            <span class="px-2 py-0.5 rounded-full font-bold" :class="tsCurSub.s3 ? 'bg-rose-500 text-white' : 'bg-emerald-500 text-white'">
              {{ tsCurSub.s3 ? '⚠ 三单主语' : '复数主语' }}
            </span>
          </div>
          <div class="text-sm font-serif bg-white/10 rounded-lg px-3 py-2 text-amber-200 font-bold">
            ✓ 肯定：{{ tsCurTense.build(tsCurSub) }}
          </div>
          <div class="text-xs font-serif bg-white/10 rounded-lg px-3 py-1.5 text-emerald-200">
            ✓ 否定：{{ tsCurTense.neg(tsCurSub) }}
          </div>
          <div class="text-[11px] text-indigo-100">💡 {{ tsCurTense.rule }}</div>
        </div>
      </div>
    </template>

    <!-- ==================== 2. 五大状语从句连词天平 ==================== -->
    <template v-else-if="demoKey === 'clause_connector_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">⚖️ U1–U6 五大状语从句连词天平实验室</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-[#f2f0fa] text-[#574b90] font-bold">一秒排雷：禁连 cp & 主将从现</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button
          v-for="(t, i) in ccTabs" :key="i" type="button" @click="ccTab = i"
          class="px-2.5 py-1.5 rounded-lg text-xs font-bold border cursor-pointer transition"
          :class="ccTab === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white text-[#4c427a] border-[#dfd9f2]'"
        >{{ t.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-2">
        <div class="text-xs font-bold text-[#574b90]">核心标签：{{ ccTabs[ccTab].badge }}</div>
        <div class="p-2.5 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-900 font-serif font-semibold">
          ✓ 标准：{{ ccTabs[ccTab].good }}
        </div>
        <div class="p-2.5 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 font-semibold">
          {{ ccTabs[ccTab].bad }}
        </div>
        <div class="text-xs text-[#3b316b]">💡 <b>铁律：</b>{{ ccTabs[ccTab].rule }}</div>
      </div>
    </template>

    <!-- ==================== 3. 复合不定代词矩阵 ==================== -->
    <template v-else-if="demoKey === 'indefinite_pronoun_lab'">
      <div class="text-sm font-extrabold text-[#3e346b]">🧩 Unit 2 复合不定代词 4×3 拼词矩阵（形容词后置 + 永远三单）</div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <div class="p-3 rounded-xl bg-white border border-[#e3dff2] space-y-2">
          <div class="flex items-center gap-1.5 flex-wrap">
            <span class="text-[11px] font-bold text-[#667085]">前缀：</span>
            <button v-for="p in ipPrefixes" :key="p" type="button" @click="ipPrefix = p"
              class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
              :class="ipPrefix === p ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-[#faf9fe] border-[#dfd9f2] text-[#4c427a]'">{{ p }}-</button>
          </div>
          <div class="flex items-center gap-1.5 flex-wrap">
            <span class="text-[11px] font-bold text-[#667085]">后缀：</span>
            <button v-for="s in ipSuffixes" :key="s" type="button" @click="ipSuffix = s"
              class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
              :class="ipSuffix === s ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-[#faf9fe] border-[#dfd9f2] text-[#4c427a]'">-{{ s }}</button>
          </div>
          <div class="p-2.5 rounded-lg bg-[#f2f0fa] text-center">
            <span class="text-base font-extrabold text-[#574b90] font-serif">{{ ipWord }}</span>
            <span class="text-xs font-bold text-rose-700 ml-2">+ amazing (形容词必后置!)</span>
            <div class="text-[11px] text-[#4c427a] mt-0.5">作主语谓语永远单数：<b>{{ ipWord }} is / works / has</b></div>
          </div>
        </div>
        <div class="p-3 rounded-xl bg-white border border-[#e3dff2] space-y-2">
          <div class="flex flex-wrap gap-1">
            <button v-for="(v, k) in ipSceneMap" :key="k" type="button" @click="ipScene = k"
              class="px-2 py-1 rounded-lg text-[11px] font-bold border cursor-pointer"
              :class="ipScene === k ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ v.label }}</button>
          </div>
          <div class="text-xs font-bold text-emerald-700">推荐选词：{{ ipSceneMap[ipScene].rec }}</div>
          <div class="p-2.5 rounded-lg bg-[#faf9fe] border border-[#e5e1f4] text-xs font-serif text-[#251f47]">
            {{ ipSceneMap[ipScene].ex }}
          </div>
        </div>
      </div>
    </template>

    <!-- ==================== 4. 动词不定式三轨分类器 ==================== -->
    <template v-else-if="demoKey === 'infinitive_pattern_lab'">
      <div class="text-sm font-extrabold text-[#3e346b]">🚀 Unit 3 动词不定式三轨分类器（带 to / 省 to / 意思大变）</div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(t, i) in infTabs" :key="i" type="button" @click="infTab = i"
          class="px-2.5 py-1.5 rounded-lg text-xs font-bold border cursor-pointer"
          :class="infTab === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ t.title }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-1.5 text-xs">
        <div><b class="text-[#574b90]">高频动词：</b><span class="font-mono text-[#251f47]">{{ infTabs[infTab].verbs }}</span></div>
        <div class="p-2 rounded-lg bg-[#f2f0fa] text-[#3e346b] font-bold">{{ infTabs[infTab].formula }}</div>
        <div class="p-2 rounded-lg bg-emerald-50 text-emerald-900 font-serif">例句：{{ infTabs[infTab].ex }}</div>
      </div>
    </template>

    <!-- ==================== 5. 句型转换变形拆解机 ==================== -->
    <template v-else-if="demoKey === 'sentence_transform_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">🔄 句型转换“变形拆解机”（4 大上海高频题型）</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-[#f2f0fa] text-[#574b90] font-bold">逐步演示 · 绝不漏原形与大写</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(c, i) in stCases" :key="i" type="button" @click="stTab = i; stStep = 1"
          class="px-2.5 py-1.5 rounded-lg text-xs font-bold border cursor-pointer"
          :class="stTab === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ c.name }}</button>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-2">
        <div class="text-xs text-[#667085]">原句：<span class="font-serif text-sm font-bold text-[#1f1d2b]">{{ stCases[stTab].orig }}</span></div>
        <div v-for="(s, si) in stCases[stTab].steps" :key="si" v-show="si < stStep"
          class="p-2 rounded-lg bg-[#f7f5fc] border border-[#e2ddf3] text-xs text-[#31295c]">{{ s }}</div>
        <div class="flex items-center justify-between pt-1">
          <button v-if="stStep < stCases[stTab].steps.length" type="button" @click="stStep++"
            class="px-3 py-1 rounded-lg bg-[#574b90] text-white text-xs font-bold cursor-pointer">
            ▶ 下一步变形
          </button>
          <div v-else class="px-3 py-1.5 rounded-lg bg-emerald-50 border border-emerald-300 text-xs font-serif font-bold text-emerald-900">
            ✓ 最终答案：{{ stCases[stTab].ans }}
          </div>
          <button type="button" @click="stStep = 1" class="text-[11px] text-[#667085] hover:underline cursor-pointer">重播演示</button>
        </div>
      </div>
    </template>

    <!-- ==================== 6. 情景对话配对教练 ==================== -->
    <template v-else-if="demoKey === 'dialogue_builder_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">💬 情景对话“上下句呼应”实战教练</div>
        <div class="flex gap-1">
          <button v-for="(d, i) in dlgItems" :key="i" type="button" @click="dlgIdx = i; dlgPick = -1"
            class="px-2 py-0.5 rounded-md text-[11px] font-bold border cursor-pointer"
            :class="dlgIdx === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">#{{ i + 1 }}</button>
        </div>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-2.5">
        <div class="text-[11px] font-bold text-[#574b90]">{{ dlgItems[dlgIdx].scene }}</div>
        <div class="text-sm font-serif font-bold text-[#1f1d2b]">{{ dlgItems[dlgIdx].q }}</div>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-2">
          <button v-for="(o, oi) in dlgItems[dlgIdx].opts" :key="oi" type="button" @click="dlgPick = oi"
            class="p-2 rounded-lg border text-xs font-semibold text-left cursor-pointer transition"
            :class="dlgPick === -1
              ? 'bg-[#faf9fe] border-[#e2ddf3] hover:border-[#574b90]'
              : (oi === dlgItems[dlgIdx].ans ? 'bg-emerald-50 border-emerald-500 text-emerald-900 font-bold' : (oi === dlgPick ? 'bg-rose-50 border-rose-400 text-rose-800' : 'bg-slate-50 border-slate-200 text-slate-400'))"
          >{{ o }}</button>
        </div>
        <div v-if="dlgPick !== -1" class="p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-xs text-amber-900">
          💡 {{ dlgItems[dlgIdx].tip }}
        </div>
      </div>
    </template>

    <!-- ==================== 7. 中译英四步搭句乐高台 ==================== -->
    <template v-else-if="demoKey === 'translation_lego_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">🧱 中译英“四步搭句乐高台”</div>
        <div class="flex gap-1">
          <button v-for="(t, i) in trItems" :key="i" type="button" @click="trIdx = i; trStep = 1"
            class="px-2 py-0.5 rounded-md text-[11px] font-bold border cursor-pointer"
            :class="trIdx === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">例句 {{ i + 1 }}</button>
        </div>
      </div>
      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-2.5">
        <div class="text-sm font-bold text-[#251f47]">中文原句：{{ trItems[trIdx].zh }}</div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
          <div v-for="(b, bi) in trItems[trIdx].blocks" :key="bi" v-show="bi < trStep"
            class="p-2.5 rounded-xl border"
            :class="bi === 3 ? 'sm:col-span-2 bg-emerald-50 border-emerald-300' : 'bg-[#f8f7fc] border-[#e2ddf3]'">
            <div class="text-[11px] font-bold text-[#574b90]">{{ b.tag }}</div>
            <div class="text-xs font-serif font-bold text-[#1f1d2b] mt-0.5">{{ b.en }}</div>
            <div class="text-[11px] text-[#667085] mt-0.5">{{ b.note }}</div>
          </div>
        </div>
        <div class="flex items-center justify-between">
          <button v-if="trStep < 4" type="button" @click="trStep++"
            class="px-3 py-1 rounded-lg bg-[#574b90] text-white text-xs font-bold cursor-pointer">
            ▶ 拼上下一块乐高 ({{ trStep }}/4)
          </button>
          <span v-else class="text-xs font-bold text-emerald-700">✓ 四步成句零扣分！</span>
          <button type="button" @click="trStep = 1" class="text-[11px] text-[#667085] hover:underline cursor-pointer">从头拼一次</button>
        </div>
      </div>
    </template>

    <!-- ==================== 8. 纯离线 Web Speech 精听教练 ==================== -->
    <template v-else-if="demoKey === 'listening_coach_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">🎧 纯离线英音/美音精听教练（Web Speech 零外网）</div>
        <div class="flex items-center gap-1.5 flex-wrap">
          <button type="button" @click="lsAccent = 'en-GB'" class="px-2 py-0.5 rounded text-[11px] font-bold border cursor-pointer"
            :class="lsAccent === 'en-GB' ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">🇬🇧 英音</button>
          <button type="button" @click="lsAccent = 'en-US'" class="px-2 py-0.5 rounded text-[11px] font-bold border cursor-pointer"
            :class="lsAccent === 'en-US' ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">🇺🇸 美音</button>
          <button v-for="r in [0.8, 1.0, 1.15]" :key="r" type="button" @click="lsRate = r"
            class="px-2 py-0.5 rounded text-[11px] font-bold border cursor-pointer"
            :class="lsRate === r ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ r }}×</button>
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="flex flex-wrap gap-1.5">
          <button v-for="(s, i) in lsScripts" :key="i" type="button" @click="stopSpeech(); lsIdx = i; lsChosen = ''"
            class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
            :class="lsIdx === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ s.title }}</button>
        </div>
        <button type="button" @click="lsExamMode = !lsExamMode"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer"
          :class="lsExamMode ? 'bg-amber-500 text-white border-amber-500' : 'bg-white border-[#cfc9e8] text-[#574b90]'">
          {{ lsExamMode ? '🎯 考场模式：隐藏原文连播 2 遍' : '📖 精听模式：显示原文 + 红标陷阱' }}
        </button>
      </div>

      <div class="p-3.5 rounded-xl bg-white border border-[#e3dff2] space-y-2.5">
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" @click="lsPlaying ? stopSpeech() : playWholeScript()"
            class="px-3.5 py-1.5 rounded-xl text-xs font-extrabold text-white cursor-pointer transition"
            :class="lsPlaying ? 'bg-rose-600 hover:bg-rose-700' : 'bg-[#574b90] hover:opacity-95'">
            {{ lsPlaying ? '⏹ 停止朗读' : (lsExamMode ? '▶ 考场连播 2 遍' : '▶ 播放整段对话') }}
          </button>
          <span class="text-[11px] text-[#667085]">{{ lsExamMode ? '考场模式已隐藏脚本，听完先答题再切回精听核对！' : '点击下方任意一句即可单句复读，红框标出高频听力陷阱！' }}</span>
        </div>

        <div v-if="lsFallbackMsg" class="p-2 rounded-lg bg-amber-50 border border-amber-200 text-[11px] text-amber-800">
          ℹ {{ lsFallbackMsg }}
        </div>

        <div v-if="!lsExamMode" class="space-y-1.5">
          <div v-for="(line, li) in lsCurrent.lines" :key="li" @click="speakLine(li)"
            class="p-2.5 rounded-lg border text-xs cursor-pointer transition flex items-start gap-2"
            :class="lsActiveLine === li ? 'bg-[#f2f0fa] border-[#574b90]' : 'bg-[#fcfbfe] border-[#eae6f5] hover:border-[#574b90]'">
            <span class="px-1.5 py-0.5 rounded bg-[#574b90] text-white font-bold text-[10px] shrink-0">{{ line.spk }} 🔊</span>
            <span class="font-serif leading-relaxed text-[#1f1d2b]" v-html="highlightTraps(line.text, line.traps)"></span>
          </div>
        </div>
        <div v-else class="p-4 rounded-xl bg-[#f5f3fb] border border-dashed border-[#b6acd9] text-center text-xs text-[#574b90] font-semibold">
          🎧 考场盲听中（脚本已隐藏，点击上方按钮连播 2 遍）
        </div>

        <!-- 随堂检验题 -->
        <div class="pt-2 border-t border-[#eeeaf8] space-y-2">
          <div class="text-xs font-extrabold text-[#251f47]">{{ lsCurrent.question }}</div>
          <div class="grid grid-cols-2 gap-1.5">
            <button v-for="o in lsCurrent.options" :key="o" type="button" @click="lsChosen = o.charAt(0)"
              class="px-2.5 py-1.5 rounded-lg border text-xs text-left cursor-pointer"
              :class="!lsChosen
                ? 'bg-white border-[#e4e1f0] hover:border-[#574b90]'
                : (o.charAt(0) === lsCurrent.answer ? 'bg-emerald-50 border-emerald-500 text-emerald-900 font-bold' : (o.charAt(0) === lsChosen ? 'bg-rose-50 border-rose-400 text-rose-800' : 'bg-slate-50 border-slate-200 text-slate-400'))"
            >{{ o }}</button>
          </div>
          <div v-if="lsChosen" class="p-2 rounded-lg bg-emerald-50 border border-emerald-200 text-xs text-emerald-900">
            <b>{{ lsChosen === lsCurrent.answer ? '✓ 答对了！' : `✗ 正确答案：${lsCurrent.answer}。` }}</b>{{ lsCurrent.explain }}
          </div>
        </div>
      </div>
    </template>

    <!-- ==================== 9. 6 大期末英文作文模板与金句工坊 ==================== -->
    <template v-else-if="demoKey === 'essay_builder_lab'">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <div class="text-sm font-extrabold text-[#3e346b]">✍️ 上海八上期末 6 大高频作文工坊 & 金句套餐（直接套用）</div>
        <span class="text-[11px] px-2 py-0.5 rounded-full bg-amber-100 text-amber-900 font-bold">零超纲 · 75–90 词一类卷模板</span>
      </div>
      <div class="flex flex-wrap gap-1.5">
        <button v-for="(t, i) in esThemes" :key="i" type="button" @click="esIdx = i; esCopied = false"
          class="px-2.5 py-1 rounded-lg text-xs font-bold border cursor-pointer transition"
          :class="esIdx === i ? 'bg-[#574b90] text-white border-[#574b90]' : 'bg-white border-[#dfd9f2] text-[#4c427a]'">{{ t.name }}</button>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-3">
        <div class="lg:col-span-7 p-3.5 rounded-xl bg-[#fdfcf8] border border-[#dad3c3] space-y-2">
          <div class="flex items-center justify-between gap-2">
            <div>
              <span class="px-2 py-0.5 rounded bg-[#f2f0fa] text-[#574b90] text-[10px] font-bold mr-1.5">{{ esCurrent.tag }}</span>
              <span class="text-xs font-extrabold text-[#251f47]">{{ esCurrent.title }}</span>
            </div>
            <div class="flex items-center gap-2">
              <span class="text-[11px] font-mono text-[#667085]">约 {{ esWordCount }} 词</span>
              <button type="button" @click="copyEssay"
                class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-[#574b90] text-white hover:opacity-90 cursor-pointer">
                {{ esCopied ? '✓ 已复制' : '📋 复制模板' }}
              </button>
            </div>
          </div>
          <div class="text-[11px] text-[#574b90] font-semibold">🕒 锁定主时态：{{ esCurrent.tense }}</div>
          <div class="p-3 rounded-lg bg-white border border-[#ece6d8] text-[13.5px] leading-[1.8] font-serif text-[#1e1d26] whitespace-pre-line">
            {{ esCurrent.sample }}
          </div>
        </div>

        <div class="lg:col-span-5 space-y-2.5">
          <div class="p-3 rounded-xl bg-white border border-[#e3dff2] space-y-1.5">
            <div class="text-xs font-extrabold text-[#574b90]">✨ 本主题必背金句套餐</div>
            <div v-for="(g, gi) in esCurrent.goldens" :key="gi"
              class="p-2 rounded-lg bg-[#f8f7fc] border border-[#e7e3f5] text-xs font-serif text-[#251f47] leading-relaxed">
              {{ gi + 1 }}. {{ g }}
            </div>
          </div>

          <div class="p-3 rounded-xl bg-amber-50/80 border border-amber-200 space-y-1.5">
            <div class="text-xs font-extrabold text-amber-900">✅ 交卷前 10 秒“防丢分”四检清单</div>
            <label v-for="(txt, ci) in [
              '① 三单主语 (he/she/it/everyone) 动词都加 -s/has 了吗？',
              '② 全文时态一致（过去故事不跳现在，未来 2050 用 will）？',
              '③ 绝没有写 although...but 或 because...so 或 there will have？',
              '④ can / should / will / didn\'t 后面动词都还原原形了吗？',
            ]" :key="ci" class="flex items-start gap-1.5 text-[11px] text-amber-950 cursor-pointer">
              <input type="checkbox" v-model="esChecks[ci]" class="mt-0.5 accent-[#574b90]" />
              <span>{{ txt }}</span>
            </label>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
