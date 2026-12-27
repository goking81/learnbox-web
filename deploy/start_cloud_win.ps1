<#
.SYNOPSIS
    学径 LearnBox · 云端多家庭口令托管模式（app.learnbox.cc）Windows 本地服务器一键启动脚本
.DESCRIPTION
    以 LEARNBOX_CLOUD_MODE=1 启动 FastAPI + Vue3 前端（默认监听 127.0.0.1:8088）：
    - 每个家庭口令拥有完全独立的物理子目录（cloud_tenants/spaces/<space_id>/）
    - 自动屏蔽本机私人原卷池（private_raw_*.db），100% 版权合规且零隐私泄露
    - 搭配 Cloudflare Tunnel（cloudflared）即可 3 分钟把 https://app.learnbox.cc 安全穿透到公网给朋友平板试用！
#>
param(
    [int]$Port = 8088,
    [string]$BindHost = "127.0.0.1",
    [string]$TenantsDir = ""
)

$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Py = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    throw "未找到 Python 虚拟环境：$Py"
}
if (-not $TenantsDir) {
    $TenantsDir = Join-Path $Root "cloud_tenants"
}

$env:LEARNBOX_CLOUD_MODE = "1"
$env:LEARNBOX_TENANTS_DIR = $TenantsDir
$env:LEARNBOX_PACKS_DIR = Join-Path $Root "packs"
$env:LEARNBOX_CLOUD_URL = "https://app.learnbox.cc"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  学径 LearnBox · 云端多家庭口令隔离模式（app.learnbox.cc）" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "监听地址  : http://$($BindHost):$Port"
Write-Host "家庭目录  : $TenantsDir"
Write-Host "公发资料包: $($env:LEARNBOX_PACKS_DIR)"
Write-Host "安全隔离  : 物理独立 DB + 独立上传目录 + 严禁加载本机私人原卷池"
Write-Host ""
Write-Host "提示：新开一个终端运行以下命令创建/查看朋友专属口令：" -ForegroundColor Yellow
Write-Host "  $Py $Root\backend\tools\manage_spaces.py create --label `"老王家八上`" --student `"小明`"" -ForegroundColor Gray
Write-Host "  $Py $Root\backend\tools\manage_spaces.py list" -ForegroundColor Gray
Write-Host ""

Set-Location (Join-Path $Root "backend")
& $Py -m uvicorn app:app --host $BindHost --port $Port
