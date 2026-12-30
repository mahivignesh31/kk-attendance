"""New Ongole, Darsi, and KK Guntur batches use the same papers. Names print on the practical paper."""

import io
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize(
    "code,centre,folder_label,name",
    [
        ("BT26D099001", "KKERDS-ONGOLE", "KK Computers - Ongole", "Asha New Ongole"),
        ("BT26D099002", "SMSE-DARSI", "SMSE - Darsi", "Bala New Darsi"),
        ("BT26D099003", "KKERDS-GUNTUR", "KK Computers - Guntur", "Chitra New Guntur"),
    ],
)
def test_new_batch_gets_named_practical_paper(tmp_path, monkeypatch, code, centre, folder_label, name):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "named.db"))
    monkeypatch.setenv("ATTENDANCE_REMOTE_DISPLAY", "0")
    from app.auth import DEFAULT_ADMIN_PASSWORD, DEFAULT_ADMIN_USERNAME
    from app.db import init_db, set_json, transaction, upsert_batch
    from app.main import app

    init_db()
    batch = {
        "batch_code": code,
        "training_center": centre,
        "batch_start_date": "2026-11-20",
    }
    with transaction() as conn:
        batch_id = upsert_batch(conn, batch)
        conn.execute(
            """
            INSERT INTO candidates (candidate_id, name, batch_registration_number, batch_id, created_at, updated_at)
            VALUES (?, ?, ?, ?, datetime('now'), datetime('now'))
            """,
            ("2628990001", name, code, batch_id),
        )
        set_json(conn, "batch", batch)
    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={
            "username": DEFAULT_ADMIN_USERNAME, "password": DEFAULT_ADMIN_PASSWORD,
        }).status_code == 200
        listed = client.get("/api/assessments")
        assert listed.status_code == 200
        papers = listed.json()["papers"]
        assert papers
        assert papers[0]["centre"] == folder_label
        monthly = next(paper for paper in papers if paper["slug"] == "monthly-1")
        assert monthly["practical_ready"] is True
        pdf = client.get("/api/assessments/monthly-1")
        assert pdf.status_code == 200
        reader = PdfReader(io.BytesIO(pdf.content))
        text = reader.pages[0].extract_text() or ""
        assert name not in text
        assert code in text
        assert "Candidate Name: ______________________________" in text
        assert "Roll Number: ______________" in text
        assert "Test Date: ____________________" in text
        master = ROOT / "assessments" / {
            "KKERDS-ONGOLE": "kk-ongole/KK_Ongole_Broadband_Monthly_Test_1.pdf",
            "SMSE-DARSI": "smse-darsi/SMSE_Darsi_Broadband_Monthly_Test_1.pdf",
            "KKERDS-GUNTUR": "kk-guntur/KK_Guntur_MST_Monthly_Test_1.pdf",
        }[centre]
        assert len(reader.pages) == len(PdfReader(str(master)).pages)
        key = client.get("/api/assessments/monthly-1", params={"kind": "key"})
        assert key.status_code == 200
        key_text = PdfReader(io.BytesIO(key.content)).pages[0].extract_text() or ""
        assert name not in key_text
        assert code not in key_text
        practical = client.get("/api/assessments/practical/download", params={
            "kind": "practical-pdf-all", "test": "monthly-1",
        })
        assert practical.status_code == 200
        practical_text = PdfReader(io.BytesIO(practical.content)).pages[0].extract_text() or ""
        assert name in practical_text
        assert code in practical_text
        assert "Test Date: ____________________" in practical_text
        if centre == "KKERDS-GUNTUR":
            assert "washing machine" in practical_text.lower()
        else:
            assert "CAT6" in practical_text
    for folder in ("kk-ongole", "smse-darsi", "kk-guntur"):
        leftover = ROOT / "assessments" / folder / "named" / f"{code}_Monthly_Test_1.pdf"
        leftover.unlink(missing_ok=True)
        (ROOT / "assessments" / folder / "named" / f"{code}_Monthly_Test_1_batch.pdf").unlink(missing_ok=True)
        practical_dir = ROOT / "assessments" / folder / "records" / "Practical_PDF" / "monthly-1"
        (practical_dir / f"{code}_All_candidates.pdf").unlink(missing_ok=True)
        for leftover_pdf in practical_dir.glob(f"{code}_*.pdf"):
            leftover_pdf.unlink(missing_ok=True)
