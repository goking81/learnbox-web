@echo off
chcp 65001 >nul
title 学径 LearnBox - 平板/手机连屏防火墙一键放行工具

:: 自动检测管理员权限；若家长直接双击打开，自动弹出 UAC 提权窗口
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo 正在请求 Windows 管理员权限以放行 LearnBox 局域网连屏端口...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo ============================================================
echo   学径 LearnBox · 平板 / 手机同 Wi-Fi 连屏一键放行工具
echo ============================================================
echo.
echo [1/3] 正在解除 Windows 防火墙对 LearnBox 的公用网络阻止规则...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-NetFirewallRule -Direction Inbound -Action Block -ErrorAction SilentlyContinue | Where-Object { $_.DisplayName -match 'LearnBox|learnbox' } | Set-NetFirewallRule -Action Allow" >nul 2>&1

echo [2/3] 正在放行 LearnBox 局域网端口 (TCP 8000-8099，含专用与公用网络)...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-NetFirewallRule -DisplayName 'LearnBox LAN 8000' -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue; Get-NetFirewallRule -DisplayName 'LearnBox LAN 8000-8099' -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue; New-NetFirewallRule -DisplayName 'LearnBox LAN 8000-8099' -Direction Inbound -Protocol TCP -LocalPort 8000-8099 -Profile Any -Action Allow | Out-Null"

echo [3/3] 正在读取本机局域网地址...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | ForEach-Object { Write-Host ('  当前电脑局域网地址: http://' + $_.IPAddress + ':8000  (' + $_.InterfaceAlias + ')') -ForegroundColor Green }"

echo.
echo ============================================================
echo   已完成 Windows 防火墙放行！请回到平板/手机刷新网页重试。
echo.
echo   如仍提示「服务器已停止响应」，请再检查以下 2 项：
echo   1. 装有 360安全卫士 / 火绒 / 电脑管家 时，请将 LearnBox.exe 加入信任白名单；
echo   2. 确认平板未连「访客 Wi-Fi」且未开启全局 VPN，平板 IP 前三段应与上方一致。
echo ============================================================
echo.
pause
