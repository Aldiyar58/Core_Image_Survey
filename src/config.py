"""Settings from environment variables / .env / Streamlit secrets, and the spreadsheet schema."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
# Locally the values come from .env; real environment variables win over it.
load_dotenv(ROOT / ".env", override=False)

# Fields of a Google service account key, as stored in the JSON file (env names are the upper-case form).
SERVICE_ACCOUNT_FIELDS = [
    "type", "project_id", "private_key_id", "private_key", "client_email", "client_id", "auth_uri",
    "token_uri", "auth_provider_x509_cert_url", "client_x509_cert_url", "universe_domain"]


def setting(name: str) -> str:
    """Environment variable, else a top-level Streamlit secret (Streamlit Cloud), else ''."""
    value = os.getenv(name)
    if value:
        return value
    try:
        import streamlit as st

        return str(st.secrets.get(name, "") or "")
    except Exception:  # no secrets.toml, or not running under Streamlit
        return ""


def service_account_info() -> dict[str, str]:
    """Service account key assembled from TYPE, PROJECT_ID, PRIVATE_KEY, ... variables."""
    info = {field: setting(field.upper()) for field in SERVICE_ACCOUNT_FIELDS}
    # A one-line PRIVATE_KEY may carry literal "\n" sequences instead of line breaks.
    info["private_key"] = info["private_key"].replace("\\n", "\n")
    return {k: v for k, v in info.items() if v}


# `or` so that an empty variable (as in .env.example) falls back to the default instead of replacing it.
SPREADSHEET_ID = setting("SPREADSHEET_ID") or "13arjK8GOl3bQJrAnsBzM_qPlNQyN6wJDrJVTFMKzmRQ"
CACHE_TTL_SECONDS = int(setting("CACHE_TTL_SECONDS") or "600")

# key -> (tab title, ID column, required columns)
SHEETS = {
    "papers": ("Literature Database", "ID", ["ID", "Year", "Authors", "Journal", "DOI", "Task", "Dataset"]),
    "datasets": ("Dataset & Annotation", "Datasets_ID", [
        "Paper_ID", "Datasets_ID", "Dataset name", "Image count", "Subsets", "Image resolution",
        "Number of classes", "Annotation source", "Train/Val/Test/split", "URL", "Note", "Sliced amount"]),
    "features": ("Feature Extraction Methods", "Feature_ID", [
        "Feature_ID", "Paper_ID", "Method", "Algorithm/Architecture", "Extracted features", "Preprocessing",
        "Feature selection", "Notes"]),
    "labels": ("Label Generation Methods", "Label_ID", [
        "Label_ID", "Paper_ID", "Method", "Annotation tool/Algorithm", "Annotation level", "Annotator",
        "Quality control"]),
    "models": ("Model Architecutre", "Model_ID", [
        "Model_ID", "Paper_ID", "Model", "Backbone", "Pretrained", "Task", "Number of classes", "Output Type",
        "Model_variation", "Output activation", "Notes"]),
    "configs": ("Model Configs", "Config_ID", [
        "Config_ID", "Model_ID", "Optimizer", "LR", "Batch Size", "Epochs", "Loss Function", "Scheduler",
        "Weight_Decay", "Dropout", "Activation", "Augmentation", "Hardware", "input_size", "Early_Stopping",
        "Early_Stopping_Patience", "Early_Stopping_Monitor", "Weight_Restoration"]),
    "metrics": ("Performance Metrics", "Metric_ID", [
        "Metric_ID", "Model_ID", "Config_ID", "Dataset_ID", "Model", "Traning_mode", "Accuracy", "Precision",
        "Recall", "F1", "IoU", "Dice", "Notes"]),
}

METRICS = ["Accuracy", "Precision", "Recall", "F1", "IoU", "Dice"]

# (table, column) -> (target table, target column)
REFERENCES = {
    ("datasets", "Paper_ID"): ("papers", "ID"),
    ("features", "Paper_ID"): ("papers", "ID"),
    ("labels", "Paper_ID"): ("papers", "ID"),
    ("models", "Paper_ID"): ("papers", "ID"),
    ("configs", "Model_ID"): ("models", "Model_ID"),
    ("metrics", "Model_ID"): ("models", "Model_ID"),
    ("metrics", "Config_ID"): ("configs", "Config_ID"),
    ("metrics", "Dataset_ID"): ("datasets", "Datasets_ID"),
}
