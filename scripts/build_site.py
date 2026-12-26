"""把網站內容建置成靜態 HTML。

來源：
    content/site_content.py   首頁文字（只取中文 zh）
    web/                      樣式與 favicon
    public/avatar.jpg, public/og-image.png  照片與分享預覽圖

輸出到 dist/（不進 git，Docker 建置時產生）：
    index.html、各頁的 index.html、404.html、assets/、robots.txt、sitemap.xml
另外輸出 build/redirects.caddy：舊網址的轉址規則（不公開，由 Caddyfile 匯入）

筆記文章已搬到品牌頁 www.whotiger.com/articles/（原稿在 whotiger-brand 的 content/articles/）。

用法：
    python scripts/build_site.py
"""

from __future__ import annotations

import hashlib
import html
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from content.site_content import SITE_CONTENT

SITE_URL = "https://dexter.whotiger.com"
SITE_TITLE = "Dexter Chang｜AI 應用與自動化"
WEB_DIR = ROOT / "web"
# 樣式檔版本：內容一改網址就變，避免訪客瀏覽器用到快取的舊樣式（Caddy 對 /assets 快取 1 天）
CSS_VERSION = hashlib.sha256((WEB_DIR / "style.css").read_bytes()).hexdigest()[:8]
PUBLIC_DIR = ROOT / "public"
DIST_DIR = ROOT / "dist"
REDIRECTS_FILE = ROOT / "build" / "redirects.caddy"
LANG = "zh"
# 筆記文章都在品牌頁；新文章只在那邊新增，這裡不用改
ARTICLES_URL = "https://www.whotiger.com/articles/"
# 2026-12-27 搬到品牌頁的文章：舊網址要一直轉過去，不要刪減
MOVED_NOTES = (
    "ai-skill-static-review",
    "api-integration-checklist",
    "deidentify-notes-before-publishing",
    "ecpay-webhook-utf8-checkmac",
    "gas-gemini-form-classify",
    "line-push-notification",
    "localhost-server-host-check",
    "n8n-ai-workflow-debug",
    "pandas-3-missing-values",
    "sqlite-idempotent-load",
)
# GitProfile 技術作品頁（GitHub Pages）
GITPROFILE_URL = "https://dexter-chang.github.io/"


def esc(text: str) -> str:
    """跳脫 HTML 特殊字元（含引號，可放進屬性值）。"""
    return html.escape(text, quote=True)


def zh(value: dict[str, str] | str) -> str:
    """取中文文字；值本身是字串時直接回傳。"""
    if isinstance(value, str):
        return value
    return value[LANG]


def head(title: str, description: str, path: str, og_type: str = "website") -> str:
    """產生 <head>，含 description、og 與 twitter 分享標籤。"""
    url = f"{SITE_URL}{path}"
    image = f"{SITE_URL}/assets/og-image.png"
    return f"""<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(url)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f4f6f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#17191c" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Dexter Chang">
<meta property="og:locale" content="zh_TW">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Dexter Chang｜AI 應用與自動化工程師">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{image}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&amp;display=swap">
<link rel="stylesheet" href="/assets/style.css?v={CSS_VERSION}">
</head>"""


def nav(current: str = "") -> str:
    """全站共用的頁首（單頁自然型）：名字＋找我合作、看我的履歷、筆記。

    current 是目前頁面的路徑：首頁用 "/"，段落連結直接用 #錨點；其他頁連回首頁的段落。
    """
    links = []
    for item in SITE_CONTENT["home"]["nav"]:
        href = item["href"]
        if href.startswith("#") and current != "/":
            href = "/" + href
        is_current = current != "/" and current.startswith(href) and not href.startswith("/#")
        attr = ' aria-current="page"' if is_current else ""
        links.append(f'<a href="{esc(href)}"{attr}>{esc(item["label"])}</a>')
    return f"""<header class="home-nav"><div class="wrap">
  <a class="brand" href="/">{esc(SITE_CONTENT["profile"]["name"])}</a>
  <nav aria-label="主要導覽">{"".join(links)}</nav>
</div></header>"""


