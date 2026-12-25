"""Leaf disease classifier (MobileNetV2) running on ONNX Runtime.

models/disease.onnx is converted from
https://huggingface.co/linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification
(see tools/export_onnx.py).
"""
import re

import numpy as np
from PIL import Image

from onnx_runtime import LABELS, get_session

RESIZE_SHORT_SIDE = 256
CROP_SIZE = 224


def _preprocess(pil_image):
    """Shrink the short side to 256, cut out the center 224 square, scale to -1..1."""
    image = pil_image.convert("RGB")
    w, h = image.size
    if w <= h:
        size = (RESIZE_SHORT_SIDE, int(RESIZE_SHORT_SIDE * h / w))
    else:
        size = (int(RESIZE_SHORT_SIDE * w / h), RESIZE_SHORT_SIDE)
    image = image.resize(size, Image.Resampling.BILINEAR)
    left, top = (size[0] - CROP_SIZE) // 2, (size[1] - CROP_SIZE) // 2
    image = image.crop((left, top, left + CROP_SIZE, top + CROP_SIZE))
    pixels = np.asarray(image, dtype=np.float32) / 127.5 - 1
    return pixels.transpose(2, 0, 1)[None]


def predict(pil_image, top_k=3):
    logits = get_session("disease").run(None, {"images": _preprocess(pil_image)})[0][0]
    exp = np.exp(logits - logits.max())
    probs = exp / exp.sum()
    return [
        {"label": LABELS["disease"][i], "score": float(probs[i])}
        for i in np.argsort(-probs)[:top_k]
    ]


_WITH_RE = re.compile(r"\bwith\b", re.IGNORECASE)

# The model names healthy classes "Healthy Tomato Plant" or "Healthy Apple".
_HEALTHY_RE = re.compile(r"^healthy\s+(.+?)(?:\s+plant)?$", re.IGNORECASE)

_LABEL_SEPARATORS = ["___", "__", " - ", "-"]


def parse_disease_label(raw_label):
    raw_label = (raw_label or "").strip()
    crop, condition = "", raw_label

    healthy_match = _HEALTHY_RE.match(raw_label)
    if healthy_match:
        return healthy_match.group(1), "healthy", True

    with_match = _WITH_RE.search(raw_label)
    if with_match:
        crop_part = raw_label[:with_match.start()].strip()
        condition_part = raw_label[with_match.end():].strip()
        if condition_part:
            crop, condition = crop_part, condition_part
    else:
        for sep in _LABEL_SEPARATORS:
            if sep in raw_label:
                crop_part, _, condition_part = raw_label.partition(sep)
                if crop_part.strip() and condition_part.strip():
                    crop, condition = crop_part, condition_part
                    break

    crop = crop.replace("_", " ").strip()
    condition = condition.replace("_", " ").strip()
    is_healthy = condition.lower() == "healthy"
    return crop, condition, is_healthy
