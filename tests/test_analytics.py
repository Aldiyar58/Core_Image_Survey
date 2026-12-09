import io

import pandas as pd
import pytest

from src.analytics import performance as perf
from src.analytics import survey
from src.data.loader import build_dataset


def test_entity_counts_are_distinct(data):
    assert survey.entity_counts(data.tables) == {
        "Papers": 2, "Datasets": 3, "Models": 5, "Configurations": 5, "Result records": 12}


def test_paper_tasks_split(data):
    counts = survey.paper_task_counts(data.tables["papers"]).set_index("Task")["Papers"]
    assert counts.to_dict() == {"Classification": 2, "Segmentation": 1, "Feature Extraction": 1}


def test_paper_summary_has_no_join_multiplication(data):
    summary = survey.paper_summary(data.tables).set_index("ID")
    assert len(summary) == 2
    assert summary.loc["P001", ["Models", "Datasets", "Results"]].tolist() == [2, 1, 8]
    assert summary.loc["P002", ["Models", "Datasets", "Results"]].tolist() == [3, 2, 4]


def test_joins_keep_row_count_even_with_duplicate_lookup_ids(raw):
    raw["Model Architecutre"].insert(2, raw["Model Architecutre"][1])
    tables = build_dataset(raw).tables
    assert len(perf.metrics_view(tables)) == 12
    assert len(survey.model_config_table(tables)) == 5


def test_completeness_adds_up(data):
    table = survey.completeness(data.tables["metrics"]).set_index("Column")
    assert table.loc["Accuracy", ["Reported", "Not reported", "Blank"]].tolist() == [11, 0, 1]
    assert (table[["Reported", "Not reported", "Blank"]].sum(axis=1) == 12).all()


def test_empty_filters_change_nothing(data):
    filtered = survey.apply_filters(data.tables, {})
    assert all(len(filtered[k]) == len(v) for k, v in data.tables.items())


@pytest.mark.parametrize("selection,papers,models,results", [
    ({"years": ["2021"]}, 1, 3, 4),
    ({"papers": ["P001"]}, 1, 2, 8),
    ({"datasets": ["D003"]}, 1, 3, 4),
    ({"datasets": ["D002"]}, 1, 3, 0),
    ({"tasks": ["Classification"]}, 2, 5, 12),
])
def test_filters(data, selection, papers, models, results):
    t = survey.apply_filters(data.tables, selection)
    assert (len(t["papers"]), len(t["models"]), len(t["metrics"])) == (papers, models, results)


def results(tables, metric="Accuracy"):
    return perf.group_results(perf.metrics_view(tables), metric)


def test_groups(data):
    out = results(data.tables)
    assert len(out) == 12
    p1 = out[out["Paper_ID"] == "P001"]
    assert p1["group"].nunique() == 4 and (p1["group_size"] == 2).all()
    by_id = out.set_index("Metric_ID")
    assert by_id.loc["MT010", "group"] != by_id.loc["MT012", "group"]
    assert pd.isna(by_id.loc["MT009", "value"])
    assert by_id.loc["MT001", "subset_source"] == "notes"


def test_sheet_columns_override_notes(raw):
    rows = raw["Performance Metrics"]
    rows[0] += ["Subset", "Postprocessing"]
    rows[1] += ["basin", "crf"]
    out = results(build_dataset(raw).tables).set_index("Metric_ID")
    assert out.loc["MT001", ["subset", "subset_source", "postprocessing"]].tolist() == ["basin", "column", "crf"]
    assert out.loc["MT002", "subset"] == "first subset"


def test_warnings_for_mixed_subset_and_repeats(raw):
    rows = raw["Performance Metrics"]
    rows[2][-1] = "no subset mentioned"
    rows.append(list(rows[1]))
    rows[-1][0] = "MT013"
    out = results(build_dataset(raw).tables).set_index("Metric_ID")
    assert out.loc["MT002", "mixed_subset"]
    assert out.loc["MT001", "repeated_conditions"] and out.loc["MT013", "repeated_conditions"]


def test_paired_difference(data):
    pairs = perf.paired_mode_diff(results(data.tables))
    assert len(pairs) == 4
    row = pairs[(pairs["Model_ID"] == "M001") & (pairs["subset"] == "first subset")].iloc[0]
    assert row["Difference (pp)"] == pytest.approx(-0.1)


def test_metrics_availability(data):
    assert perf.available_metrics(data.tables["metrics"]) == ["Accuracy"]


def test_coverage_and_task_gaps(data):
    matrix = survey.coverage_matrix(data.tables).set_index("Paper_ID")
    assert matrix.loc["P002", "Features"] == 0 and matrix.loc["P001", "Features"] == 1
    gaps = survey.tasks_without_models(data.tables)
    assert set(gaps["Declared task"]) == {"Segmentation", "Feature Extraction"}


def test_csv_round_trip(data):
    payload = survey.to_csv_bytes(data.tables["metrics"])
    back = pd.read_csv(io.BytesIO(payload), encoding="utf-8-sig", dtype=str, keep_default_na=False)
    assert back.equals(data.tables["metrics"].reset_index(drop=True))


def test_search_rows_matches_any_cell_case_insensitive(data):
    from src.analytics import labels
    maps = labels.label_maps(data.tables)
    models = data.tables["models"]
    assert list(survey.search_rows(models, "resnet", maps)["Model_ID"]) == ["M003"]
    assert survey.search_rows(models, "  ", maps).equals(models)
    assert survey.search_rows(models, "no such text", maps).empty


def test_search_rows_finds_ids_by_their_name(data):
    from src.analytics import labels
    maps = labels.label_maps(data.tables)
    configs = data.tables["configs"]  # holds only Model_ID, not the model name
    assert "M002" in set(survey.search_rows(configs, "vgg16", maps)["Model_ID"])
    features = data.tables["features"]
    assert len(survey.search_rows(features, "Serdoun", maps)) == 1  # paper name behind Paper_ID


def test_record_fields_spells_out_ids_and_moves_blanks_last(data):
    from src.analytics import labels
    maps = labels.label_maps(data.tables)
    record = data.tables["features"].iloc[0].to_dict()
    filled, empty = survey.record_fields(record, maps)
    assert ("Paper_ID", "P001 · Serdoun et al. (2026)") in filled
    assert ("Method", "Color Histogram + Gabor") in filled
    assert empty == ["Notes"]
