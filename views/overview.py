import plotly.express as px
import streamlit as st

from src.analytics import survey
from src.components import ui
from src.config import SHEETS

t = ui.tables()
ui.page("Overview", "How large is the collected literature and how completely is it reported?", "Survey",
        "dashboard")
ui.stop_if_empty(t["papers"], "papers")

counts = survey.entity_counts(t)
years = sorted(t["papers"]["Year"])
icons = {"Papers": "article", "Datasets": "dataset", "Models": "model_training", "Configurations": "settings",
         "Result records": "analytics"}
ui.kpis({**{label: (value, icons[label]) for label, value in counts.items()},
         "Publication years": (f"{years[0]}–{years[-1]}", "calendar_month")})

left, right = st.columns(2)
with left, ui.block("Publications by year", f"{counts['Papers']} papers (too few to read as a trend)",
                    icon="calendar_month"):
    by_year = survey.count_by(t["papers"], "Year", "ID", "Papers").sort_values("Year")
    ui.count_chart(by_year, "Year", "Papers")
    ui.records(t["papers"], "papers_by_year", own="ID")
with right, ui.block("Tasks studied", f"{counts['Papers']} papers; one paper may list several tasks", icon="task"):
    ui.count_chart(survey.paper_task_counts(t["papers"]), "Task", "Papers")
    ui.records(t["papers"][["ID", "Task"]], "paper_tasks", own="ID")

with ui.block("What is not reported?", icon="rule"):
    key = st.selectbox("Sheet", list(SHEETS), format_func=lambda k: SHEETS[k][0], index=list(SHEETS).index("configs"),
                       help="Model Configs is shown first: it has the most unreported fields.")
    st.caption(f"n = {len(t[key])} records in {SHEETS[key][0]}")
    if t[key].empty:
        st.info("No records match in this sheet.", icon=":material/filter_alt_off:")
    else:
        table = survey.completeness(t[key])
        long = table.melt("Column", var_name="State", value_name="Records")
        figure = px.bar(long, x="Records", y="Column", color="State", orientation="h", pattern_shape="State",
                        pattern_shape_map={"Reported": "", "Not reported": "", "Blank": "/"},
                        color_discrete_map={"Reported": ui.colors()[0], "Not reported": ui.GREY, "Blank": ui.GREY})
        figure.update_yaxes(autorange="reversed", title=None)
        ui.show(figure, height=100 + 24 * len(table))
        ui.records(table, "completeness")
