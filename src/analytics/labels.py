"""Readable names for IDs (memory-bank/creative/creative-labels.md). Source tables are never changed."""
import re
from collections import Counter

import pandas as pd

from src.data import parsing

Maps = dict[str, dict[str, str]]

# Column -> entity whose label it can show.
ENTITY = {"Paper_ID": "papers", "ID": "papers", "Datasets_ID": "datasets", "Dataset_ID": "datasets",
          "Model_ID": "models", "Config_ID": "configs", "Feature_ID": "features", "Label_ID": "labels"}
HEADER = {"papers": "Paper", "datasets": "Dataset", "models": "Model", "configs": "Configuration",
          "features": "Feature method", "labels": "Label method"}
_ET_AL = re.compile(r"\s*\b(et|at)\s+(al|el)\.?\s*$", re.IGNORECASE)


def _value(text) -> str:
    """Cell text, or '' when it is blank or 'Not reported'."""
    text = "" if text is None or (isinstance(text, float) and pd.isna(text)) else str(text).strip()
    return "" if parsing.missing_kind(text) else text


def _squash(text: str) -> str:
    return re.sub(r"[^0-9a-z]", "", text.lower())


def model_label(model, backbone) -> str:
    """'Model · Backbone', without repeating a backbone already in the model name."""
    model, backbone = _value(model), _value(backbone)
    if not backbone or (model and _squash(backbone) in _squash(model)):
        return model
    return f"{model} · {backbone}" if model else backbone


def paper_label(record: dict) -> str:
    """The title when the sheet has one, otherwise 'First author et al. (Year)'."""
    title = _value(record.get("Title"))
    if title:
        return title
    authors = _value(record.get("Authors"))
    if not authors:
        return ""
    first = _ET_AL.sub("", re.split(r"[;,]| and ", authors)[0]).strip()
    year = _value(record.get("Year"))
    return f"{first} et al. ({year})" if year else f"{first} et al."


def _unique(labels: dict[str, str]) -> dict[str, str]:
    """Drop empty labels; labels shared by several IDs get the ID appended."""
    labels = {key: text for key, text in labels.items() if key and text}
    counts = Counter(labels.values())
    return {key: (f"{text} ({key})" if counts[text] > 1 else text) for key, text in labels.items()}


def label_maps(t: dict[str, pd.DataFrame]) -> Maps:
    """ID -> label per entity. Build from unfiltered tables so filters never change a label."""
    papers = t["papers"].drop_duplicates("ID")
    models = t["models"].drop_duplicates("Model_ID")
    model_names = {r["Model_ID"]: model_label(r["Model"], r["Backbone"]) for r in models.to_dict("records")}

    def config_label(r):
        parts = [_value(r["Optimizer"]), f"lr {_value(r['LR'])}" if _value(r["LR"]) else ""]
        details = ", ".join(p for p in parts if p)
        base = model_names.get(r["Model_ID"], "")
        return " · ".join(p for p in [base, details] if p)

    maps = {
        "papers": {r["ID"]: paper_label(r) for r in papers.to_dict("records")},
        "datasets": {r["Datasets_ID"]: _value(r["Dataset name"]) for r in t["datasets"].to_dict("records")},
        "models": model_names,
        "configs": {r["Config_ID"]: config_label(r) for r in t["configs"].to_dict("records")},
        "features": {r["Feature_ID"]: _value(r["Method"]) for r in t["features"].to_dict("records")},
        "labels": {r["Label_ID"]: _value(r["Method"]) for r in t["labels"].to_dict("records")},
    }
    return {entity: _unique(names) for entity, names in maps.items()}


def id_columns(table: pd.DataFrame, own: str | None = None) -> list[str]:
    """Columns that can show names; the table's own key stays an ID (its names are already beside it)."""
    return [c for c in table.columns if c in ENTITY and c != own]


def relabel(table: pd.DataFrame, modes: dict[str, str], maps: Maps) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(table to show, table to export). Export keeps each replaced ID right before its name."""
    shown, export = table.copy(), table.copy()
    for column, mode in modes.items():
        if mode == "id" or column not in table.columns:
            continue
        names = maps.get(ENTITY[column], {})
        if mode == "both":
            values = table[column].map(lambda v: f"{v} · {names[v]}" if v in names else v)
            shown[column] = values
            export[column] = values
            continue
        header = HEADER[ENTITY[column]]
        if header in table.columns:
            header = f"{header} (name)"
        values = table[column].map(lambda v: names.get(v, v))
        shown[column] = values
        shown = shown.rename(columns={column: header})
        export.insert(export.columns.get_loc(column) + 1, header, values)
    return shown, export


def option_label(value: str, maps: Maps, entity: str) -> str:
    """Text for a select option: 'ID · name', or the ID alone when there is no name."""
    name = maps.get(entity, {}).get(value)
    return f"{value} · {name}" if name else str(value)