def footer() -> str:
    year = date.today().year
    return f'<footer><div class="wrap">© {year} {esc(SITE_CONTENT["profile"]["name"])}</div></footer>'


def page(title: str, description: str, path: str, body: str, og_type: str = "website") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
{head(title, description, path, og_type)}
<body>
<a class="skip" href="#main">跳到主要內容</a>
{body}
{footer()}
</body>
</html>
"""


def linkedin_href() -> str:
    for item in SITE_CONTENT["profile"]["profileLinks"]:
        if "linkedin.com" in item["href"]:
            return item["href"]
    raise ValueError("site_content 缺少 LinkedIn 連結")


def github_href() -> str:
    for item in SITE_CONTENT["profile"]["profileLinks"]:
        if item["href"].rstrip("/") == "https://github.com/Dexter-Chang":
            return item["href"]
    raise ValueError("site_content 缺少 GitHub 個人頁連結")


def page_head(title: str, lead: str) -> str:
    """分頁最上方的標題區。"""
    return f"""<header class="page-head"><div class="wrap">
  <h1>{esc(title)}</h1>
  <p class="section-lead">{esc(lead)}</p>
</div></header>"""


# 作品區的說明：講明是示範專案、不含客戶資料
DEMO_LEAD = "以下是示範專案，用來展示我能交付的內容，不包含任何客戶資料。每個都附原始碼，其中幾個可以直接在網頁上試用。"


def project_card(project: dict) -> str:
    live = next((l["href"] for l in project["links"] if zh(l["label"]) == "Live Demo"), None)
    repo = next((l["href"] for l in project["links"] if "github.com" in l["href"]), None)
    buttons = []
    if live:
        buttons.append(f'<a class="btn pri" href="{esc(live)}">線上試用</a>')
    if repo:
        buttons.append(f'<a class="btn sec" href="{esc(repo)}">看原始碼</a>')
    chips = f'<span class="chip">{esc(zh(project["tag"]))}</span>'
    if live:
        chips += '<span class="chip">可線上試用</span>'
    details = "".join(
        f'<p class="fit"><strong>{label}</strong>{esc(zh(project[key]))}</p>'
        for key, label in (("demonstrates", "示範了："), ("fit", "適合："))
        if key in project
    )
    return (
        f'<article class="card"><div class="chips">{chips}</div><h3>{esc(zh(project["title"]))}</h3>'
        f'<p>{esc(zh(project["description"]))}</p>{details}'
        f'<div class="meta">{esc(" · ".join(project["stack"]))}</div>'
        f'<div class="btns">{"".join(buttons)}</div></article>'
    )


def contact_block(heading_tag: str = "h2") -> str:
    contact = SITE_CONTENT["contact"]
    return f"""<div class="contact">
    <{heading_tag} id="contact-title">{esc(zh(contact["heading"]))}</{heading_tag}>
    <p>{esc(zh(contact["description"]))}</p>
    <div class="btns"><a class="btn pri" href="mailto:{esc(contact["email"])}">寫信給我</a><a class="btn sec" href="{esc(linkedin_href())}">LinkedIn</a><a class="btn sec" href="{esc(github_href())}">GitHub</a></div>
  </div>"""


def home_demo_card(demo: dict) -> str:
    """首頁示範作品卡片：從 projects 找出同一個 repo 的線上試用連結與技術標籤。"""
    project = next(
        (p for p in SITE_CONTENT["projects"] if any(l["href"] == demo["repo"] for l in p["links"])),
        None,
    )
    if project is None:
        raise ValueError(f"home.demos 的 repo 在 projects 找不到：{demo['repo']}")
    live = next((l["href"] for l in project["links"] if zh(l["label"]) == "Live Demo"), None)
    buttons = f'<a class="btn sec" href="{esc(demo["repo"])}">看原始碼</a>'
    if live:
        buttons = f'<a class="btn pri" href="{esc(live)}">線上試用</a>' + buttons
    return (
        f'<article class="card"><p class="tag">{esc(demo["tag"])}</p>'
        f'<h3>{esc(demo["headline"])}</h3><p>{esc(demo["description"])}</p>'
        f'<div class="meta">{esc(zh(project["title"]))}・{esc(" · ".join(project["stack"]))}</div>'
        f'<div class="btns">{buttons}</div></article>'
    )


def render_index() -> str:
    """首頁：單頁自然型。開場 → 接案合作與示範作品 → 經歷 → 聯絡，筆記等由頂部連結進入。"""
    home = SITE_CONTENT["home"]
    contact = SITE_CONTENT["contact"]
    services = "".join(
        f'<article class="card"><h3>{esc(s["title"])}</h3><p>{esc(s["description"])}</p></article>'
        for s in home["services"]
    )
    demos = "".join(home_demo_card(d) for d in home["demos"])
    steps = "".join(
        f'<li class="card"><span class="num">{i}</span><h3>{esc(st["title"])}</h3><p>{esc(st["description"])}</p></li>'
        for i, st in enumerate(home["steps"], start=1)
    )
    roles = "".join(f"<li>{esc(r)}</li>" for r in home["roles"])
    history = "".join(
        f'<li><h3>{esc(job_title(job))}</h3><p class="when">{esc(job["period"])}</p>'
        f'<p>{esc(job["description"])}</p></li>'
        for job in SITE_CONTENT["about"]["background"]
    )
    skills = "".join(f"<li>{esc(x)}</li>" for x in home["skills"])
    email = contact["email"]
    body = f"""{nav("/")}
