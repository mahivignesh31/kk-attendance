import pytest

from app.portal_attendance import assessment_attendance, parse_assessment_attendance, save_assessment_attendance


def test_server_values_refresh_by_candidate_id_without_local_recalculation(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "assessment.db"))
    from app.db import init_db, transaction

    init_db()
    candidates = [
        {"id": 1, "candidate_id": "001", "name": "One"},
        {"id": 2, "candidate_id": "002", "name": "Two"},
        {"id": 3, "candidate_id": "003", "name": "Missing"},
    ]
    rows = [
        {"batchId": 12, "candidateId": "001", "attendancePercentage": 73},
        {"batchId": 12, "candidateId": "002", "attendancePercentage": 0},
    ]
    with transaction() as conn:
        assert save_assessment_attendance(conn, "BATCH", "12", rows) == 2
        result = assessment_attendance(conn, "BATCH", candidates)
        assert result["matched_count"] == 2
        assert {r["candidate_id"]: r["percent"] for r in result["candidates"]} == {"001": 73, "002": 0, "003": None}
        rows[0]["attendancePercentage"] = 76
        save_assessment_attendance(conn, "BATCH", "12", rows)
        assert next(r for r in assessment_attendance(conn, "BATCH", candidates)["candidates"] if r["candidate_id"] == "001")["percent"] == 76
        assert assessment_attendance(conn, "OTHER", candidates)["matched_count"] == 0
        with pytest.raises(ValueError):
            save_assessment_attendance(conn, "BATCH", "99", rows)
        assert assessment_attendance(conn, "BATCH", candidates)["matched_count"] == 2


@pytest.mark.parametrize("value", [None, True, -1, 101, "NaN", "Infinity", "bad"])
def test_invalid_server_percentages_are_rejected(value):
    with pytest.raises(ValueError):
        parse_assessment_attendance([{"batchId": 12, "candidateId": "001", "attendancePercentage": value}], "12")


def test_portal_client_reads_assessment_without_submitting(monkeypatch):
    from app.portal import PortalClient

    client = PortalClient(None)
    monkeypatch.setattr(client, "_resolve_portal_batch_id", lambda batch: "12")
    calls = []
    rows = [{"batchId": 12, "candidateId": "001", "attendancePercentage": 73}]
    def get_many(urls):
        calls.extend(urls)
        return [{"status": 200, "data": rows}]
    monkeypatch.setattr(client, "_report_get_many", get_many)
    assert client.read_assessment_attendance({"batch_code": "BATCH"}) == ("12", rows)
    assert calls == ["https://kaushal.dord.gov.in/backendApi/rseti/getCandidateDetails/12"]


def test_ongole_batch_resolution_accepts_portal_spelling_and_rejects_ambiguity(monkeypatch):
    from app.portal import PortalClient, PortalError

    client = PortalClient(None)
    responses = {
        "getAttendanceStateList": [{"stateName": "ANDHRA PRADESH", "stateCode": "02"}],
        "getAttendancePIAList": [{"pia_name": "KK EDUCATIONAL", "prn": "PIA"}],
        "getSanctionOrder": [{"sanction_order_id": "SO"}],
        "getTrainingCenter": [
            {"trainingCenterName": "KKERS-ONGOLE", "id": 1},
            {"trainingCenterName": "KKERDS-NELLORE", "id": 2},
        ],
        "getBatch": [{"batch_reg_no": "BATCH", "batch_id": 12}],
    }
    monkeypatch.setattr(client, "_report_get", lambda path, params=None: responses[path])
    batch = {"state": "ANDHRA PRADESH", "pia": "KK EDUCATIONAL", "sanction_order": "SO", "training_center": "KKERDS-ONGOLE", "batch_code": "BATCH"}
    assert client._resolve_portal_batch_id(batch) == "12"
    responses["getTrainingCenter"].append({"trainingCenterName": "KKERS Ongole", "id": 3})
    with pytest.raises(PortalError):
        client._resolve_portal_batch_id(batch)
