"""Comparison groups. Results are never averaged (memory-bank/creative/creative-comparison-groups.md)."""
import re

import pandas as pd

from src.config import METRICS
from src.data import parsing

_SUBSET = re.compile(r"\b(first|second|third)\s+subset\b", re.IGNORECASE)
_SMOOTHING = "after applying the smoothing"
GROUP_KEY = ["Paper_ID", "Dataset_ID", "subset", "Traning_mode", "postprocessing"]


def available_metrics(metrics: pd.DataFrame) -> list[str]:
    return [m for m in METRICS if metrics[m].map(parsing.number).notna().any()]


def metrics_view(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Result records with their paper, backbone and dataset name; row count is unchanged."""
    models = t["models"].drop_duplicates("Model_ID")[["Model_ID", "Paper_ID", "Backbone"]]
    datasets = t["datasets"].drop_duplicates("Datasets_ID")[["Datasets_ID", "Dataset name"]]
    out = t["metrics"].merge(models, on="Model_ID", how="left", validate="many_to_one")
    out = out.merge(datasets.rename(columns={"Datasets_ID": "Dataset_ID"}), on="Dataset_ID", how="left",
                    validate="many_to_one")
    return out.fillna({"Paper_ID": "unknown", "Backbone": "unknown", "Dataset name": "unknown"})


def _condition(record: dict, column: str, from_notes, default: str) -> tuple[str, str]:
    explicit = record.get(column, "")
    if not parsing.missing_kind(explicit):
        return explicit, "column"
    found = from_notes(record["Notes"])
    return (found, "notes") if found else (default, "default")


def derive_conditions(view: pd.DataFrame) -> pd.DataFrame:
    def subset_note(notes):
        match = _SUBSET.search(notes)
        return f"{match.group(1).lower()} subset" if match else None

    def smoothing_note(notes):
        return "smoothing" if _SMOOTHING in notes.lower() else None

    records = view.to_dict("records")
    subsets = [_condition(r, "Subset", subset_note, "not specified") for r in records]
    posts = [_condition(r, "Postprocessing", smoothing_note, "none recorded") for r in records]
    return view.assign(subset=[s[0] for s in subsets], subset_source=[s[1] for s in subsets],
                       postprocessing=[p[0] for p in posts], postprocessing_source=[p[1] for p in posts])


def group_results(view: pd.DataFrame, metric: str) -> pd.DataFrame:
    out = derive_conditions(view)
    values = out[metric].map(parsing.number)
    out["value"] = values.where(values.between(0, 1))
    out["group"] = [" · ".join(str(v) for v in row) for row in out[GROUP_KEY].itertuples(index=False)]
    out["group_size"] = out.groupby("group")["value"].transform("count").astype(int)
    out["repeated_conditions"] = out.duplicated(["group", "Model_ID", "Config_ID"], keep=False)
    pair = out.groupby(["Paper_ID", "Dataset_ID"])["subset_source"]
    some_default = pair.transform(lambda s: (s == "default").any())
    some_known = pair.transform(lambda s: (s != "default").any())
    out["mixed_subset"] = some_default.astype(bool) & some_known.astype(bool)
    return out


def paired_mode_diff(grouped: pd.DataFrame, base: str = "Fully supervised",
                     other: str = "Semi-supervised") -> pd.DataFrame:
    """other - base in percentage points, only where each side has exactly one value."""
    key = ["Paper_ID", "Model_ID", "Config_ID", "Dataset_ID", "subset", "postprocessing"]
    rows = []
    for values, cell in grouped.groupby(key, sort=True):
        a = cell.loc[cell["Traning_mode"] == base, "value"]
        b = cell.loc[cell["Traning_mode"] == other, "value"]
        if len(a) == 1 and len(b) == 1 and a.notna().all() and b.notna().all():
            rows.append({**dict(zip(key, values)), "Backbone": cell["Backbone"].iloc[0], base: a.iloc[0],
                         other: b.iloc[0], "Difference (pp)": round((b.iloc[0] - a.iloc[0]) * 100, 2)})
    return pd.DataFrame(rows, columns=key + ["Backbone", base, other, "Difference (pp)"])
