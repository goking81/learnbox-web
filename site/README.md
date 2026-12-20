# k12.learnbox.cc 产品介绍与在线试玩官网（纯静态）

位置：`D:\LearnBox-Web\site`
构建产物：`D:\LearnBox-Web\site\dist\`（纯 HTML/CSS/JS，零后端依赖，0 张第三方教辅截图，100% 原创改写例题与自绘 SVG 动图）

## 1. 本地预览

```powershell
cd D:\LearnBox-Web\site
npm run dev
```

或使用 `D:\LearnBox-Web\start_site.ps1` 直接在 `http://127.0.0.1:8001` 预览生产构建版 `dist/`。

## 2. 免费部署到 Cloudflare Pages（绑定 `k12.learnbox.cc`）

1. 先构建生产静态文件：
   ```powershell
   cd D:\LearnBox-Web\site
   npm run build
   ```
2. 登录 Cloudflare → **Workers & Pages** → **Create** → **Pages** → **Upload assets**（或连接 GitHub 仓库，构建目录填 `site`，构建命令 `npm run build`，输出目录 `dist`）。
3. 把 `D:\LearnBox-Web\site\dist` 整个文件夹拖进去部署。
4. 在项目的 **Custom domains** 里添加 `k12.learnbox.cc`，Cloudflare 自动配好 DNS 和 HTTPS 证书（全免费、全球 CDN、抗高并发）。