<main id="main" class="home">
<section class="intro"><div class="wrap">
  <img src="/assets/avatar.jpg" width="400" height="400" alt="Dexter 的照片">
  <div>
    <h1>{esc(home["title"])}</h1>
    <p class="lead">{esc(home["lead"])}{esc(home["availability"])}</p>
  </div>
</div></section>

<section id="work" aria-labelledby="work-title"><div class="wrap">
  <p class="eyebrow">{esc(home["workEyebrow"])}</p>
  <h2 id="work-title">{esc(home["workTitle"])}</h2>
  <div class="grid">{services}</div>

  <div class="section-top" id="demos"><h2 id="demos-title">{esc(home["demoTitle"])}</h2><a class="more" href="{esc(GITPROFILE_URL)}">技術作品頁</a></div>
  <p class="section-lead">{esc(home["demoLead"])}</p>
  <div class="grid wide">{demos}</div>

  <h2 id="steps-title">{esc(home["stepsTitle"])}</h2>
  <ol class="grid steps" aria-labelledby="steps-title">{steps}</ol>
</div></section>

<section id="resume" class="band" aria-labelledby="roles-title"><div class="wrap">
  <p class="eyebrow">{esc(home["resumeEyebrow"])}</p>
  <h2 id="roles-title">{esc(home["rolesTitle"])}</h2>
  <ul class="roles">{roles}</ul>
  <div class="resume-cols">
    <div>
      <h2>{esc(home["historyTitle"])}</h2>
      <ol class="history">{history}</ol>
    </div>
    <div>
      <h2>{esc(home["skillsTitle"])}</h2>
      <ul class="skills">{skills}</ul>
      {credentials_html()}
      <div class="btns start"><a class="btn line" href="/about/">看完整介紹</a><a class="btn line" href="{esc(linkedin_href())}">LinkedIn</a></div>
    </div>
  </div>
</div></section>

<section id="contact" class="dark" aria-labelledby="contact-title"><div class="wrap">
  <h2 id="contact-title">{esc(home["contactTitle"])}</h2>
  <p>{esc(home["contactText"])}</p>
  <div class="btns"><a class="btn warm" href="mailto:{esc(email)}">寫信給我</a></div>
  <p class="mail">{esc(email)}</p>
