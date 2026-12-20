"""把網站內容建置成靜態 HTML。

來源：
    content/site_content.py   首頁文字（只取中文 zh）
    content/notes/*.md        筆記（frontmatter + Markdown；draft: true 不發布）
    web/                      樣式與 favicon
    public/avatar.jpg, public/og-image.png  照片與分享預覽圖

輸出到 dist/（不進 git，Docker 建置時產生）：
    index.html、notes/<slug>/index.html、404.html、assets/、robots.txt、sitemap.xml
另外輸出 build/redirects.caddy：舊 Streamlit 網址的轉址規則（不公開，由 Caddyfile 匯入）

用法：
    python scripts/build_site.py
"""

from __future__ import annotations

import hashlib
import html
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from content.site_content import SITE_CONTENT

SITE_URL = "https://dexter.whotiger.com"
SITE_TITLE = "Dexter Chang｜AI 應用與自動化"
NOTES_DIR = ROOT / "content" / "notes"
WEB_DIR = ROOT / "web"
# 樣式檔版本：內容一改網址就變，避免訪客瀏覽器用到快取的舊樣式（Caddy 對 /assets 快取 1 天）
CSS_VERSION = hashlib.sha256((WEB_DIR / "style.css").read_bytes()).hexdigest()[:8]
PUBLIC_DIR = ROOT / "public"
DIST_DIR = ROOT / "dist"
REDIRECTS_FILE = ROOT / "build" / "redirects.caddy"
LANG = "zh"
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# 全部學習筆記的公開 repo（2026-12-13 改為公開）；設成 False 可隱藏筆記頁的入口按鈕
NOTES_REPO_URL = "https://github.com/Dexter-Chang/tiger-notes-public"
# GitProfile 技術作品頁（GitHub Pages）
GITPROFILE_URL = "https://dexter-chang.github.io/"
SHOW_NOTES_REPO = True
# 筆記分類：左邊是 frontmatter 的 category 值，筆記頁依這裡的順序分組
CATEGORIES = {
    "ai": "AI 自動化",
    "integration": "系統串接",
    "data": "資料處理",
    "security": "安全把關",
}


@dataclass
class Note:
    """一篇筆記的中繼資料與內文。"""

    slug: str
    title: str
    summary: str
    date: date
    category: str
    tags: list[str] = field(default_factory=list)
    body_html: str = ""


def esc(text: str) -> str:
    """跳脫 HTML 特殊字元（含引號，可放進屬性值）。"""
    return html.escape(text, quote=True)


def zh(value: dict[str, str] | str) -> str:
    """取中文文字；值本身是字串時直接回傳。"""
    if isinstance(value, str):
        return value
    return value[LANG]


