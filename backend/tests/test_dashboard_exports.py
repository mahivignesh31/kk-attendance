from io import BytesIO

import pytest
from openpyxl import load_workbook

from app.attendance_exports import dashboard_report_sheets
from app.exporter import workbook_response


@pytest.fixture
def dashboard_data():
    return {
        "batch": {"batch_code": "BATCH-1", "training_center": "KKERDS-ONGOLE", "expected_end_date": "2027-02-07"},
        "planned_report_date": "2026-12-28",
        "portal_attendance": {"fetched_at": "2026-12-28T22:00:00+05:30", "candidates": [
            {"name": "Candidate", "candidate_id": "001", "percent": 73},
            {"name": "Missing", "candidate_id": "002", "percent": None},
        ]},
        "planned_attendance": [{
            "name": "Candidate", "candidate_id": "001", "credited_classroom_days": 41,
            "planned_classroom_days": 64, "planned_classroom_percent": 64.06,
            "planned_days_to_threshold": 7, "planned_threshold": 75,
        }],
        "attendance_projection": {"available": True, "end_date": "2027-01-19", "threshold": 75, "candidates": [{
            "name": "Candidate", "candidate_id": "001", "credited_days": 41, "planned_days": 64,
            "days_needed": 7, "remaining_days": 16, "maximum_percent": 89.06,
            "shortfall_days": 0, "target_reached": False, "can_reach": True,
        }]},
    }


def test_combined_workbook_keeps_all_reports_and_numeric_percentages(dashboard_data):
    book = load_workbook(workbook_response(dashboard_report_sheets(dashboard_data)))
    assert book.sheetnames == ["Portal Attendance", "Planned Attendance", "Days Needed", "Report Details"]
    portal = book["Portal Attendance"]
    assert portal["B2"].value == "001"
    assert portal["C2"].value == 73
    assert portal["C2"].number_format == "0.00"
    assert portal["C3"].value is None
    assert portal["D3"].value == "Not returned by portal"
    planned = book["Planned Attendance"]
    assert planned["E2"].value == 64.06
    assert planned["F2"].value == 7
    projection = book["Days Needed"]
    assert projection["E2"].value == 7
    assert projection["F2"].value == 16
    assert projection["G2"].value == 89.06
    assert projection["I2"].value == "Yes"
    assert book["Report Details"]["C2"].value == "2026-12-28"


@pytest.mark.parametrize("report,sheet", [("portal", "Portal Attendance"), ("planned", "Planned Attendance"), ("projection", "Days Needed")])
def test_individual_report_includes_its_metadata(dashboard_data, report, sheet):
    assert [name for name, rows in dashboard_report_sheets(dashboard_data, report)] == [sheet, "Report Details"]


def test_missing_plan_and_invalid_report(dashboard_data):
    dashboard_data["attendance_projection"]["available"] = False
    rows = dashboard_report_sheets(dashboard_data, "projection")[0][1]
    assert "Set the batch end date" in rows[0]["Message"]
    with pytest.raises(ValueError):
        dashboard_report_sheets(dashboard_data, "unknown")


def test_download_endpoint_requires_login_and_preserves_report_date(tmp_path, monkeypatch, dashboard_data):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "exports.db"))
    monkeypatch.setenv("ATTENDANCE_SKIP_SEED", "1")
    from fastapi.testclient import TestClient
    from app.main import app

    selected_dates = []
    def report_data(conn, selected):
        selected_dates.append(selected)
        return dashboard_data
    monkeypatch.setattr("app.api.dashboard", report_data)
    with TestClient(app) as client:
        assert client.get("/api/export/dashboard-attendance").status_code == 401
        assert client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"}).status_code == 200
        response = client.get("/api/export/dashboard-attendance?report=projection&date=2026-12-28")
        assert response.status_code == 200
        assert "projection-attendance-BATCH-1.xlsx" in response.headers["content-disposition"]
        book = load_workbook(BytesIO(response.content))
        assert book.sheetnames == ["Days Needed", "Report Details"]
        assert selected_dates == ["2026-12-28"]
        assert client.get("/api/export/dashboard-attendance?report=invalid").status_code == 400
        assert client.get("/api/export/dashboard-attendance?date=bad").status_code == 400
