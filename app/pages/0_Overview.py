# -*- coding: utf-8 -*-
"""
Page 0 — Overview: hero, KPIs, map, navigation cards.
"""
import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from i18n import t
from theme import (
    BG, BG_CARD, BORDER, TEXT_1, TEXT_2, TEXT_3,
    ACCENT, ACCENT_WATER, ACCENT_EARTH,
    GROUP_COLORS, GROUP_COLORS_RGBA,
)

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "processed"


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
    df["color"] = df["grupo_pressao"].map(GROUP_COLORS_RGBA)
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
        get_line_color=[80, 80, 80, 60],
        line_width_min_pixels=1,
    )
    view = pdk.ViewState(latitude=-19.3, longitude=-43.9, zoom=6.5, pitch=0)
    tooltip_html = (
        "<b style='color:#2D6A4F'>{Estação}</b><br/>"
        f"{t('tooltip_procs')}: <b>{{n_processos_25km}}</b><br/>"
        f"{t('tooltip_area')}: <b>{{area_ha_25km}}</b> ha"
    )
    deck = pdk.Deck(
        layers=[layer],
        initial_view_state=view,
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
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
        f"<div style='color:{TEXT_1};font-size:0.85rem;font-weight:600'>{t('pressure_group')}</div>"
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
        <h3 style="color:{ACCENT_WATER}">📈 {t('nav_explore_title')}</h3>
        <p>{t('nav_explore_desc')}</p>
    </div>
    """, unsafe_allow_html=True)
with n2:
    st.markdown(f"""
    <div class="nav-card">
        <h3 style="color:{ACCENT}">🔗 {t('nav_corr_title')}</h3>
        <p>{t('nav_corr_desc')}</p>
    </div>
    """, unsafe_allow_html=True)
with n3:
    st.markdown(f"""
    <div class="nav-card">
        <h3 style="color:{ACCENT_EARTH}">🤖 {t('nav_model_title')}</h3>
        <p>{t('nav_model_desc')}</p>
    </div>
    """, unsafe_allow_html=True)


# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown(f'<div class="app-footer">{t("footer")}</div>', unsafe_allow_html=True)
