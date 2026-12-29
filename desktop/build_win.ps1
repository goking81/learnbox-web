<#
.SYNOPSIS
学径 LearnBox · Windows 绿色便携桌面版一键打包脚本（全流程严格在 D 盘构建）

.DESCRIPTION
1. 编译 Vue 3 前端产物到 frontend/dist
2. 生成版权干净（0 教辅扫描图、0 区县名）的学科资料包 packs/pack_sh_8a_math.db
3. 生成应用图标 desktop/learnbox.ico
4. 调用 PyInstaller --onedir --windowed 打包原生 Edge WebView2 桌面壳到 dist_desktop/学径LearnBox/
5. 装配三层目录结构（程序本体 _internal/ + packs/ + user_data/ + 使用说明.txt）
6. 运行真实 exe --headless-check 冒烟自检
#>

param(
    [switch]$SkipFrontend,
    [switch]$SkipPacks,
    [switch]$SkipCheck,
    [string]$OutDistDir = ''
)

$ErrorActionPreference = 'Stop'

$Root      = 'D:\LearnBox-Web'
$VenvPy    = Join-Path $Root '.venv\Scripts\python.exe'
$PyInst    = Join-Path $Root '.venv\Scripts\pyinstaller.exe'
$DistDir   = if ($OutDistDir) { $OutDistDir } else { Join-Path $Root 'dist_desktop' }
$WorkDir   = Join-Path $Root 'build_desktop'
$TmpDir    = Join-Path $WorkDir 'tmp'
$AppName   = 'LearnBox'
$OutFolder = Join-Path $DistDir $AppName

New-Item -ItemType Directory -Force -Path $TmpDir, $DistDir | Out-Null

# 所有缓存与临时文件严格留在 D 盘，不占 C 盘空间
$env:TMP                  = $TmpDir
$env:TEMP                 = $TmpDir
$env:PYINSTALLER_CONFIG_DIR = Join-Path $WorkDir 'pyi_config'
$env:npm_config_cache     = Join-Path $Root '.npm-cache'

Write-Host '=== [1/5] 编译前端工作台 (frontend/dist) ===' -ForegroundColor Cyan
if (-not $SkipFrontend) {
    Push-Location (Join-Path $Root 'frontend')
    try {
        npm run build
    } finally {
        Pop-Location
    }
} else {
    Write-Host '已跳过前端编译（使用现有 frontend/dist）' -ForegroundColor Yellow
}

Write-Host '=== [2/5] 校验五科混合加密资料包 & 应用图标 ===' -ForegroundColor Cyan
if (-not $SkipPacks) {
    & $VenvPy (Join-Path $Root 'backend\tools\generate_sample_20.py')
    & $VenvPy (Join-Path $Root 'backend\tools\build_clean_pack.py')
} else {
    Write-Host '已跳过资料包重建（使用已验真的五科 packs/pack_sh_8a_*.db）' -ForegroundColor Yellow
}
& $VenvPy (Join-Path $Root 'desktop\make_icon.py')

Write-Host '=== [3/5] PyInstaller 打包 Windows 原生桌面版 ===' -ForegroundColor Cyan
$IconPath = Join-Path $Root 'desktop\learnbox.ico'
$FrontendDist = Join-Path $Root 'frontend\dist'

# 若本机交付目录已存在用户数据（如已激活 license.json / 错题记录），先暂存备份，等打完干净公开 ZIP 后再无损还原！
$ExistingUserDir = Join-Path $OutFolder 'user_data'
$SavedUserBackup = Join-Path $TmpDir 'saved_local_user_data'
if (Test-Path $SavedUserBackup) { Remove-Item -Recurse -Force $SavedUserBackup }
$HasSavedUserData = $false
if ((Test-Path $ExistingUserDir) -and ((Get-ChildItem -Force $ExistingUserDir | Measure-Object).Count -gt 0)) {
    Write-Host "🔒 检测到本机已有 user_data/（含激活凭证或错题），已暂存保护并在打完公开包后自动无损还原" -ForegroundColor Yellow
    Copy-Item -Recurse -Force $ExistingUserDir $SavedUserBackup
    $HasSavedUserData = $true
}

