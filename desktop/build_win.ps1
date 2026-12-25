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

Write-Host '=== [2/5] 生成 20 题 SymPy 验算样板、混合加密资料包 & 应用图标 ===' -ForegroundColor Cyan
& $VenvPy (Join-Path $Root 'backend\tools\generate_sample_20.py')
& $VenvPy (Join-Path $Root 'backend\tools\build_clean_pack.py')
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

Copy-Item -Force (Join-Path $Root 'packs\pack_sh_8a_math.db') (Join-Path $OutPacks 'pack_sh_8a_math.db')
if (Test-Path (Join-Path $Root 'packs\pack_manifest.json')) {
    Copy-Item -Force (Join-Path $Root 'packs\pack_manifest.json') (Join-Path $OutPacks 'pack_manifest.json')
}

$AppVer = 'v1.5.0'
$readme = @"
LearnBox · 离线学习工作台（Windows 绿色便携版 $AppVer）
============================================================

一、如何启动（如遇蓝色提示框 2 步放行）
1. 直接双击本文件夹中的「LearnBox.exe」即可打开学习工作台（无需安装、无需注册账号）。
2. 若首次启动弹出 Windows Defender SmartScreen「Windows 已保护你的电脑」蓝色提示框：
   第 1 步：点击提示框左侧文字链接「更多信息」；
   第 2 步：点击下方出现的「仍要运行」按钮即可正常打开。
   （说明：独立开发者早期版本未购买高价 EV 代码签名证书，软件 100% 本地运行、绝不上传任何隐私。）

二、文件夹三层隔离与一键备份迁移（升级绝不丢错题）
- _internal/   ：程序运行环境（支持软件内发现新版时原目录一键无损升级）
- packs/       ：只读学科资料包（如 pack_sh_8a_math.db，支持一键热更新或离线导入）
- user_data/   ：孩子的全部错题、照片、每日打卡、加密 API Key 与激活凭证
                 ★ 在软件「家长与 API」页可随时「一键导出全部数据备份 (.zip)」，换电脑后一键导入无损恢复！

三、核心高效复习闭环（v1.5.0 重大升级）
1. 期末真卷手绘红绿热力图 + 68 套考频排行：打开「复习总览」第一眼即可摊开期末真卷，红圈直连孩子薄弱错题；「知识点精讲」支持一键切换「按教材章 / 按 68 套考频排行」，红标 🔥必考 12 个核心考点一眼抓大头。
2. 138 道全重构五步剥洋葱母题 + 4 维精准同考法：35 个新八上考点全部 ≥ 3 道不同视角真题变式，高频考点达 5~6 种细分考法；错题自动精准匹配同题型同考法，0 跨考点凑数、0 雷同。
3. 手机同 Wi-Fi 扫码拍卷 + 宽屏沉浸阅读：内测推广期内置官方免费识卷通道（未激活送 10 页、激活送 50 页），支持拖框重裁原卷、一键打印无红叉 A4 空白重做卷；全站侧栏与目录支持一键收起全宽看题。

四、免费体验与永久买断激活
- 免激活即可直接体验 4 大高频必考考点（21.5 / 22.1 / 20.7 / 22.8）+ 2 个互动压轴模型 + 3 次拍照录错题 + A4 空白重做卷打印。
- 点击界面左下角「去激活解锁」，输入激活码或离线签名凭证（LBX1.…）即可解锁全册；按年级永久买断有效，支持连续 30 天纯离线使用（联网自动免感续签），1 码支持 2 台电脑。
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
$PackSha = (Get-FileHash -Path (Join-Path $OutPacks 'pack_sh_8a_math.db') -Algorithm SHA256).Hash.ToLower()

# 将最终 ZIP 的 SHA-256 与体积以纯 UTF-8（无 BOM）回写到 manifest.json（供客户端自动升级强校验！）
& $VenvPy -c "import json, sys; from pathlib import Path; sha, sz = sys.argv[1], int(sys.argv[2]); [ (p.write_text(json.dumps({**d, 'app': {**d['app'], 'sha256': sha, 'size_bytes': sz}}, ensure_ascii=False, indent=2), encoding='utf-8')) for p in [Path(x) for x in sys.argv[3:]] if p.exists() and (d := json.loads(p.read_text(encoding='utf-8'))) ]" $ZipSha $ZipSize (Join-Path $Root 'packs\pack_manifest.json') (Join-Path $Root 'site\public\manifest.json') (Join-Path $OutPacks 'pack_manifest.json')

$verifyTxt = @"
LearnBox · 发版透明度与杀软白名单校验单（$AppVer）
============================================================
构建时间：$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
架构说明：PyInstaller --onedir 绿色便携壳 + AES-256-GCM 混合防破解资料包（0 第三方扫描图）+ 全站印刷级根号/分式渲染

【一、官网下载页可直接公示的 SHA-256 校验值】
- 压缩包 ($AppName-$AppVer-win64.zip, $ZipMB MB):
  $ZipSha
- 主程序 (LearnBox.exe):
  $ExeSha
- 加密资料包 (packs/pack_sh_8a_math.db):
  $PackSha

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
