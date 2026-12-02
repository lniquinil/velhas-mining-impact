"""Leitura das planilhas de qualidade da água do IGAM."""
import re
from pathlib import Path

import pandas as pd

from .config import EXCLUDED_STATIONS, PARAMS

DATE, STATION, UPGRH = "Data de Amostragem", "Estação", "UPGRH"
LAT, LON = "Latitude - Graus Decimais", "Longitude - Graus Decimais"
SIGN = "Sinal "
HEADER_SEARCH_ROWS = 15


def clean_name(value) -> str:
    return re.sub(r"\s+", " ", str(value)).strip()


def find_header(sheet: pd.DataFrame) -> int | None:
    """A linha do cabeçalho varia: é a que contém a coluna de data."""
    for i in range(min(HEADER_SEARCH_ROWS, len(sheet))):
        if DATE in [clean_name(v) for v in sheet.iloc[i]]:
            return i
    return None


def parse_sheet(sheet: pd.DataFrame) -> pd.DataFrame | None:
    header = find_header(sheet)
    if header is None:
        return None
    df = sheet.iloc[header + 1:].copy()
    df.columns = [clean_name(c) for c in sheet.iloc[header]]
    df = df.loc[:, ~df.columns.duplicated()]
    wanted = [STATION, DATE, UPGRH, LAT, LON]
    wanted += [c for p in PARAMS.values() for c in (p, SIGN + p)]
    return df.reindex(columns=wanted)


def to_number(series: pd.Series) -> pd.Series:
    text = series.astype("string").str.strip().str.replace(",", ".", regex=False)
    return pd.to_numeric(text, errors="coerce").astype("Float64").astype("float64")


def read_folder(folder: Path) -> pd.DataFrame:
    frames = []
    for path in sorted(folder.glob("*.xls*")):
        sheets = pd.read_excel(path, sheet_name=None, header=None, engine="calamine")
        parsed = [p for p in (parse_sheet(s) for s in sheets.values()) if p is not None]
        if not parsed:
            raise ValueError(f"Nenhuma tabela reconhecida em {path.name}")
        frames += parsed
        print(f"  {path.name[-60:]}: {sum(map(len, parsed)):,} linhas (todas as bacias)")
    if not frames:
        raise FileNotFoundError(f"Nenhuma planilha em {folder}")
    return pd.concat(frames, ignore_index=True)


def build_samples(raw: pd.DataFrame) -> pd.DataFrame:
    """Amostras do Rio das Velhas: uma linha por estação e data.

    Planilhas recentes não dizem a bacia. Usamos os códigos das estações que
    aparecem como SF5 (Rio das Velhas) em alguma planilha que diz.
    """
    raw = raw.copy()
    raw[STATION] = raw[STATION].astype("string").str.strip()
    is_velhas = raw[UPGRH].astype("string").str.contains("SF5", na=False)
    codes = set(raw.loc[is_velhas, STATION].dropna()) - EXCLUDED_STATIONS
    df = raw[raw[STATION].isin(codes)].copy()

    out = pd.DataFrame({
        "estacao": df[STATION].astype(str),
        "data": pd.to_datetime(df[DATE], dayfirst=True, errors="coerce"),
        "lat": to_number(df[LAT]),
        "lon": to_number(df[LON]),
    })
    for code, name in PARAMS.items():
        value = to_number(df[name])
        below = df[SIGN + name].astype("string").str.strip().eq("<").fillna(False).astype(bool)
        # "<0,01" quer dizer "menos que 0,01": usamos metade do limite e marcamos
        out[code] = value.where(~below, value / 2)
        out[f"{code}_abaixo_limite"] = below & value.notna()
    if out["data"].isna().any():
        raise ValueError(f"{out['data'].isna().sum()} amostras sem data")

    coords = out.groupby("estacao")[["lat", "lon"]].median()
    out = out.drop(columns=["lat", "lon"]).drop_duplicates()
    if out.duplicated(["estacao", "data"]).any():
        raise ValueError("Há amostras diferentes para a mesma estação e data")
    out = out.join(coords, on="estacao").sort_values(["estacao", "data"])
    out["ano"] = out["data"].dt.year
    out["mes"] = out["data"].dt.month
    return out.reset_index(drop=True)
