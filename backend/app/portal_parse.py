"""Parse attendance tables copied from the Kaushal portal.

Parsing accepts only cells that are present. Missing dates are not created.
"""

from __future__ import annotations

import re
from typing import Optional

from .calculator import parse_clock, parse_date
from .matching import clean_id, clean_text

SUMMARY_HEADERS = {
    "sr no": "sr_no",
    "s no": "sr_no",
    "sno": "sr_no",
    "date": "date",
    "attendance date": "date",
    "number of candidates enrolled": "enrolled",
    "no of candidates enrolled": "enrolled",
    "candidates enrolled": "enrolled",
    "enrolled": "enrolled",
    "present": "present",
    "half day": "half_day",
    "halfday": "half_day",
    "absent": "absent",
    "rf attendance": "rf",
    "rf": "rf",
    "ojt attendance": "ojt",
    "ojt": "ojt",
    "logbook status": "logbook",
    "log book status": "logbook",
}

DETAIL_HEADERS = {
    "sr no": "sr_no",
    "s no": "sr_no",
    "candidate id": "candidate_id",
    "kp id": "candidate_id",
    "kpid": "candidate_id",
    "kaushal panjee id": "candidate_id",
    "candidate name": "name",
    "attendance id": "attendance_id",
    "device type": "device_type",
    "attendance date": "attendance_date",
    "date": "attendance_date",
    "in time": "in_time",
    "in device id": "in_device_id",
    "out time": "out_time",
    "out device id": "out_device_id",
}

# Candidate Attendance Report (by KP Id / Candidate ID) — punch history table.
CANDIDATE_PUNCH_HEADERS = {
    "sr no": "sr_no",
    "s no": "sr_no",
    "candidate id": "candidate_id",
    "kp id": "candidate_id",
    "kpid": "candidate_id",
    "kaushal panjee id": "candidate_id",
    "attendance id": "attendance_id",
    "batch reg no": "batch_reg_no",
    "batch registration number": "batch_reg_no",
    "consume date": "consume_date",
    "log date": "log_date",
    "attendance date": "consume_date",
    "date": "consume_date",
    "in time": "in_time",
    "in device id": "in_device_id",
    "out time": "out_time",
    "out device id": "out_device_id",
    "latitude": "latitude",
    "longitude": "longitude",
    "location": "location",
    "center name": "location",
    "centre name": "location",
    "location center name": "location",
}


