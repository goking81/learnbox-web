# -*- coding: utf-8 -*-
"""生成 100% 版权清白的上海 2025–2026 新教材八上化学期末仿真样卷扫描图（4 页）：
frontend/public/exam-xray/sh8a_chem_p1.jpg ~ sh8a_chem_p4.jpg

特点：
1. 100% 原创自排仿真试卷，零第三方水印、零版权风险；
2. 完整复刻上海 2025–2026 新八上化学「四大真实情境主题大题」格局（100 分 / 60 分钟）：
   - P1：一、古法海水制盐与厨房化学（22 分）—— 变化性质 / 化学语言 / 电子天平与量筒 / 粗盐提纯 / 垃圾分类
   - P2：二、空气奥秘与微型 AQI 检测站（26 分）—— 空气组成 / 红磷测氧与压强传感器曲线 / 铜粉改良 / AQI 污染物
   - P3：三、氧气、二氧化碳与双碳循环（26 分）—— 燃烧现象 / 蜡烛探究 / 高低蜡烛 / 四朵石蕊纸花 / 碳中和
   - P4：四、气体实验室制取与便携供氧器（26 分）—— H₂O₂ & KClO₃ 制氧 / 催化剂验证 / 制 CO₂ / 多孔隔板 / 万能瓶 / 便携供氧器
3. 模拟微暖纸张打印扫描质感，完美契合 ExamXrayMap.vue 立体手绘批注地图！
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "frontend" / "public" / "exam-xray"
TMP_DIR = ROOT / "build_desktop" / "tmp" / "chem_xray_html"

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

BASE_CSS = r"""
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 960px; height: 1358px;
  background: #fbfaf5;
  background-image: radial-gradient(rgba(120,105,80,0.035) 1px, transparent 0);
  background-size: 16px 16px;
  color: #161616;
  font-family: "SimSun", "STSong", "Songti SC", serif;
  padding: 54px 62px 50px;
  line-height: 1.72;
  font-size: 17px;
  position: relative;
}
.head-title { text-align: center; font-size: 22.5px; font-weight: 900; letter-spacing: 1px; margin-bottom: 5px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.head-sub { text-align: center; font-size: 13.8px; color: #333; margin-bottom: 14px; padding-bottom: 9px; border-bottom: 2px solid #222; }
.sec-h { font-size: 18.5px; font-weight: 800; margin: 12px 0 8px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.q-block { padding: 9px 8px; margin-bottom: 8px; }
.q-num { font-weight: 800; }
.opts { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 18px; margin-top: 5px; padding-left: 16px; font-size: 16px; }
.fig-row { display: flex; justify-content: center; gap: 22px; margin: 10px 0 6px; align-items: center; }
.tbl { width: 92%; margin: 9px auto; border-collapse: collapse; font-size: 15px; text-align: center; }
.tbl th, .tbl td { border: 1.2px solid #222; padding: 5px 8px; }
.tbl th { background: #f2efe6; font-weight: 700; }
sub { font-size: 0.72em; vertical-align: -0.22em; }
.footer { position: absolute; bottom: 24px; left: 0; right: 0; text-align: center; font-size: 13.5px; color: #555; }
"""

PAGES_HTML = [
    # ==================== Page 1: 主题一 · 古法海水制盐与厨房化学 (22分) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="head-title">2025 学年第一学期上海市八年级期末学业评价化学试卷（样卷）</div>
    <div class="head-sub">（上海沪教新教材专题 1~3 · 四大情境主题卷 · 满分 100 分 · 时间 60 分钟 · 零超纲）</div>

    <div class="sec-h">一、古法海水制盐与厨房化学（共 22 分）</div>

    <div class="q-block" style="min-height:200px;">
      <div><span class="q-num">1. 物质的变化、性质与生活垃圾分类（6 分）</span></div>
      <div>（1）崇明古法晒盐经历“纳潮 → 日晒结晶 → 提纯”，其中日晒使海水析出粗盐晶体属于 ________ 变化；厨房中米酒发酵、铁锅生锈属于 ________ 变化；食盐易溶于水属于食盐的 ________（选填“物理”或“化学”）性质。</div>
      <div>（2）按《上海市生活垃圾管理条例》，洗净的空塑料盐罐应投入 ________ 桶，厨余茶叶渣应投入 ________ 桶，废旧含汞体温计属于 ________ 垃圾。</div>
    </div>

    <div class="q-block" style="min-height:190px;">
      <div><span class="q-num">2. 通用化学语言与纯净物/混合物辨析（5 分）</span></div>
      <div>（1）精盐主要成分氯化钠的化学式为 NaCl，由 ________ 和 ________ 两种元素组成；元素符号书写遵循“一大二小”，写出钙、氯、铜的元素符号：________、________、________。</div>
      <div>（2）下列物质中属于【纯净物】的是（　　）</div>
      <div class="opts">
        <div>A. 洁净的空气</div><div>B. 冰水混合物</div>
        <div>C. 粗盐</div><div>D. 澄清石灰水</div>
      </div>
    </div>

    <div class="q-block" style="min-height:225px;">
      <div><span class="q-num">3. 常见仪器、电子天平与量筒定量操作（5 分）</span></div>
      <div>（1）用电子天平称取 5.0 g 粗盐：开机调零放称量纸后，必须先按 ________ 键再加粗盐；盛放固体粗盐的试剂瓶是 ________（选填“广口瓶”或“细口瓶”）。</div>
      <div>（2）量取 20 mL 蒸馏水溶解粗盐，应选用 ________ mL 量筒，接近刻度时改用 ________ 滴加；若【仰视】凹液面最低处读到 20 mL，实际量得的水 ________（选填“大于”“小于”或“等于”）20 mL。</div>
    </div>

    <div class="q-block" style="min-height:365px;">
      <div><span class="q-num">4. 粗盐中难溶性杂质的去除与产率分析（6 分）</span></div>
      <div class="fig-row">
        <svg viewBox="0 0 470 150" width="460" height="146" style="border:1px solid #d5cfc2;background:#fff;">
          <!-- Left: Filtration -->
          <line x1="36" y1="18" x2="36" y2="136" stroke="#222" stroke-width="3"/>
          <line x1="20" y1="136" x2="88" y2="136" stroke="#222" stroke-width="3"/>
          <line x1="36" y1="74" x2="108" y2="74" stroke="#222" stroke-width="2"/>
          <polygon points="88,52 138,52 117,84 109,84" fill="#fff" stroke="#222" stroke-width="1.8"/>
          <line x1="113" y1="84" x2="113" y2="108" stroke="#222" stroke-width="2"/>
          <line x1="158" y1="24" x2="106" y2="66" stroke="#222" stroke-width="2"/>
          <rect x="90" y="96" width="52" height="38" fill="#f7f7f7" stroke="#222" stroke-width="1.6"/>
          <text x="113" y="147" text-anchor="middle" font-size="12">图甲 · 过滤操作</text>
          <!-- Right: Evaporation -->
          <line x1="264" y1="18" x2="264" y2="136" stroke="#222" stroke-width="3"/>
          <line x1="246" y1="136" x2="324" y2="136" stroke="#222" stroke-width="3"/>
          <line x1="264" y1="72" x2="378" y2="72" stroke="#222" stroke-width="2"/>
          <path d="M 314 56 Q 346 84 378 56 Z" fill="#fff" stroke="#222" stroke-width="1.8"/>
          <line x1="346" y1="26" x2="356" y2="68" stroke="#222" stroke-width="2"/>
          <path d="M 339 98 Q 346 78 353 98 Z" fill="#e5e7eb" stroke="#222" stroke-width="1.3"/>
          <rect x="328" y="100" width="36" height="28" rx="4" fill="#fff" stroke="#222" stroke-width="1.6"/>
          <text x="346" y="147" text-anchor="middle" font-size="12">图乙 · 蒸发结晶</text>
          <text x="414" y="64" font-size="11.5">① 蒸发皿</text>
          <text x="414" y="86" font-size="11.5">② 玻璃棒</text>
        </svg>
      </div>
      <div>（1）图甲过滤中玻璃棒的作用是 ________，下端应轻靠在 ________ 一侧；若滤液仍浑浊，写出一条原因：________。</div>
      <div>（2）图乙蒸发中玻璃棒不断搅拌以防止 ________；待蒸发皿中 ________ 时停止加热，利用余热蒸干；精盐仍属于 ________（选填“纯净物”或“混合物”）。</div>
      <div>（3）下列操作会导致精盐产率【偏低】的是（不定项）（　　）A. 滤纸破损  B. 粗盐未充分溶解  C. 蒸发时液滴飞溅  D. 未蒸干即称量</div>
    </div>

    <div class="footer">上海新八上化学期末样卷 · 第 1 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 2: 主题二 · 空气奥秘与微型 AQI 检测站 (26分) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">二、空气的组成、氧气含量测定与微型 AQI 检测站（共 26 分）</div>

    <div class="q-block" style="min-height:220px;">
      <div><span class="q-num">5. 空气成分（体积分数）与氮气/稀有气体用途（8 分）</span></div>
      <div>（1）法国化学家 ________ 最早通过定量实验得出空气由氮气和氧气组成；按【体积分数】计，空气中氮气约占 ________%，氧气约占 ________%，稀有气体约占 0.94%。</div>
      <div>（2）食品包装袋中充入氮气防腐利用了氮气 ________ 的化学性质；稀有气体通电发出不同颜色的光用于霓虹灯，体现的是 ________（选填“物理”或“化学”）性质；饼干露置空气中变软证明空气含 ________（填化学式）。</div>
    </div>

    <div class="q-block" style="min-height:240px;">
      <div><span class="q-num">6. 微型空气质量检测站与 AQI 数据解读（6 分）</span></div>
      <div>某日上海空气质量日报显示 AQI = 36（优），首要污染物为 PM<sub>2.5</sub>。</div>
      <div>（1）AQI 数值越 ________（选填“大”或“小”），空气质量越好；下列物质中【不计入】空气质量监测污染物的是（　　）</div>
      <div class="opts">
        <div>A. 二氧化硫（SO<sub>2</sub>）</div><div>B. 二氧化碳（CO<sub>2</sub>）</div>
        <div>C. 二氧化氮（NO<sub>2</sub>）</div><div>D. 一氧化碳（CO）</div>
      </div>
      <div>（2）请写出一条改善城市空气质量、降低 PM<sub>2.5</sub> 浓度的合理措施：________________。</div>
    </div>

    <div class="q-block" style="min-height:580px;">
      <div><span class="q-num">7. 红磷测氧与数字化压强传感器曲线（12 分）</span></div>
      <div>小组用图丙密闭装置及压强传感器测定空气中氧气含量，得到图丁压强-时间曲线。</div>
      <div class="fig-row">
        <svg viewBox="0 0 510 175" width="500" height="170" style="border:1px solid #d5cfc2;background:#fff;">
          <!-- Bottle -->
          <rect x="28" y="42" width="84" height="106" rx="8" fill="#f8fbff" stroke="#222" stroke-width="2"/>
          <rect x="48" y="28" width="44" height="16" rx="3" fill="#d6d3d1" stroke="#222" stroke-width="1.5"/>
          <rect x="30" y="124" width="80" height="22" fill="#dbeafe"/>
          <line x1="28" y1="124" x2="42" y2="124" stroke="#222" stroke-width="1.5"/>
          <line x1="28" y1="104" x2="40" y2="104" stroke="#444" stroke-width="1"/>
          <line x1="28" y1="84" x2="40" y2="84" stroke="#444" stroke-width="1"/>
          <line x1="28" y1="64" x2="40" y2="64" stroke="#444" stroke-width="1"/>
          <line x1="70" y1="44" x2="70" y2="98" stroke="#222" stroke-width="2"/>
          <circle cx="70" cy="98" r="6" fill="#555"/>
          <path d="M 82 28 L 82 14 L 154 14 L 154 128" fill="none" stroke="#222" stroke-width="2"/>
          <rect x="114" y="9" width="16" height="10" fill="#fff" stroke="#222" stroke-width="1.5"/>
          <rect x="132" y="92" width="52" height="56" fill="#eff6ff" stroke="#222" stroke-width="1.8"/>
          <text x="106" y="166" text-anchor="middle" font-size="12">图丙 · 红磷测氧装置</text>
          <!-- Pressure Graph -->
          <line x1="234" y1="142" x2="486" y2="142" stroke="#222" stroke-width="1.8"/>
          <line x1="234" y1="142" x2="234" y2="20" stroke="#222" stroke-width="1.8"/>
          <text x="478" y="158" font-size="11">时间 t</text>
          <text x="206" y="28" font-size="11">压强</text>
          <line x1="234" y1="84" x2="480" y2="84" stroke="#999" stroke-dasharray="4 3"/>
          <text x="228" y="88" text-anchor="end" font-size="11">p₀</text>
          <path d="M 236 84 L 268 84 Q 294 28 312 38 Q 348 112 396 124 L 428 124 L 440 84 L 478 84" fill="none" stroke="#222" stroke-width="2.4"/>
          <circle cx="268" cy="84" r="3" fill="#222"/><text x="262" y="76" font-size="11" font-weight="700">A</text>
          <circle cx="304" cy="34" r="3.5" fill="#222"/><text x="308" y="30" font-size="11" font-weight="700">B</text>
          <circle cx="396" cy="124" r="3" fill="#222"/><text x="392" y="116" font-size="11" font-weight="700">C</text>
          <circle cx="428" cy="124" r="3.5" fill="#222"/><text x="424" y="138" font-size="11" font-weight="700">D</text>
          <circle cx="440" cy="84" r="3" fill="#222"/><text x="444" y="76" font-size="11" font-weight="700">E</text>
          <text x="360" y="166" text-anchor="middle" font-size="12">图丁 · 集气瓶内压强曲线</text>
        </svg>
      </div>
      <div>（1）红磷燃烧产生大量 ________，写出文字表达式：________________________；集气瓶底预先留少量水的作用是 ________________。</div>
      <div>（2）图丁 AB 段压强先急剧上升的原因是 ________________；打开止水夹的操作对应图中的 ________ 点；冷却后水倒吸约占原空气体积的 ________。</div>
      <div>（3）能否直接用木炭或铁丝代替红磷？分别说明理由：木炭 ________；铁丝 ________。</div>
      <div>（4）若测得结果明显【小于】1/5，写出一条原因：________；若结果【大于】1/5，写出一条原因：________。</div>
    </div>

    <div class="footer">上海新八上化学期末样卷 · 第 2 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 3: 主题三 · 氧气、二氧化碳性质与双碳循环 (26分) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">三、氧气、二氧化碳的性质及自然界氧/碳循环（共 26 分）</div>

    <div class="q-block" style="min-height:280px;">
      <div><span class="q-num">8. 氧气的性质、常见燃烧现象与瓶底水对比（9 分）</span></div>
      <div>（1）下列实验现象描述【完全正确】的是（　　）</div>
      <div class="opts">
        <div>A. 铁丝在氧气中剧烈燃烧，生成四氧化三铁</div><div>B. 硫在氧气中发出明亮蓝紫色火焰</div>
        <div>C. 红磷燃烧产生大量白雾</div><div>D. 液氧作火箭燃料体现可燃性</div>
      </div>
      <div>（2）细铁丝在氧气中燃烧，铁丝绕成螺旋状的目的是 ________，待下端火柴 ________ 时伸入集气瓶；瓶底留少量水或细沙是为了 ________，写出该反应的文字表达式：________________________。</div>
      <div>（3）硫在氧气中燃烧瓶底也留少量水，该水 ________（选填“能”或“不能”）用细沙代替，理由是 ________________。</div>
    </div>

    <div class="q-block" style="min-height:255px;">
      <div><span class="q-num">9. 蜡烛燃烧与控制变量对照探究（7 分）</span></div>
      <div>（1）将火柴梗平放蜡烛火焰中约 1 s，与 ________ 接触处最先碳化；吹灭蜡烛瞬间冒出一缕白烟，用火柴靠近白烟能重新点燃蜡烛，说明白烟主要成分是 ________，具有 ________ 性。</div>
      <div>（2）向收集蜡烛燃烧气体的锥形瓶与装有室内空气的空锥形瓶中分别加澄清石灰水振荡，设置“室内空气”组的目的是 ________________。</div>
      <div>（3）探究维 C 泡腾片溶解速率时，要验证“温度”对速率的影响，须保持泡腾片质量、颗粒大小与 ________ 完全相同。</div>
    </div>

    <div class="q-block" style="min-height:500px;">
      <div><span class="q-num">10. 二氧化碳性质四连击与“碳中和”循环（10 分）</span></div>
      <div class="fig-row">
        <svg viewBox="0 0 510 155" width="500" height="150" style="border:1px solid #d5cfc2;background:#fff;">
          <!-- Step candles -->
          <rect x="28" y="38" width="96" height="94" fill="#fafafa" stroke="#222" stroke-width="2"/>
          <rect x="48" y="76" width="12" height="54" fill="#fff" stroke="#222" stroke-width="1.4"/>
          <ellipse cx="54" cy="68" rx="4" ry="8" fill="#cbd5e1" stroke="#222"/>
          <rect x="86" y="102" width="12" height="28" fill="#fff" stroke="#222" stroke-width="1.4"/>
          <line x1="92" y1="95" x2="92" y2="102" stroke="#222" stroke-width="1.5"/>
          <text x="92" y="90" text-anchor="middle" font-size="10">先灭</text>
          <text x="76" y="146" text-anchor="middle" font-size="11.5">图戊 · 高低蜡烛</text>
          <!-- 4 litmus flowers -->
          <g transform="translate(158,20)">
            <rect x="0" y="12" width="70" height="104" rx="5" fill="#fff" stroke="#222" stroke-width="1.5"/>
            <text x="35" y="30" text-anchor="middle" font-size="11" font-weight="700">① 喷醋酸</text>
            <circle cx="35" cy="70" r="14" fill="#e5e7eb" stroke="#222"/>
            <text x="35" y="104" text-anchor="middle" font-size="11">变红</text>

            <rect x="82" y="12" width="70" height="104" rx="5" fill="#fff" stroke="#222" stroke-width="1.5"/>
            <text x="117" y="30" text-anchor="middle" font-size="11" font-weight="700">② 喷纯水</text>
            <circle cx="117" cy="70" r="14" fill="#f3f4f6" stroke="#222"/>
            <text x="117" y="104" text-anchor="middle" font-size="11">仍紫</text>

            <rect x="164" y="12" width="76" height="104" rx="5" fill="#fff" stroke="#222" stroke-width="1.5"/>
            <text x="202" y="30" text-anchor="middle" font-size="11" font-weight="700">③ 干入CO₂</text>
            <circle cx="202" cy="70" r="14" fill="#f3f4f6" stroke="#222"/>
            <text x="202" y="104" text-anchor="middle" font-size="11">仍紫</text>

            <rect x="252" y="12" width="84" height="104" rx="5" fill="#fff" stroke="#222" stroke-width="1.5"/>
            <text x="294" y="30" text-anchor="middle" font-size="11" font-weight="700">④ 湿入CO₂</text>
            <circle cx="294" cy="70" r="14" fill="#e5e7eb" stroke="#222"/>
            <text x="294" y="104" text-anchor="middle" font-size="11">变红→热回紫</text>
            <text x="168" y="130" text-anchor="middle" font-size="11.5">图己 · 四朵紫色石蕊干燥纸花对照实验</text>
          </g>
        </svg>
      </div>
      <div>（1）图戊倾倒 CO₂ 后观察到蜡烛自下而上依次熄灭，同时证明 CO₂ 的物理性质是 ________，化学性质是 ________。</div>
      <div>（2）图己 ①–④ 对比证明使紫色石蕊变红的物质是 ________（填名称），将第 ④ 朵变红纸花吹热风后恢复紫色，写出分解文字表达式：________________________。</div>
      <div>（3）检验 CO₂ 唯一标准试剂是 ________，反应现象为 ________；干冰升华制冷属于 ________ 变化；自然界中绿色植物通过 ________ 作用吸收 CO₂ 释放 O₂，助力“碳中和”。</div>
    </div>

    <div class="footer">上海新八上化学期末样卷 · 第 3 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 4: 主题四 · 气体实验室制取与便携供氧器 (26分) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">四、气体实验室制取、万能瓶与跨学科便携供氧器（共 26 分）</div>

    <div class="q-block" style="min-height:245px;">
      <div><span class="q-num">11. 氧气制取原理、催化剂验证与工业制氧（8 分）</span></div>
      <div>（1）写出上海新教材实验室制取氧气的两种文字表达式：分解过氧化氢：________________________；加热氯酸钾：________________________；工业分离液态空气制氧利用液氮与液氧 ________ 不同，属于 ________ 变化。</div>
      <div>（2）证明氧化铜（CuO）可作 H₂O₂ 分解催化剂，除了对比加/不加 CuO 的冒泡速率外，还须验证反应前后 CuO 的 ________ 和 ________ 均不发生改变；加入催化剂 ________（选填“能”或“不能”）增加最终生成氧气的总质量。</div>
    </div>

    <div class="q-block" style="min-height:465px;">
      <div><span class="q-num">12. 气体发生/收集装置选配、制 CO₂ 与万能多功能瓶（10 分）</span></div>
      <div class="fig-row">
        <svg viewBox="0 0 510 160" width="500" height="155" style="border:1px solid #d5cfc2;background:#fff;">
          <!-- A: solid heat -->
          <g transform="translate(18,16)">
            <rect x="6" y="42" width="76" height="18" rx="8" transform="rotate(10 44 51)" fill="#fff" stroke="#222" stroke-width="1.8"/>
            <path d="M 82 54 L 98 54 L 98 30" fill="none" stroke="#222" stroke-width="1.8"/>
            <rect x="26" y="92" width="32" height="24" rx="4" fill="#fff" stroke="#222" stroke-width="1.6"/>
            <text x="50" y="136" text-anchor="middle" font-size="12" font-weight="700">A 固固加热</text>
          </g>
          <!-- B: porous plate -->
          <g transform="translate(148,14)">
            <rect x="22" y="26" width="54" height="84" rx="14" fill="#fff" stroke="#222" stroke-width="1.8"/>
            <line x1="24" y1="76" x2="74" y2="76" stroke="#222" stroke-width="2" stroke-dasharray="4 3"/>
            <circle cx="38" cy="70" r="4" fill="#888"/><circle cx="50" cy="70" r="4" fill="#666"/><circle cx="62" cy="70" r="4" fill="#888"/>
            <line x1="40" y1="10" x2="40" y2="98" stroke="#222" stroke-width="2.4"/>
            <path d="M 60 26 L 60 16 L 98 16" fill="none" stroke="#222" stroke-width="2"/>
            <rect x="74" y="11" width="12" height="10" fill="#fff" stroke="#222" stroke-width="1.5"/>
            <text x="54" y="138" text-anchor="middle" font-size="12" font-weight="700">B 多孔隔板</text>
          </g>
          <!-- C: multi-function bottle -->
          <g transform="translate(278,14)">
            <rect x="26" y="34" width="78" height="76" rx="10" fill="#fff" stroke="#222" stroke-width="1.8"/>
            <rect x="46" y="22" width="38" height="14" rx="2" fill="#d6d3d1" stroke="#222" stroke-width="1.4"/>
            <path d="M 8 18 L 56 18 L 56 98" fill="none" stroke="#222" stroke-width="2.2"/>
            <path d="M 74 48 L 74 18 L 118 18" fill="none" stroke="#222" stroke-width="2.2"/>
            <text x="8" y="14" font-size="11.5" font-weight="700">a</text>
            <text x="112" y="14" font-size="11.5" font-weight="700">b</text>
            <text x="65" y="138" text-anchor="middle" font-size="12" font-weight="700">C 万能瓶</text>
          </g>
          <!-- D: dual O2 generator -->
          <g transform="translate(410,16)">
            <rect x="2" y="34" width="36" height="74" rx="6" fill="#fff" stroke="#222" stroke-width="1.6"/>
            <rect x="52" y="34" width="36" height="74" rx="6" fill="#eef6ff" stroke="#222" stroke-width="1.6"/>
            <path d="M 24 34 L 24 14 L 66 14 L 66 94" fill="none" stroke="#222" stroke-width="1.8"/>
            <path d="M 78 52 L 78 14 L 94 14" fill="none" stroke="#222" stroke-width="1.8"/>
            <text x="20" y="76" text-anchor="middle" font-size="10">反应</text>
            <text x="70" y="76" text-anchor="middle" font-size="10">加湿</text>
            <text x="45" y="136" text-anchor="middle" font-size="12" font-weight="700">D 供氧器</text>
          </g>
        </svg>
      </div>
      <div>（1）实验室制取 CO₂ 选用的药品是块状大理石和 ________（不选稀硫酸的原因：________________________）；若用装置 B 制 CO₂，关闭止水夹后反应立刻停止的原理是 ________________。</div>
      <div>（2）用装置 A 加热制氧气并用排水法收集，结束时必须先 ________，再熄灭酒精灯，以防 ________。</div>
      <div>（3）用万能瓶 C：① 空瓶正放收集 CO₂ 气体从 ________ 口进，燃着木条放 ________ 口验满；② 装满水排水收集 O₂ 从 ________ 口进；③ 装半瓶石灰水检验 CO₂ 从 ________ 口进。</div>
    </div>

    <div class="q-block" style="min-height:245px;">
      <div><span class="q-num">13. 跨学科实践：便携式简易供氧器设计评价（8 分）</span></div>
      <div>如图 D 便携供氧器，反应仓加入固体过碳酸钠（遇水产生 H₂O₂）与二氧化锰，加湿过滤仓装入适量纯净水。</div>
      <div>（1）写出加湿过滤仓中水的三项主要作用：① ________________；② ________________；③ ________________。</div>
      <div>（2）相比加热氯酸钾或携液态双氧水，户外急救选用固体过碳酸钠 + 二氧化锰的一条优点是 ________________；若冬季水温过低产氧偏慢，可采取的改进措施是 ________________。</div>
    </div>

    <div class="footer">上海新八上化学期末样卷 · 第 4 页（共 4 页）</div>
    </body></html>""",
]


def main() -> None:
    browser = next((p for p in EDGE_PATHS if os.path.exists(p)), None)
    if not browser:
        raise RuntimeError("未找到 Edge/Chrome 可执行文件用于渲染化学仿真样卷！")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    profile_dir = Path(tempfile.gettempdir()) / "edge_chem_xray_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)

    for idx, html in enumerate(PAGES_HTML, 1):
        hp = TMP_DIR / f"sh8a_chem_p{idx}.html"
        png_p = TMP_DIR / f"sh8a_chem_p{idx}.png"
        jpg_p = OUT_DIR / f"sh8a_chem_p{idx}.jpg"
        hp.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                f"--user-data-dir={profile_dir}",
                "--hide-scrollbars",
                "--window-size=960,1358",
                "--force-device-scale-factor=1.5",
                f"--screenshot={png_p}",
                hp.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(png_p).convert("RGB")
        im.save(jpg_p, "JPEG", quality=88, optimize=True)
        print(f"[OK] Rendered {jpg_p.name}: {im.size[0]}x{im.size[1]} ({jpg_p.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()