</div></section>
</main>"""
    return page(SITE_TITLE, zh(SITE_CONTENT["seo"]["description"]), "/", body)


def render_work() -> str:
    services = SITE_CONTENT["services"]
    service_cards = "".join(
        f'<article class="card"><h3>{esc(zh(s["title"]))}</h3><p>{esc(zh(s["description"]))}</p></article>'
        for s in services["items"]
    )
    body = f"""{nav("/work/")}
<main id="main">
{page_head("示範作品", DEMO_LEAD)}
<section aria-labelledby="projects-title"><div class="wrap">
  <h2 id="projects-title" class="visually-hidden">作品列表</h2>
  <div class="grid">{"".join(project_card(p) for p in SITE_CONTENT["projects"])}</div>
  <div class="btns start"><a class="btn sec" href="{esc(GITPROFILE_URL)}">看技術作品頁</a><a class="btn sec" href="{esc(github_href())}">GitHub 主頁</a></div>
</div></section>
<section id="services" aria-labelledby="services-title"><div class="wrap">
  <h2 id="services-title">{esc(zh(services["title"]))}</h2>
  <div class="grid">{service_cards}</div>
</div></section>
</main>"""
    return page(f"示範作品｜{SITE_TITLE}", "Dexter 自己做的示範作品，附原始碼，部分可以線上試用。", "/work/", body)


def job_title(job: dict) -> str:
    return f'{job["role"]}・{job["org"]}' if job["role"] else job["org"]


def credentials_html(heading_tag: str = "h3") -> str:
    """證照、訓練與學歷（首頁與關於我共用）。"""
    about = SITE_CONTENT["about"]
    certs = "".join(f"<li>{esc(x)}</li>" for x in about["certs"])
    training = "".join(
        f'<li>{esc(t["name"])}<span class="when">{esc(t["period"])}</span></li>' for t in about["training"]
    )
    edu = about["education"]
    return f"""<div class="creds">
      <{heading_tag}>證照</{heading_tag}><ul class="roles small">{certs}</ul>
      <{heading_tag}>訓練</{heading_tag}><ul class="plain">{training}</ul>
      <{heading_tag}>學歷</{heading_tag}><ul class="plain"><li>{esc(edu["name"])}<span class="when">{esc(edu["period"])}</span></li></ul>
    </div>"""


def render_about() -> str:
    about = SITE_CONTENT["about"]
    intro = "".join(f"<p>{esc(line)}</p>" for line in about["intro"])
    help_cards = "".join(
        f'<article class="card"><h3>{esc(item["title"])}</h3><p>{esc(item["description"])}</p></article>'
        for item in about["help"]
    )
    jobs = "".join(
        f'<li><h3>{esc(job["org"])}</h3>'
        + f'<div class="meta">{esc(" ・ ".join(x for x in (job["role"], job["period"]) if x))}</div>'
        + f'<p>{esc(job["description"])}</p></li>'
        for job in about["background"]
    )
    paragraphs = "".join(f"<p>{esc(zh(p))}</p>" for p in about["paragraphs"])
    focuses = "".join(f"<li>{esc(zh(f))}</li>" for f in about["focuses"])
    lead = zh(about["lead"])
    body = f"""{nav("/about/")}
<main id="main">
{page_head("關於我", lead)}
<section aria-label="自我介紹"><div class="wrap">
  <div class="about single"><article class="card">{intro}</article></div>
</div></section>
<section aria-labelledby="help-title"><div class="wrap">
  <h2 id="help-title">我能幫上忙的地方</h2>
  <div class="grid">{help_cards}</div>
</div></section>
<section aria-labelledby="background-title"><div class="wrap">
  <h2 id="background-title">我的背景</h2>
  <div class="about single"><article class="card"><ol class="timeline">{jobs}</ol></article></div>
