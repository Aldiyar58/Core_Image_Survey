import plotly.express as px
import streamlit as st

from src.analytics import survey
from src.components import ui
from src.data import parsing

t = ui.tables()
ui.page("Models & Training", "Which architectures are used and how are they trained?", "Analysis",
        "model_training")
ui.stop_if_empty(t["models"], "models")

table = survey.model_config_table(t)
table["Paper_ID"] = table["Paper_ID"].fillna("unknown")
local = {"Backbone": "Backbone", "Optimizer": "Optimizer", "Pretrained": "Pretrained", "Model_variation": "Variation"}
with ui.block("Filters for this page", icon="filter_list"):
    chosen = {}
    for column, (name, label) in zip(st.columns(len(local)), local.items()):
        source = t["models"] if name in t["models"].columns else table
        chosen[name] = column.multiselect(label, sorted(set(source[name].dropna())), placeholder="All",
                                          key=f"models_{name}")
models = t["models"]
for name, values in chosen.items():
    if not values:
        continue
    table = table[table[name].isin(values)]
    if name in models.columns:
        models = models[models[name].isin(values)]
if chosen["Optimizer"]:
    models = models[models["Model_ID"].isin(table["Model_ID"])]
ui.stop_if_empty(models, "models for these local filters")
n = f"{models['Model_ID'].nunique()} models from {models['Paper_ID'].nunique()} papers"

left, right = st.columns(2)
with left, ui.block("Backbones", n, icon="account_tree"):
    counts = survey.count_by(models, "Backbone", "Model_ID", "Models")
    ui.count_chart(counts, "Backbone", "Models")
    papers = survey.count_by(models, "Backbone", "Paper_ID", "Papers")
    ui.records(counts.merge(papers, on="Backbone"), "backbones")
with right, ui.block("Pretrained × model variation", n, icon="grid_view"):
    cross = models.pivot_table(index="Pretrained", columns="Model_variation", values="Model_ID",
                               aggfunc="nunique", fill_value=0)
    ui.heatmap(cross, height=260)
    ui.records(models, "models", own="Model_ID")

ui.stop_if_empty(table, "training configurations")
with ui.block("Model and configuration comparison", f"{len(table)} configurations", icon="compare"):
    if st.toggle("Show only columns that differ", key="models_differ") and len(table) > 1:
        keep = ["Config_ID", "Model_ID"]
        table_view = table[keep + [c for c in table.columns if c not in keep and table[c].nunique() > 1]]
    else:
        table_view = table
    ui.table_with_download(table_view, "model_configs", own="Config_ID")

with ui.block("Numeric hyperparameters", f"{len(table)} configurations; text rules and missing values are not plotted",
              icon="tune"):
    paper_name = ui.option("papers")
    model_name = ui.option("models")
    for column, name in zip(st.columns(3), ["LR", "Batch Size", "Epochs"]):
        with column:
            points = table.assign(value=table[name].map(parsing.number)).dropna(subset=["value"])
            st.markdown(f"**{name}** · {len(points)} of {len(table)} numeric")
            if points.empty:
                st.write("Not reported.")
                continue
            points = points.assign(Paper=points["Paper_ID"].map(paper_name), Model=points["Model_ID"].map(model_name))
            if len(points) == 1:
                only = points.iloc[0]
                ui.single_value(name, f"{only['value']:g}", f"{only['Config_ID']} · {only['Model']} · {only['Paper']}")
                continue
            figure = px.strip(points, x="value", y="Paper", hover_data=["Config_ID", "Model"],
                              color_discrete_sequence=[ui.accent()], log_x=name == "LR")
            figure.update_traces(marker_size=10)
            figure.update_xaxes(title=name, exponentformat="power", dtick=1 if name == "LR" else None)
            figure.update_yaxes(title=None)
            ui.show(figure, height=120 + 50 * points["Paper"].nunique())
    ui.records(table[["Config_ID", "Model_ID", "Paper_ID", "LR", "Batch Size", "Epochs", "input_size"]],
               "hyperparameters", own="Config_ID")

with ui.block("Categorical settings", f"{len(table)} configurations", icon="category"):
    settings = ["Optimizer", "Loss Function", "Dropout", "Activation", "Augmentation", "input_size", "Hardware",
                "Early_Stopping", "Scheduler", "Weight_Decay"]
    empty = [c for c in settings if table[c].map(parsing.missing_kind).notna().all()]
    columns = st.columns(3)
    for index, name in enumerate(c for c in settings if c not in empty):
        with columns[index % 3].container(border=True):
            st.markdown(f"**{name}**")
            st.dataframe(survey.count_by(table, name, "Config_ID", "Configurations"), hide_index=True)
    if empty:
        st.caption(f"Not reported in any configuration: {', '.join(empty)}.")
