"""Plant knowledge graph, built with Graphify (https://github.com/Graphify-Labs/graphify).

Three layers go into one graph:
  1. sourced plant facts from plant_knowledge.json   (confidence EXTRACTED)
  2. every saved scan, linked to its crop and finding (confidence EXTRACTED)
  3. what the latest soil reading suggests            (confidence INFERRED)
"""
import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime

import networkx as nx
from graphify.affected import affected_nodes
from graphify.analyze import god_nodes
from graphify.build import build_from_json
from graphify.cluster import cluster
from graphify.export import to_json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KNOWLEDGE_PATH = os.path.join(BASE_DIR, "plant_knowledge.json")
DATA_DIR = os.environ.get("AURA_DATA_DIR", os.path.join(BASE_DIR, "data"))
MAX_GRAPH_SCANS = 25

# Demo cut-offs for the simulated soil feed. These are assumptions, not
# crop-specific agronomic thresholds.
DRY_MOISTURE_PCT = 30
HOT_TEMP_C = 29
LOW_NITROGEN_PPM = 30
HIGH_NITROGEN_PPM = 80

THREAT_RELATIONS = ("affects", "attacks", "favors", "spreads")

with open(KNOWLEDGE_PATH, encoding="utf-8") as _f:
    KNOWLEDGE = json.load(_f)
_FACT_NODES = {n["id"]: n for n in KNOWLEDGE["nodes"]}


# ---------- scan history ----------

def _connect():
    os.makedirs(DATA_DIR, exist_ok=True)
    db = sqlite3.connect(os.path.join(DATA_DIR, "scans.db"))
    db.row_factory = sqlite3.Row
    db.execute(
        "CREATE TABLE IF NOT EXISTS scans ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, "
        "created_at TEXT NOT NULL, summary TEXT NOT NULL)"
    )
    return db


def save_scan(kind, result):
    """Store the parts of a pest or disease result that the graph needs."""
    if kind == "disease":
        keys = ("crop", "condition", "diagnosis", "severity", "affected_pct", "confidence")
    else:
        keys = ("species_counts", "total", "risk")
    summary = json.dumps({k: result.get(k) for k in keys})
    with closing(_connect()) as db, db:
        db.execute(
            "INSERT INTO scans (kind, created_at, summary) VALUES (?, ?, ?)",
            (kind, datetime.now().strftime("%Y-%m-%d %H:%M"), summary),
        )


def scan_history(limit=MAX_GRAPH_SCANS):
    """Newest first."""
    with closing(_connect()) as db:
        rows = db.execute("SELECT * FROM scans ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [
        {"id": r["id"], "kind": r["kind"], "created_at": r["created_at"], **json.loads(r["summary"])}
        for r in rows
    ]


# ---------- matching model labels to graph nodes ----------

def _names(node):
    return node.get("match") or [node["label"].lower()]


def match_crop(text):
    text = (text or "").lower()
    for node in KNOWLEDGE["nodes"]:
        if node["type"] == "crop" and any(name in text for name in _names(node)):
            return node["id"]
    return None


def is_healthy_scan(scan):
    text = f"{scan.get('condition') or ''} {scan.get('diagnosis') or ''}".lower()
    return "healthy" in text


def match_finding(text, crop_id=None):
    """Find the disease or pest named in a model label.

    Names such as "black rot" exist for several crops, so a finding only counts
    if it is known on the scanned crop (when we know the crop).
    """
    text = (text or "").lower()
    hosts = {}
    for src, rel, dst, _, _ in KNOWLEDGE["edges"]:
        if rel in ("affects", "attacks"):
            hosts.setdefault(src, set()).add(dst)
    for node in KNOWLEDGE["nodes"]:
        if node["type"] not in ("disease", "pest"):
            continue
        if crop_id and crop_id not in hosts.get(node["id"], set()):
            continue
        if any(name in text for name in _names(node)):
            return node["id"]
    return None


def _match_pest(species):
    species = species.lower()
    for node in KNOWLEDGE["nodes"]:
        if node["type"] == "pest" and species in _names(node):
            return node["id"]
    return None


