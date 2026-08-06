# Rio das Velhas × Mining Impact

**How does iron ore mining in the Quadrilátero Ferrífero affect water quality in one of Brazil's most historically significant rivers?**

This project crosses **18 years of water quality monitoring data** (2007–2025) from IGAM with **mining concession records** from ANM/SIGMINE to quantify the spatial and temporal relationship between mining pressure and water quality across the Rio das Velhas watershed in Minas Gerais, Brazil.

> 🌐 **[Live App →](https://velhas-mining-impact-ogew2hj2hfjtymp9sqsr8f.streamlit.app)** 

---

## Key Findings

| Finding | Detail |
|---------|--------|
| **Mn and Fe concentrations are 2–3× higher** near mining clusters | Stations within 25 km of >1,500 active mining processes show median Mn = 0.164 mg/L vs. 0.057 mg/L in low-pressure areas |
| **Spatial scale matters** | Cumulative mining pressure within 50 km is the strongest predictor (27.6% feature importance), more than immediate proximity |
| **Seasonality drives ~21% of variation** | Mn peaks in the dry season (May–Sep), reflecting reduced dilution of mine drainage during low-flow periods |
| **Non-linear effects** | Random Forest (R² = 0.35) outperforms linear regression (R² = 0.08) by 4×, capturing interaction effects between pressure metrics |

---

## The App

An interactive Streamlit dashboard with four sections:

| Page | Description |
|------|-------------|
| **🌊 Overview** | Context, KPI summary, and an interactive map of 146 monitoring stations colored by mining pressure index |
| **📈 Exploration** | Time series of 13 water quality parameters segmented by pressure group, with boxplot distributions and summary statistics |
| **🔗 Correlations** | Spearman ρ heatmap across 6 pressure metrics × 13 parameters, plus an interactive scatter explorer |
| **🤖 Predictive Model** | Random Forest performance (feature importance, predicted vs. observed, seasonal patterns), with interpretation notes |

The interface supports **English / Portuguese** toggle.

---

## Data Sources

| Source | Description | Access |
|--------|-------------|--------|
| **IGAM** | Water quality monitoring — quarterly sampling at stations across Minas Gerais (28 spreadsheet files, 2007–2025) | [Portal IGAM](http://portalinfohidro.igam.mg.gov.br/) |
| **ANM / SIGMINE** | Mining concession polygons for Minas Gerais (~60k processes, downloaded via ArcGIS REST API) | [SIGMINE](https://geo.anm.gov.br/arcgis/rest/services/SIGMINE/) |

---

## Project Structure

```
velhas-mining-impact/
├── app/
│   ├── main.py                  # Landing page — map + KPIs
│   ├── i18n.py                  # EN/PT-BR translations
│   └── pages/
│       ├── 1_Exploration.py     # Time series + distributions
│       ├── 2_Correlations.py    # Spearman heatmap + scatter
│       └── 3_Model.py          # RF model results
├── scripts/
│   ├── 01_download_sigmine.py   # ANM data via REST API
│   ├── 02_explore_igam.py       # Parse 28 IGAM spreadsheets
│   ├── 03_merge_spatial.py      # Spatial join (stations × mining)
│   ├── 04_eda.py                # EDA + Spearman correlations
│   └── 05_model.py              # Random Forest training
├── data/                        # Not tracked (see Data Pipeline)
│   ├── raw/                     # IGAM .xls/.xlsx + ANM .gpkg
│   └── processed/               # Parquet files for the app
├── .streamlit/config.toml       # Theme configuration
├── requirements.txt
└── README.md
```

---

## Data Pipeline

The `scripts/` folder contains a reproducible 5-step pipeline. Each script reads from the previous step's output:

```
01_download_sigmine.py   →  data/raw/anm/sigmine_MG.gpkg
02_explore_igam.py       →  data/processed/igam_velhas_consolidado.parquet
03_merge_spatial.py      →  data/processed/igam_anm_merged.parquet
                             data/processed/station_mining_pressure.parquet
04_eda.py                →  data/processed/igam_clean.parquet
                             data/processed/correlations.parquet
05_model.py              →  data/processed/model_predictions.parquet
                             data/processed/feature_importance.parquet
                             app/assets/model_rf.pkl
```

> **Note:** Raw IGAM data (28 spreadsheets) must be manually downloaded from the IGAM portal and placed in `data/raw/igam/`. The ANM download script (`01`) fetches data automatically via API.

---

## Tech Stack

- **Python 3.11** — data processing and analysis
- **Pandas / GeoPandas** — tabular and spatial data manipulation
- **Scikit-learn** — Random Forest regression, cross-validation
- **Plotly** — interactive charts (time series, heatmaps, scatter)
- **PyDeck** — WebGL map visualization
- **Streamlit** — app framework and deployment
- **SciPy** — Spearman rank correlation

---

## Running Locally

```bash
# Clone
git clone https://github.com/lniquinil/velhas-mining-impact.git
cd velhas-mining-impact

# Install dependencies
pip install -r requirements.txt

# Run the pipeline (requires raw data in data/raw/)
python scripts/01_download_sigmine.py
python scripts/02_explore_igam.py
python scripts/03_merge_spatial.py
python scripts/04_eda.py
python scripts/05_model.py

# Launch the app
streamlit run app/main.py
```

---

## Methodology Notes

- **Mining pressure metric:** For each monitoring station, we count active ANM mining processes (phases: Pesquisa, Lavra, Licenciamento, Extração, Garimpeira) whose concession polygons intersect a buffer of R km (10, 25, 50) around the station. Total concession area (ha) within each buffer is also computed.
- **Pressure groups:** Low (<500 processes at 25 km), Medium (500–1,500), High (>1,500).
- **Target variable:** Mn total was selected based on Spearman correlation screening and mechanistic relevance (Mn is a common byproduct of iron ore weathering and acid mine drainage).
- **Model honesty:** R² = 0.35 is reported transparently. Water quality depends on geology, land use, sewage, and hydrology beyond what mining metrics alone can explain. The model captures a meaningful first-order signal, not a complete causal story.

---

## Context

This is the second project in a technical portfolio by **João Gabriel Niquini Cordeiro** (Chemical Engineering, UFMG). The portfolio narrative is *"from bench to territory"*:

| # | Project | Scale |
|---|---------|-------|
| 01 | [Hydromet Simulator](https://github.com/lniquinil/hydromet-simulator) | Bench — selective metal precipitation in brines |
| **02** | **Rio das Velhas × Mining Impact** | **Regional — mining impact on watershed water quality** |

---

## License

MIT

---

*Data: IGAM · ANM/SIGMINE · Analysis & app by [João Gabriel Niquini Cordeiro](https://lniquinil.github.io) · UFMG Chemical Engineering*
