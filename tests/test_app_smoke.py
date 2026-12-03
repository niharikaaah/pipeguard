from pathlib import Path

from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_default_app_page_renders_without_exception():
    app = AppTest.from_file(APP_PATH).run()
    assert not app.exception
    # AppTest may enumerate sidebar and page-level radios in a different
    # order depending on Streamlit's layout traversal. Assert by value,
    # not by positional index.
    radio_values = {radio.value for radio in app.radio}
    assert "Data Lab" in radio_values


def test_data_lab_manual_input_is_default():
    app = AppTest.from_file(APP_PATH).run()
    assert not app.exception
    radio_values = {radio.value for radio in app.radio}
    assert "Enter records manually" in radio_values