$pyiArgs = @(
    '--noconfirm',
    '--clean',
    '--onedir',
    '--windowed',
    '--name', $AppName,
    '--icon', $IconPath,
    '--distpath', $DistDir,
    '--workpath', (Join-Path $WorkDir 'work'),
    '--specpath', $WorkDir,
    '--paths', (Join-Path $Root 'backend'),
    '--add-data', "$FrontendDist;frontend/dist",
    '--collect-all', 'webview',
    '--collect-all', 'pythonnet',
    '--collect-all', 'clr_loader',
    '--hidden-import', 'uvicorn.logging',
    '--hidden-import', 'uvicorn.loops',
    '--hidden-import', 'uvicorn.loops.auto',
    '--hidden-import', 'uvicorn.protocols',
    '--hidden-import', 'uvicorn.protocols.http',
    '--hidden-import', 'uvicorn.protocols.http.auto',
    '--hidden-import', 'uvicorn.protocols.websockets',
    '--hidden-import', 'uvicorn.protocols.websockets.auto',
    '--hidden-import', 'uvicorn.lifespan',
    '--hidden-import', 'uvicorn.lifespan.on',
    '--hidden-import', 'multipart',
    '--hidden-import', 'python_multipart',
    '--hidden-import', 'cryptography.hazmat.primitives.asymmetric.ed25519',
    '--hidden-import', 'cryptography.fernet',
    '--hidden-import', 'PIL',
    '--hidden-import', 'httpx',
    '--hidden-import', 'app',
    '--hidden-import', 'config',
    '--hidden-import', 'db',
    '--hidden-import', 'crypto',
    '--hidden-import', 'image_ops',
    '--hidden-import', 'llm_client',
    '--hidden-import', 'license_mgr',
    '--hidden-import', 'pack_crypto',
    '--hidden-import', 'pack_manager',
    '--hidden-import', 'self_updater',
    '--hidden-import', 'tenant_ctx',
    '--hidden-import', 'math_engine',
    '--hidden-import', 'math_fmt',
    (Join-Path $Root 'desktop\desktop_main.py')
)

& $PyInst @pyiArgs
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller 打包失败，退出码：$LASTEXITCODE"
}

Write-Host '=== [4/5] 装配三层绿色便携目录 (packs / user_data / 使用说明) ===' -ForegroundColor Cyan
$OutPacks = Join-Path $OutFolder 'packs'
$OutUser  = Join-Path $OutFolder 'user_data'
New-Item -ItemType Directory -Force -Path $OutPacks, $OutUser | Out-Null

$PublicPacks = @(
    'pack_sh_8a_chinese.db',
    'pack_sh_8a_math.db',
    'pack_sh_8a_english.db',
    'pack_sh_8a_physics.db',
    'pack_sh_8a_chemistry.db'
)
foreach ($pk in $PublicPacks) {
    $srcPk = Join-Path $Root "packs\$pk"
    if (-not (Test-Path $srcPk)) {
        throw "缺少公发学科加密包：$srcPk"
    }
    Copy-Item -Force $srcPk (Join-Path $OutPacks $pk)
}
# 安全强校验：严禁任何私人原卷库进入公开打包目录
$leakedPrivate = Get-ChildItem -Recurse -Path $OutFolder -Filter 'private_raw*' -ErrorAction SilentlyContinue
if ($leakedPrivate) {
    throw "安全门禁拦截：公开目录意外混入私人原卷文件：$($leakedPrivate.FullName -join ', ')"
}
if (Test-Path (Join-Path $Root 'packs\pack_manifest.json')) {
    Copy-Item -Force (Join-Path $Root 'packs\pack_manifest.json') (Join-Path $OutPacks 'pack_manifest.json')
}

$AppVer = 'v1.6.4'
$readme = @"
LearnBox · 离线学习工作台（Windows 绿色便携版 $AppVer · 上海八上五科全覆盖）
============================================================

一、如何启动（如遇蓝色提示框 2 步放行）
1. 直接双击本文件夹中的「LearnBox.exe」即可打开学习工作台（无需安装、无需注册账号）。
2. 若首次启动弹出 Windows Defender SmartScreen「Windows 已保护你的电脑」蓝色提示框：
   第 1 步：点击提示框左侧文字链接「更多信息」；
   第 2 步：点击下方出现的「仍要运行」按钮即可正常打开。
   （说明：独立开发者早期版本未购买高价 EV 代码签名证书，软件 100% 本地运行、绝不上传任何隐私。）

