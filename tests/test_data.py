import math

import pytest

from src.data import google_sheets, parsing
from src.data.loader import SchemaError, build_dataset
from src.data.validation import find_issues


def test_empty_environment_values_fall_back_to_defaults(monkeypatch):
    import importlib

    from src import config

    # .env.example ships 'SPREADSHEET_ID=' with no value.
    monkeypatch.setenv("SPREADSHEET_ID", "")
    monkeypatch.setenv("CACHE_TTL_SECONDS", "")
    monkeypatch.setenv("GOOGLE_SERVICE_ACCOUNT_FILE", "")
    try:
        reloaded = importlib.reload(config)
        assert reloaded.SPREADSHEET_ID and reloaded.CACHE_TTL_SECONDS == 600
        assert reloaded.KEY_FILE.name == "service_account.json"
    finally:
        monkeypatch.undo()
        importlib.reload(config)


def test_template_rows_are_not_records(data):
    assert {k: len(v) for k, v in data.tables.items()} == {
        "papers": 2, "datasets": 3, "features": 1, "labels": 1, "models": 5, "configs": 5, "metrics": 12}
    assert data.template_rows["models"] == 2


def test_original_values_are_preserved(data):
    assert data.tables["metrics"]["Accuracy"].iloc[0] == "0,932"
    assert data.tables["models"]["Pretrained"].iloc[0] == "FALSE"


def test_missing_column_is_reported_by_name(raw):
    raw["Model Configs"][0][3] = "Learning rate"
    with pytest.raises(SchemaError, match="Model Configs.*LR"):
        build_dataset(raw)


def test_missing_tab_is_reported(raw):
    del raw["Performance Metrics"]
    with pytest.raises(SchemaError, match="Performance Metrics"):
        build_dataset(raw)


def test_extra_columns_and_short_rows_are_accepted(raw):
    raw["Performance Metrics"][0].append("Subset")
    data = build_dataset(raw)
    assert (data.tables["metrics"]["Subset"] == "").all()


def test_row_without_id_is_kept_as_issue(raw):
    raw["Literature Database"].append(["", "2024", "Someone", "J", "", "", ""])
    data = build_dataset(raw)
    assert len(data.tables["papers"]) == 2
    assert any(i["Check"] == "Row without ID" for i in find_issues(data))


@pytest.mark.parametrize("text,kind", [("", "blank"), (" Not reported ", "not_reported"), ("N\\A", "not_reported"),
                                       ("Note reported", "not_reported"), ("0", None), ("FALSE", None)])
def test_missing_kind(text, kind):
    assert parsing.missing_kind(text) == kind


def test_numbers():
    assert parsing.number("0,00001") == pytest.approx(1e-5)
    assert parsing.number("0.5") == 0.5
    assert parsing.number("0") == 0
    for text in ["", "Not reported", "32 +2 every 20 epochs", "96,983; 20,312"]:
        assert math.isnan(parsing.number(text))


def test_split_and_lists():
    assert parsing.split_ratio("70/20/10") == (70, 20, 10)
    assert parsing.split_ratio("0/0/100") == (0, 0, 100)
    assert parsing.split_ratio("70/20") is None
    assert parsing.split_list("Classification, Segmentation", ",") == ["Classification", "Segmentation"]


def test_issues_detect_orphans_duplicates_and_range(raw):
    raw["Performance Metrics"][1][1] = "M999"
    raw["Performance Metrics"][2][6] = "88,4"
    raw["Literature Database"].append(raw["Literature Database"][1])
    checks = {i["Check"] for i in find_issues(build_dataset(raw))}
    assert {"Unknown reference", "Duplicate ID", "Metric outside 0-1"} <= checks


def test_fixture_has_no_reference_issues(data):
    assert not {i["Check"] for i in find_issues(data)} & {"Unknown reference", "Duplicate ID"}


def test_fetch_uses_readonly_scope_and_reads_all_tabs(monkeypatch, tmp_path):
    key = tmp_path / "key.json"
    key.write_text("{}")
    seen = {}

    class Tab:
        title = "T"

        def get_all_values(self):
            return [["ID"], ["P001"]]

    class Client:
        def open_by_key(self, _):
            return type("Book", (), {"worksheets": lambda self: [Tab()]})()

    def fake(filename, scopes):
        seen["scopes"] = scopes
        return Client()

    monkeypatch.setattr(google_sheets.gspread, "service_account", fake)
    assert google_sheets.fetch_raw("id", key) == {"T": [["ID"], ["P001"]]}
    assert seen["scopes"] == ["https://www.googleapis.com/auth/spreadsheets.readonly"]


def test_fetch_errors_are_safe(tmp_path):
    with pytest.raises(google_sheets.DataLoadError, match="not found"):
        google_sheets.fetch_raw("id", tmp_path / "absent.json")
    bad = tmp_path / "bad.json"
    bad.write_text("/{secret-content")
    with pytest.raises(google_sheets.DataLoadError) as error:
        google_sheets.fetch_raw("id", bad)
    assert "secret-content" not in str(error.value)
