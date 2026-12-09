"""Shared page building blocks and charts.

Layout and colour: memory-bank/creative/creative-redesign.md (blocks, section accents, 8-slot palette).
ID/name tables: memory-bank/creative/creative-labels.md.
"""
from contextlib import contextmanager

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analytics import labels
from src.analytics.survey import to_csv_bytes

# Reference palette (dataviz skill), fixed order; the dark column is stepped for the dark surface.
SERIES = {
    "light": ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"],
    "dark": ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"],
}
SEQUENTIAL = ["#cce3fd", "#0e3d7e"]
GREY = "#9c9c9c"
SYMBOLS = ["circle", "square", "diamond", "triangle-up", "x", "star", "triangle-down", "cross"]

# Navigation section -> (badge colour, series slot used for single-series charts on its pages).
SECTIONS = {"Survey": ("blue", 0), "Analysis": ("green", 5), "Compare": ("violet", 6), "Quality": ("orange", 1)}

_MODE_LABELS = {"ID": "id", "Name": "name", "Both": "both"}
_MODE_NAMES = {v: k for k, v in _MODE_LABELS.items()}


def theme() -> str:
    return "dark" if st.context.theme.type == "dark" else "light"


def colors() -> list[str]:
    return SERIES[theme()]


def accent() -> str:
    """Single-series colour of the current page's section."""
    return colors()[SECTIONS[st.session_state.get("_section", "Survey")][1]]


def color_map(values) -> dict:
    """Colour fixed to each value of the full option list (filters never repaint survivors); 9th+ is grey."""
    ordered = sorted(set(values), key=str)
    return {v: (colors()[i] if i < len(colors()) else GREY) for i, v in enumerate(ordered)}


def symbol_map(values) -> dict:
    ordered = sorted(set(values), key=str)
    return {v: SYMBOLS[i % len(SYMBOLS)] for i, v in enumerate(ordered)}


def tables() -> dict[str, pd.DataFrame]:
    return st.session_state["tables"]


def _style() -> None:
    # A faint tint of the text colour: works in both themes without a rerun when the viewer switches theme
    # (st.context.theme is only re-read on the next script run, so a theme-specific colour would go stale).
    st.html("<style>[class*='st-key-blk-'] { background-color: color-mix(in srgb, currentColor 3.5%, transparent); }"
            "</style>")


def page(title: str, question: str, section: str, icon: str) -> None:
    """Page header: section badge, title with icon, the question the page answers."""
    st.session_state["_section"] = section
    st.session_state["_block"] = 0
    _style()
    color = SECTIONS[section][0]
    st.badge(section, color=color)
    st.title(f":{color}[:material/{icon}:] {title}")
    st.caption(question)


@contextmanager
def block(title: str, n: str | None = None, icon: str = "insights"):
    """A bordered region with a coloured heading and its sample size."""
    st.session_state["_block"] = st.session_state.get("_block", 0) + 1
    color = SECTIONS[st.session_state.get("_section", "Survey")][0]
    with st.container(border=True, key=f"blk-{st.session_state['_block']}"):
        st.markdown(f"#### :{color}[:material/{icon}:] {title}")
        if n:
            st.caption(f"n = {n}")
        yield


def kpis(values: dict[str, tuple[object, str]]) -> None:
    """Metric cards: label -> (value, material icon)."""
    for column, (label, (value, icon)) in zip(st.columns(len(values)), values.items()):
        column.metric(label, value, border=True, icon=f":material/{icon}:")


def stop_if_empty(table: pd.DataFrame, what: str) -> None:
    if table.empty:
        st.info(f"No records match: there are no {what} for the current filters. Reset them in the sidebar.",
                icon=":material/filter_alt_off:")
        st.stop()


def records(table: pd.DataFrame, key: str, label: str = "View records", own: str | None = None) -> None:
    with st.expander(label, icon=":material/table_rows:"):
        table_with_download(table, key, own=own)


def names_mode() -> str:
    """Global ID/name switch from the sidebar."""
    return "name" if st.session_state.get("show_names") else "id"


def option(entity: str):
    """format_func for selects: 'ID · name'."""
    maps = st.session_state.get("labels", {})
    return lambda value: labels.option_label(value, maps, entity)


def _column_modes(columns: list[str], key: str) -> dict[str, str]:
    default = names_mode()
    modes = {}
    with st.popover("ID columns", icon=":material/badge:", help="Show IDs, names or both, per column"):
        st.caption("The sidebar switch 'Show names instead of IDs' resets these choices.")
        for column in columns:
            # The key includes the global mode, so flipping the sidebar switch resets every column.
            choice = st.segmented_control(column, list(_MODE_LABELS), default=_MODE_NAMES[default], required=True,
                                          key=f"lbl:{key}:{column}:{default}")
            modes[column] = _MODE_LABELS[choice]
    return modes


def table_with_download(table: pd.DataFrame, key: str, own: str | None = None, table_key: str | None = None,
                        **options):
    """Table with per-column ID/name choice and a CSV of what is shown (plus the replaced IDs).

    `table_key` is the st.dataframe widget key (needed with `on_select`). Returns what st.dataframe returns
    (the selection state when `on_select` is passed). Rows keep their order.
    """
    columns = labels.id_columns(table, own)
    maps = st.session_state.get("labels")
    shown = export = table
    with st.container(horizontal=True, vertical_alignment="center"):
        if columns and maps:
            shown, export = labels.relabel(table, _column_modes(columns, key), maps)
        st.download_button("CSV", to_csv_bytes(export), file_name=f"{key}.csv", mime="text/csv", key=f"dl_{key}",
                           icon=":material/download:", help="Download this table as CSV")
    return st.dataframe(shown, hide_index=True, key=table_key, **options)


def single_value(label: str, value: str, detail: str = "") -> None:
    """One data point as a number card: a chart with a single dot says less and takes more room."""
    st.metric(label, value, border=True)
    if detail:
        st.caption(detail)


def show(figure, height: int = 320) -> None:
    # Transparent so the chart sits on its block's surface instead of a darker rectangle.
    figure.update_layout(height=height, margin=dict(l=8, r=8, t=24, b=8), legend_title_text="",
                         paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(figure, theme="streamlit", config={"displayModeBar": False})


def count_chart(counts: pd.DataFrame, category: str, value: str) -> None:
    """Horizontal bar of counts in the section colour; a single category is shown as a table instead."""
    if len(counts) < 2:
        st.dataframe(counts, hide_index=True)
        return
    figure = px.bar(counts, x=value, y=category, orientation="h", text=value, color_discrete_sequence=[accent()])
    figure.update_yaxes(autorange="reversed", type="category", title=None)
    figure.update_xaxes(dtick=1 if counts[value].max() <= 15 else None)
    show(figure, height=90 + 38 * len(counts))


def heatmap(matrix: pd.DataFrame, height: int) -> None:
    """Count heatmap on the sequential ramp; a 1×1 or empty matrix is shown as a table."""
    if matrix.shape[0] < 2 and matrix.shape[1] < 2:
        st.dataframe(matrix, hide_index=False)
        return
    figure = px.imshow(matrix, text_auto=True, aspect="auto", color_continuous_scale=SEQUENTIAL)
    figure.update_coloraxes(showscale=False)
    figure.update_xaxes(title=None)
    figure.update_yaxes(title=None)
    show(figure, height=height)
