<script setup>
/**
 * 学径 LearnBox · 上海八上期末真卷手绘热力地图
 *
 * 视觉与产品原则：
 * 1. 立体打印纸质感（多层叠纸投影 + SVG 纸张纤维微噪点 + 折痕 + 订书钉/胶带）
 * 2. 纯手写红蓝绿笔眉批 + 手绘弯曲墨水箭头（拒绝呆板 AI 仪表盘）
 * 3. 真卷左右直接翻页（‹ / › + 键盘左右键 + 底部 26 题手写通关手账）
 * 4. 100% 真实数据驱动：新用户 0 错题时自动展示「纯命题规律批注」；录入错题后自动点亮红圈/绿钩热力
 * 5. 点击任意题目，右侧手账抽屉原地直出「孩子在本考点的真实错题 + 本考点完整精讲」，无需跳页
 */
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { api } from '../api'
import { renderMathHtml } from '../utils/mathFmt'

const props = defineProps({
  studentId: { type: Number, required: true },
  subject: { type: String, default: '数学' },
})

const emit = defineEmits([
  'open-upload',
  'jump-kp', // (kp)
  'jump-mistake', // (kp, mistakeId?)
  'jump-practice', // (kp)
  'zoom-img', // (url)
  'open-license',
])

const PAGE_LIST = [
  {
    page: 1,
    short: '第 1 / 5 页 · 一、选择题（#1–#6）',
    img: '/exam-xray/sh8a_p1.jpg',
    items: [
      { num: 1, pts: 3, side: 'left', top: 24.4, h: 9.0, kps: ['19.3'], name: '实数与无理数概念', tip: '0没倒数、负数没平方根；有理数+无理数=实数', bpNote: '历年 #1 固定送分位' },
      { num: 2, pts: 3, side: 'right', top: 33.6, h: 9.3, kps: ['20.2'], name: '最简二次根式判断', tip: '盯死两条：根号内不含分母、不含开得尽方的因式', bpNote: '68套卷考了32次' },
      { num: 3, pts: 3, side: 'left', top: 43.2, h: 9.5, kps: ['21.1'], name: '一元二次方程定义', tip: '先排掉分母带 x 的和二元的，再验二次项系数≠0', bpNote: '几乎每张卷 #3 都考' },
      { num: 4, pts: 3, side: 'right', top: 53.0, h: 12.6, kps: ['21.6'], name: '韦达定理 · 根与系数', tip: 'x₁+x₂ = −b/a，x₁x₂ = c/a，严防忘除以首项系数 a！', bpNote: '高频反复丢分重灾区' },
      { num: 5, pts: 3, side: 'left', top: 66.0, h: 11.2, kps: ['21.5'], name: '根的判别式 Δ', tip: '无实根 ⇔ b²−4ac < 0，直接心算 ac 符号秒判', bpNote: '68套卷考了36次' },
      { num: 6, pts: 3, side: 'right', top: 77.6, h: 18.8, kps: ['22.6'], name: '直角三角形全等 HL', tip: '圈清“只能用直角全等判定定理”→ 必须补斜边 AB=DE！', bpNote: '选择压轴固定几何陷阱' },
    ],
  },
  {
    page: 2,
    short: '第 2 / 5 页 · 一、选择题（#7–#10）& 填空 #11',
    img: '/exam-xray/sh8a_p2.jpg',
    items: [
      { num: 7, pts: 3, side: 'left', top: 4.0, h: 11.0, kps: ['19.7'], name: '科学记数法（负指数）', tip: '小数点与首非零数字之间恰有 3 个 0 ⇒ 10^{-4}', bpNote: '沪教八上必考' },
      { num: 8, pts: 3, side: 'right', top: 15.3, h: 19.2, kps: ['19.4'], name: '无理数估值与数轴', tip: '拿中点 3.5 平方=12.25 < 13，说明 √13 更靠近 B', bpNote: '数轴估值经典题位' },
      { num: 9, pts: 3, side: 'left', top: 34.8, h: 17.5, kps: ['21.8'], name: '双循环赛制列方程', tip: '主客场各打一次不除以 2 ⇒ x(x−1)=156', bpNote: '方程应用高频模型' },
      { num: 10, pts: 3, side: 'right', top: 52.5, h: 38.0, kps: ['21.8'], name: '新教材阅读 · 理财收益率', tip: '总收益同为 10%，比较一年后回款比例（62.5% > 60%）', bpNote: '新教材课本原素材' },
      { num: 11, pts: 2, side: 'left', top: 91.5, h: 6.8, kps: ['19.2', '19.1'], name: '立方根 / 平方根送分', tip: '立方根唯一不带 ± 号，平方根一定记得带 ± 号！', bpNote: '填空第1题固定送分位' },
    ],
  },
  {
    page: 3,
    short: '第 3 / 5 页 · 二、填空题（#12–#20）& 计算 #21',
    img: '/exam-xray/sh8a_p3.jpg',
    items: [
      { num: 12, pts: 2, side: 'left', top: 4.5, h: 4.2, kps: ['20.3', '20.5'], name: '二次根式加减合并', tip: '先把 √32 化成最简 4√2，再合并同类二次根式', bpNote: '填空基础计算位' },
      { num: 13, pts: 2, side: 'right', top: 8.9, h: 6.2, kps: ['20.1'], name: '根式有意义 + 分母≠0', tip: '双条件检查：根号内 m−1≥0 且分母 m+2≠0', bpNote: '68套考了35次' },
      { num: 15, pts: 2, side: 'left', top: 19.2, h: 8.5, kps: ['21.3'], name: '配方法转 (x+a)²=b', tip: '配一次项系数一半的平方，移项别漏加常数 4！', bpNote: '沪教八上必考填空' },
      { num: 16, pts: 2, side: 'right', top: 27.8, h: 4.3, kps: ['21.10'], name: '实数范围内因式分解', tip: '套 a(x−x₁)(x−x₂)，千万别丢掉最前面的首项系数 2！', bpNote: '沪教特色超级易错坑' },
      { num: 18, pts: 2, side: 'left', top: 38.3, h: 4.8, kps: ['20.7', '20.4'], name: '含根号不等式变号', tip: '除以负数 (−√3−3) 必须立刻把不等号方向翻过来！', bpNote: '计算高频丢分位' },
      { num: 20, pts: 2, side: 'right', top: 49.5, h: 27.5, kps: ['22.5', '22.7', '22.9'], name: '填空压轴 · 角平分线+中垂线', tip: '尺规“以 C、D 为圆心画弧”翻译成作 CD 垂直平分线！', bpNote: '几何填空固定压轴位' },
      { num: 21, pts: 5, side: 'left', top: 83.6, h: 10.5, kps: ['20.7'], name: '二次根式混合计算 (5分)', tip: '先乘除再加减、分母有理化收尾，最值得稳拿的 5 分！', bpNote: '几乎 100% 必考大题' },
    ],
  },
  {
    page: 5,
    short: '第 4 / 5 页 · 三、综合解答（#23–#24）',
    img: '/exam-xray/sh8a_p5.jpg',
    items: [
      { num: 23, pts: 10, side: 'left', top: 4.0, h: 20.5, kps: ['21.6', '21.5'], name: '判别式 + 韦达平方和 (10分)', tip: 'x₁²+x₂² = (x₁+x₂)² − 2x₁x₂，解出 m 必须用第(1)问 Δ>0 舍根！', bpNote: '核心大题 · 10分必抢' },
      { num: 24, pts: 6, side: 'right', top: 37.0, h: 46.5, kps: ['22.5', '22.9'], name: '角平分线轨迹 · 三外心作图 (6分)', tip: '到三条公路等距 = 内部 1 个内心 + 外部 3 个外角平分线交点', bpNote: '新教材尺规作图热点' },
    ],
  },
  {
    page: 6,
    short: '第 5 / 5 页 · 四、综合压轴（#25–#26）',
    img: '/exam-xray/sh8a_p6.jpg',
    items: [
      { num: 25, pts: 10, side: 'left', top: 4.0, h: 35.0, kps: ['22.4', '21.6'], name: '勾股数 + 韦达定理综合 (10分)', tip: '第(1)问平方差 a²=(c+b)(c−b) 一步送分，必拿前 4 分！', bpNote: '代数几何综合压轴' },
      { num: 26, pts: 12, side: 'right', top: 59.0, h: 36.0, kps: ['22.3', '22.8'], name: '课本实践 · 刘徽出入相补证勾股 (12分)', tip: '直接考沪教新教材课本探究页，标清割补全等块稳拿步骤分', bpNote: '2025新教材课本改编' },
    ],
  },
]

// 全卷 26 题底栏快速索引（对应真实样卷 #1–#26）
const ALL_26_SLOTS = [
  { n: 1, pIdx: 0, kps: ['19.3'], name: '实数概念' },
  { n: 2, pIdx: 0, kps: ['20.2'], name: '最简根式' },
  { n: 3, pIdx: 0, kps: ['21.1'], name: '方程定义' },
  { n: 4, pIdx: 0, kps: ['21.6'], name: '韦达定理' },
  { n: 5, pIdx: 0, kps: ['21.5'], name: '根的判别式' },
  { n: 6, pIdx: 0, kps: ['22.6'], name: '直角全等HL' },
  { n: 7, pIdx: 1, kps: ['19.7'], name: '科学记数法' },
  { n: 8, pIdx: 1, kps: ['19.4'], name: '无理数估值' },
  { n: 9, pIdx: 1, kps: ['21.8'], name: '方程应用' },
  { n: 10, pIdx: 1, kps: ['21.8'], name: '理财收益率' },
  { n: 11, pIdx: 1, kps: ['19.2', '19.1'], name: '立方根/平方根' },
  { n: 12, pIdx: 2, kps: ['20.3', '20.5'], name: '根式加减' },
  { n: 13, pIdx: 2, kps: ['20.1'], name: '根式有意义' },
  { n: 14, pIdx: 2, kps: ['20.2'], name: '√(a²)化简' },
  { n: 15, pIdx: 2, kps: ['21.3'], name: '配方法' },
  { n: 16, pIdx: 2, kps: ['21.10'], name: '实数因式分解' },
  { n: 17, pIdx: 2, kps: ['22.1', '21.2'], name: '等腰直角+方程' },
  { n: 18, pIdx: 2, kps: ['20.7', '20.4'], name: '根号不等式' },
  { n: 19, pIdx: 2, kps: ['22.6'], name: 'HL全等求角' },
  { n: 20, pIdx: 2, kps: ['22.5', '22.7', '22.9'], name: '填空压轴' },
  { n: 21, pIdx: 2, kps: ['20.7'], name: '根式混合计算' },
  { n: 22, pIdx: 3, kps: ['21.2', '21.4', '21.11'], name: '解方程辨析' },
  { n: 23, pIdx: 3, kps: ['21.6', '21.5'], name: '判别式+韦达' },
  { n: 24, pIdx: 3, kps: ['22.5', '22.9'], name: '角平分线作图' },
  { n: 25, pIdx: 4, kps: ['22.4', '21.6'], name: '勾股数+韦达' },
  { n: 26, pIdx: 4, kps: ['22.3', '22.8'], name: '刘徽割补证勾股' },
]

