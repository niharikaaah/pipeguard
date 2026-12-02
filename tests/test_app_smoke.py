from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_default_app_page_renders_without_exception():
    app = AppTest.from_file(APP_PATH).run()
    assert not app.exception
    assert app.radio[0].value == "Data Lab"


def test_data_lab_manual_input_is_default():
    app = AppTest.from_file(APP_PATH).run()
    assert not app.exception
    assert app.radio[1].value == "Enter records manually"
