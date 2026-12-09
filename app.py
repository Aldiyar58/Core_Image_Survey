"""ML Literature Survey dashboard. Run: streamlit run app.py"""
import time
from datetime import datetime

import streamlit as st
from streamlit.logger import get_logger

from src import config
from src.analytics import labels, survey
from src.data import google_sheets, loader

st.set_page_config(page_title="ML Literature Survey", layout="wide")

FILTERS = ["f_years", "f_papers", "f_tasks", "f_datasets"]


log = get_logger("survey")  # follows `streamlit run --logger.level`


@st.cache_data(ttl=config.CACHE_TTL_SECONDS, show_spinner="Reading Google Sheets…")
def load():
    """Dataset, ID -> name maps and load time, built once per load (not on every rerun)."""
    started = time.perf_counter()
    data = loader.build_dataset(google_sheets.fetch_raw(config.SPREADSHEET_ID, config.service_account_info()))
    maps = labels.label_maps(data.tables)  # unfiltered: filters never change a name
    seconds = time.perf_counter() - started
    log.info("Spreadsheet loaded in %.2f s", seconds)
    return data, maps, datetime.now(), seconds


@st.cache_resource
def last_good() -> dict:
    return {}


def current_data():
    try:
        last_good()["value"] = load()
    except (google_sheets.DataLoadError, loader.SchemaError) as error:
        message = f"Schema problem: {error}" if isinstance(error, loader.SchemaError) else str(error)
        if "value" not in last_good():
            st.error(message)
            st.stop()
        st.warning(f"Refresh failed, showing previously loaded data. {message}")
    return last_good()["value"]


def reset_filters():
    for key in FILTERS:
        st.session_state[key] = []


def sidebar_filters(t, maps) -> dict:
    options = {
        "f_years": ("Year", sorted(set(t["papers"]["Year"])), None),
        "f_papers": ("Paper", sorted(set(t["papers"]["ID"])), "papers"),
        "f_tasks": ("Model task", sorted(set(t["models"]["Task"]) - {""}), None),
        "f_datasets": ("Dataset", sorted(set(t["datasets"]["Datasets_ID"])), "datasets"),
    }
    selection = {}
    with st.sidebar:
        st.header("Filters")
        for key, (label, values, entity) in options.items():
            # Re-assigning keeps the value across pages and drops options removed by a refresh.
            st.session_state[key] = [v for v in st.session_state.get(key, []) if v in values]
            fmt = (lambda v, e=entity: labels.option_label(v, maps, e)) if entity else str
            selection[key[2:]] = st.multiselect(label, values, key=key, format_func=fmt, placeholder="All")
        st.button("Reset filters", on_click=reset_filters, icon=":material/filter_alt_off:")
        st.divider()
        # Re-assigning keeps the switch when the page changes.
        st.session_state["show_names"] = st.session_state.get("show_names", False)
        st.toggle("Show names instead of IDs", key="show_names",
                  help="Tables show model, paper and dataset names. Each table can override this per column.")
    return selection


page = st.navigation({
    "Survey": [st.Page("views/overview.py", title="Overview", icon=":material/dashboard:", default=True),
               st.Page("views/papers.py", title="Papers", icon=":material/article:"),
               st.Page("views/tables.py", title="Tables", icon=":material/table_view:")],
    "Analysis": [st.Page("views/models.py", title="Models & Training", icon=":material/model_training:"),
                 st.Page("views/data_labels.py", title="Data & Labels", icon=":material/dataset:"),
                 st.Page("views/performance.py", title="Performance", icon=":material/speed:")],
    "Compare": [st.Page("views/compare.py", title="Compare models", icon=":material/compare_arrows:")],
    "Quality": [st.Page("views/gaps.py", title="Gaps & Data Quality", icon=":material/fact_check:")],
})

if st.sidebar.button("Refresh data", key="refresh"):
    load.clear()
data, maps, loaded_at, seconds = current_data()
st.sidebar.caption(f"Last successful load: {loaded_at:%Y-%m-%d %H:%M:%S}, loaded in {seconds:.1f} s")
st.session_state["labels"] = maps
selection = sidebar_filters(data.tables, st.session_state["labels"])
st.session_state["dataset"] = data
st.session_state["tables"] = survey.apply_filters(data.tables, selection)
page.run()
