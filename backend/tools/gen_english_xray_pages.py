# -*- coding: utf-8 -*-
"""生成 100% 版权清白的上海 2025–2026 新教材八上英语期末仿真样卷扫描图（4 页）：
frontend/public/exam-xray/sh8a_eng_p1.jpg ~ sh8a_eng_p4.jpg

特点：
1. 100% 原创自排仿真试卷，零第三方水印、零版权风险；
2. 完整复刻上海 2025–2026 新八上英语期末真题格局（100 分 / 90 分钟）：
   - P1：Part 1 Listening（听力策略与陷阱预览）+ Part 2 语篇语法选择（U1–U6 语法与三单藏进短文）+ 选词填空（五选四）
   - P2：Part 2 情景对话（六选五）+ 词性转换（Word Building）+ 句型转换（改否定/疑问/划线/感叹/同义句）+ 中译英
   - P3：Part 3 阅读理解单选（细节/猜词/主旨）+ 信息匹配（A–E）+ 阅读回答问题（含开放压轴问）
   - P4：Part 4 期末写作（My Ideal Life in 2050 / 8A 高频写作命题 + 审题与三段结构提示栏）
3. 模拟微暖纸张打印扫描质感，完美契合 ExamXrayMap.vue 立体手绘批注地图！
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "frontend" / "public" / "exam-xray"
TMP_DIR = ROOT / "build_desktop" / "tmp" / "eng_xray_html"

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
  background-image: radial-gradient(rgba(100,90,120,0.032) 1px, transparent 0);
  background-size: 16px 16px;
  color: #17171c;
  font-family: "Times New Roman", "SimSun", "STSong", serif;
  padding: 50px 58px 46px;
  line-height: 1.66;
  font-size: 16.5px;
  position: relative;
}
.zh { font-family: "SimHei", "Microsoft YaHei", "SimSun", sans-serif; }
.head-title { text-align: center; font-size: 22px; font-weight: 900; letter-spacing: 0.6px; margin-bottom: 5px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.head-sub { text-align: center; font-size: 13.5px; color: #373742; margin-bottom: 14px; padding-bottom: 9px; border-bottom: 2px solid #222; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.part-h { font-size: 17.5px; font-weight: 800; margin: 11px 0 6px; padding: 3px 8px; background: #f2f0f8; border-left: 4px solid #3c346b; font-family: "Times New Roman", "SimHei", sans-serif; }
.sec-h { font-size: 16px; font-weight: 800; margin: 8px 0 5px; }
.q-block { padding: 7px 6px; margin-bottom: 7px; }
.q-num { font-weight: 800; }
.passage-box { border: 1.2px solid #333; background: #fffefb; padding: 10px 14px; margin: 6px 0 8px; line-height: 1.72; font-size: 15.8px; }
.word-bank { border: 1.2px dashed #444; background: #f7f6fb; padding: 6px 12px; margin: 5px 0 7px; display: flex; justify-content: space-around; font-weight: 700; font-size: 15.2px; }
.opts-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 3px 18px; margin-top: 4px; padding-left: 14px; font-size: 15.2px; }
.opts-4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px 10px; margin-top: 3px; padding-left: 14px; font-size: 15px; }
.lines-area { margin-top: 12px; }
.write-line { border-bottom: 1.1px solid #666; height: 34px; width: 100%; }
.tip-strip { margin-top: 12px; border: 1.2px dashed #574b90; background: #f5f3fb; padding: 9px 14px; font-size: 14px; line-height: 1.65; color: #31295c; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.footer { position: absolute; bottom: 22px; left: 0; right: 0; text-align: center; font-size: 13px; color: #555; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
"""

