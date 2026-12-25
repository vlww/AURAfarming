import base64
import os
from datetime import datetime
from io import BytesIO
from zoneinfo import ZoneInfo

import cv2
import numpy as np
from flask import Flask, Response, jsonify, render_template, request
from PIL import Image
from werkzeug.exceptions import HTTPException

import pest_model
import scan_store
import soil
from disease_model import parse_disease_label, predict as disease_predict
from plant_graph import find_path, graph_payload, refresh_export
from report import build_report_pdf

HOSTED = scan_store.HOSTED

app = Flask(__name__)
# Vercel rejects requests over 4.5MB, so the page shrinks photos before sending them.
app.config["MAX_CONTENT_LENGTH"] = (4 if HOSTED else 12) * 1024 * 1024
# The cookie only holds the visitor's own scan summaries, so this key guards nothing secret.
app.secret_key = os.environ.get("SECRET_KEY", "aurafarming-demo")
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = HOSTED

# Larger photos make the pest model count the same insect twice.
MAX_PHOTO_SIDE = 1600
MAX_PHOTO_PIXELS = 50_000_000
MASK_SIDE = 400

_PEST_BOX_COLOR = (66, 133, 244)  # BGR


def _visitor_time(timestamp=None):
    """Server clocks run on UTC when hosted, so use the time zone the browser sent."""
    try:
        zone = ZoneInfo(request.cookies.get("tz", ""))
    except Exception:
        zone = None
    if timestamp is None:
        return datetime.now(zone)
    return datetime.fromtimestamp(timestamp, zone)


def _soil_reading(reading):
    return {**reading, "label": _visitor_time(reading["t"]).strftime("%H:%M:%S")}


def _with_time(scan):
    if not scan:
        return None
    return {**scan, "time": _visitor_time(scan["ts"]).strftime("%b %d, %H:%M")}


@app.context_processor
def _photo_limits():
    return {"max_photo_side": MAX_PHOTO_SIDE, "max_upload_mb": app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)}


@app.errorhandler(HTTPException)
def _http_error(exc):
    if not request.path.startswith("/api/"):
        return exc
    message = "That photo is too large. Try a smaller one." if exc.code == 413 else exc.description
    return jsonify({"error": message}), exc.code


@app.errorhandler(Exception)
def _unexpected_error(exc):
    app.logger.exception("Request failed: %s", request.path)
    if request.path.startswith("/api/"):
        return jsonify({"error": "Something went wrong on our side. Please try again."}), 500
    return "Something went wrong. Please go back and try again.", 500


