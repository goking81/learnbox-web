<script setup>
/**
 * 学径 LearnBox · 上海新八上化学 12 个原生可交互 SVG 实验室
 *
 * 完整覆盖 2024 上海沪教新教材专题 1~3 核心实验直觉与高频扣分点：
 *   1. meniscus_reader       量筒仰/平/俯视视线误差仪（支持“读示数”与“量定值”反转切换）
 *   2. crude_salt_flow       粗盐提纯四步流程（称量去皮/溶解/过滤一贴二低三靠/蒸发停火）
 *   3. candle_flame_lab      蜡烛三层焰温、产物检验与熄灭白烟复燃
 *   4. o2_content_sensor     红磷测氧 × 实时压强传感器曲线（含6种正常/误差工况一键切换）
 *   5. o2_combustion_lab     木炭/铁丝/硫/镁在空气 vs 纯氧中燃烧现象对比台
 *   6. co2_step_candles      CO₂ 倾倒熄灭高低蜡烛 + 杠杆天平
 *   7. co2_litmus_flowers    四朵紫色石蕊纸花控制变量 + 加热复紫
 *   8. catalyst_verify_lab   H₂O₂ 分解与 MnO₂ 催化剂「一变两不变」四步验证
 *   9. gas_generator_builder 发生装置选配 + 多孔隔板开关启停气压演示
 *  10. gas_collector_bottle  万能多功能瓶 6 大玩法（长进 vs 短进动态气流）
 *  11. oxygen_generator_dual 便携供氧器双仓透视（调水温看气泡流速 + 导管接反警报）
 *  12. aqi_trash_sorter      微型 AQI 检测站 6 项污染物排查 + 上海垃圾四分类演练
 */
import { ref, computed, watch } from 'vue'

const props = defineProps({
  demoKey: { type: String, required: true },
})

// 1. meniscus_reader
const eyeShift = ref(0) // -35(俯视) .. 0(平视) .. +35(仰视)
const meniscusMode = ref('read') // 'read' 读已有20mL | 'measure' 量取指定20mL
const eyeY = computed(() => 112 + eyeShift.value * 1.45)
const meniscusLabel = computed(() => {
  if (Math.abs(eyeShift.value) <= 4) return '平视凹液面最低处'
  return eyeShift.value < 0 ? '俯视（眼睛高于刻度）' : '仰视（眼睛低于刻度）'
})
const meniscusReadVal = computed(() => (20 - eyeShift.value * 0.06).toFixed(1))
const meniscusActualVal = computed(() => (20 + eyeShift.value * 0.06).toFixed(1))
const meniscusSummary = computed(() => {
  if (Math.abs(eyeShift.value) <= 4) {
    return '视线与凹液面最低处保持水平：读数 = 实际体积 = 20.0 mL（完全准确）！'
  }
  if (meniscusMode.value === 'read') {
    return eyeShift.value < 0
      ? `【读已有液体】俯视导致视线偏高，读出约 ${meniscusReadVal.value} mL > 实际 20.0 mL（俯大！）`
      : `【读已有液体】仰视导致视线偏低，读出约 ${meniscusReadVal.value} mL < 实际 20.0 mL（仰小！）`
  }
  return eyeShift.value < 0
    ? `【反转陷阱·量取 20 mL 水】俯视提前看到 20 刻度线就停倒了，实际倒入水仅约 ${meniscusActualVal.value} mL（偏少！）`
    : `【反转陷阱·量取 20 mL 水】仰视低估水位，倒到眼睛看齐 20 时实际水已达约 ${meniscusActualVal.value} mL（偏多！）`
})

// 2. crude_salt_flow
const saltStep = ref(2) // 0称量 1溶解 2过滤 3蒸发
const SALT_STEPS = [
  {
    name: '① 称量去皮',
    rod: '未用玻璃棒（用电天平+药匙）',
    key: '放称量纸 → 必先按「去皮」键 → 轻敲药匙柄称 5.0 g 粗盐',
    pitfall: '忘按去皮键会导致粗盐实际质量小于 5.0 g！',
  },
  {
    name: '② 烧杯溶解',
    rod: '玻璃棒：搅拌，加快粗盐溶解',
    key: '用量筒量 20 mL 蒸馏水倒入烧杯（绝不能在量筒里溶解！）',
    pitfall: '加水太少未充分溶解就过滤 → 精盐产率偏低！',
  },
  {
    name: '③ 漏斗过滤',
    rod: '玻璃棒：引流（轻靠三层滤纸！）',
    key: '一贴（滤纸贴壁无气泡）、二低（纸低口、液低纸）、三靠（杯靠棒、棒靠三层纸、漏斗靠杯壁）',
    pitfall: '滤纸破损/液面超纸边/接杯脏 → 滤液浑浊（须换滤纸重滤；产率偏高）！',
  },
  {
    name: '④ 蒸发结晶',
    rod: '玻璃棒：不断搅拌，防局部过热液滴飞溅',
    key: '瓷蒸发皿直接外焰加热；出现【较多固体】时停火，利用【余热】蒸干！',
    pitfall: '不搅拌飞溅→产率偏低；未蒸干即称重→产率偏高；得到的精盐仍是混合物！',
  },
]

// 3. candle_flame_lab
const candleMode = ref('flame') // 'flame' | 'water' | 'co2' | 'smoke'
const CANDLE_MODES = {
  flame: { title: '火柴梗测三层焰温', msg: '火柴梗平放火焰 1 s：两侧接触【外焰】处最先碳化变黑 → 外焰温度最高、焰心最低！' },
  water: { title: '干冷锥形瓶验水', msg: '干燥冷锥形瓶罩在火焰上方，内壁出现细密【水雾/水珠】 → 证明蜡烛燃烧生成了水（H₂O）！' },
  co2: { title: '石灰水 + 空气对照', msg: '火焰上方气体使澄清石灰水【变浑浊】，室内空气对照组无明显变化（排除空气原有 CO₂ 干扰）→ 生成 CO₂！' },
  smoke: { title: '吹灭白烟复燃', msg: '吹灭瞬间冒出一缕【白烟】（石蜡固体小颗粒），火柴靠近白烟即可引燃蜡烛 → 白烟具有可燃性！' },
}

