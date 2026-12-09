from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from src.data import google_sheets

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["overview", "papers", "tables", "models", "data_labels", "performance", "compare", "gaps"]


@pytest.fixture(autouse=True)
def fake_sheets(monkeypatch, raw):
    st.cache_data.clear()
    st.cache_resource.clear()
    monkeypatch.setattr(google_sheets, "fetch_raw", lambda *_: raw)
    return raw


def open_page(name):
    at = AppTest.from_file(APP, default_timeout=30).run()
    if name != "overview":
        at.switch_page(f"views/{name}.py").run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_renders(page):
    at = open_page(page)
    assert not at.exception and not at.error
    assert at.title


@pytest.mark.parametrize("page", PAGES)
def test_page_handles_empty_result(page):
    at = open_page(page)
    at.sidebar.multiselect(key="f_years").set_value(["2021"])
    at.sidebar.multiselect(key="f_papers").set_value(["P001"]).run()
    assert not at.exception
    assert any("No records match" in i.value for i in at.info)


def test_filters_survive_page_switch():
    at = open_page("overview")
    at.sidebar.multiselect(key="f_papers").set_value(["P002"]).run()
    at.switch_page("views/papers.py").run()
    assert at.sidebar.multiselect(key="f_papers").value == ["P002"]
    assert not at.exception


def frames(at):
    return [d.value for d in at.dataframe]


def test_names_switch_replaces_ids_in_tables():
    at = open_page("performance")
    assert not any("Model (name)" in f.columns for f in frames(at))
    at.sidebar.toggle(key="show_names").set_value(True).run()
    assert not at.exception
    named = [f for f in frames(at) if "Model (name)" in f.columns]
    assert named and "CNN VGG16" in set(named[0]["Model (name)"])
    assert any("Serdoun et al. (2026)" in o for o in at.sidebar.multiselect(key="f_papers").options)


def test_one_column_can_go_back_to_ids():
    at = open_page("performance")
    at.sidebar.toggle(key="show_names").set_value(True).run()
    at.segmented_control(key="lbl:all_results:Model_ID:name").set_value("ID").run()
    assert not at.exception
    table = [f for f in frames(at) if "Metric_ID" in f.columns and "Dataset name" in f.columns][-1]
    assert "Model_ID" in table.columns and "Configuration" in table.columns


def test_compare_across_papers_shows_warnings_and_a_chart():
    at = open_page("compare")
    assert not at.exception
    assert any("2 papers" in w.value for w in at.warning)
    assert at.get("plotly_chart")


def test_compare_narrowed_to_one_condition_is_comparable():
    at = open_page("compare")
    at.multiselect(key="cmp_papers").set_value(["P001"])
    at.multiselect(key="cmp_Traning_mode").set_value(["Fully supervised"])
    at.multiselect(key="cmp_subset").set_value(["first subset"]).run()
    assert not at.exception and not at.warning
    assert any("directly comparable" in s.value for s in at.success)


def test_compare_model_choice_follows_papers():
    at = open_page("compare")
    at.multiselect(key="cmp_models").set_value(["M004"]).run()
    at.multiselect(key="cmp_papers").set_value(["P001"]).run()
    assert not at.exception
    models = at.multiselect(key="cmp_models")
    assert models.value == [] and len(models.options) == 2


@pytest.mark.parametrize("color, split", [("Paper", "Dataset"), ("Annotation", "Training mode"),
                                          ("Dataset", "None")])
def test_compare_color_and_split_options(color, split):
    at = open_page("compare")
    at.segmented_control(key="cmp_color").set_value(color)
    at.segmented_control(key="cmp_split").set_value(split).run()
    assert not at.exception and at.get("plotly_chart")


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders_with_names(page):
    at = open_page(page)
    at.sidebar.toggle(key="show_names").set_value(True).run()
    assert not at.exception and not at.error


def captions(at):
    return " ".join(c.value for c in at.caption)


def test_models_page_filters_pretrained_and_variation():
    at = open_page("models")
    at.multiselect(key="models_Pretrained").set_value(["FALSE"]).run()
    assert not at.exception
    assert "1 models from 1 papers" in captions(at)
    at.multiselect(key="models_Pretrained").set_value([])
    at.multiselect(key="models_Model_variation").set_value(["Transfer Learning"]).run()
    assert "4 models from 2 papers" in captions(at)


def test_performance_page_filters_training_mode():
    at = open_page("performance")
    at.selectbox(key="perf_paper").set_value("P001")
    at.multiselect(key="perf_modes").set_value(["Semi-supervised"]).run()
    assert not at.exception
    assert "4 values of 4 result records" in captions(at)


def test_overview_counts():
    values = {m.label: m.value for m in open_page("overview").metric}
    assert values["Papers"] == "2" and values["Models"] == "5" and values["Result records"] == "12"


def test_load_error_is_shown_without_traceback(monkeypatch):
    def fail(*_):
        raise google_sheets.DataLoadError("Could not read the spreadsheet (APIError).")

    monkeypatch.setattr(google_sheets, "fetch_raw", fail)
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert "Could not read" in at.error[0].value