def parse_frontmatter(text: str, source: Path) -> tuple[dict[str, str | list[str]], str]:
    """解析筆記開頭的 frontmatter（只支援 `key: value` 與 `  - item` 清單）。

    Args:
        text: 整份 Markdown 文字。
        source: 檔案路徑，用於錯誤訊息。

    Returns:
        (中繼資料, 內文 Markdown)。

    Raises:
        ValueError: 沒有 frontmatter 或格式不符。
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{source}: 缺少 frontmatter")
    meta: dict[str, str | list[str]] = {}
    current_list: list[str] | None = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return meta, "\n".join(lines[index + 1 :])
        if line.startswith("  - ") and current_list is not None:
            current_list.append(line[4:].strip())
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"{source}: 無法解析 frontmatter 第 {index + 1} 行")
        value = value.strip()
        if value:
            meta[key.strip()] = value
            current_list = None
        else:
            current_list = []
            meta[key.strip()] = current_list
    raise ValueError(f"{source}: frontmatter 沒有結尾的 ---")


def load_notes() -> list[Note]:
    """讀取已發布的筆記，依日期新到舊排序。"""
    md = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    notes: list[Note] = []
    for path in sorted(NOTES_DIR.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"), path)
        if str(meta.get("draft", "false")).lower() == "true":
            continue
        slug = str(meta["slug"])
        if not SLUG_PATTERN.match(slug):
            raise ValueError(f"{path}: slug 格式不符：{slug}")
        if "[[" in body:
            raise ValueError(f"{path}: 含 Obsidian 內部連結 [[...]]，靜態版不支援")
        title = str(meta["title"])
        # 內文第一行若是與標題相同的 H1，由頁面標題取代，避免重複
        body = re.sub(rf"^\s*#\s+{re.escape(title)}\s*\n", "", body, count=1)
        md.reset()
        tags = meta.get("tags", [])
        category = str(meta.get("category", ""))
        if category not in CATEGORIES:
            raise ValueError(f"{path}: category 必須是 {', '.join(CATEGORIES)} 其中之一：{category!r}")
        notes.append(
            Note(
                slug=slug,
                title=title,
                summary=str(meta["summary"]),
                date=date.fromisoformat(str(meta["date"])),
                category=category,
                tags=list(tags) if isinstance(tags, list) else [str(tags)],
                body_html=md.convert(body),
            )
        )
    slugs = [note.slug for note in notes]
    if len(slugs) != len(set(slugs)):
        raise ValueError("筆記 slug 重複")
    return sorted(notes, key=lambda note: note.date, reverse=True)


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


NAV_ITEMS = (("/work/", "作品"), ("/notes/", "筆記"), ("/about/", "關於我"), ("/contact/", "聯絡我"))


def nav(current: str = "") -> str:
    """頁首導覽（捲動時固定在上方）；current 是目前頁面的路徑，用來標示所在位置。"""
    current_attr = ' aria-current="page"'
    links = "".join(
        f'<a href="{href}"{current_attr if href == current else ""}>{label}</a>'
        for href, label in NAV_ITEMS
    )
    return f"""<nav class="site-nav" aria-label="主要導覽"><div class="wrap">
  <a class="brand" href="/">{esc(SITE_CONTENT["profile"]["name"])}</a>
  <div class="links">{links}</div>
</div></nav>"""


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


def note_card(n: Note, show_category: bool = False) -> str:
    """筆記卡片；首頁不分組，所以用標籤顯示分類。"""
    chip = f'<span class="chip">{esc(CATEGORIES[n.category])}</span>' if show_category else ""
    return (
        f'<article class="card">{chip}<h3><a href="/notes/{n.slug}/">{esc(n.title)}</a></h3>'
        f"<p>{esc(n.summary)}</p>"
        f'<div class="meta"><time datetime="{n.date.isoformat()}">{n.date.isoformat()}</time></div>'
        f'<div class="btns"><a class="btn sec" href="/notes/{n.slug}/" aria-label="閱讀文章：{esc(n.title)}">閱讀文章</a></div></article>'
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


def render_index(notes: list[Note]) -> str:
    """首頁：單頁自然型。開場 → 接案合作與示範作品 → 經歷 → 聯絡，筆記等由頂部連結進入。"""
    del notes  # 首頁不列筆記，從頂部連結進筆記頁
    home = SITE_CONTENT["home"]
    profile = SITE_CONTENT["profile"]
    contact = SITE_CONTENT["contact"]
    links = "".join(f'<a href="{esc(item["href"])}">{esc(item["label"])}</a>' for item in home["nav"])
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
    body = f"""<header class="home-nav"><div class="wrap">
  <a class="brand" href="/">{esc(profile["name"])}</a>
  <nav aria-label="頁面段落">{links}</nav>
</div></header>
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


def render_notes_index(notes: list[Note]) -> str:
    repo_link = (
        f'<div class="btns start"><a class="btn sec" href="{esc(NOTES_REPO_URL)}">'
        "看全部學習筆記（GitHub）</a></div>"
        if SHOW_NOTES_REPO
        else ""
    )
    groups = [
        (key, label, [n for n in notes if n.category == key]) for key, label in CATEGORIES.items()
    ]
    groups = [group for group in groups if group[2]]  # 沒有文章的分類不顯示
    jump_links = "".join(
        f'<a href="#{key}">{esc(label)}（{len(items)}）</a>' for key, label, items in groups
    )
    sections = "".join(
        f'<section class="note-group" aria-labelledby="{key}"><div class="wrap">'
        f'<h2 id="{key}">{esc(label)}</h2>'
        f'<div class="grid">{"".join(note_card(n) for n in items)}</div>'
        "</div></section>"
        for key, label, items in groups
    )
    repo_block = f'<div class="wrap">{repo_link}</div>' if repo_link else ""
    body = f"""{nav("/notes/")}
<main id="main">
{page_head("筆記", "做東西時遇到的問題、怎麼查、怎麼解決，整理成文章。")}
<div class="wrap"><nav class="cat-links" aria-label="筆記分類">{jump_links}</nav></div>
{sections}
{repo_block}
</main>"""
    return page(f"筆記｜{SITE_TITLE}", "Dexter 的技術筆記：實作與除錯的過程。", "/notes/", body)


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


