import importlib
import sys
from pathlib import Path
from types import ModuleType
from streamlit.testing.v1 import AppTest

APP=Path(__file__).resolve().parents[1]/'app.py'

def test_startup_with_stale_legacy_modules(monkeypatch):
    # Simulate names left in sys.modules by a prior Streamlit deployment.
    for name in ('presets','source_studies','market_data','sa_presets_v25','sa_source_view_v25','sa_discovery_v25'):
        monkeypatch.setitem(sys.modules,name,ModuleType(name))
    at=AppTest.from_file(str(APP),default_timeout=120).run()
    assert not at.exception
    assert not at.error,[e.value for e in at.error]
    assert any('V2.6' in m.value for m in at.markdown)
    assert at.button(key='example_discovery') is not None

def test_release_imports():
    for name in ('engine','presets','source_studies','source_view','market_data','research_ui','discovery'):
        module=importlib.import_module('sa_release_26.'+name)
        assert module.__package__=='sa_release_26'
