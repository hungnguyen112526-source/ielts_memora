"""Giao diện dùng chung (bố cục và cách tương tác theo dự án rs-dashboard, màu giữ nguyên xanh blue-600).

Màu lấy từ biến CSS --m-* và đổi theo theme sáng/tối của Streamlit (st.context.theme)."""
from __future__ import annotations

import html
import re
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT_URL = ("https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800"
            "&subset=vietnamese&display=swap")


def _stamp() -> float:
    return max((ASSETS / n).stat().st_mtime for n in ("memora.css", "tokens.css"))


@st.cache_resource
def _css_bundle(stamp: float) -> str:
    """Nội dung 3 file: memora.css (dòng đầu là dấu Hallmark) + tokens. Đọc một lần mỗi tiến trình."""
    return "".join((ASSETS / n).read_text(encoding="utf-8") for n in ("memora.css", "tokens.css"))


def inject_css() -> None:
    """Màu sáng/tối do trình duyệt chọn bằng light-dark() theo color-scheme của theme Streamlit (xem assets/tokens.css)."""
    st.markdown(f'<style>@import url("{FONT_URL}");{_css_bundle(_stamp())}</style>', unsafe_allow_html=True)


def esc(x) -> str:
    return html.escape(str(x))


def badge(text: str, kind: str = "") -> str:
    return f'<span class="memora-badge {kind}">{esc(text)}</span>'


def page_title(title: str, subtitle: str = "") -> None:
    st.markdown(f'<h1 class="memora-title">{esc(title)}</h1>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="memora-subtitle">{esc(subtitle)}</p>', unsafe_allow_html=True)


def section(title: str, note: str = "") -> None:
    st.markdown(f'<div class="memora-section">{esc(title)}</div>', unsafe_allow_html=True)


def _kpi_html(label: str, value: str, note: str | None) -> str:
    """Thẻ số. Giá trị nguyên (hoặc %) đếm tăng bằng CSS @property; giá trị thập phân hiện sẵn."""
    m = re.fullmatch(r"(\d+)(%?)", value)
    val = (f'<span class="kpi-count" style="--kn:{m.group(1)}" aria-hidden="true"></span>{m.group(2)}'
           f'<span class="sr-only">{esc(value)}</span>') if m else esc(value)
    tip = f' title="{esc(note)}"' if note else ""
    return f'<div class="kpi"{tip}><div class="kpi-label">{esc(label)}</div><div class="kpi-val">{val}</div></div>'


def kpi_row(items: list[tuple[str, str, str | None]], prefix: str = "") -> None:
    """items: (nhãn, giá trị, ghi chú hiện khi rê chuột) → một hàng thẻ số."""
    cols = st.columns(len(items))
    for i, (col, (label, value, note)) in enumerate(zip(cols, items)):
        with col.container(key=f"card-kpi-{prefix}{i}"):
            st.html(_kpi_html(label, value, note))


def progress_bar(done: int, total: int) -> str:
    pct = 0 if total <= 0 else max(0, min(100, round(done * 100 / total)))
    return f'<div class="memora-bar" role="progressbar" aria-valuenow="{pct}" aria-valuemin="0" aria-valuemax="100"><i style="--p:{pct / 100:.3f}"></i></div>'


QUESTION_TYPE_LABELS = {
    "tfng": "T/F/NG", "mcq": "Trắc nghiệm", "multi2": "Chọn 2", "matching": "Nối thông tin",
    "notes": "Điền ghi chú", "summary_box": "Tóm tắt (chọn từ)", "summary_text": "Tóm tắt (điền từ)",
    "table": "Bảng", "flowchart": "Sơ đồ",
}


def type_label(t: str) -> str:
    return QUESTION_TYPE_LABELS.get(t, t)


def coming_soon(title: str, subtitle: str, planned: list[str], data_hint: str = "") -> None:
    """Trang giữ chỗ. `data_hint` chỉ dành cho người làm nội dung nên không hiện ra cho người học."""
    page_title(title, subtitle)
    items = "".join(f"<li>{esc(i)}</li>" for i in planned)
    with st.container(key="card-soon"):
        st.markdown(f'{badge("Sắp có", "doing")}<ul class="memora-soon-list">{items}</ul>', unsafe_allow_html=True)
