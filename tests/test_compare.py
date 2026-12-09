import pandas as pd
import pytest

from src.analytics import compare, labels


@pytest.fixture
def view(data):
    return compare.comparison_view(data.tables, labels.label_maps(data.tables))


def test_view_keeps_one_row_per_result_and_adds_conditions(view):
    assert len(view) == 12 and view["Metric_ID"].is_unique
    row = view.set_index("Metric_ID")
    assert row.loc["MT001", "Annotation source"] == "Not labeled"
    assert row.loc["MT010", "Annotation source"] == "Labeled"
    assert row.loc["MT002", "Model label"] == "CNN VGG16"
    assert row.loc["MT002", "Paper label"] == "Serdoun et al. (2026)"
    assert row.loc["MT010", "Dataset label"] == "D003"           # no name in the sheet
    assert row.loc["MT002", "Pretrained"] == "TRUE"
    assert row.loc["MT001", "subset"] == "first subset"
    assert row.loc["MT012", "postprocessing"] == "smoothing"


def test_view_does_not_multiply_rows_with_duplicate_lookup_ids(raw):
    from src.data.loader import build_dataset

    raw["Dataset & Annotation"].append(raw["Dataset & Annotation"][1])   # D001 twice
    t = build_dataset(raw).tables
    assert len(compare.comparison_view(t, labels.label_maps(t))) == 12


def test_empty_selection_keeps_everything(view):
    assert len(compare.select(view)) == 12
    assert len(compare.select(view, [], [], {"Traning_mode": []})) == 12


@pytest.mark.parametrize("kwargs, ids", [
    ({"papers": ["P001"]}, 8),
    ({"models": ["M002", "M004"]}, 6),
    ({"papers": ["P001"], "models": ["M004"]}, 0),
    ({"conditions": {"Annotation source": ["Labeled"]}}, 4),
    ({"conditions": {"Traning_mode": ["Semi-supervised"]}}, 4),
    ({"conditions": {"Traning_mode": ["Fully supervised"], "Dataset_ID": ["D001"]}}, 4),
    ({"conditions": {"Pretrained": ["FALSE"]}}, 4),
    ({"conditions": {"postprocessing": ["smoothing"]}}, 1),
])
def test_select(view, kwargs, ids):
    assert len(compare.select(view, **kwargs)) == ids


def test_values_only_in_range(view):
    values = compare.with_metric(view, "Accuracy")
    assert values.set_index("Metric_ID").loc["MT001", "value"] == pytest.approx(0.932)
    assert pd.isna(values.set_index("Metric_ID").loc["MT009", "value"])


def texts(notes):
    return " ".join(text for _, text in notes)


def test_cross_paper_selection_is_flagged(view):
    notes = compare.comparability(compare.with_metric(view, "Accuracy"), "Accuracy")
    levels = dict((text.split(":")[0], level) for level, text in notes)
    assert any("2 papers" in t for _, t in notes)
    assert any("2 datasets" in t for _, t in notes)
    assert any("Labeled and not labeled" in t for _, t in notes)
    assert any("2 training modes" in t for _, t in notes)
    assert any("1 record" in t and "Accuracy" in t for _, t in notes)
    assert all(level in ("warning", "info") for level in levels.values())
    assert [level for level, t in notes if "2 papers" in t] == ["warning"]


def test_comparable_selection_has_no_notes(view):
    same = compare.select(view, papers=["P001"], conditions={"Traning_mode": ["Fully supervised"],
                                                             "subset": ["first subset"]})
    assert compare.comparability(compare.with_metric(same, "Accuracy"), "Accuracy") == []


def test_repeated_records_under_identical_conditions(view):
    twice = pd.concat([view[view["Metric_ID"] == "MT001"]] * 2, ignore_index=True)
    notes = compare.comparability(compare.with_metric(twice, "Accuracy"), "Accuracy")
    assert any("CNN · ReLU" in t and "2 records" in t for _, t in notes)


def test_pivot_shows_every_value(view):
    selected = compare.with_metric(compare.select(view, papers=["P001"]), "Accuracy")
    pivot = compare.pivot_values(selected, "Traning_mode")
    row = pivot.set_index("Model").loc["CNN · ReLU"]
    assert row["Fully supervised"] == "0.932 / 0.740"
    assert row["Semi-supervised"] == "0.931 / 0.751"
    assert list(pivot.columns[:2]) == ["Paper", "Model"]


def test_facet_rows_keep_only_each_panels_own_rows():
    data = pd.DataFrame({"Row": ["a", "b", "c", "a"], "Paper label": ["P1", "P1", "P2", "P1"]})
    assert compare.facet_rows(data, "Paper label", ["c", "b", "a"]) == {"P1": ["b", "a"], "P2": ["c"]}


def test_facet_rows_without_split_is_one_panel():
    data = pd.DataFrame({"Row": ["a", "b"], "Paper label": ["P1", "P2"]})
    assert compare.facet_rows(data, None, ["b", "a"]) == {None: ["b", "a"]}
