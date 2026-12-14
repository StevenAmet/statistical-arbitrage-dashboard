from streamlit.testing.v1 import AppTest

def test_demo_app_smoke():
    app=AppTest.from_file('app.py',default_timeout=120).run()
    assert not app.exception
    app.button[0].click().run(timeout=120)
    assert not app.exception
    assert not app.error
    assert any('Sharpe' in m.label for m in app.metric)
