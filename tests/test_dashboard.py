"""
Unit & UI integration tests for AquaSense dark dashboard and glossary on the final module.
"""

from pathlib import Path
from streamlit.testing.v1 import AppTest

from dashboard.glossary import GLOSSARY_ENTRIES


def test_glossary_entries_valid():
    assert len(GLOSSARY_ENTRIES) >= 30
    abbrs = [e["Abbreviation"] for e in GLOSSARY_ENTRIES]
    assert len(abbrs) == len(set(abbrs)), "Duplicate glossary abbreviations found"
    for entry in GLOSSARY_ENTRIES:
        assert entry["Abbreviation"].strip()
        assert entry["Full Form"].strip()
        assert entry["Meaning"].strip()


def test_dashboard_all_pages_render_and_glossary_only_on_last_module():
    app_path = Path(__file__).resolve().parent.parent / "dashboard" / "app.py"
    at = AppTest.from_file(app_path, default_timeout=25)
    at.run()
    assert len(at.exception) == 0, f"Initial page exception: {at.exception}"

    nav_options = list(at.sidebar.radio[0].options)
    assert len(nav_options) == 6

    for idx, option in enumerate(nav_options):
        at.sidebar.radio[0].set_value(option).run()
        assert len(at.exception) == 0, f"Exception on page {option}: {at.exception}"
        subheaders = [s.value for s in at.subheader]
        if idx < len(nav_options) - 1:
            assert "Glossary & Abbreviations" not in subheaders, f"Glossary should not appear on {option}"
        else:
            assert "Glossary & Abbreviations" in subheaders, "Glossary missing on last module"
