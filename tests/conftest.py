"""Fixtures that mirror the real spreadsheet schema (values abbreviated)."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

NR = "Not reported"


def _metric(i, model, config, dataset, name, mode, acc, note):
    return [f"MT{i:03d}", model, config, dataset, name, mode, acc, NR, NR, NR, NR, "Note reported", note]


def _model(i, paper, model, backbone, pretrained, classes, variation):
    return [f"M{i:03d}", paper, model, backbone, pretrained, "Classification", classes, "", variation, "SoftMax", ""]


def _config(i, optimizer, lr, batch):
    return [f"C{i:03d}", f"M{i:03d}", optimizer, lr, batch, "500", "Cross-Entropy Loss", NR, NR, NR, NR, "",
            NR, "240px x 240px", "FALSE", NR, NR, NR]


F, S = "Fully supervised", "Semi-supervised"
SUB1, SUB2 = "P001. First subset of dataset", "P001. Second subset of dataset"

RAW = {
    "Literature Database": [
        ["ID", "Year", "Authors", "Journal", "DOI", "Task", "Dataset"],
        ["P001", "2026", "Serdoun at el.", "Computers & Geosciences", "https://doi.org/x",
         "Classification, Segmentation, Feature Extraction", "Core images"],
        ["P002", "2021", "Alzubaidi at el.", "Petroleum", "https://doi.org/y", "Classification", "Core images"],
    ],
    "Dataset & Annotation": [
        ["Paper_ID", "Datasets_ID", "Dataset name", "Image count", "Subsets", "Image resolution",
         "Number of classes", "Annotation source", "Train/Val/Test/split", "URL", "Note", "Sliced amount"],
        ["P001", "D001", "Orano", "1009", "2", NR, "8", "Not labeled", "70/20/10", "N/A", "", "96,983"],
        ["P002", "D002", "GSSA", "800", "1", NR, "4", "Labeled", "70/18/12", "N/A", "", "75.500"],
        ["P002", "D003", NR, "12", "1", NR, "5", "Labeled", "0/0/100", "N/A", "", NR],
    ],
    "Feature Extraction Methods": [
        ["Feature_ID", "Paper_ID", "Method", "Algorithm/Architecture", "Extracted features", "Preprocessing",
         "Feature selection", "Notes"],
        ["F001", "P001", "Color Histogram + Gabor", "Gabor", "Texture", "text", "N\\A", ""],
    ],
    "Label Generation Methods": [
        ["Label_ID", "Paper_ID", "Method", "Annotation tool/Algorithm", "Annotation level", "Annotator",
         "Quality control"],
        ["L001", "P001", "DL", "SOM", "Patch-level", "Automated", "Experts"],
    ],
    "Model Architecutre": [
        ["Model_ID", "Paper_ID", "Model", "Backbone", "Pretrained", "Task", "Number of classes", "Output Type",
         "Model_variation", "Output activation", "Notes"],
        _model(1, "P001", "CNN", "ReLU", "FALSE", "5; 4", "Baseline CNN"),
        _model(2, "P001", "CNN VGG16", "VGG16", "TRUE", "5; 4", "Transfer Learning"),
        _model(3, "P002", "CNN", "ResNet-18", "TRUE", "4", "Transfer Learning"),
        _model(4, "P002", "CNN", "ReSnNeXt-50", "TRUE", "4", "Transfer Learning"),
        _model(5, "P002", "CNN", "Inception-v3", "TRUE", "4", "Transfer Learning"),
        ["", "", "", "", "FALSE", "", "", "", "", "", ""],
        ["", "", "", "", "FALSE", "", "", "", "", "", ""],
    ],
    "Model Configs": [
        ["Config_ID", "Model_ID", "Optimizer", "LR", "Batch Size", "Epochs", "Loss Function", "Scheduler",
         "Weight_Decay", "Dropout", "Activation", "Augmentation", "Hardware", "input_size", "Early_Stopping",
         "Early_Stopping_Patience", "Early_Stopping_Monitor", "Weight_Restoration"],
        _config(1, NR, "0,00001", "16"),
        _config(2, NR, "0,00001", "32 +2 every 20 epochs"),
        _config(3, "SGD", "0,0001", "128"),
        _config(4, "SGD", "0,0001", "32"),
        _config(5, "SGD", "0,0001", "16"),
        [""] * 14 + ["FALSE", "", "", ""],
    ],
    "Performance Metrics": [
        ["Metric_ID", "Model_ID", "Config_ID", "Dataset_ID", "Model", "Traning_mode", "Accuracy", "Precision",
         "Recall", "F1", "IoU", "Dice", "Notes"],
        _metric(1, "M001", "C001", "D001", "CNN", F, "0,932", SUB1),
        _metric(2, "M002", "C002", "D001", "VGG16", F, "0,884", SUB1),
        _metric(3, "M001", "C001", "D001", "CNN", S, "0,931", SUB1),
        _metric(4, "M002", "C002", "D001", "VGG16", S, "0,881", SUB1),
        _metric(5, "M001", "C001", "D001", "CNN", F, "0,74", SUB2),
        _metric(6, "M002", "C002", "D001", "VGG16", F, "0,675", SUB2),
        _metric(7, "M001", "C001", "D001", "CNN", S, "0,751", SUB2),
        _metric(8, "M002", "C002", "D001", "VGG16", S, "0,683", SUB2),
        _metric(9, "M003", "C003", "D003", "ResNet-18", F, "", "P002. Not compared due to poor performance."),
        _metric(10, "M004", "C004", "D003", "ResNeXt-50", F, "0,887", "P002. 91.6% for the new borehole only."),
        _metric(11, "M005", "C005", "D003", "Inception-v3", F, "0,791", "P002. 89.6% for the new borehole only."),
        _metric(12, "M004", "C004", "D003", "ResNeXt-50", F, "0,92",
                "P002. Prediction accuracy after applying the smoothing function."),
    ],
}


@pytest.fixture
def raw():
    return copy.deepcopy(RAW)


@pytest.fixture
def data(raw):
    from src.data.loader import build_dataset

    return build_dataset(raw)
