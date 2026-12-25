"""Run with: python -m unittest discover tests

Uses the real models on photos drawn in code, once in local mode and once in
hosted (Vercel) mode.
"""
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SCRIPT = textwrap.dedent("""
    import io, json, sys
    import cv2, numpy as np
    import app as web, scan_store, soil

    def photo(w=700, h=500, ext=".jpg"):
        image = np.full((h, w, 3), (40, 140, 60), np.uint8)
        cv2.circle(image, (w // 2, h // 2), h // 5, (30, 60, 110), -1)
        return cv2.imencode(ext, image)[1].tobytes()

    def send(client, url, data, name="leaf.jpg"):
        return client.post(url, data={"image": (io.BytesIO(data), name)}, content_type="multipart/form-data")

    a, b = web.app.test_client(), web.app.test_client()
    web.app.config["SESSION_COOKIE_SECURE"] = False  # the test client speaks plain http

    for page in ("/", "/pests", "/disease", "/soil", "/graph"):
        assert a.get(page).status_code == 200, page

    for url in ("/api/disease/analyze", "/api/pests/analyze"):
        r = send(a, url, photo())
        assert r.status_code == 200, r.text
        assert r.json["image"].startswith("data:image/jpeg;base64,")
        assert r.json["time"]
        bad = send(a, url, b"not a photo")
        assert (bad.status_code, "Could not read" in bad.json["error"]) == (400, True)
        assert a.post(url).status_code == 400

    big = send(a, "/api/disease/analyze", b"x" * (13 * 1024 * 1024))
    assert big.status_code == 413 and "too large" in big.json["error"], big.text
    assert a.get("/api/nothing").json["error"]
    assert a.get("/nothing").status_code == 404

    assert len(a.get("/api/graph").json["scans"]) == 2
    others = len(b.get("/api/graph").json["scans"])
    assert others == (0 if scan_store.HOSTED else 2), others
    assert a.get("/export/pdf").data.startswith(b"%PDF")
    assert "%" in a.get("/").text

    if scan_store.HOSTED:
        for _ in range(15):
            r = send(a, "/api/disease/analyze", photo(300, 300))
        cookie = max(len(h) for h in r.headers.getlist("Set-Cookie"))
        assert cookie < 4093, cookie
        assert len(a.get("/api/graph").json["scans"]) >= 5

    # every server must report the same simulated reading for the same moment
    assert soil.reading_at(1000001) == soil.reading_at(1000002)
    for t in range(0, 200000, 40):
        s = soil.reading_at(t)
        assert 15 <= s["moisture"] <= 90 and 0.1 <= s["salinity"] <= 4 and 4.5 <= s["ph"] <= 8.5, s
        assert 10 <= s["nitrogen"] <= 100 and 8 <= s["temperature"] <= 40 and 0 <= s["score"] <= 100, s
    print("OK")
""")


class AppTest(unittest.TestCase):
    def run_app(self, **env):
        with tempfile.TemporaryDirectory() as data:
            result = subprocess.run(
                [sys.executable, "-c", SCRIPT], cwd=ROOT, capture_output=True, text=True,
                env={**os.environ, "AURA_DATA_DIR": data, "PYTHONDONTWRITEBYTECODE": "1", **env},
            )
            self.assertEqual(result.stdout.strip().splitlines()[-1:], ["OK"], result.stderr[-3000:])
            return os.listdir(data) if os.path.isdir(data) else []

    def test_local(self):
        self.run_app(VERCEL="")

    def test_hosted(self):
        self.assertEqual(self.run_app(VERCEL="1"), [], "hosted mode must not write files")


if __name__ == "__main__":
    unittest.main()
