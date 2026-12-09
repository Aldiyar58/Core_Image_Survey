import plotly.express as px
import streamlit as st

from src.analytics import performance
from src.components import ui
from src.config import METRICS

t = ui.tables()
ui.page("Performance", "Which model does better under the same recorded conditions within one study?", "Analysis",
        "speed")
ui.stop_if_empty(t["metrics"], "result records")

available = performance.available_metrics(t["metrics"])
missing = [m for m in METRICS if m not in available]
view = performance.metrics_view(t)
if not available:
    st.info("No numeric metric is reported for these records.", icon=":material/info:")
    ui.table_with_download(view, "results")
    st.stop()

model_name = ui.option("models")
with ui.block("Study and metric", icon="tune"):
    first, second, third = st.columns(3)
    metric = first.selectbox("Metric", available, key="perf_metric")
    paper = second.selectbox("Paper", sorted(set(view["Paper_ID"])), format_func=ui.option("papers"),
                             key="perf_paper", help="Results are compared only within one paper here.")
    modes = third.multiselect("Training mode", sorted(set(view["Traning_mode"])), placeholder="All",
                              key="perf_modes")
    with st.container(horizontal=True, vertical_alignment="center"):
        if missing:
            st.caption(f"Not reported in the current records: {', '.join(missing)}.")
        st.page_link("views/compare.py", label="Compare across papers", icon=":material/compare_arrows:")

results = performance.group_results(view, metric)
selected = results[results["Paper_ID"] == paper]
if modes:
    selected = selected[selected["Traning_mode"].isin(modes)]
ui.stop_if_empty(selected, "result records for this paper and training mode")

with ui.block(f"{metric} within one study", f"{selected['value'].notna().sum()} values of {len(selected)} result records",
              icon="scatter_plot"):
    if selected["mixed_subset"].any():
        st.warning("Some records name a dataset subset and others do not: they are grouped separately.",
                   icon=":material/warning:")
    if selected["repeated_conditions"].any():
        st.warning("The same model and configuration appears twice in one group: conditions may differ, see Notes.",
                   icon=":material/warning:")
    plotted = selected.dropna(subset=["value"]).copy()
    if plotted.empty:
        st.info("No values to plot for this paper.", icon=":material/info:")
    else:
        plotted["Model"] = plotted["Model_ID"].map(model_name)
        # One panel per comparison group; single results are labelled as such.
        plotted["panel"] = [
            f"{r.Dataset_ID} · {r.subset} · {r.Traning_mode} · {r.postprocessing}"
            + ("" if r.group_size > 1 else " — single result")
            for r in plotted.itertuples()]
        low, high = plotted["value"].min(), plotted["value"].max()  # shared range across panels of one study
        for panel in sorted(plotted["panel"].unique()):
            part = plotted[plotted["panel"] == panel].sort_values("value", ascending=False)
            st.markdown(f"**{panel}**")
            if len(part) == 1:
                only = part.iloc[0]
                ui.single_value(metric, f"{only['value']:.3f}", f"{only['Model']} · {only['Metric_ID']} · {only['Notes']}")
                continue
            figure = px.scatter(part, x="value", y="Model", text=part["value"].map("{:.3f}".format),
                                hover_data=["Metric_ID", "Config_ID", "Notes"], color_discrete_sequence=[ui.accent()])
            figure.update_traces(marker_size=12, textposition="middle right")
            figure.update_xaxes(range=[max(0, low - 0.05), high + 0.08], title=metric)
            figure.update_yaxes(autorange="reversed", title=None)
            ui.show(figure, height=100 + 40 * part["Model"].nunique())
    columns = ["Metric_ID", "Model_ID", "Backbone", "Config_ID", "Dataset_ID", "Dataset name", "Traning_mode", "subset",
               "subset_source", "postprocessing", "postprocessing_source", metric, "Notes"]
    ui.records(selected[columns], "paper_results", "View records and where each condition came from")

with ui.block("Semi-supervised minus fully supervised", f"matched pairs, percentage points of {metric}",
              icon="difference"):
    pairs = performance.paired_mode_diff(selected)
    if pairs.empty:
        st.write("No model has exactly one result in each training mode under the same conditions.")
    else:
        ui.table_with_download(pairs, "mode_difference")

with st.expander(f"All reported results ({len(results)} records; an empty cell is missing, not zero)",
                 icon=":material/table_rows:"):
    ui.table_with_download(view, "all_results", own="Metric_ID")
