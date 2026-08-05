# -*- coding: utf-8 -*-
"""
app/main.py — Landing page: context, interactive map, navigation.
Run from project root: streamlit run app/main.py
"""
import sys
from pathlib import Path

# Add app/ to path so i18n import works from any cwd
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
from i18n import t, lang_selector

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Rio das Velhas × Mining Impact",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATA_DIR = Path(__file__).parent.parent / "data" / "processed"

# ─── CSS — Lighter dark palette ──────────────────────────────────────────────
BG       = "#0F1419"
BG_CARD  = "#1A1F2E"
BG_HOVER = "#222838"
BORDER   = "#2A3142"
TEXT_1   = "#F1F5F9"
TEXT_2   = "#94A3B8"
TEXT_3   = "#64748B"
ACCENT   = "#00D4FF"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
#MainMenu {{ visibility: hidden; }} footer {{ visibility: hidden; }}

.hero-title {{
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(130deg, #00D4FF 0%, #7B61FF 55%, #FF6B35 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.15;
    margin: 0.5rem 0 0.5rem 0;
}}
.hero-sub {{
    font-size: 1.05rem; color: {TEXT_2}; font-weight: 400;
    max-width: 680px; line-height: 1.65; margin-bottom: 0.8rem;
}}
.kpi-card {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 14px; padding: 1.3rem 1rem; text-align: center;
    transition: border-color 0.25s, transform 0.2s;
}}
.kpi-card:hover {{ border-color: rgba(0,212,255,0.4); transform: translateY(-2px); }}
.kpi-val {{ font-size: 2.1rem; font-weight: 800; color: {ACCENT}; }}
.kpi-lbl {{
    font-size: 0.72rem; color: {TEXT_3};
    text-transform: uppercase; letter-spacing: 0.06em; margin-top: 0.3rem;
}}
.sec-title {{
    font-size: 0.78rem; font-weight: 700; color: {TEXT_3};
    letter-spacing: 0.1em; text-transform: uppercase;
    margin: 2rem 0 0.8rem 0; padding-bottom: 0.5rem;
    border-bottom: 1px solid {BORDER};
}}
.legend-pill {{
    display: flex; align-items: center; gap: 8px;
    padding: 5px 12px; border-radius: 20px; font-size: 0.8rem;
    font-weight: 600; margin: 6px 0;
}}
.pill-alta  {{ background: rgba(239,68,68,0.12);  color: #EF4444; border: 1px solid rgba(239,68,68,0.3); }}
.pill-media {{ background: rgba(245,158,11,0.12); color: #F59E0B; border: 1px solid rgba(245,158,11,0.3); }}
.pill-baixa {{ background: rgba(34,197,94,0.12);  color: #22C55E; border: 1px solid rgba(34,197,94,0.3); }}
.nav-card {{
    background: {BG_CARD}; border: 1px solid {BORDER};
    border-radius: 14px; padding: 1.3rem 1.5rem;
    transition: border-color 0.25s, transform 0.2s; height: 100%;
}}
.nav-card:hover {{ border-color: rgba(0,212,255,0.35); transform: translateY(-2px); }}
.nav-card h3 {{ margin: 0 0 0.5rem 0; font-size: 1.05rem; }}
.nav-card p  {{ color: {TEXT_3}; font-size: 0.85rem; margin: 0; line-height: 1.55; }}
.app-footer {{
    color: {TEXT_3}; font-size: 0.75rem; text-align: center;
    margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid {BORDER};
}}
.app-footer a {{ color: rgba(0,212,255,0.6); text-decoration: none; }}
</style>
""", unsafe_allow_html=True)


# ─── Language toggle ──────────────────────────────────────────────────────────
lang_selector()


# ─── Data ─────────────────────────────────────────────────────────────────────
@st.cache_data
def load_stations():
    df = pd.read_parquet(DATA_DIR / "station_mining_pressure.parquet")
    df["n_processos_25km"] = pd.to_numeric(df["n_processos_25km"], errors="coerce").fillna(0)
    df["area_ha_25km"]     = pd.to_numeric(df.get("area_ha_25km", pd.Series()), errors="coerce").fillna(0)

    def pressure_group(n):
        if n <= 500:    return "baixa"
        elif n <= 1500: return "media"
        else:           return "alta"

    df["grupo_pressao"] = df["n_processos_25km"].apply(pressure_group)
    COLOR = {
        "alta":  [239, 68,  68,  210],
        "media": [245, 158, 11,  210],
        "baixa": [34,  197, 94,  210],
    }
    df["color"] = df["grupo_pressao"].map(COLOR)
    p = df["n_processos_25km"].clip(upper=df["n_processos_25km"].quantile(0.95))
    df["radius"] = np.interp(p, [p.min(), p.max()], [3500, 13000])
    return df


@st.cache_data
def load_merged():
    return pd.read_parquet(DATA_DIR / "igam_anm_merged.parquet")


stations   = load_stations()
df_merged  = load_merged()
grp_counts = stations["grupo_pressao"].value_counts()


# ─── Hero ─────────────────────────────────────────────────────────────────────
hero_lines = t("hero_title").split("\n")
st.markdown(
    f'<div class="hero-title">{"<br>".join(hero_lines)}</div>',
    unsafe_allow_html=True
)
st.markdown(f'<div class="hero-sub">{t("hero_sub")}</div>', unsafe_allow_html=True)
st.markdown(t("hero_body"))


# ─── KPIs ─────────────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-val">{stations.shape[0]}</div>'
        f'<div class="kpi-lbl">{t("kpi_stations")}</div></div>',
        unsafe_allow_html=True
    )
with c2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-val">18</div>'
        f'<div class="kpi-lbl">{t("kpi_years")}</div></div>',
        unsafe_allow_html=True
    )
with c3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-val">{len(df_merged):,}</div>'
        f'<div class="kpi-lbl">{t("kpi_records")}</div></div>',
        unsafe_allow_html=True
    )
with c4:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-val">13</div>'
        f'<div class="kpi-lbl">{t("kpi_params")}</div></div>',
        unsafe_allow_html=True
    )

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)


# ─── Map ──────────────────────────────────────────────────────────────────────
st.markdown(f'<div class="sec-title">{t("map_title")}</div>', unsafe_allow_html=True)

map_col, leg_col = st.columns([5, 1])

with map_col:
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=stations,
        get_position=["lon", "lat"],
        get_color="color",
        get_radius="radius",
        pickable=True,
        opacity=0.9,
        stroked=True,
        get_line_color=[255, 255, 255, 30],
        line_width_min_pixels=1,
    )
    view = pdk.ViewState(latitude=-19.3, longitude=-43.9, zoom=6.5, pitch=0)
    tooltip_html = (
        "<b style='color:#00D4FF'>{Estação}</b><br/>"
        f"{t('tooltip_procs')}: <b>{{n_processos_25km}}</b><br/>"
        f"{t('tooltip_area')}: <b>{{area_ha_25km}}</b> ha"
    )
    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip={
            "html": tooltip_html,
            "style": {
                "backgroundColor": BG_CARD,
                "color": TEXT_1,
                "border": f"1px solid {BORDER}",
                "borderRadius": "8px",
                "padding": "8px 12px",
                "fontSize": "13px",
            },
        },
    )
    st.pydeck_chart(deck, width="stretch", height=480)

with leg_col:
    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)
    st.markdown(
        f"<div style='color:{TEXT_2};font-size:0.85rem;font-weight:600'>{t('pressure_group')}</div>"
        f"<div style='color:{TEXT_3};font-size:0.75rem'>{t('pressure_desc')}</div>",
        unsafe_allow_html=True
    )
    st.markdown(
        f"""
        <div style="margin-top:12px">
            <div class="legend-pill pill-alta">● {t('high')} <small style="font-weight:400">&gt;1,500</small></div>
            <div style="color:{TEXT_3};font-size:0.72rem;padding-left:6px;margin-bottom:10px">{grp_counts.get('alta',0)} {t('stations')}</div>
            <div class="legend-pill pill-media">● {t('medium')} <small style="font-weight:400">500–1,500</small></div>
            <div style="color:{TEXT_3};font-size:0.72rem;padding-left:6px;margin-bottom:10px">{grp_counts.get('media',0)} {t('stations')}</div>
            <div class="legend-pill pill-baixa">● {t('low')} <small style="font-weight:400">&lt;500</small></div>
            <div style="color:{TEXT_3};font-size:0.72rem;padding-left:6px">{grp_counts.get('baixa',0)} {t('stations')}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ─── Navigation ───────────────────────────────────────────────────────────────
st.markdown(f'<div class="sec-title">{t("nav_title")}</div>', unsafe_allow_html=True)

n1, n2, n3 = st.columns(3)
with n1:
    st.markdown(f"""
    <div class="nav-card">
        <h3 style="color:#00D4FF">{t('nav_explore_title')}</h3>
        <p>{t('nav_explore_desc')}</p>
    </div>
    """, unsafe_allow_html=True)
with n2:
    st.markdown(f"""
    <div class="nav-card">
        <h3 style="color:#A78BFA">{t('nav_corr_title')}</h3>
        <p>{t('nav_corr_desc')}</p>
    </div>
    """, unsafe_allow_html=True)
with n3:
    st.markdown(f"""
    <div class="nav-card">
        <h3 style="color:#F59E0B">{t('nav_model_title')}</h3>
        <p>{t('nav_model_desc')}</p>
    </div>
    """, unsafe_allow_html=True)


# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="app-footer">{t("footer")}</div>', unsafe_allow_html=True)
