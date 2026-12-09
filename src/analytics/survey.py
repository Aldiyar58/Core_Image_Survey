"""Pure counting, filtering and joining functions. Each count names its entity."""
import pandas as pd

from src.analytics import labels
from src.data import parsing

Tables = dict[str, pd.DataFrame]


def entity_counts(t: Tables) -> dict[str, int]:
    return {"Papers": t["papers"]["ID"].nunique(), "Datasets": t["datasets"]["Datasets_ID"].nunique(),
            "Models": t["models"]["Model_ID"].nunique(), "Configurations": t["configs"]["Config_ID"].nunique(),
            "Result records": t["metrics"]["Metric_ID"].nunique()}


def count_by(table: pd.DataFrame, column: str, id_column: str, label: str) -> pd.DataFrame:
    """Distinct entities per value; missing values form their own category."""
    values = table[column].map(lambda v: "Not reported" if parsing.missing_kind(v) else v)
    out = table.assign(**{column: values}).groupby(column)[id_column].nunique().rename(label).reset_index()
    return out.sort_values([label, column], ascending=[False, True], ignore_index=True)


def paper_task_counts(papers: pd.DataFrame) -> pd.DataFrame:
    tasks = papers.assign(Task=papers["Task"].map(lambda v: parsing.split_list(v, ","))).explode("Task")
    return count_by(tasks.dropna(subset=["Task"]), "Task", "ID", "Papers")


def paper_summary(t: Tables) -> pd.DataFrame:
    """One row per paper; related entities are counted separately to avoid join multiplication."""
    out = t["papers"].drop_duplicates("ID").copy()
    models = t["models"].drop_duplicates("Model_ID")
    results = t["metrics"]["Model_ID"].map(models.set_index("Model_ID")["Paper_ID"]).value_counts()
    for name, counts in [("Models", models["Paper_ID"].value_counts()),
                         ("Datasets", t["datasets"]["Paper_ID"].value_counts()), ("Results", results)]:
        out[name] = out["ID"].map(counts).fillna(0).astype(int)
    return out


def model_config_table(t: Tables) -> pd.DataFrame:
    """One row per configuration with its model (many-to-one)."""
    models = t["models"].drop_duplicates("Model_ID").rename(columns={"Notes": "Model notes"})
    return t["configs"].drop_duplicates("Config_ID").merge(models, on="Model_ID", how="left", validate="many_to_one")


def completeness(table: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for column in table.columns:
        kinds = table[column].map(parsing.missing_kind)
        rows.append({"Column": column, "Reported": int(kinds.isna().sum()),
                     "Not reported": int((kinds == "not_reported").sum()), "Blank": int((kinds == "blank").sum())})
    return pd.DataFrame(rows)


def apply_filters(t: Tables, selection: dict) -> Tables:
    """Global filters: years, papers, tasks (from models), datasets. Empty means everything."""
    years, papers, tasks, datasets = (selection.get(k) for k in ["years", "papers", "tasks", "datasets"])
    if not any([years, papers, tasks, datasets]):
        return t
    keep = set(t["papers"]["ID"])
    if years:
        keep &= set(t["papers"].loc[t["papers"]["Year"].isin(years), "ID"])
    if papers:
        keep &= set(papers)
    if tasks:
        keep &= set(t["models"].loc[t["models"]["Task"].isin(tasks), "Paper_ID"])
    if datasets:
        keep &= set(t["datasets"].loc[t["datasets"]["Datasets_ID"].isin(datasets), "Paper_ID"])
    out = {"papers": t["papers"][t["papers"]["ID"].isin(keep)]}
    for key in ["datasets", "features", "labels", "models"]:
        out[key] = t[key][t[key]["Paper_ID"].isin(keep)]
    if tasks:
        out["models"] = out["models"][out["models"]["Task"].isin(tasks)]
    if datasets:
        out["datasets"] = out["datasets"][out["datasets"]["Datasets_ID"].isin(datasets)]
    model_ids = set(out["models"]["Model_ID"])
    out["configs"] = t["configs"][t["configs"]["Model_ID"].isin(model_ids)]
    metrics = t["metrics"][t["metrics"]["Model_ID"].isin(model_ids)]
    out["metrics"] = metrics[metrics["Dataset_ID"].isin(datasets)] if datasets else metrics
    return out


def coverage_matrix(t: Tables) -> pd.DataFrame:
    summary = paper_summary(t)
    out = pd.DataFrame({"Paper_ID": summary["ID"]})
    for name, key in [("Datasets", "datasets"), ("Models", "models"), ("Features", "features"), ("Labels", "labels")]:
        out[name] = out["Paper_ID"].map(t[key]["Paper_ID"].value_counts()).fillna(0).astype(int)
    out["Results"] = summary["Results"].to_numpy()
    return out


def tasks_without_models(t: Tables) -> pd.DataFrame:
    rows = []
    for paper, declared in zip(t["papers"]["ID"], t["papers"]["Task"]):
        modelled = set(t["models"].loc[t["models"]["Paper_ID"] == paper, "Task"])
        rows += [{"Paper_ID": paper, "Declared task": task}
                 for task in parsing.split_list(declared, ",") if task not in modelled]
    return pd.DataFrame(rows, columns=["Paper_ID", "Declared task"])


def to_csv_bytes(table: pd.DataFrame) -> bytes:
    return table.to_csv(index=False).encode("utf-8-sig")


def search_rows(table: pd.DataFrame, query: str, maps: labels.Maps) -> pd.DataFrame:
    """Rows where any cell, or the name behind an ID cell, contains the query (case-insensitive)."""
    needle = query.strip().lower()
    if not needle or table.empty:
        return table
    hit = pd.Series(False, index=table.index)
    for column in table.columns:
        text = table[column].astype(str)
        if column in labels.ENTITY:
            names = maps.get(labels.ENTITY[column], {})
            text = text + " " + table[column].map(lambda v: names.get(v, ""))
        hit |= text.str.lower().str.contains(needle, regex=False)
    return table[hit]


def record_fields(record: dict, maps: labels.Maps) -> tuple[list[tuple[str, str]], list[str]]:
    """(filled fields as (column, text), names of blank columns) for a record card; IDs read 'ID · name'."""
    filled, empty = [], []
    for column, value in record.items():
        text = "" if value is None or (isinstance(value, float) and pd.isna(value)) else str(value).strip()
        if not text:
            empty.append(column)
        elif column in labels.ENTITY:
            filled.append((column, labels.option_label(text, maps, labels.ENTITY[column])))
        else:
            filled.append((column, text))
    return filled, empty
