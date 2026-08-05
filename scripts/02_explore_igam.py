# -*- coding: utf-8 -*-
"""
Exploração e consolidação dos dados IGAM — Programa Águas de Minas.

Lida com três formatos distintos:
  - Formato A (2025):      sheet única, coluna "Estação" com código BV/AV
  - Formato B (2007–2019): múltiplas sheets por bacia, sheet "São Francisco",
                           filtro por UPGRH = "SF5" ou "Velhas"
  - Formato C (1997–2006): múltiplas sheets, HEADER em row=1 (row 0 = título
                           do relatório), filtro por coluna
                           "Bacia Relatório (Rede Básica)" = "Rio das Velhas"

Saída: data/processed/igam_velhas_consolidado.parquet
"""

import sys
import pandas as pd
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

IGAM_DIR = Path("data/raw/igam")
OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(exist_ok=True)

# Formato A: códigos de estação com esses prefixos
VELHAS_STATION_PREFIXES = ("BV", "AV")

# Formato B: sheets que podem conter dados do Rio das Velhas
SF_SHEETS = {"São Francisco", "Sao Francisco", "SF", "São Francisco "}

# Formato B: identificar Velhas dentro de uma sheet SF pelo campo UPGRH
VELHAS_UPGRH = ("SF5", "Velhas", "Rio das Velhas")


# ── Utilitários ───────────────────────────────────────────────────────────────

def find_excel_files() -> list[Path]:
    files = list(IGAM_DIR.glob("*.xlsx")) + list(IGAM_DIR.glob("*.xls"))
    if not files:
        print("NENHUM arquivo .xlsx/.xls encontrado em data/raw/igam/")
        return []
    print(f"Arquivos encontrados: {len(files)}")
    for f in sorted(files):
        print(f"  {f.name}  ({f.stat().st_size / 1024:.0f} KB)")
    return sorted(files)


def read_sheet(path: Path, sheet, header=0) -> pd.DataFrame | None:
    try:
        return pd.read_excel(path, sheet_name=sheet, header=header)
    except Exception as e:
        print(f"    ERRO lendo sheet '{sheet}': {e}")
        return None


def has_double_header(path: Path, sheet) -> bool:
    """
    Detecta Formato C: primeira célula da row 0 contém "RELATÓRIO" ou "FILTRO",
    indicando que o cabeçalho real está na row 1.
    """
    try:
        df_peek = pd.read_excel(path, sheet_name=sheet, header=None, nrows=2)
        cell = str(df_peek.iloc[0, 0]).upper()
        return "RELAT" in cell or "FILTRO" in cell
    except Exception:
        return False


# ── Detectores de formato ─────────────────────────────────────────────────────

def is_formato_a(df: pd.DataFrame) -> bool:
    """Formato A: primeira coluna é código de estação (BV/AV...)."""
    first_col = df.columns[0]
    sample = df[first_col].dropna().astype(str).head(20)
    return sample.str.startswith(VELHAS_STATION_PREFIXES).any()