const PHYSICS_PAGE_LIST = [
  {
    page: 1,
    short: '第 1 / 4 页 · 一、学科基础（情境串题 #1–#4）',
    img: '/exam-xray/sh8a_phy_p1.jpg',
    items: [
      { num: 1, pts: 10, side: 'left', top: 15.6, h: 15.2, kps: ['4.4', '4.1', '3.2', '3.3'], name: '古诗词与音乐会声光情境', tip: '水浅=折射、倒影=反射、光斑=小孔实像；辨乐器看音色、吸音板在传播途中降噪', bpNote: '新教改第1大题标配情境' },
      { num: 2, pts: 12, side: 'right', top: 31.8, h: 20.5, kps: ['1.1', '1.3'], name: '刻度尺读数 + 托盘天平', tip: '刻度尺非零起测先减起点并估读到 0.01 cm；天平左偏右调、游码读左侧、月球质量不变', bpNote: '28/30 套必考基础送分' },
      { num: 3, pts: 8, side: 'left', top: 53.8, h: 13.8, kps: ['2.1', '2.2', '3.3'], name: '高铁参照物 + 超声波倒车雷达', tip: '288 km/h ÷ 3.6 = 80 m/s；回声测距单程时间千万记得 ÷ 2！', bpNote: '29/30 套必考速度与回声' },
      { num: 4, pts: 9, side: 'right', top: 69.5, h: 18.8, kps: ['5.3', '5.5'], name: '生活估测 + 平衡力辨析', tip: '2 个鸡蛋 ≈ 1 N；辨平衡力圈出受力物体——同体才是平衡力，互换主宾是相互作用力！', bpNote: '每卷必有一道辨析选择' },
    ],
  },
  {
    page: 2,
    short: '第 2 / 4 页 · 一、学科基础（光学/力学作图与平面镜实验 #5–#7）',
    img: '/exam-xray/sh8a_phy_p2.jpg',
    items: [
      { num: 5, pts: 9, side: 'left', top: 8.8, h: 22.8, kps: ['4.3', '4.2', '4.4', '4.5'], name: '光学规范作图三连（9分）', tip: '平面镜虚像画虚线！反射折射先画虚线法线且空气角大；凸透镜平行过焦、穿心不变', bpNote: '29/30 套必考作图大户' },
      { num: 6, pts: 12, side: 'right', top: 32.8, h: 27.2, kps: ['5.3', '5.4', '5.1'], name: '斜面受力作图 + 二力合成', tip: '斜面重力 G 永远竖直向下（绝不垂直斜面！）；竖直上抛上升合力 G+f、下落 G−f', bpNote: '29/30 套力学作图与合力' },
      { num: 7, pts: 10, side: 'left', top: 61.4, h: 19.2, kps: ['4.3'], name: '探究平面镜成像特点（6问）', tip: '薄玻璃板便于定位置防重影；两等大蜡烛比大小；光屏直接看无像证虚像', bpNote: '29/30 套必考光学实验' },
    ],
  },
  {
    page: 3,
    short: '第 3 / 4 页 · 二、学科综合（水透镜压轴 + s-t 图像计算 #8–#9）',
    img: '/exam-xray/sh8a_phy_p3.jpg',
    items: [
      { num: 8, pts: 14, side: 'left', top: 9.0, h: 31.2, kps: ['4.5', '4.6'], name: '凸透镜与水透镜模拟眼睛 (14分)', tip: '先算真实物距 u=50−25=25 cm；水透镜注水变厚→焦距变小→像在前→模拟近视眼→戴凹透镜！', bpNote: '🔥 30/30 套 100% 满贯压轴' },
      { num: 9, pts: 12, side: 'right', top: 43.0, h: 27.8, kps: ['2.2', '2.3'], name: 's-t 图像相遇与追及计算 (12分)', tip: '找网格整点算 v甲=2 m/s、v乙=1 m/s；乙先走 2 s 先扣掉 2 m 再按同起点追及！', bpNote: '29/30 套综合计算主力' },
    ],
  },
  {
    page: 4,
    short: '第 4 / 4 页 · 二、学科综合（摩擦力 + 牛一律实验 #10–#11）',
    img: '/exam-xray/sh8a_phy_p4.jpg',
    items: [
      { num: 10, pts: 8, side: 'left', top: 8.8, h: 32.5, kps: ['5.6', '5.2'], name: '滑动摩擦力探究与改进装置 (8分)', tip: '控制变量结论必写“当……相同时”；固定测力计抽木板不需匀速且读数更稳！', bpNote: '27/30 套力学压轴实验' },
      { num: 11, pts: 6, side: 'right', top: 43.8, h: 32.2, kps: ['5.7'], name: '斜面阻力推理与惯性辨析 (6分)', tip: '同高静止释放控初速度相同；科学推理法得牛一律；严禁说“受到惯性力”，惯性只看质量！', bpNote: '新教改高频科学推理题' },
    ],
  },
]

const PHYSICS_ALL_SLOTS = [
  { n: 1, pIdx: 0, kps: ['4.4', '4.1', '3.2', '3.3'], name: '声光情境' },
  { n: 2, pIdx: 0, kps: ['1.1', '1.3'], name: '刻度尺/天平' },
  { n: 3, pIdx: 0, kps: ['2.1', '2.2', '3.3'], name: '参照物/回声' },
  { n: 4, pIdx: 0, kps: ['5.3', '5.5'], name: '估测/平衡力' },
  { n: 5, pIdx: 1, kps: ['4.3', '4.2', '4.4', '4.5'], name: '光学作图' },
  { n: 6, pIdx: 1, kps: ['5.3', '5.4', '5.1'], name: '受力/合力' },
  { n: 7, pIdx: 1, kps: ['4.3'], name: '平面镜实验' },
  { n: 8, pIdx: 2, kps: ['4.5', '4.6'], name: '水透镜压轴' },
  { n: 9, pIdx: 2, kps: ['2.2', '2.3'], name: 's-t图计算' },
  { n: 10, pIdx: 3, kps: ['5.6', '5.2'], name: '摩擦力探究' },
  { n: 11, pIdx: 3, kps: ['5.7'], name: '牛一律/惯性' },
]

const CHEMISTRY_PAGE_LIST = [
  {
    page: 1,
    short: '第 1 / 4 页 · 一、古法海水制盐与厨房化学（#1–#4）',
    img: '/exam-xray/sh8a_chem_p1.jpg',
    items: [
      { num: 1, pts: 6, side: 'left', top: 15.6, h: 14.2, kps: ['1.1', '1.2', '1.4'], name: '物质变化性质 + 垃圾四分类', tip: '日晒结晶无新物质=物理变化；发酵生锈=化学变化；含汞体温计归有害垃圾！', bpNote: '12/15 套开篇必考情境' },
      { num: 2, pts: 5, side: 'right', top: 30.8, h: 14.0, kps: ['1.3', '1.4'], name: '化学语言一大二小 + 纯混陷阱', tip: '元素符号 Ca/Cl/Cu 严守一大二小；冰水混合物只含 H₂O 属纯净物！', bpNote: '15/15 套 100% 必考' },
      { num: 3, pts: 5, side: 'left', top: 45.6, h: 15.8, kps: ['2.1', '2.2'], name: '电子天平去皮 + 量筒仰视反转', tip: '上海新教材用电子天平须放纸按「去皮」；量取 20 mL 水仰视导致实际水量 > 20 mL！', bpNote: '12/15 套必考定量操作' },
      { num: 4, pts: 6, side: 'right', top: 62.5, h: 27.5, kps: ['2.3'], name: '粗盐提纯全流程 + 产率误差', tip: '过滤引流靠三层滤纸；蒸发较多固体停火余热蒸干；产率偏低找丢盐/未溶完/飞溅！', bpNote: '🔥 14/15 套 93% 超级必考' },
    ],
  },
  {
    page: 2,
    short: '第 2 / 4 页 · 二、空气奥秘与微型 AQI 检测站（#5–#7）',
    img: '/exam-xray/sh8a_chem_p2.jpg',
    items: [
      { num: 5, pts: 8, side: 'left', top: 8.6, h: 16.5, kps: ['3.1'], name: '空气体积分数 + 氮气/稀气用途', tip: '78% 氮气、21% 氧气全按【体积分数】计！稀有气体通电发光是物理性质', bpNote: '11/15 套高频必抓' },
      { num: 6, pts: 6, side: 'right', top: 26.2, h: 17.5, kps: ['2.6'], name: 'AQI 检测站 · CO₂ 不是污染物！', tip: 'AQI 数值越小空气越好；6 项污染物不含 CO₂（头号防坑位！）', bpNote: '11/15 套跨学科高频' },
      { num: 7, pts: 12, side: 'left', top: 45.2, h: 43.2, kps: ['3.2'], name: '红磷测氧 × 压强曲线五段法 (12分)', tip: 'AB 放热升压冲峰 → CD 冷却谷底 → D 点开夹进水约 1/5；禁换木炭/铁丝！', bpNote: '🔥 13/15 套 86% 必考压轴' },
    ],
  },
  {
    page: 3,
    short: '第 3 / 4 页 · 三、氧气、二氧化碳与双碳循环（#8–#10）',
    img: '/exam-xray/sh8a_chem_p3.jpg',
    items: [
      { num: 8, pts: 9, side: 'left', top: 8.6, h: 20.8, kps: ['3.3'], name: '燃烧现象避坑 + 瓶底留水对比', tip: '现象绝不报生成物名！铁丝水防炸裂（可换沙），硫水吸 SO₂（不可换沙）', bpNote: '12/15 套必考辨析' },
      { num: 9, pts: 7, side: 'right', top: 30.6, h: 18.8, kps: ['2.5'], name: '蜡烛三层焰温 + 空气对照实验', tip: '外焰最热、白烟是石蜡固体颗粒可燃；室内空气组用于排除空气原有 CO₂ 干扰', bpNote: '11/15 套控制变量探究' },
      { num: 10, pts: 10, side: 'left', top: 50.8, h: 37.0, kps: ['3.4'], name: '高低蜡烛 + 四朵石蕊纸花 (10分)', tip: '下先灭证密度大+不燃不助燃；使石蕊变红的是碳酸 H₂CO₃，热风吹干恢复紫色！', bpNote: '🔥 15/15 套 100% 满贯必考' },
    ],
  },
  {
    page: 4,
    short: '第 4 / 4 页 · 四、气体实验室制取与便携供氧器（#11–#13）',
    img: '/exam-xray/sh8a_chem_p4.jpg',
    items: [
      { num: 11, pts: 8, side: 'left', top: 8.6, h: 18.2, kps: ['3.5'], name: '制氧原理 + 催化剂「一变两不变」', tip: 'H₂O₂/KClO₃ 双法表达式 + 工业沸点分离（物理）；催化剂绝不增加产氧总量！', bpNote: '🔥 15/15 套 100% 必考' },
      { num: 12, pts: 10, side: 'right', top: 28.0, h: 34.0, kps: ['3.7', '3.6'], name: '多孔隔板启停 + 万能瓶 6 玩法 (10分)', tip: '制 CO₂ 块状大理石+稀盐酸；多孔隔板靠气压压液分离；万能瓶洗气长进、排水短进！', bpNote: '🔥 15/15 套 100% 压轴大题' },
      { num: 13, pts: 8, side: 'left', top: 63.6, h: 18.2, kps: ['3.8'], name: '跨学科压轴 · 便携供氧器双仓 (8分)', tip: '加湿过滤仓水三作用：润湿氧气 + 过滤降温 + 观察气泡快慢判断流速！', bpNote: '12/15 套 80% 跨学科压轴' },
    ],
  },
]

