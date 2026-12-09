"""Cổng kiểm tra giao diện: token, chuyển động, thẻ KPI, app khởi động được."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def test_stylesheet_has_no_color_literals():
    css = _read("assets/memora.css")
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", css), "màu phải đi qua token (assets/tokens.css)"


def test_tokens_cover_both_themes():
    assert "light-dark(" in _read("assets/tokens.css")


def test_every_keyframes_file_has_reduced_motion_fallback():
    for rel in ("assets/memora.css", "engine/reader/index.html"):
        txt = _read(rel)
        if "@keyframes" in txt:
            assert "prefers-reduced-motion" in txt, rel


def test_no_layout_property_transitions():
    css = _read("assets/memora.css")
    assert not re.search(r"transition:[^;{}]*\b(width|height|top|left)\b", css)
    assert "transition: all" not in css and "transition:all" not in css


def test_kpi_markup_counts_integers_and_keeps_decimals_static():
    from core.ui import _kpi_html
    n = _kpi_html("Đề đã nộp", "12", None)
    assert 'class="kpi-count"' in n and "--kn:12" in n and ">12<" in n        # số thật vẫn nằm trong DOM cho trình đọc màn hình
    pct = _kpi_html("Chính xác", "78%", "ghi chú")
    assert "--kn:78" in pct and "%" in pct and 'title="ghi chú"' in pct
    dec = _kpi_html("Band", "6.5", None)
    assert "kpi-count" not in dec and "6.5" in dec


def test_expander_call_is_compatible_with_minimum_streamlit():
    # st.expander chưa có tham số key ở Streamlit 1.52
    assert re.search(r"st\.expander\([^)]*key=", _read("app.py")) is None


def test_app_boots_signed_out():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert not at.exception
