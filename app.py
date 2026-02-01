import streamlit as st
import json
from pathlib import Path

st.set_page_config(layout="wide", page_title="Project Hub")

# --- Load list of websites ---
SITES_FILE = Path(__file__).parent / "sites.json"

@st.cache_data
def load_sites(path: Path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

sites = load_sites(SITES_FILE)

# --- Pinned site (cannot be unpinned by users) ---
PINNED_URL = st.secrets.get("PINNED_URL", "https://florr.io")
PINNED_NAME = st.secrets.get("PINNED_NAME", "Florr (Original) (Unfortunately Currently Non-Functional)")

# --- Session state for current displayed site ---
if "current_site" not in st.session_state:
    st.session_state.current_site = None
if "page" not in st.session_state:
    st.session_state.page = 0

ITEMS_PER_PAGE = 4

# --- Layout ---
left_col, right_col = st.columns([1.2, 1])

# Pinned site
with left_col:
    st.header(PINNED_NAME)
    st.components.v1.iframe(PINNED_URL, height=400)

# Search and open other sites
with right_col:
    st.header("🔎 Browse projects")
    query = st.text_input("Search by name or URL", placeholder="e.g. example.com")

    # Filter the list
    filtered = [s for s in sites if query.lower() in s["name"].lower() or query.lower() in s["url"].lower()]
    total_pages = max(1, (len(filtered) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE)

    # Pagination controls
    col_prev, col_page, col_next = st.columns([1, 1, 1])
    with col_prev:
        if st.button("⬅ Previous") and st.session_state.page > 0:
            st.session_state.page -= 1
    with col_page:
        st.write(f"Page {st.session_state.page + 1} of {total_pages}")
    with col_next:
        if st.button("Next ➡") and st.session_state.page < total_pages - 1:
            st.session_state.page += 1

    # Slice the filtered list to show only 4 items per page
    start_idx = st.session_state.page * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE
    page_items = filtered[start_idx:end_idx]

    st.write(f"Showing {len(page_items)} of {len(filtered)} florr clones.")

    # Display the items for this page
    for i, s in enumerate(page_items):
        cols = st.columns([3, 1])
        cols[0].markdown(f"**{s['name']}**  \n{s['url']}")
        if cols[1].button("Open", key=f"open_{start_idx + i}"):
            st.session_state.current_site = s["url"]

    st.divider()
    st.write("If a page refuses to connect, use the link to open it in a new tab.")

# Current site iframe
st.header("🖥️ Current Site")
if st.session_state.current_site:
    st.components.v1.iframe(st.session_state.current_site, height=400)
else:
    st.info("Open a site from the list on the right to display it here.")
