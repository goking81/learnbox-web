$ErrorActionPreference = "Stop"
Write-Host "预览 k12.learnbox.cc 产品官网 -> http://127.0.0.1:8001" -ForegroundColor Green
& "D:\LearnBox-Web\.venv\Scripts\python.exe" -m http.server 8001 --directory "D:\LearnBox-Web\site\dist" --bind 127.0.0.1