def norm_header(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", " ", clean_text(value).lower()).strip()


def header_map(headers: list[object], catalog: dict[str, str]) -> dict[int, str]:
    mapping: dict[int, str] = {}
    used: set[str] = set()
    for index, header in enumerate(headers):
        key = catalog.get(norm_header(header))
        if key and key not in used:
            mapping[index] = key
            used.add(key)
    return mapping


def parse_count(value: object) -> Optional[int]:
    text = clean_text(value).replace(",", "")
    if not text:
        return None
    match = re.search(r"-?\d+", text)
    if not match:
        return None
    return int(match.group())


def _project(headers: list[object], row: list[object], mapping: dict[int, str]) -> dict:
    projected = {field: "" for field in mapping.values()}
    for index, field in mapping.items():
        if index < len(row):
            projected[field] = clean_text(row[index])
    return projected


def parse_summary_table(headers: list[object], rows: list[list[object]]) -> tuple[list[dict], list[str]]:
    mapping = header_map(headers, SUMMARY_HEADERS)
    warnings: list[str] = []
    if "date" not in mapping.values() or "present" not in mapping.values():
        return [], ["Summary table is missing Date or Present."]
    parsed: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        if not any(clean_text(cell) for cell in row):
            continue
        projected = _project(headers, row, mapping)
        day = parse_date(projected.get("date"))
        if day is None:
            warnings.append(f"Skipped a summary row with an unreadable date: {projected.get('date') or 'blank'}.")
            continue
        iso = day.isoformat()
        if iso in seen:
            warnings.append(f"Duplicate summary row for {iso} was ignored.")
            continue
        seen.add(iso)
        parsed.append(
            {
                "date": iso,
                "portal_date": projected.get("date") or iso,
                "sr_no": parse_count(projected.get("sr_no")),
                "enrolled": parse_count(projected.get("enrolled")),
                "present": parse_count(projected.get("present")),
                "half_day": parse_count(projected.get("half_day")),
                "absent": parse_count(projected.get("absent")),
                "rf": parse_count(projected.get("rf")),
                "ojt": parse_count(projected.get("ojt")),
                "logbook": projected.get("logbook") or None,
            }
        )
    return parsed, warnings


def parse_detail_table(
    headers: list[object],
    rows: list[list[object]],
    category: str,
) -> tuple[list[dict], list[str]]:
    mapping = header_map(headers, DETAIL_HEADERS)
    warnings: list[str] = []
    if "candidate_id" not in mapping.values() and "name" not in mapping.values():
        return [], [f"{category} detail table has no KP Id / Candidate Id column."]
    parsed: list[dict] = []
    for row in rows:
        if not any(clean_text(cell) for cell in row):
            continue
        projected = _project(headers, row, mapping)
        in_clock, in_invalid = parse_clock(projected.get("in_time"))
        out_clock, out_invalid = parse_clock(projected.get("out_time"))
        day = parse_date(projected.get("attendance_date"))
        parsed.append(
            {
                "category": category,
                "sr_no": parse_count(projected.get("sr_no")),
                "candidate_id": clean_id(projected.get("candidate_id")),
                "name": clean_text(projected.get("name")),
                "attendance_id": clean_id(projected.get("attendance_id")),
                "device_type": projected.get("device_type") or None,
                "attendance_date": day.isoformat() if day else None,
                "portal_attendance_date": projected.get("attendance_date") or None,
                "in_time": in_clock.strftime("%H:%M:%S") if in_clock else None,
                "out_time": out_clock.strftime("%H:%M:%S") if out_clock else None,
                "in_invalid": in_invalid,
                "out_invalid": out_invalid,
                "in_device_id": projected.get("in_device_id") or None,
                "out_device_id": projected.get("out_device_id") or None,
            }
        )
    return parsed, warnings


def detail_key(row: dict) -> tuple:
    return (
        row.get("candidate_id") or "",
        row.get("name") or "",
        row.get("in_time") or "",
        row.get("out_time") or "",
        row.get("in_device_id") or "",
        row.get("out_device_id") or "",
        row.get("category") or "",
        row.get("sr_no") if row.get("sr_no") is not None else "",
    )


def parse_candidate_punch_table(
    headers: list[object],
    rows: list[list[object]],
) -> tuple[list[dict], list[str]]:
    """Parse the KP Id / Candidate ID attendance report (Consume Date + In/Out punches)."""
    mapping = header_map(headers, CANDIDATE_PUNCH_HEADERS)
    warnings: list[str] = []
    fields = set(mapping.values())
    if "candidate_id" not in fields:
        return [], ["Candidate punch table has no KP Id / Candidate ID column."]
    if "consume_date" not in fields and "in_time" not in fields:
        return [], ["Candidate punch table has no Consume Date or In Time column."]
    parsed: list[dict] = []
    for row in rows:
        if not any(clean_text(cell) for cell in row):
            continue
        projected = _project(headers, row, mapping)
        day = (
            parse_date(projected.get("consume_date"))
            or parse_date(projected.get("log_date"))
            or parse_date(projected.get("in_time"))
        )
        in_clock, in_invalid = parse_clock(projected.get("in_time"))
        out_clock, out_invalid = parse_clock(projected.get("out_time"))
        if day is None and not in_clock and not out_clock:
            warnings.append(
                f"Skipped a punch row with no readable date or time: {projected.get('consume_date') or 'blank'}."
            )
            continue
        parsed.append(
            {
                "sr_no": parse_count(projected.get("sr_no")),
                "candidate_id": clean_id(projected.get("candidate_id")),
                "attendance_id": clean_id(projected.get("attendance_id")),
                "batch_reg_no": clean_text(projected.get("batch_reg_no")) or None,
                "attendance_date": day.isoformat() if day else None,
                "portal_attendance_date": projected.get("consume_date") or projected.get("log_date") or None,
                "consume_date": day.isoformat() if day else None,
                "log_date": (parse_date(projected.get("log_date")).isoformat() if parse_date(projected.get("log_date")) else None),
                "in_time": in_clock.strftime("%H:%M:%S") if in_clock else None,
                "out_time": out_clock.strftime("%H:%M:%S") if out_clock else None,
                "in_invalid": in_invalid,
                "out_invalid": out_invalid,
                "in_device_id": projected.get("in_device_id") or None,
                "out_device_id": projected.get("out_device_id") or None,
                "latitude": projected.get("latitude") or None,
                "longitude": projected.get("longitude") or None,
                "location": projected.get("location") or None,
                "device_type": None,
                "name": "",
            }
        )
    return parsed, warnings


def parse_candidate_punch_excel(path: object) -> tuple[list[dict], list[str]]:
    """Parse a portal 'Download Excel' file from the Candidate ID report.

    Kaushal files often start with a title row ("Candidate Attendance Report")
    before the real header row, so we locate the header by column names.
    """
    import pandas as pd

    frame = pd.read_excel(path, dtype=str, header=None)
    frame = frame.fillna("")
    matrix = frame.astype(str).values.tolist()
    if not matrix:
        return [], ["Excel file is empty."]

    header_index = _find_candidate_punch_header_row(matrix)
    if header_index is None:
        # Fallback: first row as headers (older flat exports).
        headers = [str(cell) for cell in matrix[0]]
        rows = matrix[1:]
        return parse_candidate_punch_table(headers, rows)

    headers = [str(cell) for cell in matrix[header_index]]
    rows = matrix[header_index + 1 :]
    return parse_candidate_punch_table(headers, rows)


def _find_candidate_punch_header_row(matrix: list[list[object]]) -> Optional[int]:
    """Return the row index that looks like the Candidate Attendance header."""
    best_index: Optional[int] = None
    best_score = 0
    for index, row in enumerate(matrix[:30]):
        mapping = header_map(row, CANDIDATE_PUNCH_HEADERS)
        fields = set(mapping.values())
        score = len(fields)
        has_id = "candidate_id" in fields
        has_day = "consume_date" in fields or "in_time" in fields or "log_date" in fields
        if has_id and has_day and score > best_score:
            best_index = index
            best_score = score
    return best_index


def _portal_norm(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", " ", clean_text(value).casefold()).strip()


def _portal_compact(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "", clean_text(value).casefold())


def _portal_hay(row: dict, fields: tuple[str, ...]) -> str:
    if fields:
        named = " ".join(str(row.get(field) or "") for field in fields)
        if clean_text(named):
            return named
    parts = []
    for value in row.values():
        if isinstance(value, str):
            parts.append(value)
    return " ".join(parts)


def pick_portal_row(rows: list[dict], wanted: object, *fields: str) -> Optional[dict]:
    """Pick the one portal dropdown row that matches a stored filter value.

    Punctuation is ignored, so KKERDS-ONGOLE matches K.K.E.R.D.S Ongole.
    A tie returns None so the caller can stop instead of guessing a batch.
    """
    target = _portal_norm(wanted)
    compact_target = _portal_compact(wanted)
    if not target or not rows:
        return None
    target_tokens = target.split()
    scored: list[tuple[int, dict]] = []
    for row in rows:
        hay = _portal_norm(_portal_hay(row, fields))
        if not hay:
            continue
        compact_hay = _portal_compact(hay)
        if hay == target or (compact_target and compact_hay == compact_target):
            score = 200
        elif target in hay or hay in target or (compact_target and compact_target in compact_hay):
            score = 150
        elif all(token in set(hay.split()) for token in target_tokens):
            score = 100
        else:
            continue
        scored.append((score, row))
    if not scored:
        return None
    best = max(score for score, _row in scored)
    winners = [row for score, row in scored if score == best]
    if len(winners) == 1:
        return winners[0]
    prefixed = []
    for row in winners:
        hay = _portal_norm(_portal_hay(row, fields))
        if hay.startswith(target) or _portal_compact(hay).startswith(_portal_compact(wanted)):
            prefixed.append((len(hay), row))
    if len(prefixed) == 1:
        return prefixed[0][1]
    if prefixed:
        prefixed.sort(key=lambda item: item[0])
        if prefixed[0][0] < prefixed[1][0]:
            return prefixed[0][1]
    return None


def summaries_from_report_api(rows: list[dict]) -> tuple[list[dict], list[str]]:
    """Map getBatchList rows onto the date summary the sync already stores."""
    warnings: list[str] = []
    parsed: list[dict] = []
    seen: set[str] = set()
    for row in rows:
        day = parse_date(row.get("log_date"))
        if day is None:
            warnings.append(f"Skipped a report row with an unreadable date: {row.get('log_date') or 'blank'}.")
            continue
        iso = day.isoformat()
        if iso in seen:
            warnings.append(f"Duplicate report row for {iso} was ignored.")
            continue
        seen.add(iso)
        flag = clean_text(row.get("is_log_fill")).upper()
        if flag == "Y":
            logbook = "Completed"
        elif flag == "N":
            logbook = "Not Completed"
        else:
            logbook = clean_text(row.get("is_log_fill")) or None
        parsed.append(
            {
                "date": iso,
                "portal_date": clean_text(row.get("log_date")) or iso,
                "log_date": clean_text(row.get("log_date")) or iso,
                "portal_batch_id": row.get("batch_id"),
                "sr_no": None,
                "enrolled": parse_count(row.get("candidate_enrolled")),
                "present": parse_count(row.get("present_no")),
                "half_day": parse_count(row.get("half_day")),
                "absent": parse_count(row.get("absent_no")),
                "rf": parse_count(row.get("rf_attendance")),
                "ojt": parse_count(row.get("total_candiddate_ojt")),
                "logbook": logbook,
            }
        )
    return parsed, warnings


def punches_from_candidate_details(rows: list[dict]) -> list[dict]:
    """Map candidateattendancedetailss rows onto punch rows.

    The Candidate Attendance Report form returns one row per in/out for the
    Candidate ID (or Attendance ID) that was submitted.
    """

    def first(row: dict, *keys: str) -> str:
        for key in keys:
            text = clean_text(row.get(key))
            if text:
                return text
        return ""

    punches = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        day = (
            parse_date(first(row, "consumedate", "consume_date", "logdate", "log_date"))
            or parse_date(first(row, "intime", "in_time"))
        )
        in_time = first(row, "intime", "in_time", "IN_TIME") or None
        out_time = first(row, "outtime", "out_time", "OUT_TIME") or None
        if day is None and not in_time and not out_time:
            continue
        punches.append(
            {
                "candidate_id": clean_id(first(row, "candidateid", "candidateId", "candidate_id", "org_emp_code")),
                "attendance_id": clean_id(first(row, "attendanceid", "attendanceId", "attendance_id", "emp_id")) or None,
                "name": first(row, "candidatename", "candidate_name", "candidateName", "name"),
                "batch_reg_no": first(row, "batchregno", "batch_reg_no", "batchRegNo") or None,
                "attendance_date": day.isoformat() if day else None,
                "portal_attendance_date": first(row, "consumedate", "logdate") or None,
                "in_time": in_time,
                "out_time": out_time,
                "in_invalid": False,
                "out_invalid": False,
                "in_device_id": first(row, "indeviceid", "in_device_id") or None,
                "out_device_id": first(row, "outdeviceid", "out_device_id") or None,
            }
        )
    return punches


def present_rows_from_report_api(rows: list[dict], day_iso: str) -> list[dict]:
    """Map getPresentCandidates rows onto reconcile detail rows."""

    def first(row: dict, *keys: str) -> str:
        for key in keys:
            text = clean_text(row.get(key))
            if text:
                return text
        return ""

    details = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        details.append(
            {
                "category": "present",
                "candidate_id": first(row, "org_emp_code", "candidate_id", "kp_id"),
                "name": first(row, "candidate_name", "name"),
                "attendance_id": first(row, "emp_id", "attendance_id") or None,
                "device_type": first(row, "device_type") or None,
                "attendance_date": day_iso,
                "portal_attendance_date": day_iso,
                "in_time": first(row, "IN_TIME", "in_time") or None,
                "out_time": first(row, "OUT_TIME", "out_time") or None,
                "in_invalid": False,
                "out_invalid": False,
                "in_device_id": first(row, "in_device_id", "IN_DEVICE_ID") or None,
                "out_device_id": first(row, "OUT_DEVICE_ID", "out_device_id") or None,
            }
        )
    return details