def extract_formato_a(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra registros da bacia do Velhas pelo prefixo da estação."""
    station_col = df.columns[0]
    mask = df[station_col].astype(str).str.startswith(VELHAS_STATION_PREFIXES)
    result = df[mask].copy()
    # Normaliza nome da coluna de estação
    result = result.rename(columns={station_col: "Estação"})
    return result


def extract_formato_b(df: pd.DataFrame) -> pd.DataFrame:
    """
    Formato B (2018+): sheet São Francisco, filtrar por UPGRH = SF5/Velhas.
    Normaliza colunas para compatibilidade com Formato A.
    """
    cols_upper = {c.upper().strip(): c for c in df.columns}

    # Encontrar coluna UPGRH
    upgrh_col = cols_upper.get("UPGRH")
    if upgrh_col is None:
        return pd.DataFrame()

    mask = df[upgrh_col].astype(str).str.contains(
        "|".join(VELHAS_UPGRH), case=False, na=False
    )
    result = df[mask].copy()

    if result.empty:
        return result

    # Normalizar coluna de estação
    estacao_col = cols_upper.get("ESTAÇÃO") or cols_upper.get("ESTACAO") or cols_upper.get("ESTAÇÃO ")
    if estacao_col and estacao_col != "Estação":
        result = result.rename(columns={estacao_col: "Estação"})
    elif estacao_col is None:
        # Criar coluna de estação a partir de UPGRH + Descrição
        desc_col = cols_upper.get("DESCRIÇÃO") or cols_upper.get("DESCRICAO")
        if desc_col:
            result["Estação"] = result[upgrh_col].astype(str) + "_" + result[desc_col].astype(str)
        else:
            result["Estação"] = result[upgrh_col].astype(str)

    return result


# ── Processador principal ─────────────────────────────────────────────────────

def extract_formato_c(df: pd.DataFrame) -> pd.DataFrame:
    """
    Formato C (1997–2006): header em row=1, sem coluna UPGRH.
    Filtrar por 'Bacia Relatório (Rede Básica)' == 'Rio das Velhas'.
    Normalizar coluna de estação.
    """
    cols_upper = {c.upper().strip(): c for c in df.columns}

    # Possíveis nomes da coluna de sub-bacia
    subbacia_col = (
        cols_upper.get("BACIA RELATÓRIO (REDE BÁSICA)")
        or cols_upper.get("BACIA RELATORIO (REDE BASICA)")
        or cols_upper.get("BACIA RELAT")  # fallback parcial
    )
    # Fallback: procurar qualquer coluna que contenha "VELHAS" nos valores
    if subbacia_col is None:
        for col in df.columns:
            if df[col].astype(str).str.contains("Velhas", case=False, na=False).any():
                subbacia_col = col
                break

    if subbacia_col is None:
        return pd.DataFrame()

    mask = df[subbacia_col].astype(str).str.contains("Velhas", case=False, na=False)
    result = df[mask].copy()

    if result.empty:
        return result

    # Normalizar coluna de estação (pode ser 'Estação' ou 'Ponto de Monitoramento')
    estacao_col = (
        cols_upper.get("ESTAÇÃO") or cols_upper.get("ESTACAO")
        or cols_upper.get("PONTO DE MONITORAMENTO")
    )
    if estacao_col and estacao_col != "Estação":
        result = result.rename(columns={estacao_col: "Estação"})
    elif estacao_col is None:
        result["Estação"] = result[subbacia_col].astype(str)

    return result


def process_file(path: Path) -> pd.DataFrame | None:
    print(f"\n{'─'*55}")
    print(f"Arquivo: {path.name}")

    try:
        xl = pd.ExcelFile(path)
    except Exception as e:
        print(f"  ERRO ao abrir: {e}")
        return None

    sheets = xl.sheet_names
    print(f"  Sheets: {sheets}")

    all_frames = []

    # Detectar Formato A: sheet única com código de estação
    df0 = read_sheet(path, sheets[0])
    if df0 is not None and is_formato_a(df0):
        print(f"  → Formato A detectado (sheet '{sheets[0]}')")
        result = extract_formato_a(df0)
        if not result.empty:
            result["_source_file"] = path.name
            result["_sheet"] = str(sheets[0])
            print(f"  ✓ {len(result):,} registros do Rio das Velhas")
            all_frames.append(result)
        return pd.concat(all_frames) if all_frames else None

    # Procurar sheet de São Francisco
    sf_sheet = next(
        (s for s in sheets if any(k in str(s) for k in ["Francisco", "SF"])),
        None
    )
    candidates = [sf_sheet] if sf_sheet else sheets

    for sheet in candidates:
        # Detectar Formato C: double header
        if has_double_header(path, sheet):
            print(f"  → Formato C detectado (double header em '{sheet}')")
            df = read_sheet(path, sheet, header=1)
        else:
            df = read_sheet(path, sheet)

        if df is None or df.empty:
            continue

        # Tentar Formato B (UPGRH)
        result = extract_formato_b(df)
        if result.empty:
            # Tentar Formato C (Bacia Relatório)
            result = extract_formato_c(df)
        if result.empty and is_formato_a(df):
            result = extract_formato_a(df)

        if not result.empty:
            result["_source_file"] = path.name
            result["_sheet"] = str(sheet)
            print(f"  ✓ {len(result):,} registros do Rio das Velhas (sheet '{sheet}')")
            all_frames.append(result)
            break

    if not all_frames:
        print(f"  ✗ Nenhum registro do Rio das Velhas encontrado")

    if not all_frames:
        return None

    return pd.concat(all_frames, ignore_index=True)


# ── Análise de cobertura ──────────────────────────────────────────────────────

def analyze_coverage(df: pd.DataFrame) -> None:
    # Colunas de metadados a excluir
    META = {"Estação", "Data de Amostragem", "Hora de Amostragem",
            "_source_file", "_sheet"}
    param_cols = [c for c in df.columns
                  if c not in META and not c.startswith("Sinal ")]

    coverage = {}
    for col in param_cols:
        non_null = df[col].notna().sum()
        pct = 100 * non_null / len(df)
        if pct > 20:
            coverage[col] = (non_null, pct)

    print(f"\n  Parâmetros com >20% cobertura: {len(coverage)} de {len(param_cols)}")
    for param, (n, pct) in sorted(coverage.items(), key=lambda x: -x[1][1])[:30]:
        print(f"    {param}: {n}/{len(df)} ({pct:.0f}%)")


def parse_dates(df: pd.DataFrame) -> pd.Series:
    """
    Tenta extrair ano de uma série temporal do DataFrame.
    Prioridade: 'Data de Amostragem' (string de data) > 'Ano' (inteiro).
    """
    # Preferência: coluna de data completa
    for col in ["Data de Amostragem"]:
        if col in df.columns:
            parsed = pd.to_datetime(df[col], dayfirst=True, errors="coerce")
            if parsed.notna().sum() > 0:
                return parsed

    # Fallback: coluna Ano (inteiro → primeiro dia do ano)
    if "Ano" in df.columns:
        anos = pd.to_numeric(df["Ano"], errors="coerce")
        valid = anos[(anos > 1990) & (anos < 2030)]
        if valid.notna().sum() > 0:
            return pd.to_datetime(anos.where(anos > 1990).apply(
                lambda x: f"{int(x)}-01-01" if pd.notna(x) else None
            ), errors="coerce")

    return pd.Series(pd.NaT, index=df.index)


def analyze_temporal(df: pd.DataFrame) -> None:
    dates = parse_dates(df)
    if dates.notna().sum() == 0:
        print("\n  ✗ Coluna de data não encontrada ou não parseável")
        return

    anos = sorted(dates.dt.year.dropna().unique().astype(int).tolist())
    print(f"\n  Período: {dates.min().date()} → {dates.max().date()}")
    print(f"  Registros com data: {dates.notna().sum():,} de {len(df):,}")
    print(f"  Anos cobertos ({len(anos)}): {anos}")


def analyze_stations(df: pd.DataFrame) -> None:
    if "Estação" not in df.columns:
        return
    stations = df["Estação"].dropna().unique()
    print(f"\n  Estações únicas ({len(stations)}):")
    for s in sorted(stations)[:20]:
        print(f"    {s}")
    if len(stations) > 20:
        print(f"    ... (+{len(stations)-20} mais)")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("EXPLORAÇÃO IGAM — RIO DAS VELHAS")
    print("=" * 55)

    files = find_excel_files()
    if not files:
        return

    all_dfs = []
    for f in files:
        df = process_file(f)
        if df is not None and not df.empty:
            all_dfs.append(df)

    if not all_dfs:
        print("\nNenhum dado do Rio das Velhas encontrado em nenhum arquivo.")
        return

    # Consolidar
    df_all = pd.concat(all_dfs, ignore_index=True)
    print(f"\n{'='*55}")
    print(f"CONSOLIDADO FINAL: {len(df_all):,} registros")
    print(f"Arquivos com dados: {df_all['_source_file'].nunique()}")

    analyze_temporal(df_all)
    analyze_stations(df_all)
    analyze_coverage(df_all)

    # Deduplicar (ex: arquivos duplicados como Q3-2018)
    n_before = len(df_all)
    df_all = df_all.drop_duplicates(
        subset=[c for c in df_all.columns if c not in ("_source_file", "_sheet")]
    )
    if len(df_all) < n_before:
        print(f"\n  Deduplicação: {n_before - len(df_all):,} linhas removidas → {len(df_all):,} restantes")

    # Converter colunas object com tipos mistos para string (evita erro PyArrow)
    for col in df_all.select_dtypes(include="object").columns:
        if df_all[col].apply(type).nunique() > 1:
            df_all[col] = df_all[col].astype(str)

    # Salvar
    out = OUTPUT_DIR / "igam_velhas_consolidado.parquet"
    df_all.to_parquet(out, index=False)
    print(f"\n✓ Salvo em: {out}")
    print("  Próximo passo: script 03_merge_spatial.py")


if __name__ == "__main__":
    main()
