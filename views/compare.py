"""Compare models within and across papers (memory-bank/creative/creative-compare.md)."""
import plotly.express as px
import streamlit as st

from src.analytics import compare, performance
from src.components import ui

COLOR_BY = {"Training mode": "Traning_mode", "Paper": "Paper label", "Dataset": "Dataset label",
            "Annotation": "Annotation source"}
SPLIT_BY = {"None": None, **COLOR_BY}
PIVOT_BY = {"Training mode": "Traning_mode", "Dataset": "Dataset label", "Subset": "subset",
            "Post-processing": "postprocessing", "Annotation": "Annotation source"}
CONDITION_KEYS = [f"cmp_{column}" for column in compare.CONDITIONS]


@st.cache_data(show_spinner=False, max_entries=32)
def comparison_view(tables, maps):
    """Joined result rows; recomputed only when the filtered tables or the names change, not on every click."""
    return compare.comparison_view(tables, maps)


t = ui.tables()
ui.page("Compare models", "How do models compare within and across papers, and how comparable are the numbers?",
        "Compare", "compare_arrows")
ui.stop_if_empty(t["metrics"], "result records")

available = performance.available_metrics(t["metrics"])
if not available:
    st.info("No numeric metric is reported for these records.", icon=":material/info:")
    st.stop()
view = comparison_view(t, st.session_state["labels"])


def keep_valid(key: str, options: list) -> None:
    # Drops choices that the paper selection or a refresh made unavailable.
    st.session_state[key] = [v for v in st.session_state.get(key, []) if v in options]


def reset() -> None:
    for key in ["cmp_papers", "cmp_models", *CONDITION_KEYS]:
        st.session_state[key] = []


with ui.block("What to compare", icon="tune"):
    first, second, third = st.columns([2, 3, 1])
    paper_options = sorted(set(view["Paper_ID"]))
    keep_valid("cmp_papers", paper_options)
    papers = first.multiselect("Papers", paper_options, key="cmp_papers", format_func=ui.option("papers"),
                               placeholder="All papers")
    model_options = sorted(set(compare.select(view, papers)["Model_ID"]))
    keep_valid("cmp_models", model_options)
    models = second.multiselect("Models", model_options, key="cmp_models", format_func=ui.option("models"),
                                placeholder="All models of the chosen papers")
    metric = third.selectbox("Metric", available, key="cmp_metric")

    conditions = {}
    with st.expander("Conditions: annotation, training mode, dataset, subset, …", icon=":material/filter_list:"):
        columns = st.columns(4)
        for index, (column, label) in enumerate(compare.CONDITIONS.items()):
            options = sorted(set(view[column]))
            keep_valid(f"cmp_{column}", options)
            fmt = ui.option("datasets") if column == "Dataset_ID" else str
            conditions[column] = columns[index % 4].multiselect(label, options, key=f"cmp_{column}",
                                                                format_func=fmt, placeholder="All")
    with st.container(horizontal=True, vertical_alignment="center"):
        active = {column: values for column, values in conditions.items() if values}
        if not active:
            st.badge("All conditions", color="gray", icon=":material/done_all:")
        for column, values in active.items():
            st.badge(f"{compare.CONDITIONS[column]}: {', '.join(map(str, values))}", color="violet",
                     icon=":material/filter_alt:")
        st.button("Reset comparison", on_click=reset, icon=":material/restart_alt:", type="tertiary")

selected = compare.with_metric(compare.select(view, papers, models, conditions), metric)
if selected.empty:
    st.info("No result records match this comparison. Widen the conditions or press 'Reset comparison'.",
            icon=":material/filter_alt_off:")
    st.stop()
plotted = selected.dropna(subset=["value"])

with ui.block("How comparable are these numbers?", f"{len(selected)} result records", icon="rule"):
    notes = compare.comparability(selected, metric)
    warnings = [text for level, text in notes if level == "warning"]
    infos = [text for level, text in notes if level == "info"]
    if warnings:
        st.warning("Values below are not measured under the same conditions:\n\n"
                   + "\n".join(f"- {text}" for text in warnings), icon=":material/warning:")
    if infos:
        st.info("\n".join(f"- {text}" for text in infos), icon=":material/info:")
    if not notes:
        st.success("Same paper, dataset and recorded conditions: the values are directly comparable.",
                   icon=":material/check_circle:")
    else:
        st.caption("Use the conditions above to narrow the comparison to similar settings.")

