"""Every sheet of the survey, viewable in the dashboard (memory-bank/creative/creative-tables.md)."""
import streamlit as st

from src import config
from src.analytics import survey
from src.components import ui

# Sheet key -> short button label, in workbook order.
SHEET_LABELS = {"papers": "Papers", "datasets": "Datasets", "features": "Feature extraction",
                "labels": "Label generation", "models": "Models", "configs": "Configs", "metrics": "Metrics"}
FILTER_KEYS = ["f_years", "f_papers", "f_tasks", "f_datasets"]
LONG_TEXT = 40  # characters; longer columns get a wide column

ui.page("Tables", "Every sheet of the survey, as recorded. Select a row to read all its fields.", "Survey",
        "table_view")
dataset = st.session_state["dataset"]
maps = st.session_state["labels"]
filtered_tables = ui.tables()

filters_on = any(st.session_state.get(key) for key in FILTER_KEYS)
# Re-assigning keeps these choices when the viewer visits other pages.
st.session_state["tbl_sheet"] = st.session_state.get("tbl_sheet", "papers")
st.session_state["tbl_apply"] = st.session_state.get("tbl_apply", True)
apply = st.session_state["tbl_apply"] if filters_on else True
source = filtered_tables if apply else dataset.tables

sheet = st.segmented_control("Sheet", list(SHEET_LABELS), key="tbl_sheet", required=True,
                             format_func=lambda k: f"{SHEET_LABELS[k]} ({len(source[k])})")
title, own, _ = config.SHEETS[sheet]
table, total = source[sheet], len(dataset.tables[sheet])

with ui.block(title, f"{len(table)} of {total} rows", icon="table_rows"):
    with st.container(horizontal=True, vertical_alignment="bottom"):
        query = st.text_input("Search this sheet", key=f"tbl_q:{sheet}", icon=":material/search:",
                              placeholder="Any text, ID or name", width=360)
        if filters_on:
            st.toggle("Apply sidebar filters", key="tbl_apply",
                      help="Off: the whole sheet, as in Google Sheets, whatever the sidebar filters say.")
    found = survey.search_rows(table, query, maps)

    if total == 0:
        st.info("This sheet has no records yet.", icon=":material/info:")
    elif table.empty:
        st.info("No records match: no rows of this sheet fit the sidebar filters. "
                "Switch off 'Apply sidebar filters' to see the whole sheet.", icon=":material/filter_alt_off:")
    elif found.empty:
        st.info(f"Nothing matches '{query.strip()}' in {title}.", icon=":material/search_off:")
    else:
        wide = {c: st.column_config.TextColumn(width="large") for c in found.columns
                if found[c].astype(str).str.len().max() > LONG_TEXT}
        event = ui.table_with_download(found, f"sheet_{sheet}", own=own, column_config=wide,
                                       on_select="rerun", selection_mode="single-row",
                                       table_key=f"tbl_rows:{sheet}")
        rows = event.selection.rows if event is not None else []
        if rows and rows[0] < len(found):
            record = found.iloc[rows[0]].to_dict()
            filled, empty = survey.record_fields(record, maps)
            with st.container(border=True):
                st.markdown(f"**:material/description: Record {record[own]}**")
                halves = st.columns(2)
                for index, (column, text) in enumerate(filled):
                    halves[index % 2].markdown(f"**{column}**  \n{text}")
                if empty:
                    st.caption("Empty: " + ", ".join(empty))
        else:
            st.caption("Select a row to read every field in full.")

hidden = [f"{dataset.template_rows.get(sheet, 0)} empty template rows" if dataset.template_rows.get(sheet) else "",
          f"{len(dataset.rows_without_id.get(sheet, []))} rows without an ID"
          if dataset.rows_without_id.get(sheet) else ""]
hidden = [text for text in hidden if text]
if hidden:
    st.caption(f"Not shown: {' and '.join(hidden)}. See Gaps & Data Quality.")
