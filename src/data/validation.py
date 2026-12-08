"""Automatic data quality checks. Findings are reported, nothing is corrected."""
from src.config import METRICS, REFERENCES, SHEETS
from src.data import parsing
from src.data.loader import Dataset

NUMERIC = {"papers": ["Year"], "datasets": ["Image count", "Subsets", "Number of classes"],
           "configs": ["LR", "Batch Size", "Epochs"], "metrics": METRICS}


def find_issues(data: Dataset) -> list[dict]:
    issues = []

    def add(key, record, check, detail):
        issues.append({"Sheet": SHEETS[key][0], "Record": record, "Check": check, "Detail": detail})

    tables = data.tables
    for key, (_, id_column, _) in SHEETS.items():
        table = tables[key]
        for row in data.rows_without_id.get(key, []):
            add(key, f"row {row}", "Row without ID", f"has values but no {id_column}; excluded from analytics")
        for value in table[id_column][table[id_column].duplicated()].unique():
            add(key, value, "Duplicate ID", f"{id_column} repeats; joins use the first row")
        for column in NUMERIC.get(key, []):
            for record, text in zip(table[id_column], table[column]):
                if not parsing.missing_kind(text) and parsing.number(text) != parsing.number(text):
                    add(key, record, "Not a single number", f"{column} = '{text}' (kept as text)")

    for (key, column), (target, target_column) in REFERENCES.items():
        known = set(tables[target][target_column])
        for record, value in zip(tables[key][SHEETS[key][1]], tables[key][column]):
            if value not in known:
                add(key, record, "Unknown reference", f"{column} = '{value}' is not in {SHEETS[target][0]}")

    for metric in METRICS:
        for record, text in zip(tables["metrics"]["Metric_ID"], tables["metrics"][metric]):
            value = parsing.number(text)
            if value == value and not 0 <= value <= 1:
                add("metrics", record, "Metric outside 0-1", f"{metric} = '{text}' (not plotted)")

    config_model = dict(zip(tables["configs"]["Config_ID"], tables["configs"]["Model_ID"]))
    for record, model, config in zip(*(tables["metrics"][c] for c in ["Metric_ID", "Model_ID", "Config_ID"])):
        if config in config_model and config_model[config] != model:
            add("metrics", record, "Config/model mismatch", f"{config} belongs to {config_model[config]}, not {model}")

    for record, text in zip(tables["datasets"]["Datasets_ID"], tables["datasets"]["Train/Val/Test/split"]):
        if not parsing.missing_kind(text) and parsing.split_ratio(text) is None:
            add("datasets", record, "Unreadable split", f"'{text}' is not a/b/c adding to 100")
    return issues
