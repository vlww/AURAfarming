"""Convert the two PyTorch models to ONNX so the app can run without PyTorch.

Only needed if a model changes:
    pip install torch torchvision ultralytics transformers onnx
    python tools/export_onnx.py
"""
import json
import os
import shutil
import tempfile

import torch
from transformers import MobileNetV2ForImageClassification
from ultralytics import YOLO

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
DISEASE_MODEL_ID = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"


def export_pest():
    with tempfile.TemporaryDirectory() as tmp:
        weights = shutil.copy(os.path.join(MODEL_DIR, "best.pt"), tmp)
        model = YOLO(weights)
        exported = model.export(format="onnx", imgsz=896, dynamic=True, simplify=False, opset=17)
        shutil.copy(exported, os.path.join(MODEL_DIR, "pest.onnx"))
    return [model.names[i] for i in range(len(model.names))]


def export_disease():
    model = MobileNetV2ForImageClassification.from_pretrained(DISEASE_MODEL_ID).eval()
    model.config.return_dict = False
    torch.onnx.export(
        model, (torch.zeros(1, 3, 224, 224),), os.path.join(MODEL_DIR, "disease.onnx"),
        input_names=["images"], output_names=["logits"], opset_version=17, dynamo=False,
    )
    return [model.config.id2label[i] for i in range(len(model.config.id2label))]


if __name__ == "__main__":
    labels = {"pest": export_pest(), "disease": export_disease()}
    with open(os.path.join(MODEL_DIR, "labels.json"), "w", encoding="utf-8") as f:
        json.dump(labels, f, indent=1)
