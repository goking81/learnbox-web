# -*- coding: utf-8 -*-
"""生成 100% 版权清白的上海 2025–2026 新教材八上语文期末仿真样卷扫描图（4 页）：
frontend/public/exam-xray/sh8a_cn_p1.jpg ~ sh8a_cn_p4.jpg

完整复刻上海八上语文期末四大核心板块（满分 100 分 / 100 分钟）：
- P1：一、古诗文（默写 10 分 + 古诗鉴赏 4 分 + 课内外文言对比阅读 12 分）
- P2：二、现代文（一）实用类说明文 / 非连续性文本（14 分）
- P3：二、现代文（二）记叙文/散文阅读（16 分）+ 三、名著《红岩》与综合运用（10 分）
- P4：四、写作 · 600 字全命题记叙文《另一种温度》（40 分，含方格纸与审题提示栏）
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "frontend" / "public" / "exam-xray"
TMP_DIR = ROOT / "build_desktop" / "tmp" / "cn_xray_html"

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

BASE_CSS = r"""
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 960px; height: 1358px;
  background: #fbf8f1;
  background-image: radial-gradient(rgba(139,76,40,0.036) 1px, transparent 0);
  background-size: 16px 16px;
  color: #1c1612;
  font-family: "SimSun", "STSong", "Songti SC", serif;
  padding: 48px 58px 44px;
  line-height: 1.72;
  font-size: 16.5px;
  position: relative;
}
.hei { font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.head-title { text-align: center; font-size: 22px; font-weight: 900; letter-spacing: 1px; margin-bottom: 5px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.head-sub { text-align: center; font-size: 13.5px; color: #4a3a2f; margin-bottom: 13px; padding-bottom: 9px; border-bottom: 2px solid #2b1d14; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.part-h { font-size: 17.5px; font-weight: 800; margin: 10px 0 6px; padding: 3px 10px; background: #f5ece2; border-left: 4px solid #8b4c28; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.sec-h { font-size: 15.8px; font-weight: 800; margin: 7px 0 4px; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.q-block { padding: 6px 6px; margin-bottom: 6px; }
.q-num { font-weight: 800; }
.text-box { border: 1.2px solid #44362b; background: #fffefb; padding: 10px 14px; margin: 5px 0 7px; line-height: 1.78; font-size: 15.5px; }
.tip-strip { margin-top: 10px; border: 1.2px dashed #8b4c28; background: #faf3ec; padding: 9px 14px; font-size: 13.8px; line-height: 1.65; color: #5c2f16; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
.grid-paper { margin-top: 12px; display: grid; grid-template-columns: repeat(20, 1fr); border-top: 1px solid #8b6f5c; border-left: 1px solid #8b6f5c; }
.cell { height: 34px; border-right: 1px solid #b8a394; border-bottom: 1px solid #8b6f5c; background: #fffdf9; }
.footer { position: absolute; bottom: 20px; left: 0; right: 0; text-align: center; font-size: 13px; color: #665446; font-family: "SimHei", "Microsoft YaHei", sans-serif; }
"""

GRID_CELLS = "".join('<div class="cell"></div>' for _ in range(20 * 14))

PAGES_HTML = [
    # ==================== Page 1: 一、古诗文（默写 + 古诗鉴赏 + 文言对比） ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="head-title">2025 学年第一学期上海市八年级期末学业评价语文试卷（样卷）</div>
    <div class="head-sub">（上海统编五四新教材八上 · 满分 100 分 · 时间 100 分钟 · 严锁官方 18 首诗 + 9 篇文言 + 《红岩》）</div>

    <div class="part-h">一、古诗文（26 分）</div>

    <div class="q-block" style="min-height:225px;">
      <div class="sec-h">（一）默写与运用（10 分）</div>
      <div><span class="q-num">1.</span> 角声满天秋色里，________________________。（李贺《雁门太守行》）</div>
      <div><span class="q-num">2.</span> 白头搔更短，________________________。（杜甫《春望》）</div>
      <div><span class="q-num">3.</span> 折戟沉沙铁未销，________________________。（杜牧《赤壁》）</div>
      <div><span class="q-num">4.</span> 陶渊明《饮酒（其五）》中展现采菊偶遇南山、物我合一之境的名句是：________________，________________。</div>
      <div><span class="q-num">5.</span> 李清照《渔家傲》中感叹才华空具、路长日暮的句子是：________________，________________。</div>
    </div>

    <div class="q-block" style="min-height:230px;">
      <div class="sec-h">（二）阅读下面古诗，完成第 6–7 题（4 分）</div>
      <div class="text-box" style="text-align:center;">
        <b>春 望</b>（唐·杜甫）<br/>
        国破山河在，城春草木深。感时花溅泪，恨别鸟惊心。<br/>
        烽火连三月，家书抵万金。白头搔更短，浑欲不胜簪。
      </div>
      <div><span class="q-num">6.</span> 首联“城春草木深”的“深”字写出了战乱后长安城 ________________ 的荒凉景象。（2 分）</div>
      <div><span class="q-num">7.</span> 颔联运用“移情于物”的写法，集中表达了诗人 ________________ 之情。（2 分）</div>
    </div>

    <div class="q-block" style="min-height:465px;">
      <div class="sec-h">（三）阅读下面两篇文言文，完成第 8–10 题（12 分）</div>
      <div class="text-box">
        <b>【甲】《富贵不能淫》节选</b>：居天下之广居，立天下之正位，行天下之大道。得志，与民由之；不得志，独行其道。<u>富贵不能淫，贫贱不能移，威武不能屈。</u>此之谓大丈夫。<br/>
        <b>【乙】《晏子为齐相》节选</b>：晏子为齐相，出，其御之妻从门间而窥其夫。既而归，其妻请<u>去</u>。妻曰：“晏子长不满六尺，身相齐国，名显诸侯。今者妾观其出，志念深矣，常有以自下者。”
      </div>
      <div><span class="q-num">8.</span> 解释加点词：（1）与民<b>由</b>之（　　　）　（2）其妻请<b>去</b>（　　　）（4 分）</div>
      <div><span class="q-num">9.</span> 用现代汉语翻译【甲】文画线句：富贵不能淫，贫贱不能移，威武不能屈。（4 分）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________</div>
      <div><span class="q-num">10.</span> 结合【甲】文“大丈夫”标准，评析【乙】文中晏子为何堪称“大丈夫”？（4 分）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________</div>
    </div>

    <div class="footer">上海新八上语文期末样卷 · 第 1 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 2: 二、现代文（一）实用类说明文与非连 ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="part-h">二、现代文阅读（30 分）</div>

    <div class="q-block" style="min-height:1050px;">
      <div class="sec-h">（一）阅读下文，完成第 11–14 题（实用类说明文 · 14 分）</div>
      <div style="text-align:center;font-weight:900;font-size:18px;margin:6px 0;">不用一颗铁钉的飞虹：江南木拱廊桥</div>
      <div class="text-box">
        <p style="text-indent:2em;">① 江南山区的木拱廊桥，是中国古代桥梁建筑史上的活化石，其最令人惊叹之处在于“通体以原木穿插咬合，无需一颗铁钉”。</p>
        <p style="text-indent:2em;">② <u>以浙江泰顺的北涧桥为例，这座建于清代的木拱廊桥全长 51.87 米，净跨达 29 米，犹如一道红色长虹稳稳跨过溪涧，历经三百余年风雨依然坚固如初。</u></p>
        <p style="text-indent:2em;">③ 木拱廊桥之所以能经受洪水冲击，秘密藏在“编木拱”受力体系中。与普通平梁木桥相比，编木拱把桥面重量层层分散到两岸石墩上；桥上盖起的木质长廊并非多余装饰，它既能为行人遮风挡雨，又能压重稳固拱架。据测算，廊屋自重可使整座桥抗洪稳定性提升<b>约</b> 30%。</p>
        <p style="text-indent:2em;">④ <b>通常</b>情况下，工匠还会选用耐水湿的杉木作为主梁，并通过榫卯连接预留微小伸缩缝隙，以应对江南四季温湿度变化。</p>
      </div>
      <div style="margin-top:14px;"><span class="q-num">11.</span> 第 ② 段画线句运用了哪些说明方法？有什么作用？（4 分）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________</div>
      <div style="margin-top:14px;"><span class="q-num">12.</span> 第 ③ 段加点词“<b>约</b>”与第 ④ 段加点词“<b>通常</b>”能否删去？请任选其一说明理由。（3 分）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;________________________________________________________________________</div>
      <div style="margin-top:14px;"><span class="q-num">13.</span> 根据第 ③ 段内容，概括桥上修建木质长廊的两大实用功能。（4 分）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;（1）____________________________　（2）____________________________</div>
      <div style="margin-top:14px;"><span class="q-num">14.</span> 下列对文章内容理解<b>不正确</b>的一项是（3 分）（　　）<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;A. 木拱廊桥通体以原木穿插咬合，不依赖铁钉连接。<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;B. 编木拱较普通平梁木桥更能有效分散桥面荷载。<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;C. 所有木拱廊桥都完全采用同一种木材，且从不留任何缝隙。<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;D. 廊屋自重有助于提升整座桥梁的抗洪稳定性。</div>
    </div>

    <div class="footer">上海新八上语文期末样卷 · 第 2 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 3: 二、现代文（二）记叙文阅读 + 三、名著《红岩》与综合运用 ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="q-block" style="min-height:575px;">
      <div class="sec-h">（二）阅读下文，完成第 15–18 题（记叙文/散文阅读 · 16 分）</div>
      <div style="text-align:center;font-weight:900;font-size:17.5px;margin:4px 0;">巷口“时记”修表铺</div>
      <div class="text-box">
        <p style="text-indent:2em;">① 老弄堂转角有间不足十平米的小铺，木牌上“时记”二字已被岁月磨得温润。起初我总觉得陈师傅古板又慢吞吞，直到外公留给我的那块旧上海牌手表停摆，我才推开了这扇木门。</p>
        <p style="text-indent:2em;">② <u>陈师傅接过表，先用鹿皮轻轻揩去灰尘，戴上放大镜，左手稳稳托住机芯，右手捏起发丝般细的镊子，屏息凝神将错位的游丝一点点拨回原位。</u>整整一个半小时，他纹丝不动。</p>
        <p style="text-indent:2em;">③ 表针重新走动起来，他只抽走二十元手艺钱，笑着叮嘱：“老物件认主人，以后记着定时上发条。”走出小铺，掌心旧表滴答作响，我忽然懂得，他修好的何止是发条，更是一段被时光珍藏的念想。</p>
      </div>
      <div><span class="q-num">15.</span> 从人物描写角度赏析第 ② 段画线句的表达效果。（4 分）</div>
      <div><span class="q-num">16.</span> 结合全文，概括陈师傅的人物形象特点（至少三点并附依据）。（4 分）</div>
      <div><span class="q-num">17.</span> 第 ① 段写“我”起初觉得陈师傅“古板又慢吞吞”，运用了什么写法？有何作用？（4 分）</div>
      <div><span class="q-num">18.</span> 结合全文，谈谈你对结尾画波浪线句“修好的何止是发条，更是一段念想”的理解。（4 分）</div>
    </div>

    <div class="part-h">三、名著阅读《红岩》与综合运用（10 分）</div>
    <div class="q-block" style="min-height:460px;">
      <div class="sec-h">班级开展“红岩星火 · 照亮青春”主题研学活动，请完成第 19–21 题。</div>
      <div style="margin-top:6px;"><span class="q-num">19.</span> <b>【名著《红岩》100% 必考】</b>请在下列人物档案空格处填入准确姓名（3 分）：<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;① 在渣滓洞遭受竹签酷刑仍坚贞不屈、带领战友绣红旗：________；<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;② 在潮湿地牢用双手与铁镣挖穿石壁留下越狱通道：________；<br/>
      &nbsp;&nbsp;&nbsp;&nbsp;③ 秘密印刷《挺进报》并写下《我的“自白”书》：________。</div>
      <div style="margin-top:8px;"><span class="q-num">20.</span> <b>【病句修改与对联】</b>修改导语病句：“通过参观红岩展馆，使同学们深刻感悟了信仰的力量。”（2 分）；判断上联：“寸心守信书香远”还是“尺素传真墨韵长”？（2 分）</div>
      <div style="margin-top:8px;"><span class="q-num">21.</span> <b>【情境任务】</b>已设活动栏目【寻·红岩足迹】【讲·英雄故事】，请仿照格式补写栏目三，并拟写一条 16 字以内对偶宣传标语。（3 分）</div>
    </div>

    <div class="footer">上海新八上语文期末样卷 · 第 3 页（共 4 页）</div>
    </body></html>""",

    # ==================== Page 4: 四、写作（600 字全命题记叙文） ====================
    f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
    <div class="part-h">四、写作（40 分）</div>

    <div class="q-block" style="min-height:330px;">
      <div class="sec-h">22. 请以“另一种温度”为题，写一篇 600 字左右的记叙文。（40 分）</div>
      <div class="text-box">
        我们常通过肌肤感知冷暖，但生活中总有一些克制、含蓄或意想不到的“温度”，需要用心灵去细细丈量。<br/>
        要求：（1）写一篇 600 字左右的记叙文；（2）不得透露个人真实姓名与校名；（3）不得抄袭。
      </div>
      <div class="tip-strip">
        <b>【上海八上一类卷写作五步审题与升格提示】</b><br/>
        ① <b>圈题眼</b>：「另一种」（打破直白温暖，写严厉/沉默/克制背后的深爱）+「温度」（直抵心灵的暖意）；<br/>
        ② <b>黄金结构</b>：物件凤头（70字）→ 起因误解（100字）→ <b>100 字动作慢镜头高潮（260字）</b> → 顿悟转变（110字）→ 呼应豹尾（70字）；<br/>
        ③ <b>交卷前 15 秒四检</b>：超过 600 字线 2–3 行 · 分 5–6 个自然段 · 查「的/地/得」· 零真实校名人名！
      </div>
    </div>

    <div class="q-block">
      <div style="text-align:center;font-weight:900;font-size:18px;margin-bottom:4px;">另一种温度</div>
      <div class="grid-paper">{GRID_CELLS}</div>
    </div>

    <div class="footer">上海新八上语文期末样卷 · 第 4 页（共 4 页）</div>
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
    with tempfile.TemporaryDirectory(prefix="cn_xray_") as ud:
        for i, html in enumerate(PAGES_HTML, 1):
            hp = TMP_DIR / f"sh8a_cn_p{i}.html"
            png = TMP_DIR / f"sh8a_cn_p{i}.png"
            jpg = OUT_DIR / f"sh8a_cn_p{i}.jpg"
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
    print("=== 生成上海八上语文 4 页版权清白 X 光仿真样卷 ===")
    render_pages()
