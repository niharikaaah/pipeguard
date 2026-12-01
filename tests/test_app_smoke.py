from streamlit.testing.v1 import AppTest


def test_default_app_page_renders_without_exception():
    app = AppTest.from_file("app.py").run()
    assert not app.exception


def test_data_lab_page_renders_without_exception():
    app = AppTest.from_file("app.py")
    app.run()
    app.radio[0].set_value("Data Lab").run()
    assert not app.exception