const CHEMISTRY_ALL_SLOTS = [
  { n: 1, pIdx: 0, kps: ['1.1', '1.2', '1.4'], name: '变化/垃圾' },
  { n: 2, pIdx: 0, kps: ['1.3', '1.4'], name: '符号/纯混' },
  { n: 3, pIdx: 0, kps: ['2.1', '2.2'], name: '天平/量筒' },
  { n: 4, pIdx: 0, kps: ['2.3'], name: '粗盐提纯' },
  { n: 5, pIdx: 1, kps: ['3.1'], name: '空气成分' },
  { n: 6, pIdx: 1, kps: ['2.6'], name: 'AQI检测' },
  { n: 7, pIdx: 1, kps: ['3.2'], name: '测氧曲线' },
  { n: 8, pIdx: 2, kps: ['3.3'], name: '燃烧现象' },
  { n: 9, pIdx: 2, kps: ['2.5'], name: '蜡烛探究' },
  { n: 10, pIdx: 2, kps: ['3.4'], name: 'CO₂四花' },
  { n: 11, pIdx: 3, kps: ['3.5'], name: '制氧/催化' },
  { n: 12, pIdx: 3, kps: ['3.7', '3.6'], name: '万能瓶/制气' },
  { n: 13, pIdx: 3, kps: ['3.8'], name: '便携供氧器' },
]

const ENGLISH_PAGE_LIST = [
  {
    page: 1,
    short: '第 1 / 4 页 · Part 1 听力 + Part 2 语篇语法 & 选词填空',
    img: '/exam-xray/sh8a_eng_p1.jpg',
    items: [
      { num: 1, pts: 25, side: 'left', top: 14.5, h: 16.5, kps: ['8.4'], name: '听力理解与陷阱预判 (25分)', tip: '放音前先扫选项标词性！听见多个时间先贴标签，听见 but/however 立刻锁定后半句答案', bpNote: '🔥 20/20 套卷首必拿高分' },
      { num: 2, pts: 10, side: 'right', top: 34.5, h: 28.5, kps: ['8.1', '0.1', '1.1', '6.1'], name: '新卷型 · 语篇语法选择 (10分)', tip: 'U1–U6 语法与三单全藏进短文！先扫全文定过去/现在/将来时态线，严防三单漏 -s 与 if+will', bpNote: '新教改 55%+ 核心新题型' },
      { num: 3, pts: 8, side: 'left', top: 66.5, h: 24.5, kps: ['8.1', '7.5'], name: '选词填空（五选四 · 8分）', tip: '动笔前先给 5 个词库标上 n./v./adj./adv.，再看空位前后词性对号入座，正确率立涨 50%！', bpNote: '🔥 13/20 套 (65%) 必考' },
    ],
  },
  {
    page: 2,
    short: '第 2 / 4 页 · Part 2 情景对话 + 词性转换 + 句型转换 + 中译英',
    img: '/exam-xray/sh8a_eng_p2.jpg',
    items: [
      { num: 4, pts: 8, side: 'left', top: 10.2, h: 20.5, kps: ['7.3'], name: '情景对话补全 (8分)', tip: '永远同时读【上句 + 空格后下半句】！记住 Would you mind 借给你 = 不介意 Not at all', bpNote: '🔥 18/20 套 (90%) 超高频' },
      { num: 5, pts: 6, side: 'right', top: 32.0, h: 16.2, kps: ['7.5'], name: '词性转换 Word Building (6分)', tip: '判人/物(-or/-ion)、修饰动词用副词(-ly)；给形容词仍填形容词时 90% 考否定前缀 im-/un-！', bpNote: '10/20 套 (50%) 必练' },
      { num: 6, pts: 10, side: 'left', top: 50.0, h: 24.5, kps: ['7.1', '7.2'], name: '句型转换五连 (10分)', tip: 'doesn\'t/didn\'t 后动词现原形！识破隐身过去式 set/read/put；感叹句先划主谓，advice 不加 a！', bpNote: '高频拉开分差主战场' },
      { num: 7, pts: 6, side: 'right', top: 76.2, h: 15.8, kps: ['7.4', '1.2', '6.1'], name: '中译英四步搭句 (6分)', tip: '① 搭主干 → ② 挂连词(not...until / if) → ③ 地点时间甩句末 → ④ 三秒查三单与时态一致！', bpNote: '10/20 套 (50%) 必考' },
    ],
  },
  {
    page: 3,
    short: '第 3 / 4 页 · Part 3 阅读理解单选 + 阅读回答问题（含开放压轴问）',
    img: '/exam-xray/sh8a_eng_p3.jpg',
    items: [
      { num: 8, pts: 12, side: 'left', top: 10.5, h: 37.5, kps: ['8.2'], name: '阅读理解单选 (12分)', tip: '数字/人名关键词回文定位；猜词题盯死破折号后解释；主旨题紧盯末段转折词且排掉极端词！', bpNote: '🔥 20/20 套 100% 必考' },
      { num: 9, pts: 14, side: 'right', top: 50.5, h: 38.5, kps: ['8.3'], name: '阅读回答问题 + 开放压轴问 (14分)', tip: 'Where 简答必带介词、Why 禁抄 so 开头；末题 2 分开放压轴必写「明确观点 + because + 理由」！', bpNote: '🔥 16/20 套 (80%) 压轴阅读' },
    ],
  },
  {
    page: 4,
    short: '第 4 / 4 页 · Part 4 期末书面表达（2050 未来生活 / 三大主题模板）',
    img: '/exam-xray/sh8a_eng_p4.jpg',
    items: [
      { num: 10, pts: 15, side: 'left', top: 10.5, h: 35.5, kps: ['9.1', '9.2', '9.3'], name: '期末作文 · 2050 未来生活 (15分)', tip: '超 50% 上海八上期末卷考 2050/2055 未来生活！锁死 will do / There will be（绝不写 there will have）', bpNote: '🔥 20/20 套 15分决胜局' },
      { num: 11, pts: 0, side: 'right', top: 50.0, h: 38.0, kps: ['9.1', '0.1', '4.1', '6.1'], name: '交卷前 10 秒四检防丢分', tip: '① 扫三单 -s/has ② 扫全文时态一致 ③ 禁 although+but / because+so ④ 情态/助动词后现原形！', bpNote: '稳进一类卷最后防线' },
    ],
  },
]

const ENGLISH_ALL_SLOTS = [
  { n: 1, pIdx: 0, kps: ['8.4'], name: '听力陷阱' },
  { n: 2, pIdx: 0, kps: ['8.1', '0.1', '1.1', '6.1'], name: '语篇语法' },
  { n: 3, pIdx: 0, kps: ['8.1', '7.5'], name: '选词填空' },
  { n: 4, pIdx: 1, kps: ['7.3'], name: '情景对话' },
  { n: 5, pIdx: 1, kps: ['7.5'], name: '词性转换' },
  { n: 6, pIdx: 1, kps: ['7.1', '7.2'], name: '句型转换' },
  { n: 7, pIdx: 1, kps: ['7.4', '1.2', '6.1'], name: '中译英' },
  { n: 8, pIdx: 2, kps: ['8.2'], name: '阅读单选' },
  { n: 9, pIdx: 2, kps: ['8.3'], name: '回答问题' },
  { n: 10, pIdx: 3, kps: ['9.1', '9.2', '9.3'], name: '期末写作' },
  { n: 11, pIdx: 3, kps: ['9.1', '0.1', '4.1', '6.1'], name: '10秒终检' },
]

const CHINESE_PAGE_LIST = [
  {
    page: 1,
    short: '第 1 / 4 页 · 一、古诗文（18首默写 + 古诗鉴赏 + 课内外文言对比）',
    img: '/exam-xray/sh8a_cn_p1.jpg',
    items: [
      { num: 1, pts: 10, side: 'left', top: 15.0, h: 18.0, kps: ['1.1'], name: '18 首必背古诗词默写 (10分)', tip: '严防高频易错字：燕脂/折戟/采菊/搔更短/浑欲不胜簪！理解性默写先圈题干意象再回想全诗', bpNote: '🔥 11/11 套 100% 开篇送分' },
      { num: 2, pts: 4, side: 'right', top: 34.5, h: 18.5, kps: ['1.3', '1.2'], name: '古诗炼字与移情赏析 (4分)', tip: '套用三步法：释字义 → 描画面 → 析情感！第六单元《春望》《雁门太守行》《赤壁》覆盖率超 60%', bpNote: '🔥 11/11 套 100% 必考' },
      { num: 3, pts: 12, side: 'left', top: 54.5, h: 36.0, kps: ['1.6', '1.5', '1.4'], name: '课内外文言对比阅读 (12分)', tip: '课内实词反推课外（如「去=离开」）；翻译牢记使动用法（淫/移/屈）与「信/留/补/调」；主旨对比必须甲乙双扣！', bpNote: '🔥 11/11 套 12分决胜局' },
    ],
  },
  {
    page: 2,
    short: '第 2 / 4 页 · 二、现代文（一）实用类说明文与非连续性文本',
    img: '/exam-xray/sh8a_cn_p2.jpg',
    items: [
      { num: 4, pts: 7, side: 'left', top: 11.5, h: 35.0, kps: ['2.1', '2.2'], name: '说明方法与语言准确性 (7分)', tip: '举例子/列数字/打比方/作比较必落到「准确/生动说明了……特征」；「约/通常」四步法：表态→释义→删后变绝对→体现准确性！', bpNote: '🔥 10/11 套 91% 高频必拿' },
      { num: 5, pts: 7, side: 'right', top: 52.0, h: 34.0, kps: ['2.3', '2.2'], name: '信息筛选概括与正误辨析 (7分)', tip: '分条概括紧盯「既……又……」并列标志词；选择题专查「所有/从不/绝对化」偷换范围陷阱！', bpNote: '🔥 10/11 套稳拿分板块' },
    ],
  },
  {
    page: 3,
    short: '第 3 / 4 页 · 二、现代文（二）记叙文阅读 + 三、名著《红岩》与综合运用',
    img: '/exam-xray/sh8a_cn_p3.jpg',
    items: [
      { num: 6, pts: 8, side: 'left', top: 6.5, h: 25.0, kps: ['2.4', '2.5'], name: '记叙文描写赏析与人物概括 (8分)', tip: '人物描写必答「动作/细节描写 + 动词链精准还原 + 刻画匠心/性格 + 表达敬佩之情」；形象概括必须「性格词+原文事例」双配齐！', bpNote: '🔥 11/11 套 100% 必考' },
      { num: 7, pts: 8, side: 'right', top: 32.5, h: 17.0, kps: ['2.6', '2.4'], name: '先抑后扬写法与结尾深意 (8分)', tip: '先抑后扬答「先写起初误解，与后文形成反差，突出人物品质并增强波澜」；结尾句必答表层义 + 深层主旨双层含义！', bpNote: '🔥 11/11 套拉分压轴问' },
      { num: 8, pts: 10, side: 'left', top: 52.0, h: 36.0, kps: ['3.1', '3.2', '3.3', '3.4'], name: '名著《红岩》+ 病句对联综合 (10分)', tip: '2025新教材《红岩》11/11套 100% 必考（江姐/许云峰/成岗/小萝卜头）；病句首查「通过……使……」缺主语；对联严守仄起平收！', bpNote: '🔥 11/11 套 100% 新教材核心' },
    ],
  },
  {
    page: 4,
    short: '第 4 / 4 页 · 四、写作（600 字全命题记叙文 · 40 分）',
    img: '/exam-xray/sh8a_cn_p4.jpg',
    items: [
      { num: 9, pts: 40, side: 'left', top: 9.0, h: 26.0, kps: ['4.1', '4.2'], name: '600字全命题审题立意 (40分)', tip: '上海八上期末 100% 考全命题记叙文！先圈题眼（「另一种」+「温度」），用「以小见大 + 误解反转」立意稳进一类卷！', bpNote: '🔥 11/11 套 40分半壁江山' },
      { num: 10, pts: 0, side: 'right', top: 39.0, h: 46.0, kps: ['4.3', '4.4'], name: '五段黄金结构 + 15秒四检', tip: '① 物件凤头 → ② 起因误解 → ③ 260字动作慢镜头高潮 → ④ 顿悟 → ⑤ 呼应豹尾；交卷查超 600 字线、5–6 段、的/地/得、零真校名！', bpNote: '一类卷冲刺压舱石' },
    ],
  },
]