def test_failed_refresh_keeps_previous_data(monkeypatch):
    at = open_page("overview")

    def fail(*_):
        raise google_sheets.DataLoadError("offline")

    monkeypatch.setattr(google_sheets, "fetch_raw", fail)
    at.sidebar.button(key="refresh").click().run()
    assert not at.exception
    assert any("offline" in w.value for w in at.warning)
    assert at.metric


def counting(monkeypatch, module, name):
    calls, original = [], getattr(module, name)
    monkeypatch.setattr(module, name, lambda *a, **k: calls.append(1) or original(*a, **k))
    return calls


def test_names_are_built_once_per_load(monkeypatch):
    from src.analytics import labels
    calls = counting(monkeypatch, labels, "label_maps")
    at = open_page("overview")
    at.sidebar.toggle(key="show_names").set_value(True).run()
    at.switch_page("views/compare.py").run()
    assert not at.exception and len(calls) == 1


def test_comparison_view_is_cached_between_reruns(monkeypatch):
    from src.analytics import compare
    calls = counting(monkeypatch, compare, "comparison_view")
    at = open_page("compare")
    at.segmented_control(key="cmp_color").set_value("Paper").run()
    at.segmented_control(key="cmp_split").set_value("Dataset").run()
    assert not at.exception and len(calls) == 1


def test_sidebar_shows_load_time():
    at = open_page("overview")
    text = " ".join(c.value for c in at.sidebar.caption)
    assert "Last successful load" in text and "loaded in" in text


SHEET_COLUMNS = {"papers": "Authors", "datasets": "Dataset name", "features": "Feature_ID", "labels": "Label_ID",
                 "models": "Backbone", "configs": "Optimizer", "metrics": "Metric_ID"}


def sheet_frame(at):
    return frames(at)[-1]


@pytest.mark.parametrize("sheet, column", SHEET_COLUMNS.items())
def test_tables_page_shows_every_sheet(sheet, column):
    at = open_page("tables")
    at.segmented_control(key="tbl_sheet").set_value(sheet).run()
    assert not at.exception and not at.error
    assert column in sheet_frame(at).columns


def test_tables_page_lists_sheets_with_row_counts():
    at = open_page("tables")
    options = at.segmented_control(key="tbl_sheet")
    assert options.value == "papers"
    assert "Feature extraction (1)" in options.options and "Label generation (1)" in options.options


def test_tables_search_narrows_rows_and_reports_no_match():
    at = open_page("tables")
    at.segmented_control(key="tbl_sheet").set_value("models").run()
    assert len(sheet_frame(at)) == 5
    at.text_input(key="tbl_q:models").set_value("resnet").run()
    assert list(sheet_frame(at)["Model_ID"]) == ["M003"]
    count = len(at.dataframe)
    at.text_input(key="tbl_q:models").set_value("no such text").run()
    assert any("Nothing matches" in i.value for i in at.info) and len(at.dataframe) == count - 1


def test_tables_can_ignore_sidebar_filters():
    at = open_page("tables")
    at.segmented_control(key="tbl_sheet").set_value("models").run()
    assert "tbl_apply" not in [t.key for t in at.toggle]  # no sidebar filter -> nothing to switch off
    at.sidebar.multiselect(key="f_papers").set_value(["P001"]).run()
    assert len(sheet_frame(at)) == 2
    at.toggle(key="tbl_apply").set_value(False).run()
    assert not at.exception and len(sheet_frame(at)) == 5


def figure_json(at, index=0):
    import json
    return json.loads(at.get("plotly_chart")[index].proto.spec)


def test_split_by_paper_gives_each_panel_its_own_models():
    at = open_page("compare")
    at.segmented_control(key="cmp_split").set_value("Paper").run()
    assert not at.exception
    layout = figure_json(at)["layout"]
    axes = {k: v for k, v in layout.items() if k.startswith("yaxis")}
    rows = [axis["categoryarray"] for axis in axes.values()]
    assert len(rows) == 2 and all(rows)
    assert not set(rows[0]) & set(rows[1])  # no empty rows of the other paper's models
    assert all(axis.get("matches") is None for axis in axes.values())


def test_single_hyperparameter_value_is_text_not_a_chart():
    at = open_page("models")
    at.sidebar.multiselect(key="f_papers").set_value(["P001"])
    at.multiselect(key="models_Pretrained").set_value(["FALSE"]).run()
    assert not at.exception
    values = {m.label: m.value for m in at.metric}
    assert values.get("LR") == "1e-05" and values.get("Batch Size") == "16" and values.get("Epochs") == "500"
    assert not at.get("plotly_chart")


def test_single_result_panel_is_text_not_a_chart():
    at = open_page("performance")
    at.selectbox(key="perf_paper").set_value("P002").run()
    assert not at.exception
    assert any(m.value == "0.920" for m in at.metric)  # M004 with smoothing: alone in its group


def test_compare_single_value_is_text_not_a_chart():
    at = open_page("compare")
    at.multiselect(key="cmp_models").set_value(["M005"]).run()
    assert not at.exception
    assert any(m.value == "0.791" for m in at.metric) and not at.get("plotly_chart")
