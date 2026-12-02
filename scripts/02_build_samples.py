"""Planilhas do IGAM -> data/processed/samples.parquet"""
import _path  # noqa: F401
from velhas.config import IGAM_DIR, SAMPLES_FILE
from velhas.igam import build_samples, read_folder

if __name__ == "__main__":
    samples = build_samples(read_folder(IGAM_DIR))
    samples.to_parquet(SAMPLES_FILE, index=False)
    print(f"{len(samples):,} amostras, {samples['estacao'].nunique()} estações, "
          f"{samples['ano'].min()}-{samples['ano'].max()}")