const CHINESE_ALL_SLOTS = [
  { n: 1, pIdx: 0, kps: ['1.1'], name: '古诗词默写' },
  { n: 2, pIdx: 0, kps: ['1.3', '1.2'], name: '古诗鉴赏' },
  { n: 3, pIdx: 0, kps: ['1.6', '1.5', '1.4'], name: '文言对比' },
  { n: 4, pIdx: 1, kps: ['2.1', '2.2'], name: '说明方法/词' },
  { n: 5, pIdx: 1, kps: ['2.3', '2.2'], name: '说明概括' },
  { n: 6, pIdx: 2, kps: ['2.4', '2.5'], name: '记叙赏析' },
  { n: 7, pIdx: 2, kps: ['2.6', '2.4'], name: '写法/深意' },
  { n: 8, pIdx: 2, kps: ['3.1', '3.2', '3.3', '3.4'], name: '红岩/综合' },
  { n: 9, pIdx: 3, kps: ['4.1', '4.2'], name: '审题立意' },
  { n: 10, pIdx: 3, kps: ['4.3', '4.4'], name: '五段/四检' },
]

const isPhysics = computed(() => props.subject === '物理')
const isChemistry = computed(() => props.subject === '化学')
const isEnglish = computed(() => props.subject === '英语')
const isChinese = computed(() => props.subject === '语文')
const totalExamPapers = computed(() => (isChinese.value ? 11 : (isEnglish.value ? 20 : (isChemistry.value ? 15 : (isPhysics.value ? 30 : 68)))))
const activePages = computed(() => (isChinese.value ? CHINESE_PAGE_LIST : (isEnglish.value ? ENGLISH_PAGE_LIST : (isChemistry.value ? CHEMISTRY_PAGE_LIST : (isPhysics.value ? PHYSICS_PAGE_LIST : PAGE_LIST)))))
const activeSlots = computed(() => (isChinese.value ? CHINESE_ALL_SLOTS : (isEnglish.value ? ENGLISH_ALL_SLOTS : (isChemistry.value ? CHEMISTRY_ALL_SLOTS : (isPhysics.value ? PHYSICS_ALL_SLOTS : ALL_26_SLOTS)))))

const loading = ref(false)
const mapData = ref(null)
const pageIdx = ref(0)
const showHeatmap = ref(true) // 有错题时默认开启红绿热力；无错题时自动纯命题规律批注
const hoverNum = ref(null)
const drawerItem = ref(null)

const stageRef = ref(null)
const leftColRef = ref(null)
const rightColRef = ref(null)
const imgRef = ref(null)
const svgBox = ref({ w: 1000, h: 720 })
const arrows = ref([])

const curPageObj = computed(() => activePages.value[pageIdx.value] || activePages.value[0])
const hasAnyMistake = computed(() => !!mapData.value?.has_mistakes)
const heatmapActive = computed(() => hasAnyMistake.value && showHeatmap.value)

function aggregateForKps(kps) {
  const byKp = mapData.value?.by_kp || {}
  let total = 0
  let pending = 0
  let doing = 0
  let passed = 0
  let allRead = true
  const mistakes = []
  const kpDetails = []
  const seenMis = new Set()

  for (const code of kps || []) {
    const info = byKp[code]
    if (!info) {
      allRead = false
      continue
    }
    total += info.total || 0
    pending += info.pending || 0
    doing += info.doing || 0
    passed += info.passed || 0
    if (!info.is_read) allRead = false
    if (info.kp_detail) kpDetails.push(info.kp_detail)
    for (const m of info.mistakes || []) {
      if (!seenMis.has(m.id)) {
        seenMis.add(m.id)
        mistakes.push(m)
      }
    }
  }
  return { total, pending, doing, passed, allRead: kps?.length > 0 && allRead, mistakes, kpDetails }
}

function slotStatus(kps) {
  if (!heatmapActive.value) return 'blueprint'
  const agg = aggregateForKps(kps)
  if (agg.pending > 0) {
    return agg.doing > 0 && agg.doing === agg.pending ? 'doing' : 'weak'
  }
  if (agg.total > 0 && agg.pending === 0) return 'pass'
  if (agg.allRead) return 'pass'
  return 'blueprint'
}

function slotVerdict(item) {
  const agg = aggregateForKps(item.kps)
  if (!heatmapActive.value) return item.bpNote
  if (agg.pending > 0) {
    return `✗ 本考点累计 ${agg.total} 错（${agg.pending} 待通）`
  }
  if (agg.total > 0 && agg.pending === 0) {
    return `✓ 曾错 ${agg.total} 题 · 已全部通关！`
  }
  if (agg.allRead) return '✓ 精讲已复习 · 暂无错题'
  return `暂无错题 · ${item.bpNote}`
}

// 顶部便利贴：自动挑出孩子在真卷上错题最多的 Top 3 红圈题位
const topWeakSlots = computed(() => {
  if (!heatmapActive.value) return []
  const seen = new Set()
  const cands = []
  const plist = activePages.value
  for (let pi = 0; pi < plist.length; pi++) {
    for (const it of plist[pi].items) {
      const primaryKp = it.kps[0]
      if (seen.has(primaryKp)) continue
      const agg = aggregateForKps([primaryKp])
      if (agg.pending > 0) {
        seen.add(primaryKp)
        cands.push({ num: it.num, pIdx: pi, kp: primaryKp, name: it.name, pending: agg.pending, total: agg.total, item: it })
      }
    }
  }
  cands.sort((a, b) => b.pending - a.pending || b.total - a.total)
  return cands.slice(0, 3)
})

const inPageNums = computed(() => new Set(curPageObj.value.items.map((x) => x.num)))

async function loadMap() {
  loading.value = true
  try {
    mapData.value = await api.getExamMap(props.studentId, props.subject)
    await nextTick()
    scheduleLayout()
  } finally {
    loading.value = false
  }
}

function flipPage(delta) {
  const len = activePages.value.length
  const next = (pageIdx.value + delta + len) % len
  pageIdx.value = next
  hoverNum.value = null
}

// 平板 / 触屏左右滑动翻页手势（横向位移 >= 48px 且明显大于纵向滚动）
let swipeStartX = 0
let swipeStartY = 0
let swipeStartT = 0
function onPaperTouchStart(ev) {
  if (!ev.touches || ev.touches.length !== 1) return
  swipeStartX = ev.touches[0].clientX
  swipeStartY = ev.touches[0].clientY
  swipeStartT = Date.now()
}
function onPaperTouchEnd(ev) {
  if (!swipeStartT || !ev.changedTouches || !ev.changedTouches.length) return
  const dx = ev.changedTouches[0].clientX - swipeStartX
  const dy = ev.changedTouches[0].clientY - swipeStartY
  const dt = Date.now() - swipeStartT
  swipeStartT = 0
  if (dt < 750 && Math.abs(dx) >= 48 && Math.abs(dx) > Math.abs(dy) * 1.4) {
    flipPage(dx < 0 ? 1 : -1)
  }
}

function jumpToSlot(slot) {
  if (pageIdx.value !== slot.pIdx) {
    pageIdx.value = slot.pIdx
  }
  nextTick(() => {
    const found = curPageObj.value.items.find((x) => x.num === slot.n)
    if (found) {
      hoverNum.value = found.num
      openDrawer(found)
    } else {
      // 该题号若不在本页侧栏标注（如 #14/#17/#19/#22），同样用其主考点打开原地精讲+错题抽屉！
      openDrawer({
        num: slot.n,
        pts: 2,
        kps: slot.kps,
        name: slot.name,
        tip: '点击下方查看本考点完整精讲与孩子错题记录',
        bpNote: '上海新八上期末高频题位',
      })
    }
  })
}

function openDrawer(item) {
  drawerItem.value = item
}

function closeDrawer() {
  drawerItem.value = null
}

function inferSlotType(item) {
  if (!item) return ''
  const name = String(item.name || '')
  if (!isPhysics.value && !isChemistry.value && !isEnglish.value && !isChinese.value) {
    const n = Number(item.num || 0)
    if (n >= 1 && n <= 10) return '选择'
    if (n >= 11 && n <= 20) return '填空'
    if (n >= 21 && n <= 26) {
      if (name.includes('计算') || name.includes('解方程')) return '计算'
      return '解答'
    }
  }
  if (name.includes('选择')) return '选择'
  if (name.includes('填空')) return '填空'
  if (name.includes('计算')) return '计算'
  if (name.includes('作图') || name.includes('实验')) return '实验'
  if (name.includes('默写')) return '默写'
  if (name.includes('作文') || name.includes('写作')) return '作文'
  if (name.includes('阅读') || name.includes('文言') || name.includes('语篇')) return '阅读'
  return '解答'
}

function inferMistakeType(qno) {
  const s = String(qno || '')
  if (s.includes('选择') || s.includes('单选')) return '选择'
  if (s.includes('填空')) return '填空'
  if (s.includes('计算')) return '计算'
  if (s.includes('证明') || s.includes('解答') || s.includes('几何') || s.includes('综合') || s.includes('应用') || s.includes('压轴')) return '解答'
  if (s.includes('作图') || s.includes('实验')) return '实验'
  if (s.includes('默写')) return '默写'
  if (s.includes('作文') || s.includes('写作')) return '作文'
  if (s.includes('阅读') || s.includes('文言')) return '阅读'
  // 无括号标注时，数学按常见上海期末题号段兜底推断
  if (!isPhysics.value && !isChemistry.value && !isEnglish.value && !isChinese.value) {
    const m = s.match(/(\d+)/)
    if (m) {
      const n = parseInt(m[1], 10)
      if (n >= 1 && n <= 6) return '选择'
      if (n >= 7 && n <= 18) return '填空'
      if (n >= 19 && n <= 20) return '计算'
      if (n >= 21) return '解答'
    }
  }
  return ''
}

function typeDistance(slotType, misType) {
  if (!slotType || !misType) return 2
  if (slotType === misType) return 0
  // 同属主观大题（计算 ↔ 解答）或同属客观小题（选择 ↔ 填空）优先于跨大类
  if ((slotType === '计算' && misType === '解答') || (slotType === '解答' && misType === '计算')) return 1
  if ((slotType === '选择' && misType === '填空') || (slotType === '填空' && misType === '选择')) return 1
  return 2
}

