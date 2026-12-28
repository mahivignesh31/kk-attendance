"""Server-calculated assessment attendance, refreshed from an authenticated report."""

from decimal import Decimal, InvalidOperation

from .calculator import now_iso
from .db import get_json, set_json


def parse_assessment_attendance(rows: object, portal_batch_id: str) -> dict[str, float]:
    if not isinstance(rows, list) or not rows:
        raise ValueError("Kaushal returned no assessment attendance rows.")
    percentages = {}
    for row in rows:
        if not isinstance(row, dict) or str(row.get("batchId")) != str(portal_batch_id):
            raise ValueError("Kaushal returned attendance for a different batch.")
        candidate_id = str(row.get("candidateId") or "").strip()
        value = row.get("attendancePercentage")
        if not candidate_id or isinstance(value, bool) or value is None:
            raise ValueError("Kaushal returned an incomplete attendance percentage.")
        try:
            percent = Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError("Kaushal returned an invalid attendance percentage.") from exc
        if not percent.is_finite() or not 0 <= percent <= 100:
            raise ValueError("Kaushal returned an invalid attendance percentage.")
        if candidate_id in percentages:
            raise ValueError("Kaushal returned duplicate candidate attendance percentages.")
        percentages[candidate_id] = float(percent)
    return percentages


def save_assessment_attendance(conn, batch_code: str, portal_batch_id: str, rows: object) -> int:
    percentages = parse_assessment_attendance(rows, portal_batch_id)
    set_json(conn, f"assessment_attendance:{batch_code}", {
        "percentages": percentages,
        "portal_batch_id": str(portal_batch_id),
        "fetched_at": now_iso(),
        "source": "kaushal_assessment_api",
    })
    return len(percentages)


def assessment_attendance(conn, batch_code: str, candidates: list[dict]) -> dict:
    snapshot = get_json(conn, f"assessment_attendance:{batch_code}") or {}
    percentages = snapshot.get("percentages") or {}
    rows = [{
        "id": candidate["id"], "name": candidate["name"], "candidate_id": candidate["candidate_id"],
        "percent": percentages.get(str(candidate["candidate_id"])),
    } for candidate in candidates]
    rows.sort(key=lambda row: row["name"].casefold())
    return {
        "candidates": rows, "fetched_at": snapshot.get("fetched_at"),
        "matched_count": sum(row["percent"] is not None for row in rows),
    }