二、文件夹三层隔离与一键备份迁移（升级绝不丢错题）
- _internal/   ：程序运行环境（支持软件内发现新版时原目录一键无损升级）
- packs/       ：五科只读加密学科资料包（语/数/英/物/化，支持一键热更新或离线导入）
- user_data/   ：孩子的五科全部错题、照片、每日打卡、加密 API Key 与激活凭证
                 ★ 在软件「家长与 API」页可随时「一键导出全部数据备份 (.zip)」，换电脑后一键导入无损恢复！

三、v1.6.4 核心升级（激活码智能容错 + 手机端弱网自愈 + 窄屏布局与切科同步修复）
1. 激活码全场景忽略大小写与格式容错：云端登录、桌面激活与授权网关全面兼容小写、前后/中间空格、全角符号及漏写横杠的 17 位标准激活码，自动纠偏识别。
2. 移动端弱网高可用与防空白兜底：幂等 API 自动禁用陈旧缓存并启用 15 秒超时 + 弱网 2 次静默重试；「知识点精讲」「压轴模型图解」「历年真题库」「错题本」全部补齐加载态与一键重试，不再把网络波动误报为无数据。
3. 手机窄屏排版与切科同步修复：修复「家长与 API」窄屏下学生信息被徽章挤压成竖排、状态标签折行及总览右侧链接换行问题；切换学科（如数学 → 英语）时严格校验数据与当前学科一致，切回「复习总览」自动补拉，杜绝跨科串屏。

四、v1.6.3 核心升级（云端免登扫码 + 1.5s 短轮询防断连 + 选择题硬约束与快慢自适应深度验算）
1. 云端公网二维码 + 10 分钟限时扫码免重登：云端托管版（https://app.learnbox.cc）拍卷与连屏弹窗统一生成公网二维码，手机微信/相机扫一下即可在 4G/5G/任意 Wi-Fi 下免重输激活码直拍同步。
2. 异步后台识卷 + 1.5 秒短轮询（彻底免疫断连与超时）：将 AI 识卷重构为 50ms 启动后台任务 + 1.5s 短轮询拉回结果（支持实时读秒与并发防重扣次），彻底杜绝手机 Wi-Fi/5G 切换、微信切后台或 Cloudflare 长连接吞包导致的界面卡死。
3. 选择题 A/B/C/D 硬约束 + 快慢自适应自动深度验算：强制选择题完整抄录四选项并输出正确选项字母与数值；常规题 7–13 秒极速返回，若后端检测到「答案未命中选项 / 答案为空 / 步骤含自纠草稿」则自动免二次扣费升级深度思考重算，并新增卡片一键「🧠 深度重算」按钮攻克几何压轴题。
4. 手机端单题体验打磨：修复单题横条切图误报「横版躺倒试卷页」问题，新增实时已耗时秒表反馈，并优化窄屏竖屏按钮防折行排版。

