import streamlit as st
import wikipediaapi
import requests

LANGUAGES = {
    "English": "en",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Dutch": "nl",
    "Russian": "ru",
    "Chinese": "zh",
    "Japanese": "ja",
    "Arabic": "ar",
    "Korean": "ko",
    "Polish": "pl",
    "Swedish": "sv",
    "Turkish": "tr",
}


def search_wikipedia(keyword: str, lang: str, limit: int = 10) -> list[str]:
    """Return a list of page titles matching the keyword."""
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": keyword,
        "srlimit": limit,
        "format": "json",
    }
    # Use the correct language endpoint
    url = f"https://{lang}.wikipedia.org/w/api.php"
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    return [item["title"] for item in data.get("query", {}).get("search", [])]


def get_page(title: str, lang: str) -> dict:
    """Fetch a Wikipedia page and return its main fields."""
    wiki = wikipediaapi.Wikipedia(
        language=lang,
        user_agent="WikiScraper/1.0 (streamlit-app)",
    )
    page = wiki.page(title)
    if not page.exists():
        return {}
    sections = []
    for section in page.sections:
        sections.append({"title": section.title, "text": section.text})
    return {
        "title": page.title,
        "summary": page.summary,
        "url": page.fullurl,
        "sections": sections,
        "categories": list(page.categories.keys())[:20],
    }


# ── UI ────────────────────────────────────────────────────────────────────────

st.set_page_config(page_title="Wikipedia Scraper", page_icon="📖", layout="wide")
st.title("📖 Wikipedia Scraper")
st.caption("Search Wikipedia by keyword and language, then explore the page content.")

# Sidebar controls
with st.sidebar:
    st.header("Search settings")
    lang_name = st.selectbox("Language", list(LANGUAGES.keys()), index=0)
    lang_code = LANGUAGES[lang_name]
    keyword = st.text_input("Keyword", placeholder="e.g. Python programming")
    max_results = st.slider("Max search results", 1, 20, 10)
    search_btn = st.button("Search", type="primary", use_container_width=True)

# Session state
if "results" not in st.session_state:
    st.session_state.results = []
if "page_data" not in st.session_state:
    st.session_state.page_data = None

# Search
if search_btn and keyword.strip():
    with st.spinner(f"Searching Wikipedia ({lang_code}) for **{keyword}**…"):
        try:
            st.session_state.results = search_wikipedia(keyword.strip(), lang_code, max_results)
            st.session_state.page_data = None
        except Exception as e:
            st.error(f"Search failed: {e}")

# Show results list
if st.session_state.results:
    st.subheader(f"Results for \"{keyword}\" ({lang_name})")
    selected = st.radio(
        "Select a page to read:",
        st.session_state.results,
        label_visibility="collapsed",
    )
    if st.button("Load page", type="secondary"):
        with st.spinner(f"Loading «{selected}»…"):
            try:
                st.session_state.page_data = get_page(selected, lang_code)
            except Exception as e:
                st.error(f"Could not load page: {e}")
elif search_btn and keyword.strip():
    st.info("No results found. Try a different keyword or language.")

# Show page content
if st.session_state.page_data:
    data = st.session_state.page_data
    if not data:
        st.warning("Page does not exist.")
    else:
        st.divider()
        col1, col2 = st.columns([3, 1])
        with col1:
            st.header(data["title"])
            st.markdown(f"[Open on Wikipedia]({data['url']})")
        with col2:
            st.download_button(
                "Download summary (txt)",
                data=data["summary"],
                file_name=f"{data['title'].replace(' ', '_')}.txt",
                mime="text/plain",
            )

        st.subheader("Summary")
        st.write(data["summary"])

        if data["sections"]:
            st.subheader("Sections")
            for sec in data["sections"]:
                with st.expander(sec["title"]):
                    st.write(sec["text"] if sec["text"] else "_No text in this section._")

        if data["categories"]:
            st.subheader("Categories (first 20)")
            st.write(", ".join(c.replace("Category:", "") for c in data["categories"]))