n = f"{len(plotted)} values from {plotted['Model_ID'].nunique()} models in {plotted['Paper_ID'].nunique()} papers"
with ui.block(f"{metric} by model", n, icon="scatter_plot"):
    left, right = st.columns(2)
    color_by = left.segmented_control("Color by", list(COLOR_BY), default="Training mode", required=True,
                                      key="cmp_color")
    split_by = right.segmented_control("Split by", list(SPLIT_BY), default="None", required=True, key="cmp_split")
    if plotted.empty:
        st.info(f"No {metric} values for this selection.", icon=":material/info:")
    elif len(plotted) == 1:
        only = plotted.iloc[0]
        ui.single_value(metric, f"{only['value']:.3f}",
                        f"{only['Model label']} · {only['Paper label']} · {only['Dataset label']} · "
                        f"{only['Traning_mode']} · {only['Metric_ID']}")
    else:
        color, split = COLOR_BY[color_by], SPLIT_BY[split_by]
        data = plotted.copy()
        # Models grouped by paper, best value first.
        own_rows = split == "Paper label"  # models never repeat across papers: a shared y axis is mostly empty
        # Row = model, with its paper underneath (the panel title names the paper when split by paper).
        data["Row"] = data["Model label"] if own_rows else (
            data["Model label"] + "<br><sub>" + data["Paper label"] + "</sub>")
        best = data.groupby("Row")["value"].max()
        order = sorted(best.index, key=lambda r: (data.loc[data["Row"] == r, "Paper label"].iloc[0], -best[r]))
        many = view[color].nunique() > 3
        panels = compare.facet_rows(data, split, order)
        figure = px.scatter(
            data, x="value", y="Row", color=color, symbol=color if many else None,
            color_discrete_map=ui.color_map(view[color]), symbol_map=ui.symbol_map(view[color]) if many else None,
            facet_col=split, facet_col_wrap=min(3, len(panels)) if split else 0,
            facet_col_spacing=0.25 if own_rows else 0.03,
            category_orders={"Row": order, **({split: list(panels)} if split else {})},
            text=data["value"].map("{:.3f}".format) if len(data) <= 30 else None,
            hover_name="Model label",
            hover_data={"Row": False, "Metric_ID": True, "Paper label": True, "Dataset label": True,
                        "Annotation source": True, "Traning_mode": True, "subset": True, "postprocessing": True,
                        "Notes": True, "value": ":.3f"})
        # Slight transparency instead of a surface-coloured ring: overlapping points stay visible in both themes.
        figure.update_traces(marker=dict(size=12, opacity=0.85, line=dict(width=0)))
        # Close values in one row would overlap: alternate labels above and below in value order.
        rank = data.groupby("Row")["value"].rank(method="first").astype(int)
        place = dict(zip(data["Metric_ID"], ["top center" if r % 2 else "bottom center" for r in rank]))
        figure.for_each_trace(lambda trace: trace.update(
            textposition=[place[m[0]] for m in trace.customdata]) if trace.customdata is not None else None)
        low, high = data["value"].min(), data["value"].max()
        figure.update_xaxes(range=[max(0, low - 0.05), min(1.02, high + 0.07)], title=metric)
        figure.update_yaxes(title=None)
        figure.for_each_annotation(lambda a: a.update(text=a.text.split("=")[-1]))
        if own_rows:
            figure.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.2, x=0))  # clear of titles
            # Each panel's axis lists only the rows its points sit on (traces know their axis).
            figure.update_yaxes(matches=None, showticklabels=True)
            on_axis = {}
            for trace in figure.data:
                on_axis.setdefault(trace.yaxis, set()).update(trace.y)
            for axis, rows in on_axis.items():
                own = [r for r in order if r in rows]
                # Half a row of headroom at each end so value labels above/below the edge rows are not cut.
                figure.layout["yaxis" + axis[1:]].update(categoryarray=own, categoryorder="array",
                                                         range=[len(own) - 0.2, -0.8])
            sizes = [len(rows) for rows in panels.values()]
            lines = sum(max(sizes[i:i + 3]) for i in range(0, len(sizes), 3))
        else:
            lines = len(order) * ((len(panels) + 2) // 3)
        ui.show(figure, height=110 + 66 * lines)
        st.caption("Each point is one reported result; nothing is averaged. Hover a point for its conditions.")

with ui.block("Values by model and condition", f"{plotted['Model_ID'].nunique()} models with a {metric} value",
              icon="table_chart"):
    by = st.segmented_control("Columns", list(PIVOT_BY), default="Training mode", required=True, key="cmp_pivot")
    st.caption("A cell lists every reported value, separated by ' / ' — never an average.")
    ui.table_with_download(compare.pivot_values(selected, PIVOT_BY[by]), "comparison_pivot")

columns = ["Metric_ID", "Paper_ID", "Model_ID", "Config_ID", "Dataset_ID", "Annotation source", "Traning_mode",
           "subset", "postprocessing", "Pretrained", "Model_variation", "Backbone", metric, "Notes"]
ui.records(selected[columns], "comparison_records", "View the compared result records")