四、v1.6.2 核心升级（拍单题当场拉白框秒识 + 手机全自动文字旋正 + 近全屏高清调框 + 全站配图零缺漏）
1. 手机/平板新增「🎯 拍单题 · 当场框选即识」模式：复刻学习机手感，拍完立即全屏手拉四角白色 L 形框切出单题，跳过多题切分与标尺干扰，几秒钟直接在手机/平板出答案与解析并一键入错题本（保留「📄 拍整页 · 多页连拍」双模式随时切换）。
2. 全自动试卷方向识别与旋正 + 手机满屏零偏移：内置文字行投影方差 + Windows 原生离线中文/英文 OCR 批量评分，自动识别并扶正 0°/90°/180°/270° 横倒/倒拍试卷（0 API 费用），手机扫码弹窗满屏居中零灰边零偏移。
3. 人工框选矫正升级为近全屏高清缩放视图（97vw×94vh）：默认「高清铺宽」字号放大 2.5 倍、打开自动居中定位选框、支持 Ctrl+滚轮缩放与四向微调，手柄外挂绝不遮挡题干文字。
4. AI 识卷准确率大幅跃升：五科视觉识别改为「先推演 steps、再抄录 correct_ans」+ 后端答案步骤自动一致校验与空答案兜底提取；修复 AI 幻觉编造非法章节考点号问题。
5. 错题本新增「✓ 确认过关 / 撤销」手动过关按钮；真卷热力图右侧抽屉按「① 同考点优先 → ② 同题型优先（🎯 同考点·同题型）→ ③ 待通优先」双优先级重排。
6. 全站五科 484 道母题 + 64 个专题模型配图全面补齐（补绘 10 道数学精确解析几何 SVG + 化学万能多功能瓶 SVG，新增构建期配图防漏断言）；支持云端种子内测无限免配置识卷徽章与一码两用云端隔离引擎。
7. 八上五科一站全覆盖（115 考点 · 64 套互动专题工坊 · 484 道零超纲原创母题 · 21 页手绘期末 X 光地图）：
   - 📖 语文（古籍暖赭）：20 考点 + 18 首古诗词默写诊所 + 双栏文言/现代文阅读台 + 100% 必考《红岩》图谱 + 600 字作文升格工坊 + 默认拦截旧教材《昆虫记》；
   - 📐 数学（松柏墨绿）：35 考点 + 16 压轴模型（含可拖动动图）+ 138 母题 + 5 页护眼暖纸手绘期末卷；
   - 🔤 英语（牛津靛紫）：20 考点 + 左文右题双栏语篇台（语法雷达+证据句高亮）+ 纯离线英/美音精听教练 + 6 大作文模板 + 超前语法一键放行；
   - ⚡ 物理（深海蓝）：22 考点 + 12 实验专项（平面镜/凸透镜/水透镜/s-t图原生 SVG 实验室）+ 90 母题 + 「密度」校本一键放行；
   - 🧪 化学（酚酞梅紫）：18 考点 + 12 装置实验室（粗盐提纯/红磷测氧压强曲线/CO₂四花/万能瓶/供氧器）+ 88 母题 + 「专题4水」一键放行。

四、免费体验与永久买断激活
- 免激活即可直接体验五科各 4 大高频必考考点 + 各 2 个互动专题工坊 + 免费推广拍卷通道 + A4 空白重做卷打印。
- 点击界面左下角「去激活解锁」，输入激活码或离线签名凭证（LBX1.…）即可一码解锁八上五科全册；按年级永久买断有效，支持连续 30 天纯离线使用（联网自动免感续签），1 码支持 2 台电脑。
"@
Set-Content -Path (Join-Path $OutFolder '使用说明.txt') -Value $readme -Encoding UTF8

$ExePath = Join-Path $OutFolder "$AppName.exe"
$TotalMB = [math]::Round(((Get-ChildItem -Recurse $OutFolder | Measure-Object -Property Length -Sum).Sum / 1MB), 1)

# 压缩便携 ZIP 并计算 SHA-256 信任校验单（便于 VirusTotal 扫描与三大杀软白名单申诉）
$ZipPath = Join-Path $DistDir "$AppName-$AppVer-win64.zip"
if (Test-Path $ZipPath) { Remove-Item -Force $ZipPath }
Compress-Archive -Path $OutFolder -DestinationPath $ZipPath -CompressionLevel Optimal
$ZipMB = [math]::Round((Get-Item $ZipPath).Length / 1MB, 1)

$ExeSha  = (Get-FileHash -Path $ExePath -Algorithm SHA256).Hash.ToLower()
$ZipSha  = (Get-FileHash -Path $ZipPath -Algorithm SHA256).Hash.ToLower()
$ZipSize = (Get-Item $ZipPath).Length
$PackShaLines = ($PublicPacks | ForEach-Object {
    $h = (Get-FileHash -Path (Join-Path $OutPacks $_) -Algorithm SHA256).Hash.ToLower()
    "- 加密资料包 (packs/$_):`n  $h"
}) -join "`n"

# 将最终 ZIP 的 SHA-256 与体积以纯 UTF-8（无 BOM）回写到 manifest.json（供客户端自动升级强校验！）
& $VenvPy -c "import json, sys; from pathlib import Path; sha, sz = sys.argv[1], int(sys.argv[2]); [ (p.write_text(json.dumps({**d, 'app': {**d['app'], 'sha256': sha, 'size_bytes': sz}}, ensure_ascii=False, indent=2), encoding='utf-8')) for p in [Path(x) for x in sys.argv[3:]] if p.exists() and (d := json.loads(p.read_text(encoding='utf-8'))) ]" $ZipSha $ZipSize (Join-Path $Root 'packs\pack_manifest.json') (Join-Path $Root 'site\public\manifest.json') (Join-Path $OutPacks 'pack_manifest.json')

