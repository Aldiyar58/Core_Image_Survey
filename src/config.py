"""Settings from environment variables and the spreadsheet schema (names as in the source)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# `or` so that an empty variable (as in .env.example) falls back to the default instead of replacing it.
SPREADSHEET_ID = os.getenv("SPREADSHEET_ID") or "13arjK8GOl3bQJrAnsBzM_qPlNQyN6wJDrJVTFMKzmRQ"
KEY_FILE = Path(os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE") or ROOT / ".secrets" / "service_account.json")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS") or "600")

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
