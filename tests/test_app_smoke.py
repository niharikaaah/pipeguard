from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_default_app_page_renders_without_exception():
    app = AppTest.from_file(APP_PATH).run()
    assert not app.exception


def test_data_lab_page_renders_without_exception():
    app = AppTest.from_file(APP_PATH)
    app.run()
    app.radio[0].set_value("Data Lab").run()
    assert not app.exception
