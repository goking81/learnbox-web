<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import ExamXrayMap from './ExamXrayMap.vue'

const props = defineProps({
  data: Object,
  subject: { type: String, default: '数学' },
  bootLoading: { type: Boolean, default: false },
  bootError: { type: String, default: '' },
})
const emit = defineEmits([
  'navigate',
  'jump-kp',
  'jump-mistake',
  'jump-practice',
  'zoom-img',
  'open-upload',
  'open-license',
  'open-report',
  'switch-student',
  'retry-boot',
])

const isSubjectSynced = computed(() => {
  if (!props.data) return false
  if (props.data.current_subject && props.data.current_subject !== props.subject) return false
  return true
})

const mapView = ref('xray')
try {
  const saved = localStorage.getItem('lb_map_view')
  if (saved === 'xray' || saved === 'chapters') mapView.value = saved
} catch {}

function setMapView(v) {
  mapView.value = v
  try {
    localStorage.setItem('lb_map_view', v)
  } catch {}
}

const dailyPlan = ref(null)
const dailyExpanded = ref(false)
const loadingPlan = ref(false)
const editingDate = ref(false)
const examDateInput = ref('')

async function loadDailyPlan(refresh = false) {
  const sid = props.data?.current_student?.id
  if (!sid || props.data?.current_student?.curriculum_key !== 'sh-hujiao-8a') {
    dailyPlan.value = null
    return
  }
  loadingPlan.value = true
  try {
    const res = await api.getDailyPlan(sid, refresh, props.subject)
    dailyPlan.value = res
    examDateInput.value = res.exam_date || ''
  } catch {
    // 忽略异常不阻塞主总览
  } finally {
    loadingPlan.value = false
  }
}

async function toggleTask(item) {
  const sid = props.data?.current_student?.id
  if (!sid) return
  try {
    const res = await api.toggleDailyPlan(sid, item.id, !item.done, props.subject)
    dailyPlan.value = res
  } catch {}
}

async function saveExamDate() {
  const sid = props.data?.current_student?.id
  if (!sid) return
  try {
    await api.updateExamDate(sid, examDateInput.value)
    editingDate.value = false
    await loadDailyPlan(false)
  } catch {}
}

function goTask(item) {
  if (item.kind === 'kp') emit('jump-kp', item.target)
  else if (item.kind === 'mistake') emit('jump-mistake', '', item.target || '')
  else if (item.kind === 'model') emit('navigate', 'models')
  else if (item.kind === 'practice') emit('jump-practice', item.target)
}

watch(
  () => [props.data?.current_student?.id, props.subject, props.data?.license?.activated, props.data?.stats?.mistake_pending],
  () => loadDailyPlan(false),
)
onMounted(() => loadDailyPlan(false))
</script>

