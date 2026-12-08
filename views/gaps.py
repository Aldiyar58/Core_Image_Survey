import pandas as pd
import streamlit as st

from src.analytics import survey
from src.components import ui
from src.config import METRICS, SHEETS
from src.data import parsing
from src.data.validation import find_issues

t = ui.tables()
ui.page("Gaps & Data Quality", "What is missing from the collected literature, and what should be fixed?", "Quality",
        "fact_check")
st.caption("These are gaps in the collected records, not in the scientific field as a whole.")
ui.stop_if_empty(t["papers"], "papers")

matrix = survey.coverage_matrix(t)
with ui.block("Coverage by paper", f"{len(matrix)} papers; number of recorded entries", icon="grid_on"):
    ui.heatmap(matrix.assign(Paper=matrix["Paper_ID"].map(ui.option("papers"))).drop(columns="Paper_ID")
               .set_index("Paper"), height=120 + 36 * len(matrix))
    ui.records(matrix, "coverage")

left, right = st.columns(2)
gaps = survey.tasks_without_models(t)
with left, ui.block("Declared tasks with no recorded model", f"{len(gaps)} paper-task pairs", icon="report"):
    if gaps.empty:
        st.success("Every declared task has at least one model.", icon=":material/check_circle:")
    else:
        ui.table_with_download(gaps, "task_gaps")

total = len(t["metrics"])
with right, ui.block("Metric reporting", f"{total} result records", icon="analytics"):
    coverage = pd.DataFrame({"Metric": METRICS,
                             "Records reporting it": [int(t["metrics"][m].map(parsing.number).notna().sum())
                                                      for m in METRICS]})
    ui.count_chart(coverage, "Metric", "Records reporting it")

issues = pd.DataFrame(find_issues(st.session_state["dataset"]), columns=["Sheet", "Record", "Check", "Detail"])
with ui.block("Data issues", f"{len(issues)} findings in the whole spreadsheet (global filters do not apply)",
              icon="warning"):
    st.caption("Automatic checks only: wrong but well-formed values, such as an activation entered as a backbone, "
               "are not detected. See docs/DATA_AUDIT.md.")
    if issues.empty:
        st.success("No issues found.", icon=":material/check_circle:")
    else:
        sheets = st.multiselect("Sheet", [s[0] for s in SHEETS.values()], placeholder="All", key="gaps_sheets")
        ui.table_with_download(issues[issues["Sheet"].isin(sheets)] if sheets else issues, "data_issues")
