# -*- coding: utf-8 -*-
"""生成 100% 版权清白的上海 2025–2026 新教改八上物理期末仿真样卷扫描图（4 页）：
frontend/public/exam-xray/sh8a_phy_p1.jpg ~ sh8a_phy_p4.jpg

特点：
1. 100% 原创自排仿真试卷，零第三方水印、零版权风险；
2. 完整遵循上海 2025–2026 新教改「一、学科基础 + 二、学科综合」情境格局，内含矢量光路图、凸透镜光具座图、受力图与 s-t 图像；
3. 模拟真实打印试卷微暖纸张纤维与扫描质感，完美契合 ExamXrayMap.vue 立体手绘批注地图！
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "frontend" / "public" / "exam-xray"
TMP_DIR = ROOT / "build_desktop" / "tmp" / "phy_xray_html"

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
  padding: 58px 64px 52px;
  line-height: 1.72;
  font-size: 17.5px;
  position: relative;
}
.head-title { text-align: center; font-size: 23px; font-weight: 900; letter-spacing: 1px; margin-bottom: 6px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.head-sub { text-align: center; font-size: 14px; color: #333; margin-bottom: 14px; padding-bottom: 10px; border-bottom: 2px solid #222; }
.sec-h { font-size: 19px; font-weight: 800; margin: 14px 0 8px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.q-block { padding: 10px 8px; margin-bottom: 8px; }
.q-num { font-weight: 800; }
.opts { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 18px; margin-top: 5px; padding-left: 16px; font-size: 16.5px; }
.fig-row { display: flex; justify-content: center; margin: 10px 0 4px; }
.tbl { width: 92%; margin: 10px auto; border-collapse: collapse; font-size: 15.5px; text-align: center; }
.tbl th, .tbl td { border: 1.2px solid #222; padding: 5px 8px; }
.tbl th { background: #f2efe6; font-weight: 700; }
.footer { position: absolute; bottom: 26px; left: 0; right: 0; text-align: center; font-size: 13.5px; color: #555; }
"""

