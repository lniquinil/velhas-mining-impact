"""Entrada do app. Rode da raiz do projeto: streamlit run app/main.py"""
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent
for folder in (APP, APP.parent):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

import streamlit as st

from i18n import lang_selector, t
from theme import BASE_CSS

st.set_page_config(page_title="Rio das Velhas × Mining", page_icon="🌊", layout="wide")
st.markdown(BASE_CSS, unsafe_allow_html=True)
lang_selector()

st.navigation([
    st.Page("pages/0_Overview.py", title=t("nav_overview"), icon="🌊", default=True),
    st.Page("pages/1_Exploration.py", title=t("nav_explore"), icon="📈"),
    st.Page("pages/2_Correlations.py", title=t("nav_corr"), icon="🔗"),
    st.Page("pages/3_Model.py", title=t("nav_model"), icon="🤖"),
]).run()