<template>
  <div v-if="!isSubjectSynced && bootError" class="max-w-[1380px] mx-auto bg-white border border-amber-200 rounded-2xl p-8 text-center space-y-3">
    <div class="text-sm font-bold text-[#17261f]">网络波动，暂未同步到「{{ subject }}」复习总览</div>
    <div class="text-xs text-[#607268]">{{ bootError }}</div>
    <button
      type="button"
      @click="emit('retry-boot')"
      class="px-4 py-2 rounded-xl bg-[#1f6f54] text-white text-xs font-semibold hover:opacity-95 cursor-pointer"
    >
      🔄 重新加载{{ subject }}总览
    </button>
  </div>

  <div v-else-if="!isSubjectSynced" class="max-w-[1380px] mx-auto bg-white border border-[#dfe6e1] rounded-2xl p-10 text-center text-sm text-[#607268]">
    正在切换至八上{{ subject }}复习总览…
  </div>

  <div v-else class="max-w-[1380px] mx-auto space-y-3">
    <!-- 二宝（三年级上）占位引导 -->
    <div v-if="data.current_student.curriculum_key !== 'sh-hujiao-8a'" class="space-y-4">
      <div class="hero-grad text-white rounded-2xl p-6 flex flex-wrap items-center gap-5 shadow-sm">
        <div class="text-5xl">{{ data.current_student.avatar }}</div>
        <div class="flex-1 min-w-[240px]">
          <div class="text-xs bg-white/15 inline-block px-2.5 py-0.5 rounded-full mb-2">
            {{ data.current_student.region }} · {{ data.current_student.textbook }} · {{ data.current_student.grade_term }}
          </div>
          <h1 class="text-xl font-bold">{{ data.current_student.name }} · 学习空间已就绪</h1>
          <p class="text-xs text-white/90 mt-1.5 leading-relaxed">
            当前已上线「八年级上语文 + 数学 + 英语 + 物理 + 化学」五科完整工作台。{{ data.current_student.grade_term }}已预留独立档案，拍照录错题现在就可以用。
          </p>
        </div>
        <button
          @click="emit('switch-student', data.students[0].id)"
          class="px-4 py-2.5 rounded-xl bg-white text-[#17261f] text-xs font-bold shadow hover:opacity-95 cursor-pointer"
        >
          切回八上五科工作台 →
        </button>
      </div>
      <div class="grid sm:grid-cols-3 gap-4">
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-4">
          <div class="font-bold text-sm">📷 拍照直传已可用</div>
          <p class="text-xs text-[#607268] mt-1.5 leading-relaxed">配置好家里本地 Qwen 4.0 接口后，现在就能拍错题自动识别。</p>
          <button @click="emit('open-upload')" class="mt-3 text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer">
            去试拍一张 →
          </button>
        </div>
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-4">
          <div class="font-bold text-sm">📚 多学段架构已打通</div>
          <p class="text-xs text-[#607268] mt-1.5 leading-relaxed">数据库已按地区/教材/年级学期隔离，未来开放小学+初中全科无需改架构。</p>
        </div>
        <div class="bg-white border border-[#dfe6e1] rounded-2xl p-4">
          <div class="font-bold text-sm">⚙ 家长自备 API</div>
          <p class="text-xs text-[#607268] mt-1.5 leading-relaxed">点右侧进入设置，填入你的 Qwen 4.0 地址与密钥即可测试连通。</p>
          <button @click="emit('navigate', 'settings')" class="mt-3 text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer">
            去配置 API →
          </button>
        </div>
      </div>
    </div>

    <!-- 八上五科主总览：顶部单行轻量控制条（去掉冗余数字胶囊），让手绘真卷首屏更靠上更沉浸 -->
    <template v-else>
      <div class="space-y-2.5">
        <div class="flex flex-wrap items-center gap-2">
          <!-- 视图切换：真卷地图 ⇄ 章节目录 -->
          <div class="inline-flex rounded-xl border border-[#dfe6e1] bg-white p-0.5 text-xs shadow-2xs">
            <button
              type="button"
              @click="setMapView('xray')"
              class="px-3 py-1 rounded-lg transition cursor-pointer flex items-center gap-1"
              :class="mapView === 'xray' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
            >
              <span>🗺️</span><span>期末真卷地图</span>
            </button>
            <button
              type="button"
              @click="setMapView('chapters')"
              class="px-3 py-1 rounded-lg transition cursor-pointer flex items-center gap-1"
              :class="mapView === 'chapters' ? 'bg-[#1f6f54] text-white font-semibold shadow-xs' : 'text-[#607268] hover:text-[#17261f]'"
            >
              <span>📋</span><span>按章节目录看</span>
            </button>
          </div>

          <!-- 考前今日 20 分钟清单（默认收起不占首屏，点一下原地展开打卡） -->
          <button
            v-if="dailyPlan"
            type="button"
            @click="dailyExpanded = !dailyExpanded"
            class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold transition cursor-pointer"
            :class="dailyExpanded ? 'bg-[#1f6f54] text-white' : 'bg-white text-[#14533c] border border-[#bfe0d0] hover:bg-[#eef6f2]'"
          >
            <span>🔥 考前 {{ dailyPlan.days_left }} 天 · 今日任务 {{ dailyPlan.done_count }}/{{ dailyPlan.total_count }}</span>
            <span class="text-[10px] opacity-85">{{ dailyExpanded ? '收起 ▴' : '展开 ▾' }}</span>
          </button>

          <div class="ml-auto flex items-center gap-2">
            <button
              @click="emit('open-report')"
              class="px-3 py-1.5 rounded-xl bg-amber-100 hover:bg-amber-200/80 border border-amber-300 text-[#451a03] text-xs font-bold cursor-pointer transition"
            >
              📊 本周复盘长图
            </button>
          </div>
        </div>

        <!-- 折叠态的「考前今日 20 分钟复习清单」，点上方胶囊即原地展开 -->
        <div v-if="dailyPlan && dailyExpanded" class="bg-white border border-[#dfe6e1] rounded-2xl p-3.5 shadow-xs space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div class="flex flex-wrap items-center gap-2">
              <span class="font-bold text-[#17261f]">今日 {{ dailyPlan.total_minutes }} 分钟精准补漏清单</span>
              <span v-if="dailyPlan.checkin_days > 0" class="text-[11px] px-2 py-0.5 rounded-full bg-amber-50 border border-amber-200 text-amber-800 font-semibold">
                🏅 累计打卡 {{ dailyPlan.checkin_days }} 天
              </span>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <template v-if="editingDate">
                <input
                  v-model="examDateInput"
                  type="date"
                  class="px-2 py-1 rounded-lg border border-[#dfe6e1] text-xs bg-[#f9faf9]"
                />
                <button @click="saveExamDate" class="px-2.5 py-1 rounded-lg bg-[#1f6f54] text-white font-semibold cursor-pointer">保存日期</button>
                <button @click="editingDate = false" class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] cursor-pointer">取消</button>
              </template>
              <button
                v-else
                @click="editingDate = true"
                class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-[#f9faf9] hover:border-[#1f6f54] text-[#607268] hover:text-[#1f6f54] cursor-pointer"
              >
                📅 {{ dailyPlan.exam_date_configured ? `期末日 ${dailyPlan.exam_date}` : '设定期末考试日' }}
              </button>
              <button
                @click="loadDailyPlan(true)"
                :disabled="loadingPlan"
                class="px-2.5 py-1 rounded-lg border border-[#dfe6e1] bg-white hover:border-[#1f6f54] text-[#1f6f54] font-semibold cursor-pointer"
              >
                {{ loadingPlan ? '编排中…' : '↻ 换一组今日任务' }}
              </button>
            </div>
          </div>

          <div class="h-1.5 w-full rounded-full bg-[#e8f0ec] overflow-hidden">
            <div
              class="h-full rounded-full bg-[#1f6f54] transition-all duration-300"
              :style="{ width: `${dailyPlan.total_count ? Math.round((dailyPlan.done_count / dailyPlan.total_count) * 100) : 0}%` }"
            ></div>
          </div>

          <div class="grid md:grid-cols-3 gap-3">
            <div
              v-for="item in dailyPlan.items"
              :key="item.id"
              class="p-3 rounded-xl border transition flex flex-col justify-between gap-2"
              :class="item.done ? 'bg-emerald-50/70 border-emerald-200' : 'bg-[#f9faf9] border-[#e6ece8] hover:border-[#1f6f54]'"
            >
              <div class="flex items-start gap-2.5">
                <button
                  @click="toggleTask(item)"
                  class="mt-0.5 w-5 h-5 rounded-md border flex items-center justify-center shrink-0 cursor-pointer transition text-xs font-bold"
                  :class="item.done ? 'bg-[#1f6f54] border-[#1f6f54] text-white' : 'bg-white border-[#b7c7be] hover:border-[#1f6f54]'"
                  :title="item.done ? '取消打卡' : '标记已完成'"
                >
                  {{ item.done ? '✓' : '' }}
                </button>
                <div class="min-w-0 flex-1">
                  <div class="text-xs font-bold leading-snug" :class="item.done ? 'line-through text-[#607268]' : 'text-[#17261f]'">
                    {{ item.title }}
                  </div>
                  <div class="text-[11px] text-[#607268] mt-1 leading-relaxed">{{ item.subtitle }}</div>
                </div>
              </div>
              <div class="flex items-center justify-between pt-1.5 border-t border-[#e6ece8]/80 text-[11px]">
                <span class="text-[#607268]">⏱ 约 {{ item.minutes }} 分钟</span>
                <button
                  @click="goTask(item)"
                  class="font-bold text-[#1f6f54] hover:underline cursor-pointer"
                >
                  {{ item.kind === 'kp' ? '去精讲 →' : item.kind === 'mistake' ? '去攻克错题 →' : item.kind === 'model' ? '看交互模型 →' : '去真题验懂 →' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 主舞台：首屏第一眼直出放大版「期末真卷手绘地图」 -->
      <ExamXrayMap
        v-if="mapView === 'xray'"
        :student-id="data.current_student.id"
        :subject="subject"
        @open-upload="emit('open-upload')"
        @jump-kp="(kp) => emit('jump-kp', kp)"
        @jump-mistake="(kp, mid) => emit('jump-mistake', kp, mid)"
        @jump-practice="(kp) => emit('jump-practice', kp)"
        @zoom-img="(u) => emit('zoom-img', u)"
        @open-license="emit('open-license')"
      />

      <!-- 视图 B：按章节目录两栏（保留原视图，并打通红标 N错 直达错题本筛选） -->
      <div v-else class="grid lg:grid-cols-3 gap-5">
        <div class="lg:col-span-2 bg-white border border-[#dfe6e1] rounded-2xl p-5">
          <div class="flex items-start justify-between gap-2 mb-3.5">
            <div class="min-w-0">
              <h2 class="text-base font-bold">本学期章节知识目录</h2>
              <p class="text-xs text-[#607268] mt-0.5">点考点文字进入精讲，点红色「N错 →」直接筛选本考点错题</p>
            </div>
            <button @click="emit('navigate', 'handbook')" class="text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer whitespace-nowrap shrink-0 mt-0.5">
              全部考点 →
            </button>
          </div>
          <div class="space-y-3.5">
            <div
              v-for="ch in data.chapters"
              :key="ch.chapter"
              class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9]"
            >
              <div class="flex items-start justify-between gap-2 mb-2">
                <span class="font-bold text-sm leading-snug">{{ ch.chapter }}</span>
                <span class="text-xs text-[#607268] whitespace-nowrap shrink-0 mt-0.5">已复习 {{ ch.read_count }} / {{ ch.kps.length }}</span>
              </div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="k in ch.kps"
                  :key="k.kp"
                  @click="emit('jump-kp', k.kp)"
                  class="text-xs px-2.5 py-1.5 rounded-lg border bg-white hover:border-[#1f6f54] flex items-center gap-1.5 transition cursor-pointer"
                  :class="k.mistake_count ? 'border-red-200' : (k.locked ? 'border-[#e6ece8] opacity-70' : 'border-[#dfe6e1]')"
                >
                  <span class="font-mono font-bold text-[#1f6f54]">{{ k.kp }}</span>
                  <span>{{ k.name }}</span>
                  <span v-if="k.locked" class="text-[11px] text-[#9aa8a0]" title="完整版解锁">🔒</span>
                  <span
                    v-else-if="k.mistake_count"
                    @click.stop="emit('jump-mistake', k.kp)"
                    title="点击直接查看本考点的错题"
                    class="px-1.5 py-0.2 rounded bg-red-50 hover:bg-red-600 text-red-600 hover:text-white text-[11px] font-semibold transition cursor-pointer"
                  >
                    {{ k.mistake_count }}错 →
                  </span>
                  <span v-else-if="k.is_read" class="text-emerald-600 font-bold">✓</span>
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- 右侧：快捷操作卡片 -->
        <div class="space-y-4">
          <div class="bg-white border border-[#dfe6e1] rounded-2xl p-5 space-y-3">
            <h2 class="text-base font-bold">推荐复习闭环</h2>
            <div class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
              <div class="text-xs font-bold text-[#1f6f54]">1. 看精讲 + 做对照真题</div>
              <div class="text-xs text-[#607268] mt-1">优先从必考高频考点入手，读透结构化精讲并用同类真题演练检验。</div>
              <button
                @click="emit('jump-kp', subject === '语文' ? '1.1' : (subject === '英语' ? '0.1' : (subject === '化学' ? '3.4' : (subject === '物理' ? '4.5' : (data.license?.activated ? '21.6' : '21.5')))))"
                class="mt-2 text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer"
              >
                {{ subject === '语文'
                  ? '去复习 1.1 18首必背古诗词默写 →'
                  : (subject === '英语'
                    ? '去复习 0.1 三单与五大时态 →'
                    : (subject === '化学'
                      ? '去复习 3.4 二氧化碳与四花实验 →'
                      : (subject === '物理'
                        ? '去复习 4.5 凸透镜成像规律 →'
                        : (data.license?.activated ? '去复习 21.6 韦达定理 →' : '立即体验 21.5 根的判别式 →')))) }}
              </button>
            </div>
            <div class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
              <div class="text-xs font-bold text-[#2563eb]">
                {{ subject === '语文' ? '2. 专题与写作工坊' : (subject === '英语' ? '2. 专项工坊与作文模板' : ((subject === '物理' || subject === '化学') ? '2. 实验与装置专项突破' : '2. 攻克压轴模型')) }}
              </div>
              <div class="text-xs text-[#607268] mt-1">
                {{ subject === '语文'
                  ? `${data.stats.model_total} 个上海统编新教材八上语文专题与写作工坊，含 18 首诗默写闯关、《红岩》人物图谱与 600 字一类卷升格台。`
                  : (subject === '英语'
                    ? `${data.stats.model_total} 个上海八上高频专项与期末作文工坊，含离线精听教练与 6 大主题高分模板。`
                    : ((subject === '物理' || subject === '化学')
                      ? `${data.stats.model_total} 个上海新教材八上高频实验专项，内嵌可拖动交互实验室，彻底吃透压轴实验题。`
                      : `${data.stats.model_total} 个上海新教材八上高频压轴模型，题干内嵌可拖动交互图解，攻克填空与解答压轴题。`)) }}
              </div>
              <button @click="emit('navigate', 'models')" class="mt-2 text-xs font-semibold text-[#2563eb] hover:underline cursor-pointer">
                {{ subject === '语文' ? '打开专题与写作工坊 →' : (subject === '英语' ? '打开专项与作文工坊 →' : ((subject === '物理' || subject === '化学') ? '打开实验专项突破 →' : '打开压轴模型图解 →')) }}
              </button>
            </div>
            <div class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
              <div class="text-xs font-bold text-[#dc2626]">3. 手机直拍录错题</div>
              <div class="text-xs text-[#607268] mt-1">拍完试卷直接上传，通过内置免配置通道或自备 API 识别并自动匹配同考法 3 题。</div>
              <div class="flex gap-2 mt-2.5">
                <button
                  @click="emit('open-upload')"
                  class="px-3 py-1.5 rounded-lg bg-[#1f6f54] text-white text-xs font-semibold cursor-pointer"
                >
                  📷 拍照 / 传卷
                </button>
                <button
                  @click="emit('navigate', 'settings')"
                  class="px-3 py-1.5 rounded-lg border border-[#dfe6e1] text-xs cursor-pointer hover:bg-[#e8f3ee]"
                >
                  {{ data.ai_status.configured ? '管理识卷通道' : '去配置 API' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
