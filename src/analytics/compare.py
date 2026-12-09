"""Model comparison across and within papers (memory-bank/creative/creative-compare.md).

Every plotted point is one result record: nothing is averaged. Differences in conditions are reported, not hidden.
"""
import pandas as pd

from src.analytics import performance
from src.analytics.labels import Maps
from src.data import parsing

# Filterable condition column -> label shown in the UI.
CONDITIONS = {"Annotation source": "Annotation", "Traning_mode": "Training mode", "Dataset_ID": "Dataset",
              "subset": "Subset", "postprocessing": "Postprocessing", "Pretrained": "Pretrained",
              "Model_variation": "Variation", "Backbone": "Backbone"}
REPEAT_KEY = ["Model_ID", "Config_ID", "Dataset_ID", "subset", "Traning_mode", "postprocessing"]


def _lookup(table: pd.DataFrame, key: str, column: str) -> pd.Series:
    return table.drop_duplicates(key).set_index(key)[column]


def _reported(series: pd.Series) -> pd.Series:
    return series.fillna("").map(lambda v: "Not reported" if parsing.missing_kind(v) else v)


def comparison_view(t: dict[str, pd.DataFrame], maps: Maps) -> pd.DataFrame:
    """One row per result record with its paper, model, dataset and every recorded condition."""
    view = performance.derive_conditions(performance.metrics_view(t))
    # map() through de-duplicated lookups never adds rows.
    view["Annotation source"] = view["Dataset_ID"].map(_lookup(t["datasets"], "Datasets_ID", "Annotation source"))
    for column in ["Pretrained", "Model_variation"]:
        view[column] = view["Model_ID"].map(_lookup(t["models"], "Model_ID", column))
    for column in ["Annotation source", "Traning_mode", "Pretrained", "Model_variation", "Backbone"]:
        view[column] = _reported(view[column])
    view["Paper label"] = view["Paper_ID"].map(lambda v: maps["papers"].get(v, v))
    view["Model label"] = view["Model_ID"].map(lambda v: maps["models"].get(v, v))
    view["Dataset label"] = view["Dataset_ID"].map(lambda v: maps["datasets"].get(v, v))
    return view


def select(view: pd.DataFrame, papers=None, models=None, conditions: dict | None = None) -> pd.DataFrame:
    """Keep chosen papers, models and condition values; an empty choice keeps everything."""
    keep = pd.Series(True, index=view.index)
    if papers:
        keep &= view["Paper_ID"].isin(papers)
    if models:
        keep &= view["Model_ID"].isin(models)
    for column, values in (conditions or {}).items():
        if values:
            keep &= view[column].isin(values)
    return view[keep]


def with_metric(view: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Adds 'value': the metric as a 0-1 number; text, blanks and out-of-range values become NaN."""
    values = view[metric].map(parsing.number)
    return view.assign(value=values.where(values.between(0, 1)))


def _distinct(series: pd.Series) -> list[str]:
    return sorted(set(series.dropna()))


def comparability(selected: pd.DataFrame, metric: str) -> list[tuple[str, str]]:
    """(level, text) for each way the selected records differ. Empty when they share every condition."""
    notes = []
    papers = _distinct(selected["Paper_ID"])
    if len(papers) > 1:
        notes.append(("warning", f"{len(papers)} papers: protocols, splits and reporting differ between studies."))
    datasets = _distinct(selected["Dataset_ID"])
    if len(datasets) > 1:
        notes.append(("warning", f"{len(datasets)} datasets: values were measured on different data."))
    annotation = _distinct(selected["Annotation source"])
    if len(annotation) > 1:
        mixed = " and ".join([annotation[0]] + [a.lower() for a in annotation[1:]])
        notes.append(("warning", f"{mixed} datasets are mixed."))
    modes = _distinct(selected["Traning_mode"])
    if len(modes) > 1:
        notes.append(("info", f"{len(modes)} training modes: {', '.join(modes)}."))
    for column, name in [("subset", "Subsets"), ("postprocessing", "Post-processing")]:
        values = _distinct(selected[column])
        if len(values) > 1:
            notes.append(("info", f"{name} differ: {', '.join(values)}."))
    plotted = selected.dropna(subset=["value"])
    repeats = plotted.groupby(REPEAT_KEY, dropna=False).agg(n=("value", "size"), label=("Model label", "first"))
    for row in repeats[repeats["n"] > 1].itertuples():
        notes.append(("info", f"{row.label}: {row.n} records under identical recorded conditions; see Notes."))
    missing = int(selected["value"].isna().sum())
    if missing:
        noun = "record does" if missing == 1 else "records do"
        notes.append(("info", f"{missing} {noun} not report {metric} and {'is' if missing == 1 else 'are'} "
                              "not plotted."))
    return notes


def pivot_values(selected: pd.DataFrame, by: str) -> pd.DataFrame:
    """Model × condition table; a cell lists every value (never an average)."""
    plotted = selected.dropna(subset=["value"]).sort_values("Metric_ID")
    if plotted.empty:
        return pd.DataFrame(columns=["Paper", "Model"])
    cells = (plotted.groupby(["Paper label", "Model label", by])["value"]
             .agg(lambda v: " / ".join(f"{x:.3f}" for x in v)).unstack(by, fill_value=""))
    cells.columns.name = None
    return cells.reset_index().rename(columns={"Paper label": "Paper", "Model label": "Model"})


def facet_rows(data: pd.DataFrame, split: str | None, order: list[str]) -> dict:
    """Panel value -> its own chart rows, in `order` (so a panel never lists another panel's models)."""
    if not split:
        present = set(data["Row"])
        return {None: [row for row in order if row in present]}
    return {value: [row for row in order if row in set(part["Row"])]
            for value, part in sorted(data.groupby(split), key=lambda item: str(item[0]))}
