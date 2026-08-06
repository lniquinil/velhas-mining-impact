# -*- coding: utf-8 -*-
"""
Shared color palette and CSS — Environmental Water Quality theme.
"""

# ─── Color Palette ────────────────────────────────────────────────────────────
BG          = "#F5F7F2"    # warm off-white, sage undertone
BG_CARD     = "#FFFFFF"    # clean white cards
BG_SIDEBAR  = "#E8EDE3"   # soft sage sidebar
BORDER      = "#C8D5C0"   # muted sage border
TEXT_1      = "#1C2E1F"    # dark forest — primary text
TEXT_2      = "#4A6048"    # mid forest — secondary
TEXT_3      = "#7A9478"    # light forest — tertiary
ACCENT      = "#2D6A4F"   # forest green — primary accent
ACCENT_WATER = "#1B6B93"  # water blue — secondary accent
ACCENT_EARTH = "#8B6914"  # earth/mining amber

# Pressure groups
GROUP_COLORS = {"alta": "#C53030", "media": "#B7791F", "baixa": "#2F855A"}
GROUP_COLORS_RGBA = {
    "alta":  [197, 48,  48,  210],
    "media": [183, 121, 31,  210],
    "baixa": [47,  133, 90,  210],
}


def plotly_layout_defaults():
    """Common Plotly layout kwargs for all charts."""
    return dict(
        plot_bgcolor=BG,
        paper_bgcolor=BG,
        font=dict(family="Inter, sans-serif"),
    )


def plotly_axis_defaults():
    """Common axis styling."""
    return dict(gridcolor=BORDER, color=TEXT_2)


# ─── Shared CSS ───────────────────────────────────────────────────────────────
BASE_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
html, body, [class*="css"] {{ font-family: 'Inter', sans-serif !important; }}
#MainMenu {{ visibility: hidden; }}
footer    {{ visibility: hidden; }}

/* Page header */
.page-title {{
    font-size: 1.9rem; font-weight: 800; color: {TEXT_1}; margin-bottom: 0.25rem;
}}
.page-sub {{
    font-size: 0.9rem; color: {TEXT_3}; margin-bottom: 1.5rem;
}}

/* Hero */
.hero-title {{
    font-size: 2.6rem; font-weight: 800;
    background: linear-gradient(135deg, {ACCENT_WATER} 0%, {ACCENT} 55%, {ACCENT_EARTH} 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; line-height: 1.15; margin: 0.5rem 0 0.5rem 0;
}}
.hero-sub {{
    font-size: 1.05rem; color: {TEXT_2}; font-weight: 400;
    max-width: 680px; line-height: 1.65; margin-bottom: 0.8rem;
}}

/* KPI cards */
.kpi-card {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 14px; padding: 1.3rem 1rem; text-align: center;
    transition: border-color 0.25s, transform 0.2s;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}
.kpi-card:hover {{ border-color: {ACCENT}; transform: translateY(-2px); }}
.kpi-val {{ font-size: 2.1rem; font-weight: 800; color: {ACCENT}; }}
.kpi-lbl {{
    font-size: 0.72rem; color: {TEXT_3};
    text-transform: uppercase; letter-spacing: 0.06em; margin-top: 0.3rem;
}}

/* Section titles */
.sec-title {{
    font-size: 0.78rem; font-weight: 700; color: {TEXT_3};
    letter-spacing: 0.1em; text-transform: uppercase;
    margin: 2rem 0 0.8rem 0; padding-bottom: 0.5rem;
    border-bottom: 1px solid {BORDER};
}}

/* Legend pills */
.legend-pill {{
    display: flex; align-items: center; gap: 8px;
    padding: 5px 12px; border-radius: 20px; font-size: 0.8rem;
    font-weight: 600; margin: 6px 0;
}}
.pill-alta  {{ background: rgba(197,48,48,0.08);   color: #C53030; border: 1px solid rgba(197,48,48,0.2); }}
.pill-media {{ background: rgba(183,121,31,0.08);  color: #B7791F; border: 1px solid rgba(183,121,31,0.2); }}
.pill-baixa {{ background: rgba(47,133,90,0.08);   color: #2F855A; border: 1px solid rgba(47,133,90,0.2); }}

/* Nav cards */
.nav-card {{
    background: {BG_CARD}; border: 1px solid {BORDER};
    border-radius: 14px; padding: 1.3rem 1.5rem;
    transition: border-color 0.25s, transform 0.2s; height: 100%;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}
.nav-card:hover {{ border-color: {ACCENT}; transform: translateY(-2px); }}
.nav-card h3 {{ margin: 0 0 0.5rem 0; font-size: 1.05rem; }}
.nav-card p  {{ color: {TEXT_3}; font-size: 0.85rem; margin: 0; line-height: 1.55; }}

/* Stat box */
.stat-box {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 10px; padding: 10px 14px; margin: 6px 0;
    font-size: 0.82rem;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
}}

/* Metric box */
.metric-box {{
    background: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.1rem 0.8rem; text-align: center;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}
.metric-val {{ font-size: 1.9rem; font-weight: 800; color: {ACCENT_EARTH}; }}
.metric-lbl {{
    font-size: 0.68rem; color: {TEXT_3};
    text-transform: uppercase; letter-spacing: 0.06em; margin-top: 0.25rem;
}}

/* Model / interp cards */
.model-card {{
    background: {BG_CARD}; border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.2rem 1.4rem;
    font-size: 0.85rem; color: {TEXT_2}; line-height: 1.8;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}
.model-card b {{ color: {TEXT_1}; }}

.interp-box {{
    background: {BG_CARD}; border: 1px solid {BORDER};
    border-radius: 12px; padding: 1.3rem 1.5rem;
    font-size: 0.88rem; line-height: 1.7;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}}

/* Correlation cards */
.corr-card {{
    background: {BG_CARD}; border: 1px solid {BORDER};
    border-radius: 10px; padding: 9px 13px; margin: 5px 0;
    font-size: 0.82rem; line-height: 1.5;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
}}

/* Footer */
.app-footer {{
    color: {TEXT_3}; font-size: 0.75rem; text-align: center;
    margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid {BORDER};
}}
.app-footer a {{ color: {ACCENT}; text-decoration: none; }}
</style>
"""
