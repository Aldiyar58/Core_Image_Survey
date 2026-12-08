import pandas as pd
import plotly.express as px
import streamlit as st

from src.components import ui
from src.data import parsing

t = ui.tables()
ui.page("Data & Labels", "Which datasets are used, how are they split and labelled?", "Analysis", "dataset")
ui.stop_if_empty(t["datasets"], "datasets")

datasets = t["datasets"]
with ui.block("Datasets", icon="dataset"):
    sources = st.multiselect("Annotation source", sorted(set(datasets["Annotation source"])), placeholder="All",
                             key="data_sources")
    if sources:
        datasets = datasets[datasets["Annotation source"].isin(sources)]
    st.caption(f"n = {datasets['Datasets_ID'].nunique()} datasets")
    if datasets.empty:
        st.info("No datasets for this annotation source.", icon=":material/filter_alt_off:")
    else:
        ui.table_with_download(datasets, "datasets", own="Datasets_ID",
                               column_config={"URL": st.column_config.LinkColumn("URL")})
ui.stop_if_empty(datasets, "datasets for this annotation source")
dataset_name = ui.option("datasets")

for column, name in zip(st.columns(2), ["Image count", "Number of classes"]):
    values = datasets.assign(**{name: datasets[name].map(parsing.number)}).dropna(subset=[name])
    with column, ui.block(name, f"{len(values)} of {len(datasets)} datasets report it", icon="numbers"):
        if values.empty:
            st.write("Not reported.")
        else:
            ui.count_chart(values.assign(Dataset=values["Datasets_ID"].map(dataset_name))[["Dataset", name]],
                           "Dataset", name)
        if name == "Image count":
            st.caption("May mean trays or slices depending on the study; see Note and Sliced amount.")

rows, unreadable = [], []
for dataset, text in zip(datasets["Datasets_ID"], datasets["Train/Val/Test/split"]):
    ratio = parsing.split_ratio(text)
    if ratio is None:
        unreadable.append(f"{dataset}: '{text}'")
    else:
        rows += [{"Dataset": dataset_name(dataset), "Part": part, "Share (%)": share}
                 for part, share in zip(["Train", "Validation", "Test"], ratio)]
with ui.block("Train / validation / test split", f"{len(rows) // 3} datasets with a readable split", icon="splitscreen"):
    if rows:
        split = pd.DataFrame(rows)
        figure = px.bar(split, x="Share (%)", y="Dataset", color="Part", orientation="h", text="Share (%)",
                        color_discrete_map=dict(zip(["Train", "Validation", "Test"], ui.colors())))
        figure.update_traces(marker_line_width=1, textposition="inside")
        figure.update_yaxes(autorange="reversed", title=None)
        ui.show(figure, height=120 + 45 * len(rows) // 3)
        ui.records(split, "splits")
    if unreadable:
        st.caption("Not shown: " + "; ".join(unreadable))

left, right = st.columns(2)
for column, (title, key, own, icon) in zip([left, right], [("Feature extraction", "features", "Feature_ID", "biotech"),
                                                           ("Label generation", "labels", "Label_ID", "label")]):
    with column, ui.block(title, f"{len(t[key])} records", icon=icon):
        if t[key].empty:
            st.write("Nothing recorded for the current filters.")
        else:
            ui.table_with_download(t[key], key, own=own)