def render_note(note: Note) -> str:
    tags = "".join(f'<span class="chip">{esc(tag)}</span>' for tag in note.tags)
    body = f"""{nav("/notes/")}
<main id="main"><div class="wrap">
<article class="article">
  <a class="back" href="/notes/">← 回到筆記列表</a>
  <header>
    <h1>{esc(note.title)}</h1>
    <div class="meta"><time datetime="{note.date.isoformat()}">{note.date.isoformat()}</time>・Dexter Chang・<a href="/notes/#{note.category}">{esc(CATEGORIES[note.category])}</a></div>
    <div class="tags">{tags}</div>
  </header>
  <div class="body">{note.body_html}</div>
</article>
</div></main>"""
    return page(f"{note.title}｜Dexter Chang", note.summary, f"/notes/{note.slug}/", body, og_type="article")


def render_404() -> str:
    body = f"""{nav()}
<main id="main"><div class="wrap">
<article class="article">
  <h1>找不到這個頁面</h1>
  <p>網址可能打錯了，或這個頁面已經搬走。</p>
  <div class="btns start"><a class="btn pri" href="/">回到首頁</a><a class="btn sec" href="/notes/">看筆記列表</a></div>
</article>
</div></main>"""
    return page("找不到頁面｜Dexter Chang", zh(SITE_CONTENT["seo"]["description"]), "/404.html", body)


def render_redirects(notes: list[Note]) -> str:
    """舊網址的 Caddy 轉址規則（依序比對）。

    /notes/ 與 /about/ 現在是真正的頁面，不再轉址；只轉舊 Streamlit 的 ?note= 網址與 /projects。
    """
    lines = ["route {"]
    for note in notes:
        name = f"@old_note_{note.slug.replace('-', '_')}"
        lines.append(f"\t{name} {{\n\t\tpath /notes /notes/\n\t\tquery note={note.slug}\n\t}}")
        lines.append(f"\tredir {name} /notes/{note.slug}/ 301")
    lines.append("\tredir /projects /work/ 301")
    lines.append("\tredir /projects/ /work/ 301")
    lines.append("}")
    return "\n".join(lines) + "\n"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build() -> None:
    """清空並重建 dist/。"""
    notes = load_notes()
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    assets = DIST_DIR / "assets"
    assets.mkdir(parents=True)
    for name in ("style.css", "favicon.svg"):
        shutil.copy2(WEB_DIR / name, assets / name)
    for name in ("avatar.jpg", "og-image.png"):
        shutil.copy2(PUBLIC_DIR / name, assets / name)

    write(DIST_DIR / "index.html", render_index(notes))
    write(DIST_DIR / "work" / "index.html", render_work())
    write(DIST_DIR / "notes" / "index.html", render_notes_index(notes))
    write(DIST_DIR / "about" / "index.html", render_about())
    write(DIST_DIR / "contact" / "index.html", render_contact())
    for note in notes:
        write(DIST_DIR / "notes" / note.slug / "index.html", render_note(note))
    write(DIST_DIR / "404.html", render_404())
    write(DIST_DIR / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = [f"{SITE_URL}{p}" for p in ("/", "/work/", "/notes/", "/about/", "/contact/")] + [f"{SITE_URL}/notes/{n.slug}/" for n in notes]
    sitemap = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    write(
        DIST_DIR / "sitemap.xml",
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap}</urlset>\n',
    )
    write(REDIRECTS_FILE, render_redirects(notes))
    print(f"已建置 {DIST_DIR}：主要頁面 5 頁、筆記 {len(notes)} 篇")


if __name__ == "__main__":
    build()
