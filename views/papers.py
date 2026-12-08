import streamlit as st

from src.analytics import performance, survey
from src.components import ui

t = ui.tables()
ui.page("Papers", "What is known about each study?", "Survey", "article")
ui.stop_if_empty(t["papers"], "papers")

summary = survey.paper_summary(t)
with ui.block("Paper explorer", icon="travel_explore"):
    query = st.text_input("Search ID, authors, journal or DOI", icon=":material/search:").strip().lower()
    if query:
        text = summary[["ID", "Authors", "Journal", "DOI"]].agg(" ".join, axis=1).str.lower()
        summary = summary[text.str.contains(query, regex=False)]
    st.caption(f"n = {len(summary)} papers")
    if summary.empty:
        st.info("No papers match the search.", icon=":material/search_off:")
    else:
        ui.table_with_download(summary, "paper_explorer", own="ID",
                               column_config={"DOI": st.column_config.LinkColumn("DOI")})
ui.stop_if_empty(summary, "papers matching the search")

with ui.block("Paper card", icon="description"):
    paper = st.selectbox("Paper", summary["ID"].tolist(), format_func=ui.option("papers"))
    models = t["models"][t["models"]["Paper_ID"] == paper]
    # (tab, rows of this paper, own key of the table)
    parts = [("Datasets", t["datasets"][t["datasets"]["Paper_ID"] == paper], "Datasets_ID"),
             ("Models", models, "Model_ID"),
             ("Features", t["features"][t["features"]["Paper_ID"] == paper], "Feature_ID"),
             ("Labelling", t["labels"][t["labels"]["Paper_ID"] == paper], "Label_ID"),
             ("Configurations", t["configs"][t["configs"]["Model_ID"].isin(models["Model_ID"])], "Config_ID"),
             ("Results", performance.metrics_view(t).query("Paper_ID == @paper"), "Metric_ID")]
    for tab, (name, content, own) in zip(st.tabs([f"{name} ({len(c)})" for name, c, _ in parts]), parts):
        with tab:
            if content.empty:
                st.write("Nothing recorded for this paper.")
            else:
                ui.table_with_download(content, f"{paper}_{name}", own=own)

with ui.block("Journals", f"{summary['ID'].nunique()} papers; spelling as in the source", icon="menu_book"):
    ui.count_chart(survey.count_by(summary, "Journal", "ID", "Papers"), "Journal", "Papers")
