# 第一阶段：构建前端静态文件
FROM node:22-alpine AS fe-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# 第二阶段：运行 FastAPI 后端 + 托管前端产物（支持云端多家庭口令隔离模式）
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir fastapi uvicorn python-multipart httpx pillow cryptography sympy
COPY backend/ ./backend/
COPY --from=fe-build /app/frontend/dist ./frontend/dist
EXPOSE 8088
CMD ["uvicorn", "app:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8088"]
