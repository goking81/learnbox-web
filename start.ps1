$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
Write-Host "启动学径 LearnBox Web 工作台 -> http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "同局域网手机可直接用本机局域网 IP:8000 访问测试" -ForegroundColor Cyan
& "D:\LearnBox-Web\.venv\Scripts\uvicorn.exe" app:app --app-dir "D:\LearnBox-Web\backend" --host 0.0.0.0 --port 8000