// 4. o2_content_sensor
const o2Prog = ref(88) // 0..100
const o2Case = ref('normal') // 'normal' | 'lessP' | 'leak' | 'hot' | 'loose' | 'charcoal'
const O2_CASES = {
  normal: { label: '正常实验 (1/5)', waterFrac: 0.2, peak: 42, valley: 138, finalP: 100, note: '足量红磷耗氧生成固体 P₂O₅，冷却至室温 D 点开夹，水倒吸约占原空气体积的 1/5（20%）。' },
  lessP: { label: '红磷量不足 (<1/5)', waterFrac: 0.11, peak: 58, valley: 122, finalP: 100, note: '结果偏小：红磷太少未能耗尽氧气，冷却后瓶内气压降幅不够，进水明显小于 1/5！' },
  leak: { label: '装置漏气 (<1/5)', waterFrac: 0.08, peak: 52, valley: 114, finalP: 100, note: '结果偏小：冷却降压时瓶外空气偷偷钻入，瓶内压差变小，进水明显小于 1/5！' },
  hot: { label: '未冷却开夹 (<1/5)', waterFrac: 0.12, peak: 42, valley: 118, finalP: 100, note: '结果偏小：瓶内气体温度还偏高、气压尚未降到谷底就打开止水夹，进水偏少！' },
  loose: { label: '止水夹未夹紧 (>1/5)', waterFrac: 0.31, peak: 62, valley: 156, finalP: 100, note: '结果偏大：燃烧放热时瓶内热空气经导管提前逸出，冷却后倒吸水量明显大于 1/5！' },
  charcoal: { label: '木炭替代 (≈0)', waterFrac: 0.02, peak: 46, valley: 102, finalP: 100, note: '实验失败：木炭燃烧消耗 O₂ 但生成等体积 CO₂ 气体，气压几乎不变，水面几乎不上升！' },
}
const curO2 = computed(() => O2_CASES[o2Case.value])
const o2CurvePoints = computed(() => {
  const c = curO2.value
  return `M 16 100 L 42 100 Q 66 ${c.peak} 82 ${c.peak + 8} Q 116 ${c.valley - 12} 152 ${c.valley} L 182 ${c.valley} L 196 100 L 236 100`
})
const o2WaterH = computed(() => {
  if (o2Prog.value < 78) return 10
  const k = Math.min(1, (o2Prog.value - 78) / 14)
  return Math.round(10 + curO2.value.waterFrac * 110 * k)
})
const o2StageText = computed(() => {
  const p = o2Prog.value
  if (p < 18) return 'A 准备阶段：密闭集气瓶初始气压 p₀，瓶底预先留少量水（吸有毒白烟 P₂O₅ + 降温）。'
  if (p < 40) return 'AB 放热冲峰：点燃红磷，剧烈放热升温引起的升压 > 耗氧降压 → 压强冲顶 B 点！'
  if (p < 76) return 'BC 耗氧冷却：红磷耗氧熄灭并逐渐冷却至室温 → 瓶内气压跌至最低平台 CD！'
  return `DE 开夹进水：D 点打开止水夹，大气压压水入瓶 → ${curO2.value.note}`
})

// 5. o2_combustion_lab
const combSub = ref('iron') // 'carbon' | 'iron' | 'sulfur' | 'magnesium'
const combEnv = ref('o2') // 'air' | 'o2'
const COMB_DATA = {
  carbon: {
    name: '木炭 (C)',
    air: { glow: '#f97316', desc: '持续红热、发红光、放热', flame: false },
    o2: { glow: '#fef08a', desc: '剧烈燃烧、发出耀眼【白光】、放热，生成使澄清石灰水变浑浊的气体', flame: false },
    eq: '碳 + 氧气 —点燃→ 二氧化碳',
    water: '无需留水（验产物时反应后倒入澄清石灰水振荡变浑浊）',
  },
  iron: {
    name: '细铁丝 (Fe)',
    air: { glow: '#ea580c', desc: '只能烧至红热，【不能燃烧】！', flame: false },
    o2: { glow: '#facc15', desc: '剧烈燃烧、【火星四射】、放热，生成【黑色固体】（严禁在现象里写四氧化三铁！）', flame: true },
    eq: '铁 + 氧气 —点燃→ 四氧化三铁',
    water: '瓶底留水或铺细沙：防止高温熔融物溅落炸裂集气瓶底（可换细沙）',
  },
  sulfur: {
    name: '硫粉 (S)',
    air: { glow: '#60a5fa', desc: '发出微弱的【淡蓝色】火焰、放热、产生刺激性气味气体', flame: true },
    o2: { glow: '#7c3aed', desc: '发出明亮的【蓝紫色】火焰、放热、产生刺激性气味气体', flame: true },
    eq: '硫 + 氧气 —点燃→ 二氧化硫',
    water: '瓶底留少量水：吸收有毒的二氧化硫（SO₂）防污染空气（不可用细沙代替！）',
  },
  magnesium: {
    name: '镁带 (Mg)',
    air: { glow: '#ffffff', desc: '剧烈燃烧，发出【耀眼白光】、放热，生成白色粉末状固体', flame: true },
    o2: { glow: '#ffffff', desc: '极其剧烈燃烧，发出刺眼强白光、放热，生成白色固体（须戴护目镜防伤眼）', flame: true },
    eq: '镁 + 氧气 —点燃→ 氧化镁',
    water: '在陶土网上方进行（防止高温产物烫坏桌面）',
  },
}
const curComb = computed(() => COMB_DATA[combSub.value])

// 6. co2_step_candles
const co2Pour = ref(0) // 0..100
const lowOut = computed(() => co2Pour.value >= 38)
const highOut = computed(() => co2Pour.value >= 78)

// 7. co2_litmus_flowers
const litmusStep = ref(4) // 1..5
const LITMUS_INFO = {
  1: '① 喷稀醋酸 → 紫色纸花变【红】：说明酸性物质能使紫色石蕊变红。',
  2: '② 喷蒸馏水 → 仍为【紫】：排除“水”单独使石蕊变红。',
  3: '③ 干花直接入干燥 CO₂ → 仍为【紫】：排除“干燥 CO₂ 本身”使石蕊变红！',
  4: '④ 喷水后放入 CO₂ → 变【红】：结合①②③严密证明 CO₂ + H₂O → H₂CO₃（碳酸）使石蕊变红！',
  5: '⑤ 吹热风加热第④朵红花 → 恢复【紫】：证明碳酸不稳定，受热分解：碳酸 —加热→ CO₂ + 水！',
}

// 8. catalyst_verify_lab
const catStep = ref(2) // 1..4
const CAT_STEPS = [
  { title: '① 单独 H₂O₂ 对照', bubbles: 2, relight: false, mass: '0.00 g', msg: '常温下 5% 过氧化氢溶液分解极慢，几乎看不到气泡，带火星木条【不复燃】。' },
  { title: '② 加入 0.20 g MnO₂', bubbles: 14, relight: true, mass: '0.20 g', msg: '立即产生大量气泡，带火星木条【迅速复燃】 → 证明 MnO₂ 能明显加快分解速率！' },
  { title: '③ 过滤烘干再称重', bubbles: 0, relight: false, mass: '0.20 g', msg: '反应后过滤、洗涤、烘干，电子天平复称仍为【0.20 g】 → 证明反应前后【质量不变】！' },
  { title: '④ 回收再加新 H₂O₂', bubbles: 14, relight: true, mass: '0.20 g', msg: '把回收的 0.20 g 固体重新投入新双氧水，仍剧烈冒泡使木条复燃 → 证明【化学性质不变】！' },
]

// 9. gas_generator_builder
const genValveClosed = ref(false)
const genSolidType = ref('marble') // 'marble' 块状大理石 | 'powder' 粉末MnO2
const genStatusMsg = computed(() => {
  if (genSolidType.value === 'powder') {
    return '❌ 粉末状二氧化锰（或纯碳酸钠粉末）会直接漏穿多孔隔板沉到管底，关闭止水夹也无法固液分离！必须换用【分液漏斗】控速率！'
  }
  return genValveClosed.value
    ? '🛑 已关闭止水夹：继续产生的 CO₂ 使管内气压增大 → 把稀盐酸压回长颈漏斗 → 液面降至隔板下方 → 固液分离，反应停止！'
    : '✅ 已打开止水夹：气体顺利排出、管内气压恢复 → 稀盐酸回升浸没多孔隔板上的块状大理石 → 固液接触，反应持续进行！'
})

