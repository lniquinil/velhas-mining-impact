import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts/01_download_sigmine.py"
spec = importlib.util.spec_from_file_location("download_sigmine", SCRIPT)
sigmine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sigmine)


def test_accepts_exact_set_in_any_order():
    sigmine.validate([3, 1, 2], [1, 2, 3])


@pytest.mark.parametrize("received", [[1, 2, 2], [1, 2, 3, 3], [1, 2], [1, 2, 3, 4]])
def test_rejects_repeated_missing_or_extra(received):
    with pytest.raises(ValueError):
        sigmine.validate(received, [1, 2, 3])


def test_download_rejects_server_repeating_first_batch(monkeypatch):
    """Reproduz o defeito antigo: todo pedido devolve o mesmo lote."""
    monkeypatch.setattr(sigmine, "BATCH_SIZE", 2)
    monkeypatch.setattr(sigmine.time, "sleep", lambda _: None)
    monkeypatch.setattr(sigmine, "fetch_ids", lambda uf: [1, 2, 3, 4])
    batch = [{"properties": {"OBJECTID": i}} for i in (1, 2)]
    monkeypatch.setattr(sigmine, "fetch_batch", lambda ids: batch)
    with pytest.raises(ValueError, match="repetidos"):
        sigmine.download()