const drawerSlotType = computed(() => inferSlotType(drawerItem.value))

const drawerAgg = computed(() => {
  if (!drawerItem.value) return null
  const agg = aggregateForKps(drawerItem.value.kps)
  const kps = drawerItem.value.kps || []
  const primaryKp = kps[0] || ''
  const sType = drawerSlotType.value

  // 严格按两级优先级排序：
  // 1) 第一优先级：知识点匹配度（精确命中主考点 kps[0] > 次考点 kps[1..]）
  // 2) 第二优先级：题型匹配度（同题型 > 相近题型 > 跨大类题型）
  // 3) 第三优先级：待通关优先于已通关，同级按录入日期倒序
  const ranked = agg.mistakes
    .map((m) => {
      const kpTier = m.kp === primaryKp ? 0 : 1
      const mType = inferMistakeType(m.qno)
      const tTier = typeDistance(sType, mType)
      return {
        ...m,
        _kpTier: kpTier,
        _mType: mType,
        _typeTier: tTier,
        _exactType: tTier === 0,
      }
    })
    .sort((a, b) => {
      if (a._kpTier !== b._kpTier) return a._kpTier - b._kpTier
      if (a._typeTier !== b._typeTier) return a._typeTier - b._typeTier
      const pa = a.status === 'pass' ? 1 : 0
      const pb = b.status === 'pass' ? 1 : 0
      if (pa !== pb) return pa - pb
      return String(b.created_at || '').localeCompare(String(a.created_at || ''))
    })

  return {
    ...agg,
    mistakes: ranked,
    exactTypeCount: ranked.filter((x) => x._kpTier === 0 && x._exactType).length,
  }
})

function splitLines(txt) {
  return String(txt || '')
    .split('\n')
    .map((s) => s.trim())
    .filter(Boolean)
}

// ---------- 自动对齐左右手写眉批 + 绘制有机弯曲手绘墨水箭头 ----------
let layoutTimer = null
function scheduleLayout() {
  if (layoutTimer) cancelAnimationFrame(layoutTimer)
  layoutTimer = requestAnimationFrame(() => {
    alignAndDraw()
    setTimeout(alignAndDraw, 120)
  })
}

function alignAndDraw() {
  const stage = stageRef.value
  if (!stage) return
  if (window.innerWidth <= 1024) {
    arrows.value = []
    for (const colEl of [leftColRef.value, rightColRef.value]) {
      if (!colEl) continue
      colEl.querySelectorAll('.note-item').forEach((el) => {
        el.style.marginTop = '0px'
      })
    }
    return
  }
  const sRect = stage.getBoundingClientRect()
  if (sRect.width < 100 || sRect.height < 100) return

  // 1. 先对齐左右眉批纵坐标，防止重叠
  for (const [side, colEl] of [
    ['left', leftColRef.value],
    ['right', rightColRef.value],
  ]) {
    if (!colEl) continue
    const notes = Array.from(colEl.querySelectorAll('.note-item'))
    let prevBottom = 0
    notes.forEach((el, idx) => {
      el.style.marginTop = '0px'
      const qNum = el.dataset.q
      const mark = stage.querySelector(`[data-mark-q="${qNum}"]`)
      if (!mark) return
      const mRect = mark.getBoundingClientRect()
      const targetCenter = mRect.top + mRect.height / 2 - sRect.top
      const h = el.offsetHeight
      let top = Math.max(0, targetCenter - h / 2)
      if (idx > 0 && top < prevBottom + 10) top = prevBottom + 10
      const gap = idx === 0 ? top : top - prevBottom
      el.style.marginTop = `${Math.max(0, Math.round(gap))}px`
      prevBottom = top + h
    })
  }

  // 2. 重算舞台尺寸并画手绘弯曲墨水箭头
  const sRect2 = stage.getBoundingClientRect()
  svgBox.value = { w: Math.round(sRect2.width), h: Math.round(sRect2.height) }

  const colorMap = {
    weak: '#c62828',
    doing: '#b86200',
    pass: '#1b6e42',
    blueprint: '#254a7c',
  }

  const nextArrows = []
  curPageObj.value.items.forEach((it, idx) => {
    const note = stage.querySelector(`[data-note-q="${it.num}"]`)
    const mark = stage.querySelector(`[data-mark-q="${it.num}"]`)
    if (!note || !mark) return
    const nRect = note.getBoundingClientRect()
    const mRect = mark.getBoundingClientRect()
    const st = slotStatus(it.kps)
    const col = colorMap[st] || '#23201c'

    const y1 = nRect.top + nRect.height * 0.42 - sRect2.top
    const y2 = mRect.top + mRect.height * 0.5 - sRect2.top
    const isLeft = it.side === 'left'
    const x1 = isLeft ? nRect.right - sRect2.left + 4 : nRect.left - sRect2.left - 4
    const x2 = isLeft ? mRect.left - sRect2.left - 6 : mRect.right - sRect2.left + 6

    const bend = idx % 2 === 0 ? -9 : 9
    const cx1 = x1 + (x2 - x1) * 0.36
    const cy1 = y1 + bend
    const cx2 = x1 + (x2 - x1) * 0.72
    const cy2 = y2 - bend * 0.55

    const ang = Math.atan2(y2 - cy2, x2 - cx2)
    const al = 8.5
    const a1x = x2 - al * Math.cos(ang - 0.48)
    const a1y = y2 - al * Math.sin(ang - 0.48)
    const a2x = x2 - al * Math.cos(ang + 0.48)
    const a2y = y2 - al * Math.sin(ang + 0.48)

    nextArrows.push({
      num: it.num,
      color: col,
      curve: `M ${x1.toFixed(1)} ${y1.toFixed(1)} C ${cx1.toFixed(1)} ${cy1.toFixed(1)}, ${cx2.toFixed(1)} ${cy2.toFixed(1)}, ${x2.toFixed(1)} ${y2.toFixed(1)}`,
      head: `M ${a1x.toFixed(1)} ${a1y.toFixed(1)} L ${x2.toFixed(1)} ${y2.toFixed(1)} L ${a2x.toFixed(1)} ${a2y.toFixed(1)}`,
    })
  })
  arrows.value = nextArrows
}

function onKeydown(ev) {
  if (drawerItem.value) {
    if (ev.key === 'Escape') closeDrawer()
    return
  }
  if (ev.key === 'ArrowLeft') flipPage(-1)
  else if (ev.key === 'ArrowRight') flipPage(1)
}

watch(() => [props.studentId, props.subject], () => {
  pageIdx.value = 0
  drawerItem.value = null
  hoverNum.value = null
  loadMap()
})
watch([pageIdx, showHeatmap], () => nextTick(scheduleLayout))

onMounted(() => {
  loadMap()
  window.addEventListener('resize', scheduleLayout)
  window.addEventListener('keydown', onKeydown)
})
onBeforeUnmount(() => {
  window.removeEventListener('resize', scheduleLayout)
  window.removeEventListener('keydown', onKeydown)
  if (layoutTimer) cancelAnimationFrame(layoutTimer)
})
</script>

