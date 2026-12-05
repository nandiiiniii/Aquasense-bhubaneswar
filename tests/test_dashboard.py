"""
Unit & UI integration tests for AquaSense dark UI/UX dashboard and per-page glossary.
"""

from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.glossary import GLOSSARY_ENTRIES, PAGE_GLOSSARY_KEYS, get_entries_for_page


def test_glossary_entries_valid():
    assert len(GLOSSARY_ENTRIES) >= 30
    abbrs = [e["abbr"] for e in GLOSSARY_ENTRIES]
    assert len(abbrs) == len(set(abbrs)), "Duplicate glossary abbreviations found"
    for entry in GLOSSARY_ENTRIES:
        assert entry["abbr"].strip()
        assert entry["full_form"].strip()
        assert entry["category"].strip()
        assert entry["description"].strip()


def test_every_page_has_glossary_mapping():
    expected_pages = {"gis_map", "track_a", "track_b", "risk_matrix", "scenario", "briefing"}
    assert expected_pages.issubset(set(PAGE_GLOSSARY_KEYS.keys()))
    for page_key in expected_pages:
        entries = get_entries_for_page(page_key)
        assert len(entries) >= 8, f"Page {page_key} should expose meaningful abbreviations"


def test_dashboard_all_pages_render_without_exceptions():
    app_path = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"
    at = AppTest.from_file(app_path, default_timeout=25)
    at.run()
    assert len(at.exception) == 0, f"Initial page exception: {at.exception}"

    nav_options = list(at.sidebar.radio[0].options)
    assert len(nav_options) == 6

    for option in nav_options:
        at.sidebar.radio[0].set_value(option).run()
        assert len(at.exception) == 0, f"Exception on page {option}: {at.exception}"
        assert len(at.tabs) >= 1, f"Expected glossary tabs on page {option}"
        markdown_text = "\n".join(m.value for m in at.markdown)
        assert "Glossary &amp; Abbreviations" in markdown_text, f"Glossary header missing on page {option}"
        assert "glossary-abbr" in markdown_text, f"Abbreviation cards missing on page {option}"
