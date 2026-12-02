"""Abre cada página, nos dois idiomas, com os dados reais do repositório."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app"
PAGES = sorted(p.name for p in (APP / "pages").glob("*.py"))


@pytest.mark.parametrize("lang", ["en", "pt"])
@pytest.mark.parametrize("page", PAGES)
def test_page_opens(page, lang):
    at = AppTest.from_file(str(APP / "main.py"), default_timeout=60)
    at.session_state["lang_radio"] = lang
    at.run()
    at.switch_page(f"pages/{page}").run()
    assert not at.exception
    assert at.markdown