<template>
  <div class="xray-desk rounded-2xl border border-[#dfd8c8] p-3.5 sm:p-5 relative overflow-hidden">
    <!-- 隐形 SVG 滤镜：为中间电子样卷叠加真实打印纸张微颗粒纤维感 -->
    <svg width="0" height="0" class="absolute pointer-events-none">
      <defs>
        <filter id="lbPaperGrain" x="0%" y="0%" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch" result="noise" />
          <feColorMatrix type="saturate" values="0" in="noise" result="grayNoise" />
          <feComponentTransfer in="grayNoise" result="softNoise">
            <feFuncA type="linear" slope="0.065" />
          </feComponentTransfer>
        </filter>
      </defs>
    </svg>

    <!-- 顶部手写抬头 + 右上角歪斜黄便利贴 -->
    <div class="flex flex-wrap items-start justify-between gap-3 mb-2.5">
      <div class="max-w-2xl space-y-1">
        <div class="flex flex-wrap items-center gap-2">
          <h3 class="xray-hand text-2xl sm:text-[26px] leading-tight text-[#23201c] m-0">
            上海八上{{ subject }}期末真卷 ·
            <span class="xray-marker-red">{{ heatmapActive ? '真实错题红绿热力图' : '固定命题规律手绘批注' }}</span>
          </h3>
        </div>
        <p class="xray-kai text-[13px] text-[#5c564c] leading-relaxed m-0">
          <template v-if="heatmapActive">
            已实时读取孩子{{ subject }}错题库：红圈代表该题位考点还有未通关错题，全部做对后自动变绿钩。<b>点击卷面任意一题</b>，右侧展开孩子错题与考点精读直达入口。
          </template>
          <template v-else>
            {{ isChinese
              ? '上海 2025 统编五四新教材八上语文期末卷稳定采用「古诗文（18首诗+9篇文言）+ 实用/文学双现代文 + 名著《红岩》与综合 + 600字全命题作文」10 大核心板块——点卷子左右翻页，上传语文错卷后自动点亮专属红绿热力！'
              : (isEnglish
                ? '上海 2025 新八上英语期末卷全面采用「语篇化语法 + 选词 + 情景对话 + 句型翻译 + 阅读问答 + 2050 写作」11 大固定板块——点卷子左右翻页，上传英语错卷后自动点亮专属红绿热力！'
                : (isChemistry
                  ? '上海 2025 新八上化学期末卷全面采用「四大真实生活/科技情境大题」13 大核心题位（粗盐/测氧曲线/CO₂/制气与供氧器）——点卷子左右翻页，上传化学错卷后自动点亮红绿热力！'
                  : (isPhysics
                    ? '上海 2025 新教改物理期末卷全面采用「学科基础 + 学科综合」11 大情境板块，作图与实验题位高度固定——点卷子左右翻页，上传物理错卷后自动点亮专属红绿热力！'
                    : '期末 26 道题的考点与题位几乎年年固定——点卷子左右直接翻页；上传孩子第一张试卷后，这里会自动点亮专属红圈与绿钩热力。'))) }}
          </template>
        </p>

        <!-- 有错题时仅提供 1 个安静开关，绝不堆叠迷惑人的模式按钮 -->
        <div v-if="hasAnyMistake" class="pt-1 flex flex-wrap items-center gap-3 text-xs">
          <label class="inline-flex items-center gap-1.5 cursor-pointer text-[#3a352c] select-none">
            <input type="checkbox" v-model="showHeatmap" class="accent-[#c62828] w-3.5 h-3.5" />
            <span class="xray-kai font-bold">叠加我的真实错题红绿热力（共 {{ mapData?.summary?.total_mistakes || 0 }} 错）</span>
          </label>
          <span class="text-[11px] text-[#7a7265]">· 卷子左右直接点 ‹ › 或手指滑动翻页</span>
        </div>
      </div>

      <!-- 右上角真实感歪斜黄便利贴 -->
      <div class="xray-sticky">
        <div class="xray-sticky-tape"></div>
        <template v-if="heatmapActive">
          <div class="flex items-baseline justify-between border-b border-dashed border-[#8a6d1f]/35 pb-1 mb-1.5">
            <span class="xray-hand text-[19px] text-[#23201c]">孩子全卷红绿复盘便签</span>
            <span class="xray-hand text-[22px] text-[#c62828]">{{ mapData?.summary?.pending_mistakes || 0 }} 待通</span>
          </div>
          <div class="xray-kai text-[12.5px] text-[#3d3319] leading-relaxed">
            已录 <b>{{ mapData?.summary?.total_mistakes || 0 }}</b> 道错题（涉及 <b>{{ mapData?.summary?.weak_kp_count || 0 }}</b> 个红圈考点，已通关 {{ mapData?.summary?.passed_mistakes || 0 }} 题）。
            <div v-if="topWeakSlots.length" class="mt-1">
              优先攻这 3 个高频红圈：
              <div class="flex flex-wrap gap-x-2.5 gap-y-0.5 mt-0.5">
                <button
                  v-for="tw in topWeakSlots"
                  :key="tw.kp"
                  @click="jumpToSlot({ n: tw.num, pIdx: tw.pIdx, kps: [tw.kp], name: tw.name })"
                  class="text-left text-[#c62828] font-bold underline decoration-wavy decoration-[#c62828]/60 hover:bg-red-100/60 px-0.5 rounded cursor-pointer"
                >
                  #{{ tw.num }} {{ tw.kp }}({{ tw.pending }}错)
                </button>
              </div>
            </div>
          </div>
        </template>
        <template v-else>
          <div class="flex items-baseline justify-between border-b border-dashed border-[#8a6d1f]/35 pb-1 mb-1.5">
            <span class="xray-hand text-[19px] text-[#1e4e8c]">纯命题规律批注态</span>
            <span class="xray-kai text-[11.5px] text-[#5c564c]">{{ isChinese ? '11套新卷提炼' : (isEnglish ? '20套新卷提炼' : (isChemistry ? '15套新教材提炼' : (isPhysics ? '30套新教改提炼' : '68套真题提炼'))) }}</span>
          </div>
          <div class="xray-kai text-[12.5px] text-[#3d3319] leading-relaxed">
            还没有上传错题哦！拍完第一张测试卷后，整张期末地图就会自动标出孩子的红圈薄弱题位。
            <div class="mt-1.5">
              <button
                @click="emit('open-upload')"
                class="px-2.5 py-1 rounded-lg bg-[#1b6e42] text-white text-xs font-bold cursor-pointer hover:opacity-95"
              >
                📷 去拍第一张测试卷 →
              </button>
            </div>
          </div>
        </template>
      </div>
    </div>

    <!-- 核心三栏：左眉批 ← 手绘弯箭头 → 中间立体真卷（自带左右翻页键）← 手绘弯箭头 → 右眉批 -->
    <div ref="stageRef" class="xray-stage relative">
      <!-- 手绘弯曲墨水箭头层 -->
      <svg
        v-if="arrows.length"
        class="xray-sketch-svg"
        :viewBox="`0 0 ${svgBox.w} ${svgBox.h}`"
      >
        <g
          v-for="a in arrows"
          :key="'ar-' + a.num"
          class="transition-opacity duration-150"
          :class="hoverNum !== null ? (hoverNum === a.num ? 'opacity-100' : 'opacity-15') : 'opacity-90'"
        >
          <path
            :d="a.curve"
            fill="none"
            :stroke="a.color"
            :stroke-width="hoverNum === a.num ? 2.5 : 1.75"
            stroke-linecap="round"
          />
          <path
            :d="a.head"
            fill="none"
            :stroke="a.color"
            :stroke-width="hoverNum === a.num ? 2.5 : 1.75"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </g>
      </svg>

      <!-- 左眉批列 -->
      <div ref="leftColRef" class="xray-margin left">
        <div
          v-for="it in curPageObj.items.filter((x) => x.side === 'left')"
          :key="'l-' + it.num"
          :data-q="it.num"
          :data-note-q="it.num"
          class="note-item"
          :class="[`st-${slotStatus(it.kps)}`, hoverNum === it.num ? 'is-active' : '']"
          @mouseenter="hoverNum = it.num"
          @mouseleave="hoverNum = null"
          @click="openDrawer(it)"
        >
          <span class="note-q">第 {{ it.num }} 题 · {{ it.kps[0] }}（{{ it.pts }}分）</span>
          <div class="note-title xray-hand math-rich" v-html="renderMathHtml(it.name)"></div>
          <svg class="note-wave" viewBox="0 0 180 8" preserveAspectRatio="none">
            <path
              d="M 2 5 Q 25 1, 48 5 T 96 4 T 142 5 T 178 4"
              fill="none"
              :stroke="slotStatus(it.kps) === 'weak' ? '#c62828' : slotStatus(it.kps) === 'pass' ? '#1b6e42' : slotStatus(it.kps) === 'doing' ? '#b86200' : '#254a7c'"
              stroke-width="1.5"
              stroke-linecap="round"
              opacity="0.55"
            />
          </svg>
          <div class="note-text xray-kai math-rich" v-html="renderMathHtml(it.tip)"></div>
          <div class="note-verdict xray-kai">{{ slotVerdict(it) }}</div>
        </div>
      </div>

      <!-- 中间立体打印纸真卷 + 左右直接翻页按钮 -->
      <div class="xray-paper-col">
        <div class="relative w-full flex items-center justify-center">
          <!-- 左侧翻页按钮（紧贴真卷左边） -->
          <button
            type="button"
            @click="flipPage(-1)"
            class="xray-flip-btn left"
            title="翻到上一页（也支持键盘 ←）"
          >
            ‹
          </button>

          <!-- 立体多层叠纸容器（支持平板/手机左右滑动翻页） -->
          <div
            class="xray-paper-stack"
            @touchstart.passive="onPaperTouchStart"
            @touchend.passive="onPaperTouchEnd"
          >
            <!-- 真实感半透明胶带 + 左上角订书钉 -->
            <div class="xray-tape-l"></div>
            <div class="xray-tape-r"></div>
            <div class="xray-staple" title="上海八上期末样卷装订"></div>

            <div
              class="xray-paper-sheet"
              :class="{ 'is-math-sheet': !isPhysics && !isChemistry && !isEnglish && !isChinese }"
            >
              <img
                ref="imgRef"
                :src="curPageObj.img"
                :alt="curPageObj.short"
                @load="scheduleLayout"
                draggable="false"
              />
              <!-- 真实打印纸张纤维粗糙纹理层 + 轻微中缝折痕光影 -->
              <svg class="xray-paper-grain" preserveAspectRatio="none">
                <rect width="100%" height="100%" filter="url(#lbPaperGrain)" />
              </svg>
              <div class="xray-paper-crease"></div>

              <!-- 叠加在真实卷面上的手绘红圈 & 荧光笔涂抹层 -->
              <div
                v-for="it in curPageObj.items"
                :key="'m-' + it.num"
                :data-mark-q="it.num"
                class="q-mark"
                :class="[`st-${slotStatus(it.kps)}`, hoverNum === it.num ? 'is-active' : '']"
                :style="{ top: it.top + '%', height: it.h + '%' }"
                @mouseenter="hoverNum = it.num"
                @mouseleave="hoverNum = null"
                @click="openDrawer(it)"
              >
                <svg
                  v-if="slotStatus(it.kps) === 'weak'"
                  class="hand-circle-svg"
                  viewBox="0 0 200 60"
                  preserveAspectRatio="none"
                >
                  <path
                    d="M 4 8 C 52 2, 148 3, 196 7 C 199 22, 198 43, 195 54 C 142 58, 56 57, 5 53 C 2 38, 2 20, 6 6"
                    fill="none"
                    stroke="#c62828"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-dasharray="6,3"
                    vector-effect="non-scaling-stroke"
                    opacity="0.74"
                  />
                </svg>
                <span v-if="slotStatus(it.kps) === 'weak'" class="pen-stamp weak">✗</span>
                <span v-else-if="slotStatus(it.kps) === 'doing'" class="pen-stamp doing">△</span>
                <span v-else-if="slotStatus(it.kps) === 'pass'" class="pen-stamp pass">✓</span>
              </div>
            </div>
          </div>

          <!-- 右侧翻页按钮（紧贴真卷右边） -->
          <button
            type="button"
            @click="flipPage(1)"
            class="xray-flip-btn right"
            title="翻到下一页（也支持键盘 →）"
          >
            ›
          </button>
        </div>

        <!-- 卷底轻量页码条 -->
        <div class="mt-3 flex items-center gap-3 text-xs text-[#5c564c] xray-kai">
          <button @click="flipPage(-1)" class="hover:text-[#23201c] cursor-pointer">← 上一页</button>
          <span class="font-bold text-[#23201c]">{{ curPageObj.short }}</span>
          <button @click="flipPage(1)" class="hover:text-[#23201c] cursor-pointer">下一页 →</button>
        </div>
      </div>

      <!-- 右眉批列 -->
      <div ref="rightColRef" class="xray-margin right">
        <div
          v-for="it in curPageObj.items.filter((x) => x.side === 'right')"
          :key="'r-' + it.num"
          :data-q="it.num"
          :data-note-q="it.num"
          class="note-item"
          :class="[`st-${slotStatus(it.kps)}`, hoverNum === it.num ? 'is-active' : '']"
          @mouseenter="hoverNum = it.num"
          @mouseleave="hoverNum = null"
          @click="openDrawer(it)"
        >
          <span class="note-q">第 {{ it.num }} 题 · {{ it.kps[0] }}（{{ it.pts }}分）</span>
          <div class="note-title xray-hand math-rich" v-html="renderMathHtml(it.name)"></div>
          <svg class="note-wave" viewBox="0 0 180 8" preserveAspectRatio="none">
            <path
              d="M 2 5 Q 25 1, 48 5 T 96 4 T 142 5 T 178 4"
              fill="none"
              :stroke="slotStatus(it.kps) === 'weak' ? '#c62828' : slotStatus(it.kps) === 'pass' ? '#1b6e42' : slotStatus(it.kps) === 'doing' ? '#b86200' : '#254a7c'"
              stroke-width="1.5"
              stroke-linecap="round"
              opacity="0.55"
            />
          </svg>
          <div class="note-text xray-kai math-rich" v-html="renderMathHtml(it.tip)"></div>
          <div class="note-verdict xray-kai">{{ slotVerdict(it) }}</div>
        </div>
      </div>
    </div>

    <!-- 底部手写全卷过关登记条（一眼纵览全卷，点任意题号翻页并打开抽屉） -->
    <div class="xray-ledger mt-4">
      <span class="xray-hand text-[18px] text-[#23201c] shrink-0">全卷 {{ activeSlots.length }} 题手账（点题号直跳）：</span>
      <div class="flex flex-wrap gap-1">
        <button
          v-for="sl in activeSlots"
          :key="'sl-' + sl.n"
          type="button"
          @click="jumpToSlot(sl)"
          class="xray-lcell"
          :class="[`st-${slotStatus(sl.kps)}`, inPageNums.has(sl.n) ? 'in-page' : '']"
          :title="`第 ${sl.n} 题 · ${sl.kps.join('/')} ${sl.name}`"
        >
          <span>{{ sl.n }}</span>
          <span class="text-[8.5px] leading-none mt-0.5">
            {{ slotStatus(sl.kps) === 'weak' ? '✗' : slotStatus(sl.kps) === 'doing' ? '△' : slotStatus(sl.kps) === 'pass' ? '✓' : '·' }}
          </span>
        </button>
      </div>
    </div>

    <!-- 右侧手账笔记抽屉：轻盈展示「孩子在本考点的真实错题 + 精简考点导览与直达精讲按钮」 -->
    <Teleport to="body">
      <div
        v-if="drawerItem && drawerAgg"
        class="no-print fixed inset-0 z-[75] bg-black/42 flex justify-end"
        @click.self="closeDrawer"
      >
        <div class="xray-drawer w-[min(460px,94vw)] h-screen overflow-y-auto p-5 flex flex-col gap-3.5">
          <!-- 抽屉头 -->
          <div class="flex items-start justify-between gap-3 border-b border-dashed border-[#8c7f68]/50 pb-3">
            <div>
              <div class="text-xs font-bold text-[#1b6e42] xray-kai">
                期末真卷第 {{ drawerItem.num }} 题<span v-if="drawerSlotType">（{{ drawerSlotType }}题）</span> · 关联考点 {{ drawerItem.kps.join(' / ') }}
              </div>
              <h3 class="xray-hand text-[25px] leading-tight text-[#23201c] m-0 mt-0.5 math-rich" v-html="renderMathHtml(drawerItem.name)"></h3>
            </div>
            <button
              @click="closeDrawer"
              class="w-8 h-8 rounded-lg border border-[#23201c] bg-white hover:bg-[#f6f2e9] text-lg cursor-pointer shrink-0"
            >
              ×
            </button>
          </div>

          <!-- 区块 1：孩子在该考点的真实错题（直连错题本！） -->
          <div class="xray-dcard space-y-2.5">
            <div class="flex items-center justify-between gap-2">
              <b class="text-xs sm:text-sm text-[#c62828] xray-kai">
                📌 孩子在本考点的真实错题（共 {{ drawerAgg.total }} 道 · {{ drawerAgg.pending }} 待通关）
              </b>
              <button
                v-if="drawerAgg.total > 0"
                @click="const k = drawerItem.kps[0]; closeDrawer(); emit('jump-mistake', k)"
                class="text-[11px] px-2 py-0.5 rounded-md bg-red-50 border border-red-200 text-red-700 font-bold hover:bg-red-100 cursor-pointer shrink-0"
              >
                去错题本全部重做 →
              </button>
            </div>

            <div v-if="!drawerAgg.mistakes.length" class="text-xs text-[#5c564c] py-1">
              {{ hasAnyMistake ? '太棒了！目前上传的试卷里，孩子在这个考点还没有错题。' : '还没有上传错题，传卷后这里会自动汇集该考点的历次错题。' }}
            </div>
            <div v-else class="space-y-2 max-h-72 overflow-y-auto pr-1">
              <div v-if="drawerSlotType && drawerAgg.mistakes.length > 1" class="text-[11px] text-[#5c564c] px-0.5">
                已按「① 知识点优先匹配 → ② {{ drawerSlotType }}题型优先」排序<span v-if="drawerAgg.exactTypeCount > 0" class="text-[#1b6e42] font-semibold">（命中 {{ drawerAgg.exactTypeCount }} 道同题型）</span>
              </div>
              <div
                v-for="m in drawerAgg.mistakes"
                :key="m.id"
                class="p-2.5 rounded-xl bg-white border space-y-1.5 text-xs"
                :class="m._kpTier === 0 && m._exactType ? 'border-[#8fd1b5] bg-[#f8fdf9]' : 'border-[#e5dfd2]'"
              >
                <div class="flex flex-wrap items-center gap-1.5">
                  <span class="px-1.5 py-0.5 rounded bg-[#1f6f54] text-white font-mono text-[10px] font-bold">{{ m.id }}</span>
                  <b class="text-[#17261f]">{{ m.qno }}</b>
                  <span
                    v-if="m._kpTier === 0 && m._exactType"
                    class="text-[10px] px-1.5 py-0.5 rounded-md bg-emerald-100 text-emerald-800 font-bold"
                  >
                    🎯 同考点·同题型
                  </span>
                  <span
                    v-else-if="m._mType"
                    class="text-[10px] px-1.5 py-0.5 rounded-md bg-[#f4f6f4] text-[#5c6660] font-semibold"
                  >
                    同考点·{{ m._mType }}题
                  </span>
                  <span class="text-[11px] text-[#7a7265]">{{ m.created_at }}</span>
                  <span
                    class="ml-auto text-[10px] px-1.5 py-0.5 rounded-full font-bold"
                    :class="m.status === 'pass' ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'"
                  >
                    {{ m.status === 'pass' ? (m.manual_pass ? '✓ 已手动过关' : '✓ 已通关') : `待通关 ${m.ok_count}/${m.total_checks || 0}` }}
                  </span>
                </div>
                <div v-if="m.wrong_txt" class="text-[#5c564c] leading-relaxed math-rich" v-html="renderMathHtml(m.wrong_txt)"></div>
                <div class="flex items-center justify-between gap-2 pt-0.5">
                  <button
                    v-if="m.img_url"
                    @click="emit('zoom-img', m.img_url)"
                    class="text-[11px] px-2 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54] font-semibold hover:bg-[#dceee6] cursor-pointer"
                  >
                    🔍 看原卷错题图
                  </button>
                  <button
                    @click="closeDrawer(); emit('jump-mistake', m.kp, m.id)"
                    class="ml-auto text-[11px] font-bold text-[#c62828] hover:underline cursor-pointer"
                  >
                    打开本题详情重做 →
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- 区块 2：精简考点导览卡（只给核心一句话 + 最多 2 条易错坑，完整精讲一键直达「知识点精讲」） -->
          <div v-for="kd in drawerAgg.kpDetails" :key="'kd-' + kd.kp" class="xray-dcard space-y-2.5 bg-white/95">
            <div class="flex flex-wrap items-center gap-2">
              <span class="font-mono text-xs px-2 py-0.5 rounded bg-[#eef6f2] text-[#1f6f54] font-bold">{{ kd.kp }}</span>
              <b class="text-sm text-[#17261f]">{{ kd.name }}</b>
              <span class="ml-auto text-[11px] px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
                {{ kd.level }} · 覆 {{ kd.covers }}/{{ totalExamPapers }} 套
              </span>
            </div>

            <div v-if="kd.one_liner" class="p-2.5 rounded-lg bg-[#eef6f2] border border-[#cde3d7] text-xs leading-relaxed math-rich">
              <b class="text-[#1f6f54]">💡 一句话速记：</b>
              <span v-html="renderMathHtml(kd.one_liner)"></span>
            </div>

            <div v-if="kd.locked" class="p-3 rounded-xl bg-amber-50/70 border border-amber-200 flex items-center justify-between gap-2 text-xs">
              <span class="font-semibold text-amber-900">🔒 完整精讲需激活解锁</span>
              <button @click="closeDrawer(); emit('open-license')" class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-bold cursor-pointer shrink-0">
                去激活 →
              </button>
            </div>
            <template v-else>
              <div v-if="kd.pitfalls" class="p-2.5 rounded-lg bg-red-50/65 border border-red-200/70 space-y-1 text-xs">
                <div class="font-bold text-red-800">⚠️ 必避易错坑</div>
                <div class="space-y-0.5 text-[#451a1a] math-rich">
                  <div v-for="(line, li) in splitLines(kd.pitfalls).slice(0, 2)" :key="li" v-html="renderMathHtml(line)"></div>
                </div>
              </div>

              <button
                @click="closeDrawer(); emit('jump-kp', kd.kp)"
                class="w-full py-2.5 px-3 rounded-xl border-2 border-[#1f6f54] bg-[#eef6f2] hover:bg-[#1f6f54] text-[#1f6f54] hover:text-white text-xs font-bold transition cursor-pointer flex items-center justify-center gap-1.5"
              >
                <span>📖</span>
                <span>去「知识点精讲」完整精读 {{ kd.kp }} {{ kd.name }} →</span>
              </button>
            </template>
          </div>

          <!-- 抽屉底部直达动作 -->
          <div class="mt-auto pt-3 border-t border-dashed border-[#8c7f68]/45 space-y-2">
            <div class="grid grid-cols-2 gap-2.5">
              <button
                v-if="drawerAgg.total > 0"
                @click="const k = drawerItem.kps[0]; closeDrawer(); emit('jump-mistake', k)"
                class="py-2.5 px-3 rounded-xl border-2 border-[#c62828] bg-red-50 text-[#c62828] text-xs font-bold cursor-pointer hover:bg-red-100"
              >
                🎯 去错题本攻克 ({{ drawerAgg.pending }}待通)
              </button>
              <button
                v-else
                @click="closeDrawer(); emit('open-upload')"
                class="py-2.5 px-3 rounded-xl border border-[#23201c] bg-white text-[#23201c] text-xs font-bold cursor-pointer hover:bg-[#f6f2e9]"
              >
                📷 拍照录入新试卷
              </button>
              <button
                @click="const k = drawerItem.kps[0]; closeDrawer(); emit('jump-kp', k)"
                class="py-2.5 px-3 rounded-xl bg-[#1f6f54] text-white text-xs font-bold cursor-pointer hover:opacity-95"
              >
                📖 打开完整知识点精讲 →
              </button>
            </div>
            <button
              @click="const k = drawerItem.kps[0]; closeDrawer(); emit('jump-practice', k)"
              class="w-full py-1.5 text-[11.5px] font-semibold text-[#5c564c] hover:text-[#1f6f54] hover:underline cursor-pointer text-center"
            >
              📝 顺手去历年真题库刷 {{ drawerItem.kps[0] }} 同类题 →
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.xray-desk {
  background-color: #f6f2e9;
  background-image: radial-gradient(rgba(92, 86, 76, 0.16) 1px, transparent 1px);
  background-size: 20px 20px;
}
.xray-hand {
  font-family: "STKaiti", "KaiTi", "Kaiti SC", "STXingkai", "FangSong", serif;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.xray-kai {
  font-family: "STKaiti", "KaiTi", "Kaiti SC", "FangSong", "PingFang SC", serif;
}
.xray-marker-red {
  background: linear-gradient(180deg, transparent 54%, rgba(239, 68, 68, 0.22) 54%, rgba(239, 68, 68, 0.22) 90%, transparent 90%);
  padding: 0 4px;
  color: #c62828;
}

/* 歪斜黄便利贴 */
.xray-sticky {
  position: relative;
  background: linear-gradient(165deg, #fffde0 0%, #fff7b2 100%);
  border: 1px solid #e6d575;
  padding: 11px 14px 10px;
  width: 340px;
  max-width: 100%;
  transform: rotate(0.9deg);
  box-shadow: 3px 6px 15px rgba(60, 48, 20, 0.14);
  border-radius: 2px 2px 14px 2px;
}
.xray-sticky-tape {
  position: absolute;
  top: -9px;
  left: 50%;
  transform: translateX(-50%) rotate(-2.5deg);
  width: 70px;
  height: 18px;
  background: rgba(235, 224, 195, 0.72);
  border: 1px solid rgba(180, 165, 130, 0.35);
}

/* 三栏手绘舞台：左右眉批外推靠边，把 560px–680px 绝对视野留给中间真卷 */
.xray-stage {
  display: grid;
  grid-template-columns: minmax(195px, 235px) minmax(560px, 680px) minmax(195px, 235px);
  justify-content: space-between;
  gap: 24px;
  align-items: start;
  padding: 6px 0 4px;
}
@media (max-width: 1360px) {
  .xray-stage {
    grid-template-columns: minmax(175px, 205px) minmax(500px, 600px) minmax(175px, 205px);
    gap: 18px;
  }
}
@media (max-width: 1024px) {
  .xray-stage {
    grid-template-columns: 1fr;
    gap: 14px;
  }
  /* 平板 / 手机窄屏下把真卷置顶，左右眉批排在真卷下方双列展示，第一眼直出真卷 */
  .xray-paper-col {
    order: -1;
  }
  .xray-margin {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 10px;
  }
  .xray-margin.left .note-item,
  .xray-margin.right .note-item {
    text-align: left;
    background: rgba(255, 253, 247, 0.85);
    border: 1px dashed rgba(92, 86, 76, 0.25);
    padding: 8px 10px;
  }
}

.xray-sketch-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 9;
  overflow: visible;
}

.xray-paper-col {
  position: relative;
  z-index: 5;
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
}

/* 卷子左右直接翻页圆形手绘键（紧贴卷纸边缘，不压缩卷纸宽度） */
.xray-flip-btn {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 16;
  width: 36px;
  height: 36px;
  border-radius: 999px;
  border: 1.8px solid #23201c;
  background: rgba(255, 253, 247, 0.94);
  color: #23201c;
  font-size: 22px;
  line-height: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 2px 3px 0 rgba(35, 32, 28, 0.18);
  transition: transform 0.15s, background 0.15s;
  flex-shrink: 0;
}
.xray-flip-btn.left {
  left: -18px;
}
.xray-flip-btn.right {
  right: -18px;
}
@media (max-width: 1024px), (pointer: coarse) {
  .xray-flip-btn {
    width: 44px;
    height: 44px;
    font-size: 26px;
    background: rgba(255, 253, 247, 0.96);
  }
  .xray-flip-btn.left {
    left: 6px;
  }
  .xray-flip-btn.right {
    right: 6px;
  }
  .xray-lcell {
    width: 31px;
    height: 31px;
    font-size: 12px;
  }
}
.xray-flip-btn:hover {
  background: #1f6f54;
  color: #ffffff;
  border-color: #1f6f54;
  transform: translateY(-50%) scale(1.08);
}

/* 立体多层叠纸效果（保留温润手绘原风格，适度强化纸堆厚度与投影） */
.xray-paper-stack {
  position: relative;
  display: block;
  width: 100%;
  padding: 2px;
}
.xray-paper-stack::before,
.xray-paper-stack::after {
  content: '';
  position: absolute;
  inset: 2px;
  background: #f9f6ee;
  border: 1px solid #cfc5b0;
  pointer-events: none;
}
.xray-paper-stack::before {
  transform: rotate(1.35deg) translate(6px, 6px);
  box-shadow: 6px 14px 28px rgba(45, 38, 26, 0.22);
  z-index: 1;
}
.xray-paper-stack::after {
  transform: rotate(-0.95deg) translate(-4px, 4px);
  box-shadow: 3px 8px 18px rgba(45, 38, 26, 0.16);
  z-index: 2;
}

.xray-tape-l,
.xray-tape-r {
  position: absolute;
  top: -10px;
  z-index: 12;
  width: 64px;
  height: 19px;
  background: rgba(255, 250, 232, 0.72);
  border: 1px solid rgba(185, 174, 145, 0.42);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  pointer-events: none;
}
.xray-tape-l {
  left: 34px;
  transform: rotate(-12deg);
}
.xray-tape-r {
  right: 26px;
  transform: rotate(10deg);
}
.xray-staple {
  position: absolute;
  top: 14px;
  left: 14px;
  z-index: 13;
  width: 18px;
  height: 3.5px;
  border-radius: 2px;
  background: linear-gradient(90deg, #9ca3af 0%, #e5e7eb 50%, #6b7280 100%);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.35);
  transform: rotate(-38deg);
  pointer-events: none;
}

.xray-paper-sheet {
  position: relative;
  z-index: 4;
  background: #fbfaf5;
  border: 1px solid #c9bfa9;
  transform: rotate(-0.28deg);
  box-shadow:
    inset 0 0 30px rgba(178, 165, 138, 0.15),
    0 22px 44px -14px rgba(45, 38, 26, 0.38);
  overflow: hidden;
}
.xray-paper-sheet.is-math-sheet {
  /* 数学 PDF 样卷原图为纯白底，叠加柔和护眼微暖印刷纸色并正片叠底，去刺眼蓝光且保持黑字锐利 */
  background: linear-gradient(180deg, #f8f6ee 0%, #f5f2e6 100%);
}
.xray-paper-sheet img {
  width: 100%;
  height: auto;
  display: block;
  user-select: none;
  filter: contrast(1.04) sepia(0.04);
}
.xray-paper-sheet.is-math-sheet img {
  mix-blend-mode: multiply;
  filter: contrast(1.03);
}
@media (max-width: 1024px) {
  .xray-paper-sheet {
    transform: none;
  }
  .xray-paper-sheet img {
    height: auto;
    width: 100%;
  }
}

/* 纸张粗糙纤维颗粒层 + 中缝轻折痕 */
.xray-paper-grain {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 5;
  mix-blend-mode: multiply;
}
.xray-paper-crease {
  position: absolute;
  left: 0;
  right: 0;
  top: 50%;
  height: 10px;
  transform: translateY(-50%);
  background: linear-gradient(
    to bottom,
    rgba(0, 0, 0, 0) 0%,
    rgba(90, 78, 56, 0.045) 44%,
    rgba(255, 255, 255, 0.25) 52%,
    rgba(0, 0, 0, 0) 100%
  );
  pointer-events: none;
  z-index: 5;
}

/* 卷面手绘涂抹与红圈 */
.q-mark {
  position: absolute;
  left: 2%;
  width: 96%;
  cursor: pointer;
  z-index: 6;
  border-radius: 10px 6px 8px 6px;
  transition: background 0.15s;
}
.q-mark.st-weak {
  background: linear-gradient(92deg, rgba(239, 68, 68, 0.13) 0%, rgba(239, 68, 68, 0.07) 68%, rgba(239, 68, 68, 0.13) 100%);
}
.q-mark.st-doing {
  background: linear-gradient(92deg, rgba(250, 204, 21, 0.2) 0%, rgba(250, 204, 21, 0.11) 70%, rgba(250, 204, 21, 0.2) 100%);
}
.q-mark.st-pass {
  background: linear-gradient(92deg, rgba(34, 197, 94, 0.11) 0%, rgba(34, 197, 94, 0.06) 75%, rgba(34, 197, 94, 0.11) 100%);
}
.q-mark.st-blueprint {
  background: transparent;
}
.q-mark:hover,
.q-mark.is-active {
  background: rgba(250, 204, 21, 0.22);
}
.q-mark.st-weak:hover,
.q-mark.st-weak.is-active {
  background: rgba(239, 68, 68, 0.21);
}
.q-mark.st-pass:hover,
.q-mark.st-pass.is-active {
  background: rgba(34, 197, 94, 0.17);
}

.hand-circle-svg {
  position: absolute;
  inset: -2px -4px;
  width: calc(100% + 8px);
  height: calc(100% + 4px);
  pointer-events: none;
  overflow: visible;
}
.pen-stamp {
  position: absolute;
  right: 5px;
  top: 2px;
  font-family: "STKaiti", "KaiTi", serif;
  font-size: 20px;
  font-weight: 800;
  line-height: 1;
  pointer-events: none;
  transform: rotate(-8deg);
}
.pen-stamp.weak {
  color: #c62828;
}
.pen-stamp.doing {
  color: #b86200;
  font-size: 16px;
}
.pen-stamp.pass {
  color: #1b6e42;
}

/* 左右纯手写眉批 */
.xray-margin {
  position: relative;
  z-index: 7;
  display: flex;
  flex-direction: column;
}
.xray-margin.left .note-item {
  text-align: right;
}
.xray-margin.right .note-item {
  text-align: left;
}
.note-item {
  cursor: pointer;
  padding: 5px 7px;
  border-radius: 8px;
  transition: background 0.15s, transform 0.15s;
}
.note-item:hover,
.note-item.is-active {
  background: rgba(255, 253, 245, 0.9);
  transform: scale(1.015);
}
.note-q {
  display: inline-block;
  font-family: "STKaiti", "KaiTi", serif;
  font-size: 12px;
  font-weight: 700;
  padding: 0 6px;
  border-radius: 255px 15px 225px 15px / 15px 225px 15px 255px;
  border: 1.4px solid currentColor;
  line-height: 1.3;
  margin-bottom: 2px;
}
.st-weak .note-q {
  color: #c62828;
  background: rgba(254, 226, 226, 0.6);
}
.st-doing .note-q {
  color: #b86200;
  background: rgba(254, 243, 199, 0.7);
}
.st-pass .note-q {
  color: #1b6e42;
  background: rgba(220, 252, 231, 0.6);
}
.st-blueprint .note-q {
  color: #254a7c;
  background: rgba(239, 246, 255, 0.7);
}

.note-title {
  font-size: 17px;
  line-height: 1.2;
  color: #23201c;
  margin: 2px 0 2px;
}
.st-weak .note-title {
  color: #9f1b1b;
}
.st-pass .note-title {
  color: #165935;
}
.note-wave {
  display: block;
  width: 100%;
  height: 6px;
  margin-bottom: 3px;
}
.note-text {
  font-size: 12.5px;
  color: #3a352c;
  line-height: 1.95;
}
.note-verdict {
  margin-top: 2px;
  font-size: 12px;
  font-weight: 700;
}
.st-weak .note-verdict {
  color: #c62828;
}
.st-doing .note-verdict {
  color: #b86200;
}
.st-pass .note-verdict {
  color: #1b6e42;
}
.st-blueprint .note-verdict {
  color: #254a7c;
}

/* 底部 26 题手账登记条 */
.xray-ledger {
  padding: 9px 14px;
  background: #fffdf7;
  border: 1.4px solid rgba(35, 32, 28, 0.32);
  border-radius: 255px 12px 225px 12px / 12px 225px 12px 255px;
  box-shadow: 2px 3px 0 rgba(35, 32, 28, 0.08);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.xray-lcell {
  width: 25px;
  height: 25px;
  border: 1.2px solid rgba(92, 86, 76, 0.38);
  border-radius: 6px 9px 6px 8px;
  background: #fff;
  font-family: "STKaiti", "KaiTi", serif;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  line-height: 1;
  transition: transform 0.12s;
}
.xray-lcell:hover {
  transform: scale(1.12);
}
.xray-lcell.st-weak {
  background: #fee2e2;
  border-color: #c62828;
  color: #c62828;
}
.xray-lcell.st-doing {
  background: #fef3c7;
  border-color: #b86200;
  color: #b86200;
}
.xray-lcell.st-pass {
  background: #dcfce7;
  border-color: #1b6e42;
  color: #1b6e42;
}
.xray-lcell.st-blueprint {
  background: #f3f7f4;
  border-color: #7c9888;
  color: #254a7c;
}
.xray-lcell.in-page {
  box-shadow: 0 0 0 2px #23201c;
}

/* 右侧横线手账笔记抽屉 */
.xray-drawer {
  background: #fdfbf4;
  background-image: repeating-linear-gradient(
    to bottom,
    transparent 0px,
    transparent 29px,
    rgba(140, 128, 105, 0.13) 30px
  );
  border-left: 2px solid #23201c;
}
.xray-dcard {
  background: rgba(255, 255, 255, 0.88);
  border: 1.4px dashed rgba(92, 86, 76, 0.4);
  border-radius: 12px;
  padding: 12px 14px;
}
</style>