// 10. gas_collector_bottle
const bottleMode = ref('heavy_air') // 'heavy_air' | 'light_air' | 'water' | 'measure' | 'wash' | 'invert'
const BOTTLE_MODES = {
  heavy_air: { label: '空瓶正放·收O₂/CO₂', inPort: 'a', outPort: 'b', fill: 'empty', invert: false, desc: '密度 > 空气（O₂/CO₂）：从【长管 a 进】，沉底把空气从短管 b 赶走（b 口验满）！' },
  light_air: { label: '空瓶正放·收H₂', inPort: 'b', outPort: 'a', fill: 'empty', invert: false, desc: '密度 < 空气（如 H₂）：从【短管 b 进】，浮顶把空气从长管 a 向下赶走！' },
  water: { label: '满水排水集 O₂', inPort: 'b', outPort: 'a', fill: 'full', invert: false, desc: '装满水排水（不问密度！）：一律【短管 b 进】，气体浮顶把水从底端长管 a 压出！' },
  measure: { label: '排水测气体体积', inPort: 'b', outPort: 'a', fill: 'full', invert: false, desc: '【短管 b 进气】，长管 a 出口接量筒，排入量筒的水体积 = 收集到的气体体积！' },
  wash: { label: '洗气/石灰水检验', inPort: 'a', outPort: 'b', fill: 'half', invert: false, desc: '装半瓶试剂（澄清石灰水/水/干燥剂）：一律【长管 a 进短管 b 出】，让气体充分穿过液层！' },
  invert: { label: '倒放空瓶·收CO₂', inPort: 'b', outPort: 'a', fill: 'empty', invert: true, desc: '【防坑反转】瓶子倒扣时，短管 b 反而在最下方！重气体（CO₂）要从最底端【短管 b 进】！' },
}
const curBottle = computed(() => BOTTLE_MODES[bottleMode.value])

// 11. oxygen_generator_dual
const o2Temp = ref(30) // 10..50 ℃
const o2Reversed = ref(false)
const bubbleCount = computed(() => (o2Reversed.value ? 0 : Math.max(2, Math.round((o2Temp.value - 5) / 6))))

// 12. aqi_trash_sorter
const selectedPollutants = ref(['SO₂', 'NO₂', 'CO', 'O₃', 'PM₂.₅', 'PM₁₀'])
const AQI_CANDS = [
  { code: 'SO₂', name: '二氧化硫', isPollutant: true },
  { code: 'NO₂', name: '二氧化氮', isPollutant: true },
  { code: 'CO', name: '一氧化碳', isPollutant: true },
  { code: 'O₃', name: '臭氧', isPollutant: true },
  { code: 'PM₂.₅', name: '细颗粒物', isPollutant: true },
  { code: 'PM₁₀', name: '可吸入颗粒', isPollutant: true },
  { code: 'CO₂', name: '二氧化碳', isPollutant: false },
  { code: 'N₂', name: '氮气', isPollutant: false },
]
function togglePollutant(code) {
  if (selectedPollutants.value.includes(code)) {
    selectedPollutants.value = selectedPollutants.value.filter((x) => x !== code)
  } else {
    selectedPollutants.value = [...selectedPollutants.value, code]
  }
}
const aqiFeedback = computed(() => {
  const s = new Set(selectedPollutants.value)
  if (s.has('CO₂')) return '🚨 踩坑警报！二氧化碳（CO₂）虽然引起温室效应，但无毒且是空气固有成分，【不属于】AQI 空气污染物！'
  if (s.has('N₂')) return '🚨 氮气（N₂）占空气体积 78%，不是空气污染物！'
  const ok6 = ['SO₂', 'NO₂', 'CO', 'O₃', 'PM₂.₅', 'PM₁₀'].every((k) => s.has(k)) && s.size === 6
  return ok6
    ? '✅ 满分！准确锁定国家空气质量监测 6 项核心污染物，成功避开 CO₂ 头号陷阱！'
    : `已选 ${s.size}/6 项核心污染物，继续补全（SO₂、NO₂、CO、O₃、PM₂.₅、PM₁₀）。`
})

const LAB_TITLES = {
  meniscus_reader: '量筒仰/平/俯视视线误差模拟仪',
  crude_salt_flow: '粗盐提纯四步流程与「一贴二低三靠」自检台',
  candle_flame_lab: '蜡烛三层焰温、产物检验与白烟复燃实验台',
  o2_content_sensor: '红磷测氧 × 实时压强传感器曲线（6 工况联动）',
  o2_combustion_lab: '木炭 / 铁丝 / 硫 / 镁在空气 vs 纯氧中燃烧对比台',
  co2_step_candles: 'CO₂ 倾倒熄灭高低蜡烛 + 杠杆天平互动实验',
  co2_litmus_flowers: '四朵紫色石蕊纸花控制变量与加热复紫台',
  catalyst_verify_lab: 'H₂O₂ 分解与 MnO₂ 催化剂「一变两不变」四步验证',
  gas_generator_builder: '气体发生装置 & 多孔隔板「随开随停」气压演示',
  gas_collector_bottle: '万能多功能瓶 6 大玩法交互器（长进 vs 短进）',
  oxygen_generator_dual: '跨学科便携供氧器双仓透视与流速模拟仪',
  aqi_trash_sorter: '微型 AQI 检测站污染物排查 & 上海垃圾四分类',
}

watch(() => props.demoKey, () => {
  eyeShift.value = 0
  o2Prog.value = 88
  o2Case.value = 'normal'
  co2Pour.value = 0
  genValveClosed.value = false
  o2Reversed.value = false
})
</script>

