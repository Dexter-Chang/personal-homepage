from pathlib import Path

import streamlit as st

from homepage.content_loader import get_site_content, get_text
from homepage.note_loader import find_note_by_slug, get_featured_notes, get_note_tags, load_notes
from homepage.ui import (
    inject_global_styles,
    render_about_page,
    render_home_page,
    render_notes_page,
    render_projects_page,
    render_site_header,
)

BASE_DIR = Path(__file__).resolve().parent
NOTES_DIR = BASE_DIR / "content" / "notes"
NOTE_ASSETS_DIR = BASE_DIR / "static" / "notes"
PROFILE_IMAGE = BASE_DIR / "public" / "profile.jpg"
DEFAULT_LANGUAGE = "zh"
LANGUAGES = ("zh", "en")
LANGUAGE_CONTROL_KEY = "language_selector"


def get_language() -> str:
    current = st.session_state.get("language", DEFAULT_LANGUAGE)
    if current not in LANGUAGES:
        current = DEFAULT_LANGUAGE
    return current


def set_language(language: str) -> None:
    if language in LANGUAGES:
        st.session_state.language = language


def sync_language_control() -> None:
    selected_language = st.session_state.get(LANGUAGE_CONTROL_KEY, DEFAULT_LANGUAGE)
    if selected_language not in LANGUAGES:
        selected_language = DEFAULT_LANGUAGE
    set_language(selected_language)


def initialize_language_state() -> None:
    language = get_language()
    st.session_state.language = language
    if st.session_state.get(LANGUAGE_CONTROL_KEY) not in LANGUAGES:
        st.session_state[LANGUAGE_CONTROL_KEY] = language


def get_selected_note_slug() -> str | None:
    slug = st.query_params.get("note")
    return str(slug) if slug else None


def open_note(note_slug: str) -> None:
    st.switch_page(PAGES["notes"], query_params={"note": note_slug})


def clear_note() -> None:
    if "note" in st.query_params:
        del st.query_params["note"]
    st.rerun()


st.set_page_config(
    page_title="Dexter Chang｜AI 應用與自動化",
    page_icon="DC",
    layout="wide",
    initial_sidebar_state="collapsed",
)

initialize_language_state()
site_content = get_site_content()
notes = load_notes(NOTES_DIR, NOTE_ASSETS_DIR)
selected_note = find_note_by_slug(notes, get_selected_note_slug())

inject_global_styles()
header_placeholder = st.empty()

header_left, header_right = st.columns([0.75, 0.25])
with header_left:
    pass
with header_right:
    st.segmented_control(
        "Language",
        options=list(LANGUAGES),
        default=get_language(),
        key=LANGUAGE_CONTROL_KEY,
        on_change=sync_language_control,
        format_func=lambda value: "中文 / EN" if value == "zh" else "EN / 中文",
        label_visibility="collapsed",
    )

language = get_language()
with header_placeholder.container():
    render_site_header(site_content["profile"]["name"], get_text(site_content["profile"]["role"], language))

with header_left:
    st.caption(get_text(site_content["seo"]["description"], language))


def home_page() -> None:
    render_home_page(
        site_content=site_content,
        notes=get_featured_notes(notes, limit=3),
        language=language,
        profile_image=PROFILE_IMAGE,
        open_note=open_note,
    )


def projects_page() -> None:
    render_projects_page(site_content=site_content, language=language)


def notes_page() -> None:
    render_notes_page(
        site_content=site_content,
        notes=notes,
        selected_note=selected_note,
        language=language,
        tags=get_note_tags(notes),
        open_note=open_note,
        clear_note=clear_note,
        home_page=PAGES["home"],
    )


def about_page() -> None:
    render_about_page(site_content=site_content, language=language)


PAGE_TITLES = {
    "zh": {"home": "首頁", "projects": "作品", "notes": "筆記", "about": "關於"},
    "en": {"home": "Home", "projects": "Projects", "notes": "Notes", "about": "About"},
}
page_titles = PAGE_TITLES[language]
PAGES = {
    "home": st.Page(home_page, title=page_titles["home"], icon=":material/home:", url_path="", default=True),
    "projects": st.Page(projects_page, title=page_titles["projects"], icon=":material/rocket_launch:", url_path="projects"),
    "notes": st.Page(notes_page, title=page_titles["notes"], icon=":material/menu_book:", url_path="notes"),
    "about": st.Page(about_page, title=page_titles["about"], icon=":material/person:", url_path="about"),
}

navigation = st.navigation(list(PAGES.values()), position="top")

navigation.run()
