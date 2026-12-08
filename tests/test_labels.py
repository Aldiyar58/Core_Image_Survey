import pandas as pd
import pytest

from src.analytics import labels


@pytest.mark.parametrize("model, backbone, expected", [
    ("CNN", "VGG16", "CNN · VGG16"),
    ("CNN VGG16", "VGG16", "CNN VGG16"),          # backbone already in the name
    ("CNN", "ResNet-18", "CNN · ResNet-18"),
    ("ResNet18 classifier", "ResNet-18", "ResNet18 classifier"),  # ignores case, '-' and spaces
    ("CNN", "Not reported", "CNN"),
    ("", "VGG16", "VGG16"),
    ("", "", ""),
])
def test_model_label(model, backbone, expected):
    assert labels.model_label(model, backbone) == expected


def test_paper_label_uses_first_author_and_year():
    assert labels.paper_label({"Authors": "Serdoun at el.", "Year": "2026"}) == "Serdoun et al. (2026)"
    assert labels.paper_label({"Authors": "Smith, J.; Doe, A.", "Year": "2020"}) == "Smith et al. (2020)"
    assert labels.paper_label({"Authors": "", "Year": "2020"}) == ""


def test_paper_label_prefers_title_when_present():
    assert labels.paper_label({"Title": "Core image study", "Authors": "Smith", "Year": "2020"}) == "Core image study"
    assert labels.paper_label({"Title": "Not reported", "Authors": "Smith", "Year": "2020"}) == "Smith et al. (2020)"


def test_label_maps_from_the_spreadsheet(data):
    maps = labels.label_maps(data.tables)
    assert maps["papers"]["P001"] == "Serdoun et al. (2026)"
    assert maps["models"]["M002"] == "CNN VGG16"
    assert maps["models"]["M003"] == "CNN · ResNet-18"
    assert maps["datasets"]["D001"] == "Orano"
    assert "D003" not in maps["datasets"]            # 'Not reported' name: keep the ID
    assert maps["configs"]["C003"] == "CNN · ResNet-18 · SGD, lr 0,0001"
    assert maps["features"]["F001"] == "Color Histogram + Gabor"


def test_colliding_labels_get_their_id(raw):
    from src.data.loader import build_dataset

    raw["Model Architecutre"][4][3] = "ResNet-18"      # M004 now has the same label as M003
    maps = labels.label_maps(build_dataset(raw).tables)
    assert maps["models"]["M003"] == "CNN · ResNet-18 (M003)"
    assert maps["models"]["M004"] == "CNN · ResNet-18 (M004)"


def test_id_columns_skip_the_own_key(data):
    assert labels.id_columns(data.tables["metrics"]) == ["Model_ID", "Config_ID", "Dataset_ID"]
    assert labels.id_columns(data.tables["models"], own="Model_ID") == ["Paper_ID"]
    assert labels.id_columns(pd.DataFrame({"Metric_ID": ["MT001"]})) == []


def test_relabel_modes(data):
    maps = labels.label_maps(data.tables)
    table = data.tables["metrics"][["Metric_ID", "Model_ID", "Dataset_ID", "Model"]].head(2)
    original = table.copy()
    shown, csv = labels.relabel(table, {"Model_ID": "name", "Dataset_ID": "both"}, maps)
    assert list(shown.columns) == ["Metric_ID", "Model (name)", "Dataset_ID", "Model"]
    assert shown["Model (name)"].tolist() == ["CNN · ReLU", "CNN VGG16"]
    assert shown["Dataset_ID"].tolist() == ["D001 · Orano", "D001 · Orano"]
    # CSV keeps the replaced ID right before its name.
    assert list(csv.columns) == ["Metric_ID", "Model_ID", "Model (name)", "Dataset_ID", "Model"]
    pd.testing.assert_frame_equal(table, original)


def test_relabel_keeps_unknown_ids_and_id_mode(data):
    maps = labels.label_maps(data.tables)
    table = pd.DataFrame({"Dataset_ID": ["D003", "D999", ""]})
    shown, csv = labels.relabel(table, {"Dataset_ID": "name"}, maps)
    assert shown["Dataset"].tolist() == ["D003", "D999", ""]
    same, _ = labels.relabel(table, {"Dataset_ID": "id"}, maps)
    pd.testing.assert_frame_equal(same, table)


def test_option_format(data):
    maps = labels.label_maps(data.tables)
    assert labels.option_label("P002", maps, "papers") == "P002 · Alzubaidi et al. (2021)"
    assert labels.option_label("D003", maps, "datasets") == "D003"
