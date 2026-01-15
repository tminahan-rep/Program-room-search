import streamlit as st
import pandas as pd
import requests
from streamlit.components.v1 import html as st_html
import time

# ---------------- CONFIG ----------------
MASTER_JSON_URL = "https://drive.google.com/uc?export=download&id=1H0mH3Ff0BDa0r8temMLJ8FCWgM1rBogL"
CACHE_DURATION = 5 * 60  # 5 minutes
MAX_RESULTS = 50

# ---------------- CACHE ----------------
@st.cache_data(ttl=CACHE_DURATION)
def get_master_json():
    try:
        response = requests.get(MASTER_JSON_URL)
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else []
    except Exception as e:
        st.error(f"Error fetching JSON: {e}")
        return []

# ---------------- UTILITY ----------------
def trigram_similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    def trigrams(s):
        return {s[i:i+3] for i in range(len(s) - 2)}
    A = trigrams(a.lower())
    B = trigrams(b.lower())
    inter = len(A & B)
    union = len(A | B)
    return inter / union if union else 0

def search_items(query: str, data: list) -> list:
    if not query:
        return []
    q = query.lower()
    results = [
        r for r in data
        if (r.get("ItemLabel") and q in r["ItemLabel"].lower()) or
           (r.get("Contents") and q in r["Contents"].lower()) or
           (r.get("Location") and q in r["Location"].lower()) or
           (r.get("Zone") and q in r["Zone"].lower())
    ]
    results.sort(key=lambda r: trigram_similarity(r.get("ItemLabel", ""), q), reverse=True)
    return results[:MAX_RESULTS]

# ---------------- STREAMLIT UI ----------------
st.title("Inventory Search")

query = st.text_input("Search for an item...", value="", placeholder="Type here...")

data = get_master_json()
results = search_items(query, data)

if not results and query:
    st.info("No matches found.")
elif results:
    for r in results:
        st.markdown(
            f"""
            <div style="
                margin-top: 1em; 
                padding: 0.75em; 
                border: 1px solid #ccc; 
                border-radius: 6px;
            ">
                <div style="font-weight: bold; font-size: 1.1em;">{r.get('ItemLabel', '—')}</div>
                <div>Contents: {r.get('Contents', '—')}</div>
                <div>Location: {r.get('Location', '—')}</div>
                <div>Zone: {r.get('Zone', '—')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