$verifyTxt = @"
LearnBox · 发版透明度与杀软白名单校验单（$AppVer）
============================================================
构建时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
架构说明：PyInstaller --onedir 绿色便携壳 + 五科 AES-256-GCM 混合防破解资料包（0 第三方扫描图）+ 全站印刷级公式与互动实验室

【一、官网下载页可直接公示的 SHA-256 校验值】
- 压缩包 ($AppName-$AppVer-win64.zip, $ZipMB MB):
  $ZipSha
- 主程序 (LearnBox.exe):
  $ExeSha
$PackShaLines

【二、零成本上线前杀软信任 3 步实操清单】
1. VirusTotal 全球 70+ 杀软引擎查杀（上传 LearnBox.exe）：
   https://www.virustotal.com/gui/home/upload
   -> 留存绿灯报告链接，直接贴到 k12.learnbox.cc 下载区！
2. 国内三大主流防护免费误报/白名单申诉通道：
   - Windows Defender (微软官方软件提交)：https://www.microsoft.com/en-us/wdsi/filesubmission
   - 360 开放平台软件认证（免费）：https://open.soft.360.cn/
   - 火绒安全误报反馈社区：https://bbs.huorong.cn/
3. 工程保持策略：
   后续仅更新题库/知识点时，只发布 packs/*.db 资料包热更，不重编 LearnBox.exe，
   确保主程序 SHA-256 长期不变，一次过白名单后可持续复用。
"@
$VerifyPath = Join-Path $DistDir 'RELEASE_VERIFY.txt'
Set-Content -Path $VerifyPath -Value $verifyTxt -Encoding UTF8

Write-Host "✅ 打包完成：$ExePath （解压 $TotalMB MB / 压缩包 $ZipMB MB）" -ForegroundColor Green
Write-Host "🔒 校验单已生成：$VerifyPath" -ForegroundColor Green
Write-Host "   EXE SHA256 = $ExeSha" -ForegroundColor DarkGray
Write-Host "   ZIP SHA256 = $ZipSha" -ForegroundColor DarkGray

if (-not $SkipCheck) {
    Write-Host '=== [5/5] 真实 .exe 冒烟验收 (--headless-check) ===' -ForegroundColor Cyan
    # 使用临时数据目录做冒烟，保证最终交付目录里的 user_data/ 保持干净空白！
    $SmokeData = Join-Path $TmpDir 'smoke_exe_userdata'
    if (Test-Path $SmokeData) { Remove-Item -Recurse -Force $SmokeData }
    $env:LEARNBOX_DATA_DIR = $SmokeData
    try {
        $proc = Start-Process -FilePath $ExePath -ArgumentList '--headless-check' -PassThru -Wait
        if ($proc.ExitCode -ne 0) {
            throw "桌面版自检失败，退出码：$($proc.ExitCode)"
        }
        $ReportPath = Join-Path $SmokeData 'headless_check.json'
        if (-not (Test-Path $ReportPath)) {
            throw "未找到自检报告：$ReportPath"
        }
        Write-Host '自检报告：' -ForegroundColor Green
        Get-Content $ReportPath -Raw | Write-Host
    } finally {
        Remove-Item Env:\LEARNBOX_DATA_DIR -ErrorAction SilentlyContinue
        Remove-Item -Recurse -Force $SmokeData -ErrorAction SilentlyContinue
    }
}

# 公开 ZIP 压缩与冒烟验收全部完成后，无损还原当前开发机原有的 user_data/（保持用户本地激活态与错题记录不丢失！）
if ($HasSavedUserData -and (Test-Path $SavedUserBackup)) {
    Get-ChildItem -Force $SavedUserBackup | ForEach-Object {
        Copy-Item -Recurse -Force $_.FullName -Destination $OutUser
    }
    Remove-Item -Recurse -Force $SavedUserBackup
    Write-Host "✅ 已自动无损还原您本机原有的 user_data/（激活状态、.device_id 与本地记录完整保留；公开 ZIP 内仍保持 100% 空白）" -ForegroundColor Green
}
