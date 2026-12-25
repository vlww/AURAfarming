"""Loads the ONNX models once per process."""
import json
import os
import threading

import onnxruntime as ort

MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")

with open(os.path.join(MODEL_DIR, "labels.json"), encoding="utf-8") as _f:
    LABELS = json.load(_f)

_sessions = {}
_lock = threading.Lock()


def get_session(name):
    with _lock:
        if name not in _sessions:
            _sessions[name] = ort.InferenceSession(
                os.path.join(MODEL_DIR, f"{name}.onnx"), providers=["CPUExecutionProvider"]
            )
        return _sessions[name]
