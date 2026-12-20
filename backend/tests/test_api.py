import io
import os

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.database import SessionLocal
from app.models import Part, ReferenceImage

client = TestClient(app)
DATASET = os.path.expanduser("~/Documents/FYP/car parts")


def make_image_bytes(size=(300, 300), color=(120, 120, 120), fmt="JPEG"):
    """Build a small test image in memory."""
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format=fmt)
    buf.seek(0)
    return buf


# ---------- API tests ----------

def test_health_endpoint():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_valid_image_returns_best_match_and_five_matches():
    r = client.post("/identify", files=[("files", ("part.jpg", make_image_bytes(), "image/jpeg"))])
    assert r.status_code == 200
    data = r.json()
    assert data["images_received"] == 1
    assert "best_match" in data
    assert len(data["matches"]) == 5
    assert data["best_match"]["part_name"]


def test_scores_are_sorted_high_to_low():
    r = client.post("/identify", files=[("files", ("part.jpg", make_image_bytes(), "image/jpeg"))])
    scores = [m["score"] for m in r.json()["matches"]]
    assert scores == sorted(scores, reverse=True)


def test_multiple_images_in_one_request():
    files = [
        ("files", ("a.jpg", make_image_bytes(color=(200, 50, 50)), "image/jpeg")),
        ("files", ("b.jpg", make_image_bytes(color=(50, 200, 50)), "image/jpeg")),
    ]
    r = client.post("/identify", files=files)
    assert r.status_code == 200
    assert r.json()["images_received"] == 2


def test_invalid_file_is_rejected():  # T2
    files = [("files", ("notes.txt", io.BytesIO(b"this is not an image"), "text/plain"))]
    r = client.post("/identify", files=files)
    assert r.status_code == 400
    assert "not a valid image" in r.json()["detail"]


def test_large_image_is_handled():  # T3
    big = make_image_bytes(size=(4000, 3000))
    r = client.post("/identify", files=[("files", ("big.jpg", big, "image/jpeg"))])
    assert r.status_code == 200
    assert len(r.json()["matches"]) == 5


def test_request_without_files_is_rejected():
    r = client.post("/identify")
    assert r.status_code == 422


def test_known_oil_filter_photo_is_in_top_five():  # T5
    folder = os.path.join(DATASET, "test", "OIL FILTER")
    if not os.path.isdir(folder):
        pytest.skip("dataset folder not found")
    name = sorted(os.listdir(folder))[0]
    with open(os.path.join(folder, name), "rb") as f:
        r = client.post("/identify", files=[("files", (name, f, "image/jpeg"))])
    assert r.status_code == 200
    names = [m["part_name"] for m in r.json()["matches"]]
    assert "Oil Filter" in names


# ---------- Database tests ----------

def test_database_has_40_parts():
    db = SessionLocal()
    try:
        assert db.query(Part).count() == 40
    finally:
        db.close()


def test_database_has_all_reference_images():
    db = SessionLocal()
    try:
        assert db.query(ReferenceImage).count() == 6917
    finally:
        db.close()


def test_part_lookup_by_id():  # T6
    db = SessionLocal()
    try:
        part = db.query(Part).filter(Part.part_id == 23).first()
        assert part is not None
        assert part.part_name == "Oil Filter"
        assert part.part_number == "AP-023"
    finally:
        db.close()