def _scan_targets(scan):
    """(crop id or None, [finding ids], [finding names we have no facts for])"""
    if scan["kind"] == "pest":
        found, unknown = [], []
        for species in scan.get("species_counts") or {}:
            pest = _match_pest(species)
            (found if pest else unknown).append(pest or species)
        return None, list(dict.fromkeys(found)), unknown

    text = f"{scan.get('crop') or ''} {scan.get('condition') or ''}"
    crop = match_crop(text)
    if is_healthy_scan(scan):
        return crop, [], []
    finding = match_finding(text, crop)
    return crop, [finding] if finding else [], [] if finding else [scan.get("diagnosis") or "Unknown"]


# ---------- soil reading ----------

def _c_to_f(celsius):
    return celsius * 9 / 5 + 32


def soil_signals(soil):
    """Conditions the reading points to: {condition id: reason}."""
    if not soil:
        return {}
    signals = {}
    if soil["moisture"] < DRY_MOISTURE_PCT and soil["temperature"] >= HOT_TEMP_C:
        signals["hot_dry"] = f"Moisture is {soil['moisture']}% at {soil['temperature']}°C"
    if soil["nitrogen"] < LOW_NITROGEN_PPM:
        signals["low_nitrogen"] = f"Nitrogen is {soil['nitrogen']} ppm"
    if soil["nitrogen"] > HIGH_NITROGEN_PPM:
        signals["excess_nitrogen"] = f"Nitrogen is {soil['nitrogen']} ppm"
    return signals


def _temperature_reason(node, soil):
    """Explain a match between the reading and a disease's temperature range."""
    if not soil or "temp_f" not in node:
        return None
    lo, hi = node["temp_f"]
    if not lo <= _c_to_f(soil["temperature"]) <= hi:
        return None
    lo_c, hi_c = (round((t - 32) * 5 / 9) for t in (lo, hi))
    return f"{soil['temperature']}°C is inside its {lo_c}–{hi_c}°C range"


# ---------- graph ----------

def build_graph(scans, soil=None):
    nodes = [
        {"id": n["id"], "label": n["label"], "kind": n["type"], "file_type": "concept",
         "source_file": "plant_knowledge.json"}
        for n in KNOWLEDGE["nodes"]
    ]
    edges = []

    def link(src, dst, relation, confidence="EXTRACTED", origin="scans.db", **extra):
        edges.append({"source": src, "target": dst, "relation": relation,
                      "confidence": confidence, "source_file": origin, **extra})

    for src, rel, dst, source_id, claim in KNOWLEDGE["edges"]:
        source = KNOWLEDGE["sources"][source_id]
        link(src, dst, rel, origin="plant_knowledge.json", claim=claim, source_name=source["name"],
             source_url=source["url"], reviewed=source_id in KNOWLEDGE["reviewed"])

    for scan in scans:
        crop, findings, _ = _scan_targets(scan)
        node_id = f"scan_{scan['id']}"
        nodes.append({"id": node_id, "label": f"Scan {scan['id']}", "kind": "scan",
                      "file_type": "concept", "source_file": "scans.db"})
        if crop:
            link(node_id, crop, "scanned", claim=f"Scanned {scan['created_at']}.")
        for finding in findings:
            link(node_id, finding, "found", claim=f"Found by the {scan['kind']} scan on {scan['created_at']}.")

    signals = soil_signals(soil)
    if signals:
        nodes.append({"id": "soil_now", "label": "Soil reading (simulated)", "kind": "soil",
                      "file_type": "concept", "source_file": "soil feed"})
        for condition, reason in signals.items():
            link("soil_now", condition, "suggests", confidence="INFERRED", origin="soil feed",
                 claim=f"{reason} (simulated reading, demo cut-off).")

    # dedup=False: scans and same-named diseases on different crops must stay separate.
    return build_from_json({"nodes": nodes, "edges": edges}, directed=True, dedup=False)


