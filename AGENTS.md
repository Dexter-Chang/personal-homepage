# AGENTS.md

給維護這個專案的人與 AI 編碼工具看的說明。對外介紹寫在 `README.md`。

這是公開 repo，本檔也看得到：不要寫金鑰、token、個人資料或本機路徑。

## 專案概要

Dexter Chang 的個人網站（https://dexter.whotiger.com/），純 HTML／CSS 靜態網站：首頁、作品（`/work/`）、筆記（`/notes/`）、關於我（`/about/`）、聯絡我（`/contact/`），加上每篇筆記一頁。各頁共用同一個頁首（名字＋找我合作、看我的履歷、筆記），並標示目前所在頁面。

內容集中在 Python 資料檔與 Markdown 筆記，由建置腳本產生 HTML，部署在 Railway，用 Caddy 送出靜態檔。

## 檔案

| 檔案 | 用途 |
| --- | --- |
| `content/site_content.py` | 首頁、經歷、作品、合作方式、聯絡文字（網站只用 `zh` 中文） |
| `content/notes/*.md` | 筆記（frontmatter + Markdown） |
| `web/style.css` | 版面樣式（設計規範見下方） |
| `web/favicon.svg` | 網站小圖示 |
| `public/profile.jpg` | 原始照片 |
| `public/avatar.jpg` | 首頁頭像（由 `make_share_images.py` 產生） |
| `public/og-image.png` | 分享預覽圖 1200×630（由 `make_share_images.py` 產生） |
| `scripts/build_site.py` | 產生器：輸出 `dist/` 與 `build/redirects.caddy` |
| `scripts/make_share_images.py` | 換照片或改預覽圖時手動執行 |
| `Caddyfile` | 伺服器設定（監聽 `PORT`、安全標頭、舊網址轉址、404） |
| `Dockerfile` | 兩階段：Python 建置 → Caddy 送檔 |
| `requirements-build.txt` | 建置用套件（固定版本） |

`dist/` 與 `build/` 是建置產物，不進 git。

## 在自己電腦預覽

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe scripts/build_site.py
```

產生的 `dist/` 用 Docker 預覽最接近線上環境（轉址與 404 也會生效）：

```powershell
docker build -t personal-homepage .
docker run --rm -e PORT=8501 -p 8501:8501 personal-homepage
```

打開 `http://localhost:8501`。Railway 會以 `PORT` 環境變數指定埠號，Caddyfile 已照此設定。

## 修改內容

- 首頁（單頁自然型：開場、接案合作、示範作品、合作怎麼開始、經歷、聯絡）：改 `content/site_content.py` 的 `home`；示範作品卡片用 `repo` 對應 `projects` 取得技術標籤與線上試用連結。
- 經歷、證照、訓練、學歷：改 `about` 的 `background`、`certs`、`training`、`education`（首頁與關於我共用）。依本人履歷資料填寫，不自行增改公司、職稱、期間。
- 其他頁面文字：改 `content/site_content.py` 的 `zh` 欄位（`en` 目前沒有使用）。
- 照片：替換 `public/profile.jpg` 後執行 `scripts/make_share_images.py`；臉部裁切範圍在腳本的 `FACE_BOX`。
- 樣式：改 `web/style.css`。
- 分享標題與描述：首頁取 `SITE_TITLE` 與 `seo.description`；筆記頁取筆記的 `title` 與 `summary`。

## 新增筆記

在 `content/notes/` 建立 UTF-8 的 `.md` 檔：

```markdown
---
title: 我的筆記
summary: 這篇筆記的簡短介紹（也會當成分享描述）。
date: 2026-10-26
slug: my-note
category: integration
lang: zh
tags:
  - python
---

# 我的筆記

內文……
```

- 網址是 `/notes/<slug>/`；slug 只能用小寫英文、數字與 `-`，不可重複。
- `category` 必填：`ai`（AI 自動化）、`integration`（系統串接）、`data`（資料處理）、`security`（安全把關）。筆記頁依此分組；要改分類名稱或順序，改 `build_site.py` 的 `CATEGORIES`。
- `draft: true` 的筆記不發布。
- frontmatter 只支援 `key: value` 與兩個空白開頭的 `- 項目` 清單。
- 內文第一行若是和 `title` 相同的 `#` 標題，會自動省略（頁面已有標題）。
- 不支援 Obsidian 的 `[[內部連結]]`，出現時建置會失敗並指出檔案。

## 舊網址轉址

舊 Streamlit 版的網址會 301 轉到新位置：`/notes?note=<slug>` → `/notes/<slug>/`、`/projects` → `/work/`。`/notes/`、`/about/` 現在是真正的頁面，不再轉址。規則由 `build_site.py` 依已發布的筆記產生，Caddyfile 匯入。

## 設計規範（單頁自然型）

| 項目 | 淺色 | 深色 |
|---|---|---|
| 背景 | `#F4F5F7` | `#17191C` |
| 卡片 | `#FFFFFF` | `#212428` |
| 文字 | `#1C1F24` | `#ECEEF0` |
| 次要文字 | `#3A3F47` | `#B3B9C2` |
| 重點色（磚橘） | `#B23C0A` | `#F2A065` |
| 聯絡區深色底／按鈕 | `#1C1F24`／`#F2A065` | `#0F1114`／`#F2A065` |
| 標籤底／字 | `#FDECE8`／`#8F2A20` | `#3A2220`／`#F6B3A9` |

- 字型 Noto Sans TC（Google Fonts），內文 17px、行高 1.75；次要文字不低於 14px。
- 卡片圓角 16px、按鈕 14px；可點區域至少 48px 高。
- 淺色／深色以 `prefers-color-scheme` 跟系統切換。
- 不用 JavaScript；CSP 設定 `script-src 'none'`，也不允許行內 `style=`，樣式一律寫在 `web/style.css`。

## 修改時注意

- 不要手動改 `dist/` 與 `build/`：內容改來源檔，再重新建置。
- 品牌頁（www.whotiger.com，[whotiger-brand](https://github.com/Dexter-Chang/whotiger-brand)）直接連到這裡的筆記網址；改或刪除 slug 時，那邊的 `site.yaml` 要一起改。
- `Dockerfile` 只複製建置需要的檔案；新增建置會用到的資料夾或腳本時要補 `COPY`。

## 手動檢查

1. 首頁與每篇筆記在手機（375px）與桌機、淺色與深色都正常顯示。
2. 原始碼有 `<title>`、`description` 與 `og:` 標籤（`curl` 即可確認）。
3. 所有外部連結可開啟；舊網址轉址正確；不存在的網址顯示 404 頁。
4. 草稿筆記沒有出現在列表，也沒有對應網址。
