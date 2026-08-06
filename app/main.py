# -*- coding: utf-8 -*-
"""
app/main.py — Entry point with st.navigation().
Run from project root: streamlit run app/main.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
from i18n import t, lang_selector
from theme import BASE_CSS

# ─── Page config (only here, not in pages) ────────────────────────────────────
st.set_page_config(
    page_title="Rio das Velhas × Mining Impact",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Inject CSS ───────────────────────────────────────────────────────────────
st.markdown(BASE_CSS, unsafe_allow_html=True)

# ─── Language toggle (sidebar, above nav) ─────────────────────────────────────
lang_selector()

# ─── Navigation ───────────────────────────────────────────────────────────────
overview = st.Page(
    "pages/0_Overview.py",
    title=t("nav_overview"),
    icon="🌊",
    default=True,
)
exploration = st.Page(
    "pages/1_Exploration.py",
    title=t("nav_explore_title"),
    icon="📈",
)
correlations = st.Page(
    "pages/2_Correlations.py",
    title=t("nav_corr_title"),
    icon="🔗",
)
model = st.Page(
    "pages/3_Model.py",
    title=t("nav_model_title"),
    icon="🤖",
)

pg = st.navigation([overview, exploration, correlations, model])
pg.run()