def export_graph(graph):
    """Write graph.json so the graphify CLI can query the same graph."""
    out_dir = os.path.join(DATA_DIR, "graphify-out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "graph.json")
    to_json(graph, cluster(graph), path, force=True)
    return path


def _label(graph, node_id):
    return graph.nodes[node_id].get("label", node_id)


def _threats(graph, crop_id):
    """Walk backwards from a crop: what harms it, and what helps those things."""
    direct, indirect = [], []
    for hit in affected_nodes(graph, crop_id, relations=THREAT_RELATIONS, depth=2):
        (direct if hit.depth == 1 else indirect).append(_label(graph, hit.node_id))
    return {"direct": sorted(direct), "indirect": sorted(indirect)}


def explain_scan(graph, scan, scans, soil=None):
    """Turn one scan into reasons, next steps and other crops at risk."""
    crop, findings, unknown = _scan_targets(scan)
    seen_crops = {_scan_targets(s)[0] for s in scans} - {None}
    signals = soil_signals(soil)
    results = []

    for finding in findings:
        reasons, steps, at_risk = [], [], []
        temp = _temperature_reason(_FACT_NODES[finding], soil)
        if temp:
            source = KNOWLEDGE["sources"][_FACT_NODES[finding]["temp_source"]]
            reasons.append({"text": f"Temperature suits it: {temp}.", "status": "match",
                            "simulated": True, "source_name": source["name"], "source_url": source["url"]})
        for src, _, data in graph.in_edges(finding, data=True):
            base = {"source_name": data.get("source_name"), "source_url": data.get("source_url")}
            if data["relation"] == "favors":
                text = f"{_label(graph, src)}: {data['claim']}"
                if src in signals:
                    reasons.append({**base, "text": f"{text} {signals[src]}.", "status": "match", "simulated": True})
                else:
                    check = _FACT_NODES[src].get("how_to_check", "The latest soil reading doesn't show this.")
                    reasons.append({**base, "text": f"{text} {check}", "status": "check"})
            elif data["relation"] == "spreads":
                reasons.append({**base, "text": f"{_label(graph, src)}: {data['claim']}", "status": "check"})
        for _, dst, data in graph.out_edges(finding, data=True):
            base = {"source_name": data.get("source_name"), "source_url": data.get("source_url"),
                    "text": data.get("claim")}
            if data["relation"] == "managed_by":
                steps.append({**base, "label": _label(graph, dst)})
            elif data["relation"] in ("affects", "attacks") and dst != crop:
                at_risk.append({**base, "label": _label(graph, dst), "seen": dst in seen_crops})
        reasons.sort(key=lambda r: r["status"] != "match")
        at_risk.sort(key=lambda c: not c["seen"])
        results.append({"id": finding, "label": _label(graph, finding), "reasons": reasons,
                        "steps": steps, "at_risk": at_risk})

    return {
        "scan_id": scan["id"],
        "kind": scan["kind"],
        "created_at": scan["created_at"],
        "crop": _label(graph, crop) if crop else None,
        "healthy": scan["kind"] == "disease" and is_healthy_scan(scan),
        "confidence": scan.get("confidence"),
        "findings": results,
        "unknown": unknown,
    }


def graph_payload(soil=None):
    scans = scan_history()
    graph = build_graph(scans, soil)
    nodes = []
    for node_id, data in graph.nodes(data=True):
        node = {"id": node_id, "label": data["label"], "kind": data["kind"]}
        if data["kind"] == "crop":
            node["threats"] = _threats(graph, node_id)
        nodes.append(node)
    keep = ("relation", "confidence", "claim", "source_name", "source_url", "reviewed")
    edges = [
        {"from": u, "to": v, **{k: d[k] for k in keep if k in d}}
        for u, v, d in graph.edges(data=True)
    ]
    hubs = [h["label"] for h in god_nodes(graph, top_n=5)]
    return {
        "nodes": nodes,
        "edges": edges,
        "hubs": hubs,
        "scans": [explain_scan(graph, s, scans, soil) for s in scans],
    }


def find_path(start, end):
    """Shortest chain of plant facts between two nodes, or None.

    Scans and soil readings are left out, so a chain is always made of sourced facts.
    """
    graph = build_graph([])
    if start not in graph or end not in graph:
        return None
    try:
        route = nx.shortest_path(graph.to_undirected(as_view=True), start, end)
    except nx.NetworkXNoPath:
        return None
    hops = []
    for a, b in zip(route, route[1:]):
        src, dst = (a, b) if graph.has_edge(a, b) else (b, a)
        data = graph.edges[src, dst]
        hops.append({"from": src, "to": dst, "from_label": _label(graph, src), "to_label": _label(graph, dst),
                     "relation": data["relation"], "claim": data["claim"],
                     "source_name": data["source_name"], "source_url": data["source_url"]})
    return {"nodes": route, "hops": hops}


def record_scan(kind, result):
    """Save a scan and refresh graph.json. A graph problem must not lose the scan result."""
    try:
        save_scan(kind, result)
        export_graph(build_graph(scan_history()))
    except Exception as exc:
        print(f"[plant_graph] Could not update the plant graph: {exc}")