<template>
  <div v-if="LAB_TITLES[demoKey]" class="bg-white border border-[#e4bfd3] rounded-2xl p-4 space-y-3 shadow-xs">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <div class="flex items-center gap-2">
        <span class="px-2 py-0.5 rounded-md bg-[#883662] text-white text-[10px] font-bold">可交互 SVG 化学实验室</span>
        <b class="text-sm text-[#17261f]">{{ LAB_TITLES[demoKey] }}</b>
      </div>
      <span class="text-[11px] text-[#607268]">动手点一点 / 拖一拖，把易错现象与气压原理变成直觉</span>
    </div>

    <!-- 1. 量筒仰俯视 -->
    <div v-if="demoKey === 'meniscus_reader'" class="space-y-2.5">
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <button @click="meniscusMode = 'read'" class="px-2.5 py-1 rounded-lg border font-semibold cursor-pointer" :class="meniscusMode === 'read' ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">考法①：读已有 20 mL 水</button>
        <button @click="meniscusMode = 'measure'" class="px-2.5 py-1 rounded-lg border font-semibold cursor-pointer" :class="meniscusMode === 'measure' ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">考法②：量取指定 20 mL 水（反转坑！）</button>
        <label class="flex items-center gap-2 ml-auto font-semibold text-[#55675e]">
          <span>眼睛视角：{{ meniscusLabel }}</span>
          <input type="range" min="-35" max="35" v-model.number="eyeShift" class="w-36 accent-[#883662]" />
        </label>
      </div>
      <svg viewBox="0 0 460 210" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <rect x="82" y="22" width="76" height="168" rx="6" fill="#fff" stroke="#334155" stroke-width="2.2" />
        <path :d="`M 84 ${meniscusMode === 'measure' ? 104 - eyeShift * 0.48 : 104} Q 120 ${(meniscusMode === 'measure' ? 112 - eyeShift * 0.48 : 112) + 6} 156 ${meniscusMode === 'measure' ? 104 - eyeShift * 0.48 : 104} L 156 188 L 84 188 Z`" fill="#93c5fd" opacity="0.72" />
        <line x1="82" y1="62" x2="104" y2="62" stroke="#334155" stroke-width="1.6" /><text x="75" y="66" text-anchor="end" font-size="11" fill="#334155">25</text>
        <line x1="82" y1="112" x2="108" y2="112" stroke="#883662" stroke-width="2.2" /><text x="75" y="116" text-anchor="end" font-size="11.5" font-weight="800" fill="#883662">20</text>
        <line x1="82" y1="162" x2="104" y2="162" stroke="#334155" stroke-width="1.6" /><text x="75" y="166" text-anchor="end" font-size="11" fill="#334155">15</text>
        <!-- 视线 -->
        <line :x1="340" :y1="eyeY" x2="106" :y2="meniscusMode === 'read' ? 112 - eyeShift * 0.95 : 112" stroke="#dc2626" stroke-width="2" stroke-dasharray="5,3" />
        <circle :cx="346" :cy="eyeY" r="10" fill="#fff" stroke="#883662" stroke-width="2.2" />
        <circle :cx="343" :cy="eyeY" r="4" fill="#883662" />
        <text x="364" :y="eyeY + 4" font-size="11.5" font-weight="700" fill="#883662">眼睛</text>
        <text x="236" y="34" font-size="11.5" font-weight="700" fill="#334155">读数 = {{ meniscusMode === 'read' ? meniscusReadVal : '20.0' }} mL ｜ 实际水量 = {{ meniscusMode === 'measure' ? meniscusActualVal : '20.0' }} mL</text>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ meniscusSummary }}</div>
    </div>

    <!-- 2. 粗盐提纯四步 -->
    <div v-else-if="demoKey === 'crude_salt_flow'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-xs">
        <button v-for="(s, idx) in SALT_STEPS" :key="s.name" @click="saltStep = idx" class="px-3 py-1.5 rounded-lg border font-bold cursor-pointer" :class="saltStep === idx ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ s.name }}</button>
      </div>
      <svg viewBox="0 0 480 165" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <g v-if="saltStep === 0">
          <rect x="130" y="96" width="160" height="44" rx="8" fill="#e2e8f0" stroke="#334155" stroke-width="2" />
          <rect x="165" y="108" width="90" height="22" rx="4" fill="#1e293b" />
          <text x="210" y="123" text-anchor="middle" font-size="12" font-weight="800" fill="#4ade80">5.0 g (已去皮)</text>
          <rect x="155" y="84" width="110" height="10" rx="3" fill="#94a3b8" />
          <polygon points="180,82 240,82 210,64" fill="#fef3c7" stroke="#b45309" stroke-width="1.5" />
          <text x="320" y="75" font-size="11.5" font-weight="700" fill="#883662">1. 开机调零</text>
          <text x="320" y="95" font-size="11.5" font-weight="700" fill="#883662">2. 放纸 → 按「去皮」</text>
          <text x="320" y="115" font-size="11.5" font-weight="700" fill="#334155">3. 轻敲药匙柄称 5.0 g</text>
        </g>
        <g v-else-if="saltStep === 1">
          <rect x="155" y="42" width="100" height="102" rx="8" fill="#e0f2fe" stroke="#334155" stroke-width="2.2" />
          <line x1="226" y1="22" x2="184" y2="128" stroke="#883662" stroke-width="3.5" stroke-linecap="round" />
          <circle cx="185" cy="126" r="4" fill="#b45309" /><circle cx="205" cy="130" r="4" fill="#b45309" /><circle cx="222" cy="122" r="3.5" fill="#b45309" />
          <text x="290" y="70" font-size="12" font-weight="800" fill="#883662">玻璃棒：搅拌加速溶解</text>
          <text x="290" y="94" font-size="11" fill="#334155">在烧杯中溶解，绝不用量筒溶解！</text>
        </g>
        <g v-else-if="saltStep === 2">
          <line x1="88" y1="20" x2="88" y2="148" stroke="#475569" stroke-width="4" />
          <line x1="66" y1="148" x2="150" y2="148" stroke="#475569" stroke-width="4" />
          <line x1="88" y1="80" x2="174" y2="80" stroke="#475569" stroke-width="2.5" />
          <polygon points="154,54 210,54 186,92 178,92" fill="#fff" stroke="#334155" stroke-width="2" />
          <polygon points="159,58 205,58 185,87 179,87" fill="none" stroke="#883662" stroke-width="1.8" stroke-dasharray="4,2" />
          <line x1="182" y1="92" x2="182" y2="118" stroke="#334155" stroke-width="2.5" />
          <line x1="236" y1="24" x2="173" y2="74" stroke="#0f766e" stroke-width="3" />
          <rect x="158" y="106" width="60" height="40" rx="5" fill="#eef6ff" stroke="#334155" stroke-width="2" />
          <text x="255" y="48" font-size="11.5" font-weight="800" fill="#0f766e">一贴：滤纸紧贴漏斗内壁无气泡</text>
          <text x="255" y="74" font-size="11.5" font-weight="800" fill="#883662">二低：纸低于口、液低于纸边</text>
          <text x="255" y="100" font-size="11.5" font-weight="800" fill="#1e5b88">三靠：杯靠棒、棒靠三层纸、管靠杯壁</text>
          <text x="255" y="128" font-size="11" fill="#dc2626">滤液浑浊原因：破纸 / 液超边 / 烧杯脏</text>
        </g>
        <g v-else>
          <line x1="88" y1="20" x2="88" y2="148" stroke="#475569" stroke-width="4" />
          <line x1="66" y1="148" x2="160" y2="148" stroke="#475569" stroke-width="4" />
          <line x1="88" y1="84" x2="218" y2="84" stroke="#475569" stroke-width="2.5" />
          <path d="M 148 64 Q 186 98 224 64 Z" fill="#fff" stroke="#334155" stroke-width="2.2" />
          <line x1="186" y1="28" x2="202" y2="78" stroke="#883662" stroke-width="3" />
          <path d="M 176 112 Q 186 88 196 112 Z" fill="#f97316" />
          <rect x="164" y="114" width="44" height="32" rx="6" fill="#e2e8f0" stroke="#334155" stroke-width="2" />
          <text x="250" y="56" font-size="12" font-weight="800" fill="#883662">玻璃棒：不断搅拌防局部过热飞溅</text>
          <text x="250" y="84" font-size="11.5" font-weight="700" fill="#c2410c">停火时机：出现【较多固体】即熄灯</text>
          <text x="250" y="110" font-size="11.5" fill="#334155">靠【余热】蒸干；用坩埚钳夹放陶土网</text>
        </g>
      </svg>
      <div class="grid sm:grid-cols-2 gap-2 text-xs">
        <div class="px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c]"><b>📌 要点：</b>{{ SALT_STEPS[saltStep].key }}</div>
        <div class="px-3 py-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-950"><b>⚠️ 避坑：</b>{{ SALT_STEPS[saltStep].pitfall }}</div>
      </div>
    </div>

    <!-- 3. 蜡烛火焰与产物探究 -->
    <div v-else-if="demoKey === 'candle_flame_lab'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-xs">
        <button v-for="(v, k) in CANDLE_MODES" :key="k" @click="candleMode = k" class="px-2.5 py-1.5 rounded-lg border font-bold cursor-pointer" :class="candleMode === k ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ v.title }}</button>
      </div>
      <svg viewBox="0 0 460 165" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <rect x="115" y="106" width="30" height="48" rx="3" fill="#fffbeb" stroke="#b45309" stroke-width="2" />
        <line x1="130" y1="96" x2="130" y2="106" stroke="#1f2937" stroke-width="2" />
        <g v-if="candleMode !== 'smoke'">
          <ellipse cx="130" cy="72" rx="18" ry="30" fill="#fde047" opacity="0.7" />
          <ellipse cx="130" cy="76" rx="11" ry="20" fill="#fb923c" opacity="0.85" />
          <ellipse cx="130" cy="84" rx="5" ry="10" fill="#60a5fa" opacity="0.85" />
        </g>
        <g v-if="candleMode === 'flame'">
          <rect x="70" y="70" width="120" height="6" rx="2" fill="#d97706" />
          <rect x="108" y="70" width="10" height="6" fill="#111827" />
          <rect x="142" y="70" width="10" height="6" fill="#111827" />
          <text x="215" y="60" font-size="11.5" font-weight="800" fill="#883662">外焰接触处碳化最黑 → 外焰温度最高！</text>
          <text x="215" y="84" font-size="11" fill="#475569">焰心几乎未变黑 → 焰心温度最低</text>
        </g>
        <g v-else-if="candleMode === 'water'">
          <path d="M 96 58 L 116 14 L 144 14 L 164 58 Z" fill="#e0f2fe" opacity="0.55" stroke="#334155" stroke-width="2" />
          <circle cx="116" cy="36" r="2.5" fill="#2563eb" /><circle cx="144" cy="40" r="2.5" fill="#2563eb" /><circle cx="130" cy="28" r="2.5" fill="#2563eb" />
          <text x="200" y="66" font-size="11.5" font-weight="800" fill="#1e5b88">干冷锥形瓶内壁凝结水雾</text>
          <text x="200" y="88" font-size="11" fill="#475569">证明蜡烛燃烧产物之一是【水】</text>
        </g>
        <g v-else-if="candleMode === 'co2'">
          <rect x="200" y="42" width="76" height="96" rx="8" fill="#f1f5f9" stroke="#883662" stroke-width="2" />
          <rect x="202" y="96" width="72" height="40" rx="5" fill="#e2e8f0" />
          <text x="238" y="82" text-anchor="middle" font-size="10.5" font-weight="800" fill="#883662">火焰气体</text>
          <text x="238" y="120" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">变浑浊！</text>
          <rect x="306" y="42" width="76" height="96" rx="8" fill="#fff" stroke="#64748b" stroke-width="2" />
          <rect x="308" y="96" width="72" height="40" rx="5" fill="#eff6ff" />
          <text x="344" y="82" text-anchor="middle" font-size="10.5" font-weight="700" fill="#475569">室内空气对照</text>
          <text x="344" y="120" text-anchor="middle" font-size="10.5" fill="#64748b">无明显变化</text>
        </g>
        <g v-else>
          <path d="M 130 94 Q 124 72 136 52 Q 142 36 130 22" fill="none" stroke="#94a3b8" stroke-width="7" stroke-linecap="round" opacity="0.65" />
          <line x1="186" y1="42" x2="144" y2="54" stroke="#92400e" stroke-width="3" />
          <circle cx="142" cy="54" r="7" fill="#f97316" />
          <text x="205" y="66" font-size="11.5" font-weight="800" fill="#883662">白烟 = 石蜡固体小颗粒（可燃！）</text>
          <text x="205" y="90" font-size="11" fill="#475569">靠近火柴立刻顺白烟复燃，绝非 CO₂ 或水蒸气</text>
        </g>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ CANDLE_MODES[candleMode].msg }}</div>
    </div>

    <!-- 4. 红磷测氧 × 压强曲线 -->
    <div v-else-if="demoKey === 'o2_content_sensor'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-[11px]">
        <button v-for="(v, k) in O2_CASES" :key="k" @click="o2Case = k; o2Prog = 92" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="o2Case === k ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ v.label }}</button>
      </div>
      <div class="flex items-center gap-3 text-xs">
        <span class="font-semibold text-[#55675e]">实验进度（拖动看放热升压→冷却→开夹倒吸）：</span>
        <input type="range" min="0" max="100" v-model.number="o2Prog" class="flex-1 accent-[#883662]" />
        <span class="font-mono font-bold text-[#883662]">{{ o2Prog }}%</span>
      </div>
      <svg viewBox="0 0 490 206" class="w-full max-w-2xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <!-- Bottle -->
        <rect x="28" y="42" width="96" height="124" rx="10" fill="#f8fbff" stroke="#334155" stroke-width="2.2" />
        <rect x="52" y="28" width="48" height="16" rx="3" fill="#92400e" />
        <rect x="30" :y="164 - o2WaterH" width="92" :height="o2WaterH" rx="6" fill="#60a5fa" opacity="0.72" />
        <line v-for="i in 4" :key="i" x1="28" :y1="154 - i * 22" x2="42" :y2="154 - i * 22" :stroke="i === 1 ? '#883662' : '#94a3b8'" :stroke-width="i === 1 ? 2 : 1.2" />
        <text x="16" y="135" font-size="9.5" font-weight="800" fill="#883662">1/5</text>
        <line x1="76" y1="44" x2="76" y2="112" stroke="#334155" stroke-width="2" />
        <circle cx="76" cy="112" r="7" :fill="o2Prog > 18 && o2Prog < 55 ? '#ef4444' : '#7f1d1d'" />
        <circle v-if="o2Prog > 20 && o2Prog < 76" cx="76" cy="86" r="22" fill="#e2e8f0" opacity="0.82" />
        <text x="76" y="186" text-anchor="middle" font-size="10.5" font-weight="700" fill="#334155">进水占比 ≈ {{ Math.round(curO2.waterFrac * 100) }}%</text>
        <!-- Pressure Graph -->
        <g transform="translate(212, 12)">
          <rect x="0" y="0" width="262" height="178" rx="10" fill="#fff" stroke="#e4bfd3" />
          <text x="131" y="18" text-anchor="middle" font-size="11" font-weight="800" fill="#883662">数字化压强传感器 p - t 曲线</text>
          <line x1="18" y1="146" x2="248" y2="146" stroke="#64748b" stroke-width="1.4" />
          <line x1="18" y1="146" x2="18" y2="26" stroke="#64748b" stroke-width="1.4" />
          <line x1="18" y1="100" x2="244" y2="100" stroke="#cbd5e1" stroke-dasharray="4,3" />
          <text x="14" y="103" text-anchor="end" font-size="9" fill="#64748b">p₀</text>
          <path :d="o2CurvePoints" fill="none" stroke="#883662" stroke-width="2.6" stroke-linecap="round" />
          <text x="74" y="36" font-size="9.5" font-weight="700" fill="#dc2626" style="paint-order:stroke;stroke:#fff;stroke-width:3px">B 放热升压</text>
          <text x="118" y="164" font-size="9.5" font-weight="700" fill="#1e5b88">C 冷却谷底</text>
          <text x="206" y="92" font-size="9.5" font-weight="700" fill="#16a34a" style="paint-order:stroke;stroke:#fff;stroke-width:3px">D 开夹</text>
          <line :x1="18 + o2Prog * 2.2" y1="26" :x2="18 + o2Prog * 2.2" y2="146" stroke="#f59e0b" stroke-width="1.8" stroke-dasharray="3,2" />
        </g>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ o2StageText }}</div>
    </div>

    <!-- 5. 氧气燃烧现象对比 -->
    <div v-else-if="demoKey === 'o2_combustion_lab'" class="space-y-2.5">
      <div class="flex flex-wrap items-center gap-1.5 text-xs">
        <button v-for="(v, k) in COMB_DATA" :key="k" @click="combSub = k" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="combSub === k ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ v.name }}</button>
        <div class="ml-auto inline-flex rounded-lg border border-[#e4bfd3] p-0.5 bg-white">
          <button @click="combEnv = 'air'" class="px-2.5 py-0.5 rounded-md font-bold cursor-pointer" :class="combEnv === 'air' ? 'bg-slate-600 text-white' : 'text-[#607268]'">在空气中</button>
          <button @click="combEnv = 'o2'" class="px-2.5 py-0.5 rounded-md font-bold cursor-pointer" :class="combEnv === 'o2' ? 'bg-[#883662] text-white' : 'text-[#607268]'">在纯氧中</button>
        </div>
      </div>
      <svg viewBox="0 0 460 155" class="w-full max-w-xl mx-auto bg-[#1e2430] rounded-xl border border-slate-700">
        <rect x="44" y="24" width="102" height="112" rx="10" fill="#273042" stroke="#94a3b8" stroke-width="2" />
        <rect v-if="combSub === 'iron' || combSub === 'sulfur'" x="46" y="114" width="98" height="20" rx="5" fill="#38bdf8" opacity="0.55" />
        <line x1="95" y1="12" x2="95" y2="82" stroke="#cbd5e1" stroke-width="2.2" />
        <circle cx="95" cy="84" :r="combEnv === 'o2' ? 22 : 12" :fill="curComb[combEnv].glow" :opacity="combEnv === 'o2' ? 0.92 : 0.72" />
        <g v-if="combSub === 'iron' && combEnv === 'o2'" stroke="#fde047" stroke-width="2">
          <line x1="95" y1="84" x2="62" y2="62" /><line x1="95" y1="84" x2="128" y2="64" />
          <line x1="95" y1="84" x2="68" y2="108" /><line x1="95" y1="84" x2="126" y2="106" />
        </g>
        <text x="175" y="48" font-size="13" font-weight="800" fill="#f8fafc">{{ curComb.name }} · {{ combEnv === 'o2' ? '纯氧中' : '空气中' }}</text>
        <text x="175" y="76" font-size="11.5" fill="#fde68a">表达式：{{ curComb.eq }}</text>
        <text x="175" y="102" font-size="11" fill="#cbd5e1">氧气浓度越大，燃烧越剧烈（助燃不自燃！）</text>
        <text x="175" y="128" font-size="10.5" fill="#93c5fd">瓶底要求：{{ curComb.water.slice(0, 28) }}…</text>
      </svg>
      <div class="grid sm:grid-cols-2 gap-2 text-xs">
        <div class="px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c]"><b>👀 规范现象：</b>{{ curComb[combEnv].desc }}</div>
        <div class="px-3 py-2 rounded-xl bg-blue-50 border border-blue-200 text-[#123859]"><b>💧 瓶底留水目的：</b>{{ curComb.water }}</div>
      </div>
    </div>

    <!-- 6. CO2 倾倒高低蜡烛 -->
    <div v-else-if="demoKey === 'co2_step_candles'" class="space-y-2.5">
      <div class="flex items-center gap-3 text-xs">
        <span class="font-bold text-[#883662]">拖动倾倒 CO₂ 进度：</span>
        <input type="range" min="0" max="100" v-model.number="co2Pour" class="flex-1 accent-[#883662]" />
        <button @click="co2Pour = co2Pour < 50 ? 90 : 0" class="px-2.5 py-1 rounded-lg bg-[#883662] text-white font-bold cursor-pointer">{{ co2Pour < 50 ? '一键倾倒' : '重置点燃' }}</button>
      </div>
      <svg viewBox="0 0 460 175" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <rect x="64" y="42" width="136" height="118" rx="6" fill="#fff" stroke="#334155" stroke-width="2.2" />
        <!-- CO2 rising layer from bottom -->
        <rect x="66" :y="158 - co2Pour * 1.05" width="132" :height="co2Pour * 1.05" rx="4" fill="#a855f7" opacity="0.22" />
        <!-- High candle -->
        <rect x="92" y="88" width="16" height="70" fill="#fef3c7" stroke="#b45309" stroke-width="1.5" />
        <ellipse v-if="!highOut" cx="100" cy="76" rx="6" ry="11" fill="#f97316" />
        <text v-else x="100" y="78" text-anchor="middle" font-size="10" font-weight="800" fill="#64748b">后灭</text>
        <!-- Low candle -->
        <rect x="148" y="120" width="16" height="38" fill="#fef3c7" stroke="#b45309" stroke-width="1.5" />
        <ellipse v-if="!lowOut" cx="156" cy="108" rx="6" ry="11" fill="#f97316" />
        <text v-else x="156" y="110" text-anchor="middle" font-size="10" font-weight="800" fill="#dc2626">先灭!</text>
        <!-- Status text -->
        <text x="230" y="64" font-size="12.5" font-weight="800" fill="#883662">现象：蜡烛【自下而上】依次熄灭</text>
        <text x="230" y="92" font-size="11.5" font-weight="700" fill="#1e5b88">① 物理性质：CO₂ 密度比空气大（沉底）</text>
        <text x="230" y="116" font-size="11.5" font-weight="700" fill="#dc2626">② 化学性质：不能燃烧，也不支持燃烧</text>
        <text x="230" y="142" font-size="11" fill="#475569">对应应用：二氧化碳灭火器（两条性质缺一不可）</text>
      </svg>
    </div>

    <!-- 7. 四朵石蕊纸花 -->
    <div v-else-if="demoKey === 'co2_litmus_flowers'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-xs">
        <button v-for="n in 5" :key="n" @click="litmusStep = n" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="litmusStep === n ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">
          {{ ['① 喷醋酸', '② 喷纯水', '③ 干花入CO₂', '④ 湿花入CO₂', '⑤ 吹热风加热'][n - 1] }}
        </button>
      </div>
      <svg viewBox="0 0 480 140" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <g v-for="(fl, idx) in [
          { n: 1, title: '① 喷稀醋酸', color: '#dc2626', res: '变红(酸)' },
          { n: 2, title: '② 喷蒸馏水', color: '#7e22ce', res: '仍紫(排纯水)' },
          { n: 3, title: '③ 干入CO₂', color: '#7e22ce', res: '仍紫(排干气)' },
          { n: 4, title: '④ 湿入CO₂', color: litmusStep === 5 ? '#7e22ce' : '#dc2626', res: litmusStep === 5 ? '热风回紫!' : '变红(生碳酸)' },
        ]" :key="fl.n" :transform="`translate(${18 + idx * 114}, 14)`">
          <rect x="0" y="0" width="102" height="112" rx="10" fill="#fff" :stroke="litmusStep === fl.n || (litmusStep === 5 && fl.n === 4) ? '#883662' : '#e2e8f0'" :stroke-width="litmusStep === fl.n || (litmusStep === 5 && fl.n === 4) ? 2.5 : 1.4" />
          <text x="51" y="20" text-anchor="middle" font-size="11" font-weight="800" fill="#334155">{{ fl.title }}</text>
          <circle cx="51" cy="58" r="20" :fill="fl.color" opacity="0.85" />
          <circle cx="51" cy="58" r="7" fill="#fef08a" />
          <text x="51" y="100" text-anchor="middle" font-size="10.5" font-weight="800" :fill="fl.color">{{ fl.res }}</text>
        </g>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ LITMUS_INFO[litmusStep] }}</div>
    </div>

    <!-- 8. 催化剂验证 -->
    <div v-else-if="demoKey === 'catalyst_verify_lab'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-xs">
        <button v-for="(st, idx) in CAT_STEPS" :key="st.title" @click="catStep = idx + 1" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="catStep === idx + 1 ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ st.title }}</button>
      </div>
      <svg viewBox="0 0 460 155" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <rect x="54" y="24" width="44" height="112" rx="18" fill="#fff" stroke="#334155" stroke-width="2.2" />
        <rect x="56" y="76" width="40" height="58" rx="14" fill="#dbeafe" />
        <circle v-for="i in CAT_STEPS[catStep - 1].bubbles" :key="i" :cx="66 + (i * 11) % 22" :cy="122 - (i * 7) % 44" r="2.8" fill="#fff" stroke="#2563eb" stroke-width="1" />
        <rect v-if="catStep !== 1" x="62" y="124" width="28" height="8" rx="3" fill="#1e293b" />
        <g v-if="CAT_STEPS[catStep - 1].relight">
          <line x1="76" y1="8" x2="76" y2="48" stroke="#92400e" stroke-width="3" />
          <ellipse cx="76" cy="52" rx="7" ry="11" fill="#f97316" />
        </g>
        <rect x="150" y="34" width="128" height="72" rx="10" fill="#1e293b" />
        <text x="214" y="56" text-anchor="middle" font-size="10.5" fill="#94a3b8">电子天平复称 MnO₂</text>
        <text x="214" y="86" text-anchor="middle" font-size="20" font-weight="800" fill="#4ade80">{{ CAT_STEPS[catStep - 1].mass }}</text>
        <text x="304" y="56" font-size="12" font-weight="800" fill="#883662">一变：改变速率</text>
        <text x="304" y="80" font-size="12" font-weight="800" fill="#1e5b88">二不变：质量不变</text>
        <text x="304" y="104" font-size="12" font-weight="800" fill="#15803d">三不变：化学性质不变</text>
        <text x="304" y="128" font-size="10.5" fill="#dc2626">注意：绝不增加产氧总量！</text>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ CAT_STEPS[catStep - 1].msg }}</div>
    </div>

    <!-- 9. 多孔隔板随开随停 -->
    <div v-else-if="demoKey === 'gas_generator_builder'" class="space-y-2.5">
      <div class="flex flex-wrap items-center gap-2 text-xs">
        <button @click="genSolidType = 'marble'" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="genSolidType === 'marble' ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">块状大理石 + 稀盐酸</button>
        <button @click="genSolidType = 'powder'" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="genSolidType === 'powder' ? 'bg-red-600 text-white border-red-600' : 'bg-white border-red-200 text-red-700'">误放：粉末状 MnO₂ / 碳酸钠</button>
        <button @click="genValveClosed = !genValveClosed" class="ml-auto px-3 py-1 rounded-lg font-bold cursor-pointer text-white" :class="genValveClosed ? 'bg-amber-600' : 'bg-emerald-600'">
          {{ genValveClosed ? '🔒 止水夹：已关闭（点击打开）' : '🔓 止水夹：已打开（点击关闭）' }}
        </button>
      </div>
      <svg viewBox="0 0 460 175" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <rect x="108" y="34" width="76" height="122" rx="22" fill="#fff" stroke="#334155" stroke-width="2.2" />
        <!-- Liquid inside tube -->
        <rect x="110" :y="genValveClosed && genSolidType === 'marble' ? 118 : 88" width="72" :height="genValveClosed && genSolidType === 'marble' ? 36 : 66" rx="16" fill="#bfdbfe" />
        <!-- Porous plate -->
        <line x1="110" y1="100" x2="182" y2="100" stroke="#883662" stroke-width="3" stroke-dasharray="6,4" />
        <!-- Solids -->
        <g v-if="genSolidType === 'marble'">
          <circle cx="130" cy="93" r="6" fill="#64748b" /><circle cx="146" cy="92" r="6.5" fill="#475569" /><circle cx="164" cy="93" r="6" fill="#64748b" />
        </g>
        <g v-else>
          <circle v-for="i in 9" :key="i" :cx="122 + i * 6" :cy="144 + (i % 2) * 3" r="2.5" fill="#1e293b" />
          <text x="146" y="135" text-anchor="middle" font-size="9.5" font-weight="800" fill="#dc2626">粉末全漏底了!</text>
        </g>
        <!-- Long funnel -->
        <rect x="136" y="14" width="7" height="130" fill="#e2e8f0" stroke="#334155" stroke-width="1.5" />
        <rect x="137" :y="genValveClosed && genSolidType === 'marble' ? 38 : 96" width="5" :height="genValveClosed && genSolidType === 'marble' ? 105 : 47" fill="#60a5fa" />
        <!-- Delivery tube & valve -->
        <path d="M 162 34 L 162 18 L 244 18" fill="none" stroke="#334155" stroke-width="3" />
        <rect x="192" y="10" width="22" height="16" rx="3" :fill="genValveClosed ? '#dc2626' : '#16a34a'" />
        <text x="224" y="54" font-size="12" font-weight="800" fill="#883662">{{ genValveClosed ? '管内气压 > 外界大气压' : '管内气压 = 外界大气压' }}</text>
        <text x="224" y="80" font-size="11" fill="#334155">① 关阀 → 气体压液回长颈漏斗 → 固液分离</text>
        <text x="224" y="104" font-size="11" fill="#334155">② 开阀 → 气压下降液面回升 → 固液接触</text>
        <text x="224" y="130" font-size="11" font-weight="700" fill="#dc2626">红线：仅限块状固体；控速率请选分液漏斗！</text>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl border font-semibold" :class="genSolidType === 'powder' ? 'bg-red-50 border-red-200 text-red-800' : 'bg-[#faf0f5] border-[#e4bfd3] text-[#6d264c]'">{{ genStatusMsg }}</div>
    </div>

    <!-- 10. 万能多功能瓶 6 玩法 -->
    <div v-else-if="demoKey === 'gas_collector_bottle'" class="space-y-2.5">
      <div class="flex flex-wrap gap-1.5 text-[11px]">
        <button v-for="(v, k) in BOTTLE_MODES" :key="k" @click="bottleMode = k" class="px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="bottleMode === k ? 'bg-[#883662] text-white border-[#883662]' : 'bg-white border-[#e4bfd3] text-[#883662]'">{{ v.label }}</button>
      </div>
      <svg viewBox="0 0 460 175" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <g :transform="curBottle.invert ? 'translate(140, 94) rotate(180) translate(-140, -94)' : ''">
          <rect x="86" y="50" width="108" height="106" rx="14" fill="#fff" stroke="#334155" stroke-width="2.2" />
          <rect v-if="curBottle.fill === 'full'" x="88" y="52" width="104" height="102" rx="12" fill="#93c5fd" opacity="0.6" />
          <rect v-else-if="curBottle.fill === 'half'" x="88" y="102" width="104" height="52" rx="10" fill="#bfdbfe" opacity="0.7" />
          <rect x="114" y="36" width="52" height="16" rx="3" fill="#92400e" />
          <path d="M 46 30 L 126 30 L 126 142" fill="none" :stroke="curBottle.inPort === 'a' ? '#883662' : '#1e5b88'" stroke-width="3" />
          <path d="M 154 66 L 154 30 L 234 30" fill="none" :stroke="curBottle.inPort === 'b' ? '#883662' : '#1e5b88'" stroke-width="3" />
        </g>
        <text x="34" y="20" font-size="11.5" font-weight="800" :fill="curBottle.inPort === 'a' ? '#883662' : '#1e5b88'">a ({{ curBottle.inPort === 'a' ? '进气→' : '←出' }})</text>
        <text x="190" y="20" font-size="11.5" font-weight="800" :fill="curBottle.inPort === 'b' ? '#883662' : '#1e5b88'">b ({{ curBottle.inPort === 'b' ? '←进气' : '出→' }})</text>
        <text x="260" y="68" font-size="13" font-weight="800" fill="#883662">结论：{{ curBottle.inPort }} 口进，{{ curBottle.outPort }} 口出</text>
        <text x="260" y="96" font-size="11" fill="#334155">洗气检验/加湿：必长进短出（a→b）</text>
        <text x="260" y="118" font-size="11" fill="#334155">满水排水集气：必短进长出（b→a）</text>
        <text x="260" y="140" font-size="11" fill="#334155">空瓶正放排空气：重长(a)轻短(b)</text>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl bg-[#faf0f5] border border-[#e4bfd3] text-[#6d264c] font-semibold">{{ curBottle.desc }}</div>
    </div>

    <!-- 11. 便携供氧器双仓 -->
    <div v-else-if="demoKey === 'oxygen_generator_dual'" class="space-y-2.5">
      <div class="flex flex-wrap items-center gap-3 text-xs">
        <label class="flex items-center gap-2 font-semibold text-[#55675e]">
          <span>水温控制：{{ o2Temp }}℃（{{ o2Temp < 20 ? '冬季偏慢' : o2Temp > 38 ? '速率较快' : '平稳适宜' }}）</span>
          <input type="range" min="10" max="50" v-model.number="o2Temp" class="w-32 accent-[#883662]" />
        </label>
        <button @click="o2Reversed = !o2Reversed" class="ml-auto px-2.5 py-1 rounded-lg border font-bold cursor-pointer" :class="o2Reversed ? 'bg-red-600 text-white border-red-600' : 'bg-white border-amber-300 text-amber-900'">
          {{ o2Reversed ? '⚠️ 已模拟导管接反（点此复原）' : '试错：若加湿仓导管接反会怎样？' }}
        </button>
      </div>
      <svg viewBox="0 0 476 178" class="w-full max-w-xl mx-auto bg-[#faf7f9] rounded-xl border border-[#ebd7e2]">
        <!-- A 反应仓 -->
        <rect x="26" y="42" width="124" height="118" rx="12" fill="#fff" stroke="#883662" stroke-width="2.2" />
        <rect x="28" y="104" width="120" height="54" rx="8" fill="#e0f2fe" />
        <text x="88" y="64" text-anchor="middle" font-size="11" font-weight="800" fill="#883662">A 反应仓（产氧）</text>
        <text x="88" y="132" text-anchor="middle" font-size="10" fill="#334155">过碳酸钠 + MnO₂ + 水</text>
        <!-- B 加湿仓（左右导管拉开间距，中间留足纯净标题区绝不压字） -->
        <rect x="200" y="42" width="136" height="118" rx="12" fill="#fff" stroke="#1e5b88" stroke-width="2.2" />
        <rect x="202" y="92" width="132" height="66" rx="8" fill="#93c5fd" opacity="0.65" />
        <!-- Pipes -->
        <path :d="o2Reversed ? 'M 126 52 L 126 16 L 218 16 L 218 76' : 'M 126 52 L 126 16 L 218 16 L 218 144'" fill="none" stroke="#334155" stroke-width="2.8" />
        <path :d="o2Reversed ? 'M 318 144 L 318 16 L 386 16' : 'M 318 76 L 318 16 L 386 16'" fill="none" :stroke="o2Reversed ? '#dc2626' : '#16a34a'" stroke-width="2.8" />
        <circle v-for="i in bubbleCount" :key="i" :cx="218 + (i % 3) * 4 - 4" :cy="138 - i * 8" r="3" fill="#fff" stroke="#1e5b88" stroke-width="1" />
        <text x="268" y="68" text-anchor="middle" font-size="11" font-weight="800" fill="#1e5b88" style="paint-order:stroke;stroke:#fff;stroke-width:4px">B 加湿过滤仓</text>
        <text x="352" y="42" font-size="11" font-weight="800" :fill="o2Reversed ? '#dc2626' : '#15803d'">{{ o2Reversed ? '💦 水被压出呛水!' : '吸氧口 →' }}</text>
        <text x="352" y="80" font-size="10.5" font-weight="700" fill="#1e5b88">B 仓三作用：</text>
        <text x="352" y="100" font-size="10.5" fill="#334155">① 润湿氧气</text>
        <text x="352" y="120" font-size="10.5" fill="#334155">② 过滤降温</text>
        <text x="352" y="140" font-size="10.5" fill="#334155">③ 观气泡测流速</text>
      </svg>
      <div class="text-xs px-3 py-2 rounded-xl border font-semibold" :class="o2Reversed ? 'bg-red-50 border-red-200 text-red-800' : 'bg-[#faf0f5] border-[#e4bfd3] text-[#6d264c]'">
        {{ o2Reversed ? '🚨 危险！导管接成短进长出后变成了排水装置，气压会把加湿仓里的水直接压入吸氧管！必须长进短出！' : `✅ 当前水温 ${o2Temp}℃ 正常长进短出：每秒可见约 ${bubbleCount} 串气泡，实现润湿氧气 + 过滤降温 + 观测流速三大功能！` }}
      </div>
    </div>

    <!-- 12. AQI 与垃圾分类 -->
    <div v-else-if="demoKey === 'aqi_trash_sorter'" class="space-y-2.5">
      <div class="text-xs font-semibold text-[#55675e]">点选下方气体/颗粒物，挑出全部【计入国家 AQI 空气质量评价】的 6 项核心污染物：</div>
      <div class="grid grid-cols-4 sm:grid-cols-8 gap-1.5 text-xs">
        <button
          v-for="c in AQI_CANDS"
          :key="c.code"
          @click="togglePollutant(c.code)"
          class="py-2 px-1 rounded-xl border text-center cursor-pointer transition"
          :class="selectedPollutants.includes(c.code)
            ? (c.isPollutant ? 'bg-[#883662] text-white border-[#883662] font-bold' : 'bg-red-600 text-white border-red-600 font-bold')
            : 'bg-white border-[#dfe6e1] text-[#334155] hover:border-[#883662]'"
        >
          <div class="font-mono font-bold">{{ c.code }}</div>
          <div class="text-[10px] opacity-85">{{ c.name }}</div>
        </button>
      </div>
      <div class="text-xs px-3 py-2 rounded-xl border font-semibold" :class="aqiFeedback.startsWith('🚨') ? 'bg-red-50 border-red-200 text-red-800' : 'bg-[#faf0f5] border-[#e4bfd3] text-[#6d264c]'">
        {{ aqiFeedback }}
      </div>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
        <div class="p-2 rounded-xl bg-blue-50 border border-blue-200 text-blue-900"><b>♻️ 可回收物(蓝)</b><div class="mt-0.5 opacity-85">废纸、净塑料瓶、玻璃、金属罐</div></div>
        <div class="p-2 rounded-xl bg-red-50 border border-red-200 text-red-900"><b>☠️ 有害垃圾(红)</b><div class="mt-0.5 opacity-85">废电池、含汞体温计、过期药</div></div>
        <div class="p-2 rounded-xl bg-amber-50 border border-amber-200 text-amber-950"><b>🍃 湿垃圾(棕)</b><div class="mt-0.5 opacity-85">剩菜果皮、茶叶渣、咖啡渣</div></div>
        <div class="p-2 rounded-xl bg-slate-100 border border-slate-300 text-slate-800"><b>🗑️ 干垃圾(黑)</b><div class="mt-0.5 opacity-85">污损纸巾、陶瓷片、大骨头</div></div>
      </div>
    </div>
  </div>
</template>