def _box_iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def _box_ios(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    area_a = max(0, ax2 - ax1) * max(0, ay2 - ay1)
    area_b = max(0, bx2 - bx1) * max(0, by2 - by1)
    smaller = min(area_a, area_b)
    return inter / smaller if smaller > 0 else 0.0


def _center_distance_ratio(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    acx, acy = (ax1 + ax2) / 2, (ay1 + ay2) / 2
    bcx, bcy = (bx1 + bx2) / 2, (by1 + by2) / 2
    dist = ((acx - bcx) ** 2 + (acy - bcy) ** 2) ** 0.5
    diag_a = ((ax2 - ax1) ** 2 + (ay2 - ay1) ** 2) ** 0.5
    diag_b = ((bx2 - bx1) ** 2 + (by2 - by1) ** 2) ** 0.5
    avg_diag = (diag_a + diag_b) / 2
    return dist / avg_diag if avg_diag > 0 else 0.0


def _dedupe_detections(detections, iou_thresh=0.7, ios_thresh=0.88, center_dist_thresh=0.3):
    ordered = sorted(detections, key=lambda d: d["confidence"], reverse=True)
    kept = []
    kept_boxes = []
    for d in ordered:
        box = (d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"])
        is_dup = any(
            (_box_iou(box, kb) > iou_thresh or _box_ios(box, kb) > ios_thresh)
            and _center_distance_ratio(box, kb) < center_dist_thresh
            for kb in kept_boxes
        )
        if not is_dup:
            kept.append(d)
            kept_boxes.append(box)
    return kept


def detect_pests(image_bgr):
    h, w = image_bgr.shape[:2]
    img_area = h * w

    work_img = image_bgr
    scale = 1.0
    max_dim = max(h, w)
    if max_dim < 900:
        scale = 900 / max_dim
        work_img = cv2.resize(image_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)

    raw_detections = []

    for pred in pest_model.predict(work_img):
        if pred["score"] < pest_model.CONF_THRESHOLD:
            continue
        x1, y1, x2, y2 = (max(0, int(v / scale)) for v in pred["box"])
        raw_detections.append({
            "species": pred["species"].replace("_", " ").title(),
            "x": x1, "y": y1, "w": x2 - x1, "h": y2 - y1,
            "confidence": round(pred["score"] * 100, 1),
        })

    detections = _dedupe_detections(raw_detections)

    annotated = image_bgr.copy()
    for d in detections:
        x1, y1, x2, y2 = d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]
        species, confidence = d["species"], d["confidence"]
        cv2.rectangle(annotated, (x1, y1), (x2, y2), _PEST_BOX_COLOR, 2)
        label = f"{species} {confidence:.0f}%"
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        label_y = max(y1, th + 8)
        cv2.rectangle(annotated, (x1, label_y - th - 8), (x1 + tw + 6, label_y), _PEST_BOX_COLOR, -1)
        cv2.putText(annotated, label, (x1 + 3, label_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (15, 15, 15), 1, cv2.LINE_AA)

    species_counts = {}
    for d in detections:
        species_counts[d["species"]] = species_counts.get(d["species"], 0) + 1

    total = len(detections)
    risk = "Low" if total <= 1 else "Moderate" if total <= 4 else "High"

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, (25, 30, 30), (95, 255, 255))
    leaf_pct = round(100 * cv2.countNonZero(green_mask) / img_area, 1)

    return {
        "detections": detections,
        "species_counts": species_counts,
        "total": total,
        "risk": risk,
        "leaf_coverage_pct": leaf_pct,
    }, annotated


def _foreground_mask(image_bgr):
    """Outline the leaf on a small copy. At full size this step can take over a minute."""
    h, w = image_bgr.shape[:2]
    scale = min(1, MASK_SIDE / max(h, w))
    if scale == 1:
        return _grabcut_mask(image_bgr)
    small = cv2.resize(image_bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return cv2.resize(_grabcut_mask(small), (w, h), interpolation=cv2.INTER_NEAREST)


def _grabcut_mask(image_bgr):
    h, w = image_bgr.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    margin_x, margin_y = int(w * 0.06), int(h * 0.06)
    rect = (margin_x, margin_y, w - 2 * margin_x, h - 2 * margin_y)
    try:
        cv2.grabCut(image_bgr, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
        fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    except cv2.error:
        fg = None

    if fg is None or cv2.countNonZero(fg) < 0.03 * h * w:
        fg = np.full((h, w), 255, np.uint8)
    return fg


def detect_disease(image_bgr):
    h, w = image_bgr.shape[:2]

    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    pil_img = Image.fromarray(rgb)

    predictions = disease_predict(pil_img, top_k=3)  

    top = predictions[0]
    crop, condition, is_healthy = parse_disease_label(top["label"])
    confidence = round(top["score"] * 100, 1)
    diagnosis = "Healthy" if is_healthy else condition.title()

    top_predictions = []
    for p in predictions[:3]:
        p_crop, p_condition, p_healthy = parse_disease_label(p["label"])
        label = "Healthy" if p_healthy else p_condition.title()
        top_predictions.append({"label": label, "crop": p_crop, "confidence": round(p["score"] * 100, 1)})

    fg_mask = _foreground_mask(image_bgr)

    hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
    green_mask = cv2.inRange(hsv, (30, 40, 40), (95, 255, 255))
    dark_mask = cv2.inRange(hsv, (0, 0, 0), (180, 255, 40))  

    non_green = cv2.bitwise_and(fg_mask, cv2.bitwise_not(green_mask))
    non_green = cv2.bitwise_or(non_green, dark_mask)

    kernel = np.ones((5, 5), np.uint8)
    non_green = cv2.morphologyEx(non_green, cv2.MORPH_OPEN, kernel, iterations=1)
    non_green = cv2.morphologyEx(non_green, cv2.MORPH_CLOSE, kernel, iterations=2)

    leaf_mask = cv2.bitwise_or(fg_mask, dark_mask)
    leaf_px = cv2.countNonZero(leaf_mask)
    disease_px = cv2.countNonZero(non_green)
    affected_pct = round(100 * disease_px / leaf_px, 1) if leaf_px > 0 else 0.0

    overlay = image_bgr.copy()
    contours = []
    if not is_healthy:
        red_layer = np.zeros_like(image_bgr)
        red_layer[:, :] = (40, 40, 235) 
        mask_bool = non_green.astype(bool)
        overlay[mask_bool] = cv2.addWeighted(image_bgr, 0.45, red_layer, 0.55, 0)[mask_bool]

        contours, _ = cv2.findContours(non_green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = [c for c in contours if cv2.contourArea(c) > (h * w) * 0.0008]
        cv2.drawContours(overlay, contours, -1, (40, 40, 235), 2)
    else:
        affected_pct = 0.0  

    if is_healthy:
        severity = "None"
    elif affected_pct < 12:
        severity = "Minor"
    elif affected_pct < 28:
        severity = "Moderate"
    else:
        severity = "Severe"

    recommendations = {
        "None": "No action needed. Continue routine monitoring.",
        "Minor": "Monitor closely and improve airflow around plants; remove any early affected leaves.",
        "Moderate": "Remove affected leaves and consider a labeled treatment for the diagnosed condition. Avoid overhead watering.",
        "Severe": "Isolate affected plants promptly and treat. Disease appears to be spreading.",
    }

    return {
        "diagnosis": diagnosis,
        "crop": crop,
        "condition": condition,
        "top_predictions": top_predictions,
        "severity": severity,
        "affected_pct": affected_pct,
        "healthy_pct": round(100 - affected_pct, 1),
        "confidence": confidence,
        "recommendation": recommendations[severity],
        "region_count": len(contours),
    }, overlay


def _read_photo():
    """Return (image, None) or (None, error message)."""
    file = request.files.get("image")
    if not file or not file.filename:
        return None, "Choose a photo first."
    data = file.read()
    unreadable = "Could not read that photo. Try a JPG or PNG."
    try:
        width, height = Image.open(BytesIO(data)).size
    except Exception:
        return None, unreadable
    if width * height > MAX_PHOTO_PIXELS:
        return None, "That photo is too large. Try a smaller one."
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None, unreadable
    longest = max(image.shape[:2])
    if longest > MAX_PHOTO_SIDE:
        scale = MAX_PHOTO_SIDE / longest
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return image, None


def _data_url(image):
    """Send the marked-up photo inside the response, so no photo is ever stored."""
    longest = max(image.shape[:2])
    if longest > 1600:
        image = cv2.resize(image, None, fx=1600 / longest, fy=1600 / longest, interpolation=cv2.INTER_AREA)
    _, jpeg = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()


def _analyze(kind, detect):
    image, error = _read_photo()
    if error:
        return jsonify({"error": error}), 400
    result, marked = detect(image)
    scan = scan_store.add_scan(kind, result)
    if not HOSTED:
        refresh_export(scan_store.list_scans())
    return jsonify({**_with_time(scan), "image": _data_url(marked)})


@app.route("/")
def dashboard():
    reading = soil.latest()
    return render_template(
        "dashboard.html",
        pest=scan_store.last_scan("pest"),
        disease=scan_store.last_scan("disease"),
        soil=reading,
        soil_score=reading["score"],
        active_page="dashboard",
    )


@app.route("/pests")
def pests_page():
    return render_template("pests.html", last=_with_time(scan_store.last_scan("pest")), active_page="pests")


@app.route("/api/pests/analyze", methods=["POST"])
def api_pests_analyze():
    return _analyze("pest", detect_pests)


@app.route("/disease")
def disease_page():
    return render_template("disease.html", last=_with_time(scan_store.last_scan("disease")), active_page="disease")


@app.route("/api/disease/analyze", methods=["POST"])
def api_disease_analyze():
    return _analyze("disease", detect_disease)


@app.route("/soil")
def soil_page():
    return render_template("soil.html", active_page="soil")


@app.route("/api/soil/latest")
def api_soil_latest():
    return jsonify(_soil_reading(soil.latest()))


@app.route("/api/soil/history")
def api_soil_history():
    return jsonify([_soil_reading(r) for r in soil.history()])


@app.route("/graph")
def graph_page():
    return render_template("graph.html", active_page="graph")


@app.route("/api/graph")
def api_graph():
    scans = [{**s, "created_at": _with_time(s)["time"]} for s in scan_store.list_scans()]
    return jsonify(graph_payload(scans, soil.latest()))


@app.route("/api/graph/path")
def api_graph_path():
    path = find_path(request.args.get("from", ""), request.args.get("to", ""))
    if path is None:
        return jsonify({"error": "No connection found between those two."}), 404
    return jsonify(path)


@app.route("/export/pdf")
def export_pdf():
    reading = _soil_reading(soil.latest())
    now = _visitor_time()
    pdf_bytes = build_report_pdf(
        pest=_with_time(scan_store.last_scan("pest")),
        disease=_with_time(scan_store.last_scan("disease")),
        soil=reading,
        soil_score=reading["score"],
        generated_at=now,
    )
    filename = f"aurafarming_report_{now.strftime('%Y%m%d_%H%M')}.pdf"
    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5001)
