"""Guntur MST papers must stay specific to each centre and batch."""

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    "code,centre,allowed,label,sanction",
    [
        ("BT26D024414", "SMSE GUNTUR", True, "SMSE - Guntur", "SO26D021934"),
        ("BT26D024414", "KKERDS-GUNTUR", False, "", ""),
        ("BT26D023707", "KKERDS-GUNTUR", True, "KK Computers - Guntur", "SO26D021931"),
        ("BT26D023737", "KKERDS-GUNTUR", True, "KK Computers - Guntur", "SO26D021931"),
        ("BT26D024402", "KKERDS-GUNTUR", True, "KK Computers - Guntur", "SO26D021931"),
    ],
)
def test_guntur_mst_papers_and_access(tmp_path, monkeypatch, code, centre, allowed, label, sanction):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "assessments.db"))
    monkeypatch.setenv("ATTENDANCE_REMOTE_DISPLAY", "0")
    from app.auth import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
    from app.db import init_db, set_json, transaction, upsert_batch
    from app.main import app

    init_db()
    batch = {
        "batch_code": code,
        "training_center": centre,
        "sanction_order": sanction,
        "batch_start_date": "2026-11-20",
    }
    with transaction() as conn:
        upsert_batch(conn, batch)
        set_json(conn, "batch", batch)
    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={
            "username": DEFAULT_ADMIN_USERNAME, "password": DEFAULT_ADMIN_PASSWORD,
        }).status_code == 200
        response = client.get("/api/assessments")
        if not allowed:
            assert response.status_code == 403
            return
        assert response.status_code == 200
        papers = response.json()["papers"]
        assert len(papers) == 7
        for paper in papers:
            assert paper["ready"]
            assert paper["centre"] == label
            assert paper["sanction_order"] == sanction
            assert paper["trade"] == "Multi Skill Technician - Consumer Durables"
            for url in (paper["paper_url"], paper["key_url"]):
                pdf = client.get(url)
                assert pdf.status_code == 200
                assert pdf.content.startswith(b"%PDF")
        for test in ("monthly-1", "monthly-2", "monthly-3", "prefinal"):
            pdf = client.get("/api/assessments/practical/download", params={
                "kind": "practical-pdf-all", "test": test,
            })
            assert pdf.status_code == 200
            assert pdf.content.startswith(b"%PDF")
        questions = client.get("/api/assessments/monthly-1/questions")
        assert questions.status_code == 200
        assert "course admission" in questions.json()["it_practical"][0]["question"]
        monthly3 = client.get("/api/assessments/monthly-3/questions").json()
        assert len(monthly3["domain_practical"]) == 1
        assert len(monthly3["domain_practical"][0]["observations"]) == 5
        assert len(monthly3["domain_practical"][0]["points"]) == 5
        theory = len(monthly3["domain_mcq"]) + 10 * len(monthly3["domain_desc"])
        assert theory == 75
        assert theory + 25 == 100
        assert len(monthly3["it"]) * 0.5 + len(monthly3["it_true_false"]) + 25 == 50


def test_smse_guntur_eca_papers(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "assessments.db"))
    monkeypatch.setenv("ATTENDANCE_REMOTE_DISPLAY", "0")
    from app.auth import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
    from app.db import init_db, set_json, transaction, upsert_batch
    from app.main import app

    init_db()
    batch = {
        "batch_code": "BT26D024431",
        "training_center": "SMSE GUNTUR",
        "sanction_order": "SO26D021936",
        "batch_start_date": "2026-11-20",
    }
    with transaction() as conn:
        upsert_batch(conn, batch)
        set_json(conn, "batch", batch)
    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={
            "username": DEFAULT_ADMIN_USERNAME, "password": DEFAULT_ADMIN_PASSWORD,
        }).status_code == 200
        response = client.get("/api/assessments")
        assert response.status_code == 200
        papers = response.json()["papers"]
        assert len(papers) == 8
        assert sum(paper["slug"].startswith("fortnightly") for paper in papers) == 4
        for paper in papers:
            assert paper["ready"]
            assert paper["centre"] == "SMSE - Guntur"
            assert paper["sanction_order"] == "SO26D021936"
            assert paper["trade"] == "Emergency Care Assistant"
            for url in (paper["paper_url"], paper["key_url"]):
                pdf = client.get(url)
                assert pdf.status_code == 200
                assert pdf.content.startswith(b"%PDF")
        for test in ("monthly-1", "monthly-2", "monthly-3", "prefinal"):
            pdf = client.get("/api/assessments/practical/download", params={
                "kind": "practical-pdf-all", "test": test,
            })
            assert pdf.status_code == 200
            assert pdf.content.startswith(b"%PDF")
            questions = client.get(f"/api/assessments/{test}/questions").json()
            practical = questions["domain_practical"][0]
            assert len(practical["observations"]) == 5
            assert len(practical["points"]) == 5
        fortnightly = client.get("/api/assessments/fortnightly-4/questions").json()
        assert "poisoning" in fortnightly["domain_desc"][0]["question"]
