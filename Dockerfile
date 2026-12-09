# 第一階段：用 Python 把內容建置成靜態 HTML
FROM python:3.12-slim AS build

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONUTF8=1

COPY requirements-build.txt ./
RUN pip install --no-cache-dir -r requirements-build.txt

COPY content ./content
COPY scripts/build_site.py ./scripts/build_site.py
COPY web ./web
COPY public ./public
RUN python scripts/build_site.py

# 第二階段：只用 Caddy 送靜態檔
FROM caddy:2.10-alpine

ENV PORT=8501
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/build/redirects.caddy /etc/caddy/redirects.caddy
COPY --from=build /app/dist /srv

EXPOSE 8501
# Caddy 的紀錄預設寫到 stderr，Railway 會把 stderr 一律標成 error；
# 導到 stdout 後，Railway 改依 JSON 裡的 level 欄位標示（真正的 error 仍是紅色）
CMD ["sh", "-c", "exec caddy run --config /etc/caddy/Caddyfile --adapter caddyfile 2>&1"]
