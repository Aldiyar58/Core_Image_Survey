"""Turn raw tab rows into DataFrames of strings, checking the schema."""
from dataclasses import dataclass, field

import pandas as pd

from src.config import SHEETS


class SchemaError(ValueError):
    """A required tab or column is missing."""


@dataclass
class Dataset:
    tables: dict[str, pd.DataFrame]
    template_rows: dict[str, int] = field(default_factory=dict)
    rows_without_id: dict[str, list[int]] = field(default_factory=dict)  # sheet row numbers


def build_dataset(raw: dict[str, list[list[str]]]) -> Dataset:
    problems = []
    for title, _, required in SHEETS.values():
        if title not in raw or not raw[title]:
            problems.append(f"missing tab '{title}'")
            continue
        header = [h.strip() for h in raw[title][0]]
        absent = [c for c in required if c not in header]
        if absent:
            problems.append(f"tab '{title}' lacks columns: {', '.join(absent)}")
    if problems:
        raise SchemaError("; ".join(problems))

    data = Dataset(tables={})
    for key, (title, id_column, _) in SHEETS.items():
        header = [h.strip() for h in raw[title][0]]
        records, no_id, templates = [], [], 0
        for number, row in enumerate(raw[title][1:], start=2):
            cells = [str(c).strip() for c in row] + [""] * (len(header) - len(row))
            record = {name: cell for name, cell in zip(header, cells) if name}
            # Unused rows hold nothing but unticked checkboxes.
            if all(v in ("", "FALSE") for v in record.values()):
                templates += 1
            elif not record[id_column]:
                no_id.append(number)
            else:
                records.append(record)
        data.tables[key] = pd.DataFrame(records, columns=[h for h in header if h])
        data.template_rows[key] = templates
        data.rows_without_id[key] = no_id
    return data
