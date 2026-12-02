# Rio das Velhas × Mining

**Is the water different where there is more mining?** This project compares water samples from the Rio das Velhas basin (Minas Gerais, Brazil) with mining permits around each monitoring station.

🌐 **[Live app](https://velhas-mining-impact-ogew2hj2hfjtymp9sqsr8f.streamlit.app)** (English / Portuguese)

## What we found

- **Manganese is higher where there are more mining concessions nearby.** Median of station medians: 0.158 mg/L in the high group, 0.104 mg/L in the low group.
- **Mining and month alone cannot predict manganese at a new station.** R² is about 0, tested only on stations the model never saw.
- **Manganese is usually higher in the rainy season.** At the typical station it is 1.36× the dry-season value.

These are associations, not proof of cause. Rocks here are naturally rich in iron and manganese. A concession is not necessarily an active mine, the mining data is a snapshot of today, and distance is a straight line rather than along the river.

## Data

| Source | What | Size |
|---|---|---|
| IGAM | Water samples, 1997–2025 | 11,700 samples, 156 stations, 13 parameters |
| ANM / SIGMINE | Mining processes in Minas Gerais | 51,369 areas, 49,045 processes |

## Method

- **Mining nearby:** distinct processes with a mining concession (*concessão de lavra*) within 10, 25 and 50 km, and the permitted area inside each circle.
- **Groups:** stations split into thirds by concessions within 25 km.
- **Correlations:** each station counts once, using its median since 2007 (at least 5 samples). Corrected for multiple tests. Neighboring stations are alike, so significance is somewhat optimistic.
- **Lab limits:** "less than X" becomes half of X and is flagged.
- **Model:** Random Forest against a linear model and the plain average. Test stations are never used in training.
- **Excluded:** station BV131, whose official coordinates fall far from the basin.

## Run it

App only:

```bash
pip install -r requirements.txt
streamlit run app/main.py
```

Rebuild the data (put the IGAM spreadsheets in `data/raw/igam/`):

```bash
pip install -r requirements-pipeline.txt
python scripts/01_download_sigmine.py
python scripts/02_build_samples.py
python scripts/03_mining_pressure.py
python scripts/04_analyze.py
pytest
```

## Structure

```
app/       Streamlit app (pages, texts, theme)
velhas/    shared code: settings, reading, mining, analysis
scripts/   the four pipeline steps
tests/     pipeline and app tests
data/      raw/ (not in Git) and processed/ (used by the app)
```

By [João Gabriel Niquini Cordeiro](https://lniquinil.github.io). MIT license.