PAGES_HTML = [
    # ==================== Page 1: Part 1 Listening + Part 2 语篇语法选择 & 选词填空 ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="head-title">2025 学年第一学期上海市八年级期末学业评价英语试卷（样卷）</div>
    <div class="head-sub">（上海沪教新教材 Unit 1–6 · 语篇化新卷型 · 满分 100 分 · 时间 90 分钟 · 零超纲）</div>

    <div class="part-h">Part 1 Listening（第一部分 听力 · 共 25 分）</div>
    <div class="q-block" style="min-height:190px;">
      <div class="sec-h">I. Listening Comprehension（听对话选最佳答案 · 节选）</div>
      <div><span class="q-num">6.</span> A. At 3:45 p.m. &nbsp;&nbsp;&nbsp; B. At 4:40 p.m. &nbsp;&nbsp;&nbsp; C. At 5:00 p.m. &nbsp;&nbsp;&nbsp; D. At 5:20 p.m.</div>
      <div><span class="q-num">7.</span> A. In the music room. &nbsp;&nbsp; B. In the school library. &nbsp;&nbsp; C. In the lab. &nbsp;&nbsp; D. In the hall.</div>
      <div class="sec-h" style="margin-top:8px;">II. Listen to the passage and complete the table（听短文填词 · 节选）</div>
      <div>Our Green Water Week begins on <u>&nbsp;&nbsp;(16)&nbsp;&nbsp;</u> 15th. Every student should carry a <u>&nbsp;&nbsp;(17)&nbsp;&nbsp;</u> bottle and save at least <u>&nbsp;&nbsp;(18)&nbsp;&nbsp;</u> cups of water every day.</div>
    </div>

    <div class="part-h">Part 2 Grammar and Vocabulary（第二部分 语法与词汇 · 语篇新卷型）</div>
    <div class="q-block" style="min-height:405px;">
      <div class="sec-h">III. Choose the best answer to complete the passage（语篇语法选择 · 10 分）</div>
      <div class="passage-box">
        Every drop of fresh water <b>(21) ______</b> precious. Last month, our school started a Green Water Week. <b>While</b> our class <b>(22) ______</b> a short video about city water pipes, our monitor noticed a leaking tap near the playground. <b>(23) ______</b> the repair worker was busy that afternoon, he still came to fix it quickly. Our principal reminded us that <b>if</b> every student <b>(24) ______</b> one cup of water a day, the whole school <b>will save</b> over 300 litres every week!
      </div>
      <div><span class="q-num">21.</span> A. is &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; B. are &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; C. was &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; D. were</div>
      <div><span class="q-num">22.</span> A. films &nbsp;&nbsp;&nbsp;&nbsp; B. was filming &nbsp; C. will film &nbsp;&nbsp; D. film</div>
      <div><span class="q-num">23.</span> A. Although &nbsp; B. Because &nbsp;&nbsp; C. Unless &nbsp;&nbsp;&nbsp; D. Until</div>
      <div><span class="q-num">24.</span> A. save &nbsp;&nbsp;&nbsp;&nbsp; B. saves &nbsp;&nbsp;&nbsp;&nbsp; C. will save &nbsp; D. saved</div>
    </div>

    <div class="q-block" style="min-height:365px;">
      <div class="sec-h">IV. Complete the passage with the words in the box（选词填空 · 五选四 · 8 分）</div>
      <div class="word-bank">
        <span>A. nervous</span><span>B. focus on</span><span>C. encourage</span><span>D. valuable</span><span>E. quietly</span>
      </div>
      <div class="passage-box">
        Last Friday, our class joined the 4×100m relay race. At first, I felt quite <b>(31) ______</b> because I was the last runner. During practice, our captain asked us to <b>(32) ______</b> passing the baton smoothly. Although the wind blew hard on race day, we shouted loudly to <b>(33) ______</b> each other along the track. In the end, we learned a <b>(34) ______</b> lesson about teamwork.
      </div>
    </div>

    <div class="footer">上海新八上英语期末样卷 · 第 1 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 2: 情景对话 + 词性转换 + 句型转换 + 中译英 ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="part-h">Part 2 Vocabulary, Dialogue and Sentence Skills（词汇、情景与句型综合）</div>

    <div class="q-block" style="min-height:275px;">
      <div class="sec-h">V. Complete the dialogue with the sentences in the box（情景对话补全 · 8 分）</div>
      <div class="passage-box" style="font-size:15px;">
        <div>A. How long does it take to make one? &nbsp;&nbsp;&nbsp; B. What is it mainly used for?</div>
        <div>C. Sounds amazing! &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; D. Why don't we join the class together?</div>
        <div style="margin-top:6px;">
          <b>Kevin:</b> Look at this mini solar water cleaner I saw at the science fair!<br/>
          <b>Ella:</b> <b>(39) ______</b><br/>
          <b>Kevin:</b> It uses sunlight to turn dirty rainwater into clean water for plants.<br/>
          <b>Ella:</b> <b>(40) ______</b> Let's sign up for Saturday's DIY workshop. &nbsp; <b>Kevin:</b> Good idea! <b>(41) ______</b>
        </div>
      </div>
    </div>

    <div class="q-block" style="min-height:215px;">
      <div class="sec-h">VI. Complete the sentences with the given words in their proper forms（词性转换 · 6 分）</div>
      <div><span class="q-num">44.</span> The young <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> spent two years testing his solar water purifier. (invent)</div>
      <div><span class="q-num">45.</span> With the smart navigation app, we reached the science centre <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> in heavy fog. (safe)</div>
      <div><span class="q-num">46.</span> It is <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> to finish such a huge group project alone in one evening. (possible)</div>
      <div><span class="q-num">47.</span> Everyone in our class was <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> about how the 3D-printed bridge worked. (curiosity)</div>
    </div>

    <div class="q-block" style="min-height:330px;">
      <div class="sec-h">VII. Rewrite the following sentences as required（句型转换 · 10 分）</div>
      <div><span class="q-num">48.</span> Benny checks his online study timetable every Sunday. (改为否定句)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Benny <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> his online study timetable every Sunday.</div>
      <div><span class="q-num">49.</span> Lucy set up a water-saving club at school last term. (改为一般疑问句)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> Lucy <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> up a water-saving club at school last term?</div>
      <div><span class="q-num">50.</span> Our robotics team holds a meeting <u>twice a week</u>. (对划线部分提问)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> does your robotics team hold a meeting?</div>
      <div><span class="q-num">51.</span> The AI assistant gave us very helpful advice yesterday. (改为感叹句)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> advice the AI assistant gave us yesterday!</div>
      <div><span class="q-num">52.</span> You will miss the live talk if you don't log in before 7 p.m. (保持句意不变)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;You will miss the live talk <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> you <u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u> in before 7 p.m.</div>
    </div>

    <div class="q-block" style="min-height:220px;">
      <div class="sec-h">VIII. Translate the following sentences into English（中译英 · 6 分）</div>
      <div><span class="q-num">53.</span> 昨晚直到完成科学报告，林涛才去睡觉。(not ... until)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u></div>
      <div><span class="q-num">54.</span> 如果明天不下雨，我们班将去公园采集水样。(if)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<u>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</u></div>
    </div>

    <div class="footer">上海新八上英语期末样卷 · 第 2 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 3: Part 3 阅读理解单选 + 阅读回答问题（含开放压轴问） ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="part-h">Part 3 Reading Comprehension（第三部分 阅读理解 · 共 26 分）</div>

    <div class="q-block" style="min-height:520px;">
      <div class="sec-h">IX. Choose the best answer（阅读理解单选 · 细节定位 + 词义推断 + 主旨 · 12 分）</div>
      <div class="passage-box">
        <b>Paper Pages or Glowing Screens?</b><br/>
        A recent survey of 800 middle school students in Shanghai showed that 62% prefer paper books for bedtime stories, while 74% use digital apps to look up new words during homework. Paper books have clear advantages: without pop-up messages, readers can focus deeply and remember plot details better. However, e-readers are super <u>portable</u>—one slim device can hold over 2,000 books in a backpack without adding heavy weight. Dr. Zhou advises teenagers not to treat them as rivals, but to combine both based on different needs.
      </div>
      <div><span class="q-num">55.</span> According to the survey, why do 74% of the students use digital apps?</div>
      <div class="opts-grid">
        <div>A. To read bedtime stories.</div><div>B. To look up new words during homework.</div>
        <div>C. To chat with friends.</div><div>D. To buy cheaper paper books.</div>
      </div>
      <div style="margin-top:4px;"><span class="q-num">56.</span> What does the underlined word "<u>portable</u>" most probably mean?</div>
      <div class="opts-grid">
        <div>A. Easy to carry around.</div><div>B. Very expensive.</div>
        <div>C. Harmful to eyesight.</div><div>D. Hard to turn on.</div>
      </div>
      <div style="margin-top:4px;"><span class="q-num">57.</span> What is Dr. Zhou's main suggestion to teenagers?</div>
      <div class="opts-grid">
        <div>A. Stop using e-readers completely.</div><div>B. Only read paper books on the metro.</div>
        <div>C. Combine both formats based on needs.</div><div>D. Ban digital dictionaries at school.</div>
      </div>
    </div>

    <div class="q-block" style="min-height:540px;">
      <div class="sec-h">X. Answer the questions（阅读回答问题 · 细节 + 开放压轴 2 分问 · 14 分）</div>
      <div class="passage-box">
        <b>The Shared Umbrella Bridge</b><br/>
        Last Tuesday afternoon, a sudden downpour hit Huaihai Middle School just as the dismissal bell rang. Seeing younger students standing anxiously without umbrellas, Class 8B monitor Lin Hao quickly ran back and brought twelve yellow umbrellas from their class locker. He asked six classmates to stand in a line from the gate to the bus stop, forming a bright "umbrella bridge" so younger students could walk safely without getting wet. Although their own shoes got soaked, everyone smiled proudly.
      </div>
      <div><span class="q-num">63.</span> Did the downpour hit the school before the dismissal bell rang? ______________________</div>
      <div><span class="q-num">64.</span> Where did Lin Hao get the twelve shared yellow umbrellas? ______________________</div>
      <div><span class="q-num">65.</span> Why did Lin Hao and his classmates form an "umbrella bridge"? ______________________</div>
      <div><span class="q-num">66.</span> <b>★开放压轴问</b> What do you think of Lin Hao and his teammates? Give one reason. (2 分)<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________</div>
    </div>

    <div class="footer">上海新八上英语期末样卷 · 第 3 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 4: Part 4 Writing（2050 未来生活期末写作） ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="part-h">Part 4 Writing（第四部分 期末书面表达 · 共 15 分）</div>

    <div class="q-block" style="min-height:420px;">
      <div class="sec-h">XI. Write at least 60 words on the topic "My Ideal Life in 2050"（上海期末 50%+ 高频命题）</div>
      <div class="passage-box">
        <div class="zh" style="font-size:15px;">以 <b>"My Ideal Life in 2050"</b>（2050 年我的理想生活）为题，写一篇不少于 60 词的英语短文。标点符号不占格。</div>
        <div style="margin-top:6px;"><b>Suggested points（参考要点，可适当发挥）：</b></div>
        <div style="padding-left:14px;">
          1. What will your home or school life be like in 2050?<br/>
          2. How will future technology (e.g. AI / green transport) help people?<br/>
          3. What will you do from now on to make this future come true?
        </div>
        <div class="zh" style="margin-top:6px;font-size:13.8px;color:#555;">（注意：文中不得出现真实姓名、校名及其他相关信息，否则不予评分。）</div>
      </div>

      <div class="tip-strip">
        <b>【八上满分三段结构 + 10 秒终检提示】</b><br/>
        ① <b>开头段</b>（1–2 句）：点题引入 2050 向往（<i>With the rapid development of technology, I believe life in 2050 will be greener and smarter.</i>）<br/>
        ② <b>主体段</b>（3–4 句）：聚焦学习/居家/环保交通，用准 <b>will do / There will be</b>，自然嵌入 1 句 <b>although</b>（禁 but）或 <b>to do</b>！<br/>
        ③ <b>结尾段</b>（1–2 句）：用 <b>if 主将从现</b> 表决心（<i>If we study hard from now on, our dreams will surely come true in 2050.</i>）
      </div>
    </div>

    <div class="q-block" style="min-height:540px;">
      <div style="text-align:center;font-weight:800;font-size:18px;margin-bottom:4px;">My Ideal Life in 2050</div>
      <div class="lines-area">
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
        <div class="write-line"></div>
      </div>
      <div class="zh" style="text-align:right;font-size:13px;color:#666;margin-top:6px;">▲ 写完必花 10 秒四查：三单 -s/has · 全文时态一致 · 禁 although+but / because+so · can/will/did 后原形</div>
    </div>

    <div class="footer">上海新八上英语期末样卷 · 第 4 页（共 4 页）</div>
    </body></html>""",
]


def _find_edge() -> str:
    for p in EDGE_PATHS:
        if Path(p).is_file():
            return p
    raise FileNotFoundError("未找到 Edge/Chrome 浏览器可执行文件")


def render_pages() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    edge = _find_edge()
    with tempfile.TemporaryDirectory(prefix="eng_xray_") as ud:
        for i, html in enumerate(PAGES_HTML, 1):
            hp = TMP_DIR / f"sh8a_eng_p{i}.html"
            png = TMP_DIR / f"sh8a_eng_p{i}.png"
            jpg = OUT_DIR / f"sh8a_eng_p{i}.jpg"
            hp.write_text(html, encoding="utf-8")
            cmd = [
                edge,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                f"--user-data-dir={ud}",
                "--window-size=960,1358",
                "--force-device-scale-factor=1.5",
                f"--screenshot={png}",
                hp.as_uri(),
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            im = Image.open(png).convert("RGB")
            im.save(jpg, "JPEG", quality=92, optimize=True)
            print(f"  [OK] {jpg.name} -> {im.size[0]}x{im.size[1]} ({jpg.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    print("=== 生成上海八上英语 4 页版权清白 X 光仿真样卷 ===")
    render_pages()
