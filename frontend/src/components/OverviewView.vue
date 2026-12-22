<script setup>
defineProps({
  data: Object,
})
const emit = defineEmits(['navigate', 'jump-kp', 'open-upload', 'open-license', 'switch-student'])
</script>

<template>
  <div v-if="data" class="max-w-6xl mx-auto space-y-5">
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
            当前 MVP 题库与知识点精讲先上线「八年级上数学」。{{ data.current_student.grade_term }}已预留独立档案，拍照录错题现在就可以用；原有三年级语数英手册会在下一阶段平滑迁入。
          </p>
        </div>
        <button
          @click="emit('switch-student', data.students[0].id)"
          class="px-4 py-2.5 rounded-xl bg-white text-[#17261f] text-xs font-bold shadow hover:opacity-95 cursor-pointer"
        >
          切回八上数学 MVP →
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

    <!-- 八上数学 MVP 主总览 -->
    <template v-else>
      <div class="hero-grad text-white rounded-2xl p-5 md:p-6 flex flex-wrap items-center gap-5 shadow-sm">
        <div class="flex-1 min-w-[260px]">
          <div class="inline-flex items-center gap-2 text-xs bg-white/15 px-3 py-1 rounded-full mb-2.5">
            <span>✨ {{ data.current_student.region }}{{ data.current_student.textbook }} · {{ data.current_student.grade_term }}数学</span>
            <span>·</span>
            <span>68 套真题驱动</span>
          </div>
          <h1 class="text-xl md:text-2xl font-bold leading-snug">
            先学透本学期 {{ data.stats.kp_total }} 个新教材考点，再对照真题题型演练，最后用错题本清零盲点
          </h1>
          <p class="text-xs md:text-sm text-white/90 mt-2 max-w-2xl">
            全程开启「八上不超纲护栏」：所有精讲、压轴图解与 AI 错因解析仅使用上海八上已学工具（全等、勾股、二次根式、一元二次方程）。
          </p>
        </div>
        <div class="flex flex-wrap gap-2.5">
          <button
            @click="emit('navigate', 'handbook')"
            class="px-4 py-2.5 rounded-xl bg-white text-[#17261f] text-xs font-bold shadow hover:opacity-95 cursor-pointer"
          >
            📖 进入知识点精讲
          </button>
          <button
            @click="emit('navigate', 'models')"
            class="px-4 py-2.5 rounded-xl bg-white/15 border border-white/30 text-white text-xs font-semibold hover:bg-white/25 cursor-pointer"
          >
            📐 {{ data.stats.model_total }} 个压轴模型图解
          </button>
        </div>
      </div>

      <!-- 4 个核心数字卡 -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
        <button
          @click="emit('navigate', 'handbook')"
          class="text-left bg-white border border-[#dfe6e1] hover:border-[#1f6f54] rounded-2xl p-4 transition cursor-pointer"
        >
          <div class="text-xs text-[#607268]">本学期知识点精讲</div>
          <div class="text-2xl font-bold text-[#1f6f54] mt-1">{{ data.stats.kp_total }} 个</div>
          <div class="text-xs text-[#607268] mt-1">已补齐 19.1/19.7/20.6/21.6 · 已学 {{ data.stats.kp_read }} 个</div>
        </button>

        <button
          @click="emit('navigate', 'models')"
          class="text-left bg-white border border-[#dfe6e1] hover:border-[#2563eb] rounded-2xl p-4 transition cursor-pointer"
        >
          <div class="text-xs text-[#607268]">压轴专题模型</div>
          <div class="text-2xl font-bold text-[#2563eb] mt-1">{{ data.stats.model_total }} 个</div>
          <div class="text-xs text-[#607268] mt-1">{{ data.stats.model_total * 3 }} 道全对板题型零超纲详解 + 交互图解</div>
        </button>

        <button
          @click="emit('navigate', 'practice')"
          class="text-left bg-white border border-[#dfe6e1] hover:border-[#d97706] rounded-2xl p-4 transition cursor-pointer"
        >
          <div class="text-xs text-[#607268]">上海历年真题库</div>
          <div class="text-2xl font-bold text-[#d97706] mt-1">{{ data.stats.question_total.toLocaleString() }} 题</div>
          <div class="text-xs text-[#607268] mt-1">按题位/考点分页刷 · 已打卡 {{ data.stats.question_done }} 题</div>
        </button>

        <button
          @click="emit('navigate', 'mistakes')"
          class="text-left bg-white border border-[#dfe6e1] hover:border-[#dc2626] rounded-2xl p-4 transition cursor-pointer"
        >
          <div class="text-xs text-[#607268]">错题攻克</div>
          <div class="text-2xl font-bold text-[#dc2626] mt-1">{{ data.stats.mistake_pending }} 待通关</div>
          <div class="text-xs text-[#607268] mt-1">共 {{ data.stats.mistake_total }} 张卡 · 已通关 {{ data.stats.mistake_passed }} 张</div>
        </button>
      </div>

      <!-- 主两栏：本学期章节地图 + 快捷入口 -->
      <div class="grid lg:grid-cols-3 gap-5">
        <div class="lg:col-span-2 bg-white border border-[#dfe6e1] rounded-2xl p-5">
          <div class="flex items-center justify-between mb-4">
            <div>
              <h2 class="text-base font-bold">本学期知识复习地图</h2>
              <p class="text-xs text-[#607268] mt-0.5">点击任意考点，直接进入「知识点精讲 + 历年真题同屏对照」</p>
            </div>
            <button @click="emit('navigate', 'handbook')" class="text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer">
              全部考点 →
            </button>
          </div>

          <div class="space-y-3.5">
            <div
              v-for="ch in data.chapters"
              :key="ch.chapter"
              class="p-3.5 rounded-xl border border-[#e6ece8] bg-[#f9faf9]"
            >
              <div class="flex items-center justify-between mb-2">
                <span class="font-bold text-sm">{{ ch.chapter }}</span>
                <span class="text-xs text-[#607268]">已复习 {{ ch.read_count }} / {{ ch.kps.length }}</span>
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
                  <span v-else-if="k.mistake_count" class="px-1.5 py-0.2 rounded bg-red-50 text-red-600 text-[11px] font-semibold">
                    {{ k.mistake_count }}错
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
              <div class="text-xs text-[#607268] mt-1">优先从必考高频考点入手，读透 8 块精讲结构并用同类真题演练检验。</div>
              <button @click="emit('jump-kp', data.license?.activated ? '21.6' : '21.5')" class="mt-2 text-xs font-semibold text-[#1f6f54] hover:underline cursor-pointer">
                {{ data.license?.activated ? '去复习 21.6 韦达定理 →' : '立即体验 21.5 根的判别式 →' }}
              </button>
            </div>
            <div class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
              <div class="text-xs font-bold text-[#2563eb]">2. 攻克压轴模型</div>
              <div class="text-xs text-[#607268] mt-1">{{ data.stats.model_total }} 个上海新教材八上高频压轴模型，题干内嵌可拖动交互图解，攻克填空与解答压轴题。</div>
              <button @click="emit('navigate', 'models')" class="mt-2 text-xs font-semibold text-[#2563eb] hover:underline cursor-pointer">
                打开压轴模型图解 →
              </button>
            </div>
            <div class="p-3 rounded-xl bg-[#f9faf9] border border-[#e6ece8]">
              <div class="text-xs font-bold text-[#dc2626]">3. 手机直拍录错题</div>
              <div class="text-xs text-[#607268] mt-1">拍完试卷直接上传，通过你自备的 Qwen 4.0 接口识别并自动匹配同考法 3 题。</div>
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
                  {{ data.ai_status.configured ? '管理 BYOK 接口' : '去配置 Qwen 4.0' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