</div></section>
<section aria-labelledby="creds-title"><div class="wrap">
  <h2 id="creds-title">證照、訓練與學歷</h2>
  <div class="about single"><article class="card">{credentials_html()}</article></div>
</div></section>
<section aria-labelledby="how-title"><div class="wrap">
  <h2 id="how-title">{esc(zh(about["title"]))}</h2>
  <div class="about">
    <article class="card">{paragraphs}</article>
    <article class="card"><h3>適合找我的情況</h3><ul>{focuses}</ul></article>
  </div>
  <div class="btns start"><a class="btn pri" href="/contact/">聯絡我</a></div>
</div></section>
</main>"""
    return page(f"關於我｜{SITE_TITLE}", lead, "/about/", body)


def render_contact() -> str:
    body = f"""{nav("/contact/")}
<main id="main"><div class="wrap page-top">
  {contact_block("h1")}
</div></main>"""
    return page(f"聯絡我｜{SITE_TITLE}", zh(SITE_CONTENT["contact"]["description"]), "/contact/", body)


def render_404() -> str:
    body = f"""{nav()}
<main id="main"><div class="wrap">
<article class="article">
  <h1>找不到這個頁面</h1>
  <p>網址可能打錯了，或這個頁面已經搬走。</p>
  <div class="btns start"><a class="btn pri" href="/">回到首頁</a><a class="btn sec" href="{esc(ARTICLES_URL)}">看筆記列表</a></div>
</article>
</div></main>"""
    return page("找不到頁面｜Dexter Chang", zh(SITE_CONTENT["seo"]["description"]), "/404.html", body)


def render_redirects() -> str:
    """舊網址的 Caddy 轉址規則（依序比對）。

    搬到品牌頁的文章與筆記列表轉到品牌頁；舊 Streamlit 的 ?note= 網址也直接轉過去；/projects 轉到 /work/。
    """
    lines = ["route {"]
    for slug in MOVED_NOTES:
        name = f"@old_note_{slug.replace('-', '_')}"
        lines.append(f"\t{name} {{\n\t\tpath /notes /notes/\n\t\tquery note={slug}\n\t}}")
        lines.append(f"\tredir {name} {ARTICLES_URL}{slug}/ 301")
        lines.append(f"\tredir /notes/{slug} {ARTICLES_URL}{slug}/ 301")
        lines.append(f"\tredir /notes/{slug}/ {ARTICLES_URL}{slug}/ 301")
    lines.append(f"\tredir /notes {ARTICLES_URL} 301")
    lines.append(f"\tredir /notes/ {ARTICLES_URL} 301")
    lines.append("\tredir /projects /work/ 301")
    lines.append("\tredir /projects/ /work/ 301")
    lines.append("}")
    return "\n".join(lines) + "\n"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build() -> None:
    """清空並重建 dist/。"""
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    assets = DIST_DIR / "assets"
    assets.mkdir(parents=True)
    for name in ("style.css", "favicon.svg"):
        shutil.copy2(WEB_DIR / name, assets / name)
    for name in ("avatar.jpg", "og-image.png"):
        shutil.copy2(PUBLIC_DIR / name, assets / name)

    write(DIST_DIR / "index.html", render_index())
    write(DIST_DIR / "work" / "index.html", render_work())
    write(DIST_DIR / "about" / "index.html", render_about())
    write(DIST_DIR / "contact" / "index.html", render_contact())
    write(DIST_DIR / "404.html", render_404())
    write(DIST_DIR / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = [f"{SITE_URL}{p}" for p in ("/", "/work/", "/about/", "/contact/")]
    sitemap = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    write(
        DIST_DIR / "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap}</urlset>\n',
    )
    write(REDIRECTS_FILE, render_redirects())
    print(f"已建置 {DIST_DIR}：主要頁面 4 頁、文章轉址 {len(MOVED_NOTES)} 篇")


if __name__ == "__main__":
    build()
