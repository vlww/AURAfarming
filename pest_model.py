"""Pest detector (YOLO11s) running on ONNX Runtime.

Photos are cut into overlapping tiles so small insects stay visible, the same
way the SAHI library does it. models/pest.onnx is converted from the weights at
https://huggingface.co/underdogquality/yolo11s-pest-detection
(see tools/export_onnx.py).
"""
import os

import cv2
import numpy as np

from onnx_runtime import LABELS, get_session

CONF_THRESHOLD = float(os.environ.get("PEST_CONF_THRESHOLD", "0.15"))

# Tiles are searched at this lower bar; CONF_THRESHOLD is applied afterwards.
CONF_FLOOR = 0.05

INPUT_SIZE = 896
STRIDE = 32
SLICE_SIZE = 512
SLICE_OVERLAP = 0.2

TILE_IOU = 0.7      # duplicates of one species inside a tile
MERGE_IOU = 0.8     # duplicates across tiles, whatever the species


def _slice_boxes(height, width):
    overlap = int(SLICE_OVERLAP * SLICE_SIZE)
    boxes = []
    y_min = y_max = 0
    while y_max < height:
        x_min = x_max = 0
        y_max = y_min + SLICE_SIZE
        while x_max < width:
            x_max = x_min + SLICE_SIZE
            if y_max > height or x_max > width:
                x_max, y_max = min(width, x_max), min(height, y_max)
                x_min, y_min = max(0, x_max - SLICE_SIZE), max(0, y_max - SLICE_SIZE)
            boxes.append((x_min, y_min, x_max, y_max))
            x_min = x_max - overlap
        y_min = y_max - overlap
    return boxes


def _letterbox(image):
    """Fit the image to INPUT_SIZE and pad it to a multiple of STRIDE."""
    h, w = image.shape[:2]
    ratio = min(INPUT_SIZE / h, INPUT_SIZE / w)
    new_w, new_h = max(round(w * ratio), 1), max(round(h * ratio), 1)
    pad_w = ((INPUT_SIZE - new_w) % STRIDE) / 2
    pad_h = ((INPUT_SIZE - new_h) % STRIDE) / 2
    if (new_w, new_h) != (w, h):
        image = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
    top, bottom = round(pad_h - 0.1), round(pad_h + 0.1)
    left, right = round(pad_w - 0.1), round(pad_w + 0.1)
    image = cv2.copyMakeBorder(image, top, bottom, left, right, cv2.BORDER_CONSTANT, value=(114, 114, 114))
    return image, ratio, left, top


def _nms(boxes, scores, threshold):
    order = np.argsort(-scores, kind="stable")
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    keep = []
    while order.size:
        best, rest = order[0], order[1:]
        keep.append(best)
        x1 = np.maximum(boxes[best, 0], boxes[rest, 0])
        y1 = np.maximum(boxes[best, 1], boxes[rest, 1])
        x2 = np.minimum(boxes[best, 2], boxes[rest, 2])
        y2 = np.minimum(boxes[best, 3], boxes[rest, 3])
        inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
        iou = inter / np.maximum(areas[best] + areas[rest] - inter, 1e-9)
        order = rest[iou <= threshold]
    return np.array(keep, dtype=int)


def _detect_tile(tile_bgr):
    """Rows of [x1, y1, x2, y2, score, class] in tile pixels."""
    h, w = tile_bgr.shape[:2]
    image, ratio, left, top = _letterbox(tile_bgr)
    tensor = image[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255
    session = get_session("pest")
    output = session.run(None, {session.get_inputs()[0].name: tensor})[0][0].T

    classes = output[:, 4:].argmax(axis=1)
    scores = output[np.arange(len(output)), classes + 4]
    keep = scores > CONF_FLOOR
    output, classes, scores = output[keep], classes[keep], scores[keep]
    if not len(output):
        return np.empty((0, 6), dtype=np.float32)

    centers, sizes = output[:, :2], output[:, 2:4]
    boxes = np.concatenate([centers - sizes / 2, centers + sizes / 2], axis=1)
    # Shifting each class apart keeps different species from suppressing each other.
    keep = _nms(boxes + classes[:, None] * 7680, scores, TILE_IOU)[:300]
    boxes = (boxes[keep] - [left, top, left, top]) / ratio
    boxes = np.clip(boxes, 0, [w, h, w, h])
    return np.column_stack([boxes, scores[keep], classes[keep]])


def predict(image_bgr):
    """Return [{"species", "score", "box": (x1, y1, x2, y2)}], best first."""
    h, w = image_bgr.shape[:2]
    tiles = _slice_boxes(h, w)
    if len(tiles) > 1:
        tiles.append((0, 0, w, h))  # one look at the whole photo, for large insects

    found = []
    for x1, y1, x2, y2 in tiles:
        rows = _detect_tile(np.ascontiguousarray(image_bgr[y1:y2, x1:x2]))
        found.append(rows + [x1, y1, x1, y1, 0, 0])
    found = np.concatenate(found)
    found = found[(found[:, 2] > found[:, 0]) & (found[:, 3] > found[:, 1])]
    if not len(found):
        return []
    found = found[_nms(found[:, :4], found[:, 4], MERGE_IOU)]
    return [
        {"species": LABELS["pest"][int(row[5])], "score": float(row[4]), "box": tuple(float(v) for v in row[:4])}
        for row in found
    ]