PAGES_HTML = [
    # ==================== Page 1: 学科基础 #1 - #4 ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="head-title">2025 学年第一学期上海市八年级期末学业评价物理试卷（样卷）</div>
    <div class="head-sub">（沪科版五四制新教材 · 满分 100 分 · 测试时间 60 分钟 · 严锁八上 5 章零超纲）</div>

    <div class="sec-h">一、学科基础（情境串题 · 本大题共 60 分）</div>

    <div class="q-block" style="min-height:215px;">
      <div><span class="q-num">1. 古诗词与古法音乐会里的声光现象（10 分）</span></div>
      <div>（1）“潭清疑水浅”是由于光从水中斜射入空气时发生光的 ________ 形成的；水面映出的岸边垂柳倒影属于光的 ________ 现象；树荫下地面的圆形光斑是太阳的 ________（选填“实像”或“虚像”）。</div>
      <div>（2）古法音乐会上，观众闭上眼睛也能分辨出古筝和竹笛，依据的是两种乐器发出声音的 ________ 不同；用力拨动古筝琴弦，琴声的 ________ 明显增大；音乐厅四周墙面安装吸音板，是在 ________ 减弱噪声。</div>
    </div>

    <div class="q-block" style="min-height:245px;">
      <div><span class="q-num">2. 校园体检与实验仪器的规范测量（12 分）</span></div>
      <div>（1）如图所示，用分度值为 1 mm 的刻度尺测量物理实验木块的长度，该木块的长度读数为 ________ cm。</div>
      <div class="fig-row">
        <svg viewBox="0 0 460 95" width="430" height="88">
          <rect x="25" y="46" width="400" height="36" fill="#fff" stroke="#222" stroke-width="1.6"/>
          {"".join(f'<line x1="{45+i*7}" y1="46" x2="{45+i*7}" y2="{62 if i%10==0 else (56 if i%5==0 else 52)}" stroke="#222" stroke-width="{1.5 if i%5==0 else 0.9}"/>' + (f'<text x="{45+i*7}" y="76" font-size="12" text-anchor="middle">{1+i//10}</text>' if i%10==0 else '') for i in range(51))}
          <text x="412" y="76" font-size="11">cm</text>
          <rect x="115" y="18" width="171" height="26" fill="#e6e6e6" stroke="#222" stroke-width="1.6"/>
          <line x1="115" y1="10" x2="115" y2="46" stroke="#444" stroke-dasharray="3 2"/>
          <line x1="286" y1="10" x2="286" y2="46" stroke="#444" stroke-dasharray="3 2"/>
        </svg>
      </div>
      <div>（2）用托盘天平测金属块质量：游码归零后发现指针偏左，应将平衡螺母向 ________ 调；平衡后右盘有 50 g、10 g 砝码各 1 个，游码左侧对齐 2.6 g，金属块质量为 ________ g；带到月球上它的质量 ________（选填“变大”“不变”或“变小”）。</div>
    </div>

    <div class="q-block" style="min-height:210px;">
      <div><span class="q-num">3. 智慧出行中的运动与参照物（8 分）</span></div>
      <div>（1）复兴号高铁以 288 km/h 的速度在平直铁轨上匀速行驶，该速度合 ________ m/s；乘客看到窗外路牌飞速向后退去，是以 ________ 为参照物。</div>
      <div>（2）自动驾驶汽车倒车雷达向车后障碍物发射 ________（选填“超声波”或“次声波”），经过 0.01 s 收到回波（声速取 340 m/s），则汽车尾部距离障碍物 ________ m。</div>
    </div>

    <div class="q-block" style="min-height:230px;">
      <div><span class="q-num">4. 日常生活中的力学与光学选择辨析（每小题 3 分，共 9 分）</span></div>
      <div>（1）下列估测最符合上海初中生生活实际的是（　　）</div>
      <div class="opts">
        <div>A. 两个普通鸡蛋所受重力约为 1 N</div><div>B. 物理课本宽度约为 18 mm</div>
        <div>C. 正常中学生脉搏跳动 1 次约 8 s</div><div>D. 1 kg 铁块比 1 kg 棉花质量大</div>
      </div>
      <div style="margin-top:8px;">（2）一本书静止在水平课桌上，下列各对力中属于一对平衡力的是（　　）</div>
      <div class="opts">
        <div>A. 书对桌面的压力与桌面对书的支持力</div><div>B. 书受到的重力与桌面对书的支持力</div>
        <div>C. 书受到的重力与书对桌面的压力</div><div>D. 桌子受的重力与地面对桌子的支持力</div>
      </div>
    </div>

    <div class="footer">上海新八上物理期末样卷 · 第 1 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 2: 学科基础 #5 - #7 (光学与力学规范作图) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">一、学科基础（续 · 规范作图与概念辨析）</div>

    <div class="q-block" style="min-height:290px;">
      <div><span class="q-num">5. 光学规范作图专项（共 9 分）</span></div>
      <div>（1）如图甲，根据平面镜成像特点，画出物体 AB 在平面镜 MN 中所成的像 A'B'。（3 分）</div>
      <div>（2）如图乙，一束激光从空气斜射向平静水面 O 点，同时发生反射和折射，请画出反射光线（标出反射角）和折射光线的大致方向。（3 分）</div>
      <div>（3）如图丙，请补画出射向凸透镜的两条特殊入射光线经透镜折射后的折射光线。（3 分）</div>
      <div class="fig-row" style="gap:18px;">
        <svg viewBox="0 0 240 135" width="250" height="135" style="border:1px solid #ddd;background:#fff;">
          <line x1="120" y1="15" x2="120" y2="115" stroke="#111" stroke-width="2.2"/>
          {"".join(f'<line x1="120" y1="{20+i*9}" x2="128" y2="{26+i*9}" stroke="#555" stroke-width="1"/>' for i in range(10))}
          <line x1="56" y1="95" x2="78" y2="36" stroke="#111" stroke-width="2.4"/>
          <polygon points="80,31 73,41 82,43" fill="#111"/>
          <text x="64" y="34" font-size="13">A</text><text x="44" y="102" font-size="13">B</text>
          <text x="120" y="130" font-size="12" text-anchor="middle">图甲 · 平面镜对称作图</text>
        </svg>
        <svg viewBox="0 0 240 135" width="250" height="135" style="border:1px solid #ddd;background:#fff;">
          <rect x="10" y="72" width="220" height="44" fill="#eef4f9"/>
          <line x1="10" y1="72" x2="230" y2="72" stroke="#111" stroke-width="1.8"/>
          <line x1="120" y1="16" x2="120" y2="112" stroke="#777" stroke-dasharray="4 3"/>
          <line x1="42" y1="26" x2="120" y2="72" stroke="#111" stroke-width="2.2"/>
          <polygon points="84,51 74,49 79,41" fill="#111"/>
          <text x="24" y="58" font-size="12">空气</text><text x="24" y="96" font-size="12">水</text>
          <text x="120" y="130" font-size="12" text-anchor="middle">图乙 · 反射与折射</text>
        </svg>
        <svg viewBox="0 0 240 135" width="250" height="135" style="border:1px solid #ddd;background:#fff;">
          <line x1="10" y1="64" x2="230" y2="64" stroke="#666" stroke-dasharray="4 3"/>
          <line x1="120" y1="18" x2="120" y2="110" stroke="#111" stroke-width="2"/>
          <polyline points="113,25 120,18 127,25" fill="none" stroke="#111" stroke-width="1.8"/>
          <polyline points="113,103 120,110 127,103" fill="none" stroke="#111" stroke-width="1.8"/>
          <circle cx="65" cy="64" r="2.8" fill="#111"/><text x="65" y="80" font-size="12" text-anchor="middle">F</text>
          <circle cx="175" cy="64" r="2.8" fill="#111"/><text x="175" y="80" font-size="12" text-anchor="middle">F</text>
          <line x1="22" y1="36" x2="120" y2="36" stroke="#111" stroke-width="2"/><polygon points="75,36 66,32 66,40" fill="#111"/>
          <line x1="35" y1="45" x2="120" y2="96" stroke="#111" stroke-width="2"/><polygon points="78,71 69,70 73,63" fill="#111"/>
          <text x="120" y="130" font-size="12" text-anchor="middle">图丙 · 凸透镜特殊光线</text>
        </svg>
      </div>
    </div>

    <div class="q-block" style="min-height:285px;">
      <div><span class="q-num">6. 力学规范作图与二力合成专项（共 12 分）</span></div>
      <div>（1）如图丁，质量为 2 kg 的木块静止在倾角 30° 的斜面上（g 取 9.8 N/kg），请在图中画出木块所受重力 G（标明数值）与斜面支持力 F支 的规范示意图。（4 分）</div>
      <div>（2）将一个重 2.0 N 的苹果竖直向上抛出，空气阻力恒为 0.4 N，则苹果上升时受到的合力大小为 ________ N，下落时受到的合力大小为 ________ N，方向均 ________。（4 分）</div>
      <div>（3）已知同一直线上两力 F1 = 12 N 与 F2 的合力大小为 5 N，则 F2 的大小可能是 ________ N 或 ________ N。（4 分）</div>
      <div class="fig-row">
        <svg viewBox="0 0 360 135" width="360" height="130" style="border:1px solid #ddd;background:#fff;">
          <polygon points="50,115 310,115 310,25" fill="#f5f5f5" stroke="#222" stroke-width="1.8"/>
          <g transform="translate(195,65) rotate(-19)"><rect x="-26" y="-26" width="52" height="26" fill="#fff" stroke="#111" stroke-width="2"/><circle cx="0" cy="-13" r="2.5" fill="#111"/></g>
          <text x="180" y="130" font-size="12" text-anchor="middle">图丁 · 斜面静止木块受力作图（严防把重力画垂直斜面！）</text>
        </svg>
      </div>
    </div>

    <div class="q-block" style="min-height:230px;">
      <div><span class="q-num">7. 探究平面镜成像特点标准实验（10 分）</span></div>
      <div>（1）实验中选用较薄的透明玻璃板代替日常平面镜，目的是 ________，且可防止玻璃板前后两面成重影。</div>
      <div>（2）选用两支完全相同的蜡烛 A 和 B，是为了便于比较像与物的 ________ 关系，该物理方法叫作 ________ 法。</div>
      <div>（3）若将玻璃板略微向蜡烛 A 倾斜，桌面上的蜡烛 B 始终无法与像重合，原因是 ________；移走 B 在原处放一光屏，人眼直接看光屏表面 ________（选填“能”或“不能”）看到像，证明平面镜成 ________ 像。</div>
    </div>

    <div class="footer">上海新八上物理期末样卷 · 第 2 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 3: 学科综合 #8 (凸透镜与水透镜) & #9 (s-t 图像与综合计算) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">二、学科综合（探究与情境计算 · 本大题共 40 分）</div>

    <div class="q-block" style="min-height:455px;">
      <div><span class="q-num">8. 探究凸透镜与“水透镜”模拟眼睛成像（14 分 · 上海 2025 必考压轴）</span></div>
      <div>某小组用焦距 f = 10 cm 的凸透镜与可注水的“水透镜”在光具座上开展实验：</div>
      <div class="fig-row">
        <svg viewBox="0 0 560 130" width="540" height="125" style="border:1px solid #ddd;background:#fff;">
          <line x1="20" y1="95" x2="540" y2="95" stroke="#222" stroke-width="2"/>
          {"".join(f'<line x1="{30+i*5}" y1="95" x2="{30+i*5}" y2="{105 if i%10==0 else 100}" stroke="#222"/>' + (f'<text x="{30+i*5}" y="119" font-size="10" text-anchor="middle">{i}</text>' if i%10==0 else '') for i in range(0, 101, 2))}
          <line x1="20" y1="54" x2="540" y2="54" stroke="#888" stroke-dasharray="4 3"/>
          <ellipse cx="280" cy="54" rx="8" ry="38" fill="#e8f3fa" stroke="#111" stroke-width="2"/>
          <text x="280" y="13" font-size="11" text-anchor="middle">水透镜(50cm)</text>
          <line x1="155" y1="95" x2="155" y2="30" stroke="#111" stroke-width="3"/><polygon points="155,22 150,32 160,32" fill="#111"/>
          <text x="155" y="18" font-size="11" text-anchor="middle">光源(25cm)</text>
          <rect x="362" y="22" width="6" height="73" fill="#ddd" stroke="#111"/>
          <text x="366" y="18" font-size="11" text-anchor="middle">光屏(67cm)</text>
        </svg>
      </div>
      <div>（1）实验前应调节光源、透镜和光屏三者中心大致在 ________，目的是使像成在光屏中央。</div>
      <div>（2）如图所示将光源放 25 cm 刻度、凸透镜放 50 cm 刻度，此时真实物距 u = ________ cm，光屏上得到倒立、________ 的实像，生活中 ________ 利用了这一原理。</div>
      <div>（3）若用一张黑纸挡住凸透镜上半部分，光屏上的像 ________（选填“缺一半”或“完整但变暗”）。</div>
      <div>（4）改用水透镜并在清晰成像后向薄膜内注水使透镜变厚，水透镜焦距变 ________，清晰像跑到光屏 ________ 方，模拟的是 ________ 眼；不移动光屏，应在光源与水透镜间放 ________ 透镜矫正。</div>
    </div>

    <div class="q-block" style="min-height:460px;">
      <div><span class="q-num">9. 智慧交通 s-t 图像与速度综合计算（12 分）</span></div>
      <div>甲、乙两辆无人配送小车在平直道路上做匀速直线运动，它们的 s-t 图像如图所示：</div>
      <div class="fig-row">
        <svg viewBox="0 0 360 190" width="350" height="182" style="border:1px solid #ddd;background:#fff;">
          <line x1="45" y1="155" x2="330" y2="155" stroke="#111" stroke-width="1.8"/>
          <line x1="45" y1="155" x2="45" y2="18" stroke="#111" stroke-width="1.8"/>
          <text x="334" y="160" font-size="12">t/s</text><text x="26" y="22" font-size="12">s/m</text>
          <g stroke="#ccc" stroke-dasharray="3 3">
            <line x1="105" y1="28" x2="105" y2="155"/><line x1="165" y1="28" x2="165" y2="155"/>
            <line x1="225" y1="28" x2="225" y2="155"/><line x1="285" y1="28" x2="285" y2="155"/>
            <line x1="45" y1="115" x2="315" y2="115"/><line x1="45" y1="75" x2="315" y2="75"/><line x1="45" y1="35" x2="315" y2="35"/>
          </g>
          <text x="45" y="172" font-size="11" text-anchor="middle">0</text><text x="105" y="172" font-size="11" text-anchor="middle">2</text>
          <text x="165" y="172" font-size="11" text-anchor="middle">4</text><text x="225" y="172" font-size="11" text-anchor="middle">6</text>
          <text x="285" y="172" font-size="11" text-anchor="middle">8</text>
          <text x="38" y="119" font-size="11" text-anchor="end">4</text><text x="38" y="79" font-size="11" text-anchor="end">8</text><text x="38" y="39" font-size="11" text-anchor="end">12</text>
          <line x1="45" y1="155" x2="225" y2="35" stroke="#111" stroke-width="2.4"/><text x="233" y="40" font-size="12" font-weight="700">甲</text>
          <line x1="45" y1="155" x2="285" y2="75" stroke="#444" stroke-width="2.2" stroke-dasharray="6 3"/><text x="292" y="78" font-size="12" font-weight="700">乙</text>
        </svg>
      </div>
      <div>（1）根据图像分别求出甲、乙两小车的速度 v甲、v乙。（4 分）</div>
      <div>（2）若两车同时从相距 36 m 的 A、B 两点相向出发，求经过几秒两车相遇？（4 分）</div>
      <div>（3）若乙车先出发 2 s 后甲车再从同一地点同向追赶乙车，求甲车追上乙车所用的时间。（4 分）</div>
    </div>

    <div class="footer">上海新八上物理期末样卷 · 第 3 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 4: 学科综合 #10 (滑动摩擦力探究) & #11 (牛顿第一定律与惯性) ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="sec-h">二、学科综合（续 · 力学两大压轴实验探究）</div>

    <div class="q-block" style="min-height:470px;">
      <div><span class="q-num">10. 探究影响滑动摩擦力大小的因素与装置改进（8 分）</span></div>
      <div>某小组用弹簧测力计沿水平方向拉动木块，测得如下实验数据：</div>
      <table class="tbl">
        <tr><th>实验序号</th><th>接触面材料</th><th>压力 F压 / N</th><th>匀速拉动测力计示数 / N</th></tr>
        <tr><td>1</td><td>光滑木板</td><td>10.0</td><td>2.0</td></tr>
        <tr><td>2</td><td>光滑木板</td><td>20.0</td><td>4.0</td></tr>
        <tr><td>3</td><td>粗糙毛巾</td><td>10.0</td><td>3.6</td></tr>
      </table>
      <div>（1）实验中必须沿水平方向 ________ 拉动木块，根据 ________ 原理可知，滑动摩擦力大小等于弹簧测力计示数。</div>
      <div>（2）比较实验 1 和 2 可得出完整结论：________________________________________。</div>
      <div>（3）比较实验 1 和 3 可得出结论：当压力相同时，接触面越粗糙，滑动摩擦力越 ________。</div>
      <div>（4）若把弹簧测力计固定、改用手向右抽拉下方木板，这样改进的突出优点是：________________________________________（写一条即可）。</div>
    </div>

    <div class="q-block" style="min-height:430px;">
      <div><span class="q-num">11. 探究阻力对物体运动的影响与惯性综合（6 分）</span></div>
      <div class="fig-row">
        <svg viewBox="0 0 520 115" width="500" height="110" style="border:1px solid #ddd;background:#fff;">
          <line x1="20" y1="95" x2="500" y2="95" stroke="#222" stroke-width="2"/>
          <polygon points="20,95 145,95 20,28" fill="#f3f3f3" stroke="#222" stroke-width="1.8"/>
          <g transform="translate(56,42) rotate(28)"><rect x="-18" y="-12" width="36" height="14" rx="3" fill="#fff" stroke="#111" stroke-width="1.8"/><circle cx="-10" cy="4" r="4" fill="#333"/><circle cx="10" cy="4" r="4" fill="#333"/></g>
          <rect x="145" y="90" width="335" height="5" fill="#cbd5e1"/>
          <text x="315" y="82" font-size="12" text-anchor="middle">依次铺设：毛巾 → 棉布 → 光滑木板</text>
          <text x="80" y="22" font-size="11">同一高度由静止释放</text>
        </svg>
      </div>
      <div>（1）每次都让同一小车从同一斜面的同一高度由静止滑下，目的是使小车到达水平面时的 ________ 相同。</div>
      <div>（2）实验表明：水平面越光滑，小车受到的阻力越小，速度减小得越 ________，滑行距离越远。进一步科学推理得出：若运动的小车不受任何外力，它将保持 ________ 运动状态，这概括出了著名的 ________ 定律。</div>
      <div>（3）下列关于惯性的说法正确的是（　　）</div>
      <div class="opts">
        <div>A. 速度越大的小车惯性越大</div><div>B. 小车滑行是因为受到向前的惯性力</div>
        <div>C. 惯性大小只与物体的质量有关</div><div>D. 静止的小车没有惯性</div>
      </div>
    </div>

    <div class="footer">上海新八上物理期末样卷 · 第 4 页（共 4 页）</div>
    </body></html>""",
]


def main() -> None:
    browser = next((p for p in EDGE_PATHS if os.path.exists(p)), None)
    if not browser:
        raise RuntimeError("未找到 Edge/Chrome 可执行文件用于渲染物理仿真样卷！")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    for idx, html in enumerate(PAGES_HTML, 1):
        hp = TMP_DIR / f"sh8a_phy_p{idx}.html"
        png_p = TMP_DIR / f"sh8a_phy_p{idx}.png"
        jpg_p = OUT_DIR / f"sh8a_phy_p{idx}.jpg"
        hp.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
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
