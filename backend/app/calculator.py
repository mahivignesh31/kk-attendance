"""Local attendance-hour rules (DDU-GKY SOP SF 4.3E / SF 6.3B).

Classroom day status and attendance % use these SOP hour rules. Portal category
labels are stored for reference and warnings; they do not override SOP marks.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP
from typing import Iterable, Optional
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

STATUS_LABELS = {
    "full_day": "Present",
    "half_day": "Half Day",
    "absent": "Absent",
    "insufficient": "Insufficient Hours",
    "incomplete": "Incomplete Record",
    "not_verified": "Not Yet Verified",
    "before_enrollment": "Before Enrollment",
    "sunday": "Sunday",
    "future": "Future Date",
    "not_eligible": "Not Eligible",
}

OFFICIAL_LABELS = {
    "present": "Present",
    "half_day": "Half Day",
    "absent": "Absent",
    "rf": "RF Attendance",
    "ojt": "OJT Attendance",
    "mixed": "Multiple Categories",
    "unknown": "Unknown",
}

VERIFIED_STATUSES = {"full_day", "half_day", "absent", "insufficient"}
STATUS_WEIGHT = {"full_day": 1.0, "half_day": 0.5, "absent": 0.0, "insufficient": 0.0}

INACTIVE_WORDS = (
    "removed",
    "remove",
    "left",
    "drop",
    "dropped",
    "inactive",
    "cancel",
    "cancelled",
    "canceled",
    "terminated",
)

_EMPTY_TOKENS = {"", "-", "--", "na", "n/a", "null", "none", "nan", "nat"}
_TIME_FORMATS = ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p")
_DATE_FORMATS = (
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%d-%m-%Y",
    "%d/%m/%y",
    "%d-%m-%y",
    "%d %b %Y",
    "%d %B %Y",
    "%d-%b-%Y",
    "%d-%b-%y",
    "%d-%b-%Y",
    "%m/%d/%Y",
)


def now_ist() -> datetime:
    return datetime.now(IST)


def now_iso() -> str:
    return now_ist().isoformat(timespec="seconds")


def today_ist() -> date:
    return now_ist().date()


def parse_date(value: object) -> Optional[date]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if text.lower() in _EMPTY_TOKENS:
        return None
    head = text.replace("T", " ").split()[0].strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(head, fmt).date()
        except ValueError:
            continue
    try:
        serial = float(head)
    except ValueError:
        return None
    if 20000 < serial < 80000:
        return date(1899, 12, 30) + timedelta(days=int(serial))
    return None


def parse_clock(value: object) -> tuple[Optional[time], bool]:
    """Return (clock, invalid). Blank values are missing, not invalid."""
    if value is None:
        return None, False
    if isinstance(value, datetime):
        return value.time().replace(microsecond=0), False
    if isinstance(value, time):
        return value.replace(microsecond=0), False
    text = " ".join(str(value).strip().split())
    if text.lower() in _EMPTY_TOKENS:
        return None, False
    text = text.replace(".", ":").replace("T", " ")
    parts = text.split()
    meridiem = ""
    clock = parts[-1]
    if parts[-1].lower() in {"am", "pm"}:
        if len(parts) < 2:
            return None, True
        meridiem = parts[-1]
        clock = parts[-2]
    elif len(parts) >= 2 and re.search(r"\d", parts[-2]) and not re.search(r"\d", parts[-1]):
        return None, True
    candidate = f"{clock} {meridiem}".strip().upper()
    for fmt in _TIME_FORMATS:
        try:
            parsed = datetime.strptime(candidate, fmt).time()
            return parsed.replace(microsecond=0), False
        except ValueError:
            continue
    return None, True


def parse_time_value(value: object) -> Optional[time]:
    clock, invalid = parse_clock(value)
    if invalid:
        raise ValueError(f"Invalid time: {value}")
    if clock is None:
        raise ValueError("Time is required")
    return clock


def format_clock(value: Optional[str]) -> Optional[str]:
    clock, invalid = parse_clock(value)
    if invalid or clock is None:
        return None
    return clock.strftime("%H:%M:%S")


def format_minutes(minutes: Optional[int]) -> Optional[str]:
    if minutes is None:
        return None
    sign = "-" if minutes < 0 else ""
    minutes = abs(int(minutes))
    hours, mins = divmod(minutes, 60)
    return f"{sign}{hours}h {mins:02d}m"


def hours_decimal(minutes: Optional[int]) -> Optional[float]:
    if minutes is None:
        return None
    return round(minutes / 60, 2)


@dataclass(frozen=True)
class SessionSpan:
    in_time: Optional[time]
    out_time: Optional[time]
    invalid: bool = False


@dataclass(frozen=True)
class HourResult:
    elapsed_minutes: Optional[int]
    lunch_deduction_minutes: Optional[int]
    qualifying_minutes: Optional[int]
    calculated_status: str
    invalid_time: bool
    missing_checkout: bool
    grace_band: bool = False


def _as_time(value: str) -> time:
    clock = parse_time_value(value)
    assert clock is not None
    return clock


def merge_intervals(intervals: Iterable[tuple[datetime, datetime]]) -> list[tuple[datetime, datetime]]:
    cleaned = [(start, end) for start, end in intervals if end > start]
    cleaned.sort(key=lambda item: (item[0], item[1]))
    merged: list[list[datetime]] = []
    for start, end in cleaned:
        if not merged or start > merged[-1][1]:
            merged.append([start, end])
        elif end > merged[-1][1]:
            merged[-1][1] = end
    return [(start, end) for start, end in merged]


def _clock_minutes(start: time, end: time) -> int:
    span = datetime.combine(date(2000, 1, 1), end) - datetime.combine(date(2000, 1, 1), start)
    return int(span.total_seconds() // 60)


def sop_limits(shift_minutes: int) -> tuple[int, int, int]:
    """Return full-day minutes, absent-after minutes, and grace occasions in 15 days.

    SF 4.3E / SF 6.3B. A one-shift batch is longer than 4 hours. A double-shift
    batch is 4 hours or less. Fifteen minutes at either edge is condoned and is
    not one of these occasions. Lunch is not part of this table.
    """
    if shift_minutes > 240:
        return 60, 240, 2
    return 30, 120, 4


def sop_status(late_minutes: int, early_minutes: int, shift_minutes: int = 540) -> tuple[str, bool]:
    """Classify one day from lateness at the start and early leaving at the end."""
    deviation = max(late_minutes, early_minutes)
    full_limit, absent_after, _occasions = sop_limits(shift_minutes)
    if deviation <= 15:
        return "full_day", False
    if deviation <= full_limit:
        return "full_day", True
    if deviation <= absent_after:
        return "half_day", False
    return "absent", False


def grace_days_to_demote(days: Iterable[tuple[date, bool]], limit: int = 2) -> set[date]:
    """An occasion past the permitted count inside any 15 calendar days becomes a half day."""
    flagged = sorted(day for day, grace in days if grace)
    demoted: set[date] = set()
    for day in flagged:
        window_start = day - timedelta(days=14)
        if sum(1 for earlier in flagged if window_start <= earlier <= day) > limit:
            demoted.add(day)
    return demoted


def calculate_hours(
    day: date,
    sessions: Iterable[SessionSpan],
    *,
    lunch_start: time,
    lunch_end: time,
    full_day_hours: float,
    half_day_hours: float,
    clip_start: Optional[time] = None,
    clip_end: Optional[time] = None,
    schedule_start: Optional[time] = None,
    schedule_end: Optional[time] = None,
) -> HourResult:
    """One-shift SOP status from training start/end (lunch not subtracted).

    0–15 min late/early → full day (condoned, no grace)
    16–60 min → full day + 1 grace
    61–240 min → half day
    > 4 hours → absent
    A check-in without a check-out, or a check-out without a check-in, is absent.
    Out time 00:00:00 is a missing check-out, so that day is absent too.
    No punch on a class day → absent (handled by callers)
    """
    del lunch_start, lunch_end, full_day_hours, half_day_hours, clip_start, clip_end
    invalid = False
    missing = False
    lone_in: list[time] = []
    lone_out: list[time] = []
    intervals: list[tuple[datetime, datetime]] = []
    points: list[datetime] = []

    for session in sessions:
        if session.invalid:
            invalid = True
            continue
        out_time = session.out_time
        if out_time == time(0, 0):
            out_time = None
        if session.in_time and not out_time:
            missing = True
            lone_in.append(session.in_time)
            continue
        if out_time and not session.in_time:
            missing = True
            lone_out.append(out_time)
            continue
        if not session.in_time or not out_time:
            continue
        start = datetime.combine(day, session.in_time)
        end = datetime.combine(day, out_time)
        if end < start:
            invalid = True
            continue
        if end == start:
            points.append(start)
            continue
        intervals.append((start, end))

    shift_minutes = 540
    if schedule_start and schedule_end:
        shift_minutes = max(0, _clock_minutes(schedule_start, schedule_end))

    # One punch / midnight out: still score late/early against the timetable.
    if not intervals and not points:
        if not lone_in and not lone_out and not missing:
            return HourResult(None, 0, None, "incomplete", invalid, False, False)
        # SOP: both punches are required. A lone check-in or check-out is absent.
        return HourResult(None, 0, None, "absent", invalid, True, False)

    merged = merge_intervals(intervals)
    elapsed_seconds = sum(int((end - start).total_seconds()) for start, end in merged)
    elapsed_minutes = elapsed_seconds // 60
    starts = [start for start, _end in merged] + points
    ends = [end for _start, end in merged] + points
    if lone_in:
        starts.extend(datetime.combine(day, punch) for punch in lone_in)
        missing = True
    if lone_out:
        ends.extend(datetime.combine(day, punch) for punch in lone_out)
        missing = True
    if schedule_start is None or schedule_end is None:
        status, grace = "full_day", False
    else:
        first_in = min(starts)
        last_out = max(ends)
        late = max(0, int((first_in - datetime.combine(day, schedule_start)).total_seconds()) // 60)
        early = max(0, int((datetime.combine(day, schedule_end) - last_out).total_seconds()) // 60)
        status, grace = sop_status(late, early, shift_minutes)
    return HourResult(elapsed_minutes, 0, elapsed_minutes, status, invalid, missing, grace)


def rules_times(rules: dict) -> dict[str, time]:
    return {
        "training_start": _as_time(rules["training_start"]),
        "training_end": _as_time(rules["training_end"]),
        "lunch_start": _as_time(rules["lunch_start"]),
        "lunch_end": _as_time(rules["lunch_end"]),
    }


def scheduled_qualifying_minutes(rules: dict) -> int:
    clocks = rules_times(rules)
    start = datetime.combine(date(2000, 1, 1), clocks["training_start"])
    end = datetime.combine(date(2000, 1, 1), clocks["training_end"])
    if end <= start:
        return 0
    return int((end - start).total_seconds()) // 60


def validate_rules(rules: dict) -> dict:
    cleaned = dict(DEFAULT_RULES_FALLBACK)
    cleaned.update(rules or {})
    clocks = rules_times(cleaned)
    if clocks["training_end"] <= clocks["training_start"]:
        raise ValueError("Training end must be after training start.")
    if clocks["lunch_end"] <= clocks["lunch_start"]:
        raise ValueError("Lunch end must be after lunch start.")
    if not (clocks["training_start"] <= clocks["lunch_start"] < clocks["lunch_end"] <= clocks["training_end"]):
        raise ValueError("Lunch break must sit inside the training schedule.")
    full_hours = float(cleaned["full_day_hours"])
    half_hours = float(cleaned["half_day_hours"])
    if half_hours <= 0 or full_hours <= half_hours:
        raise ValueError("Full-day hours must be greater than half-day hours, and both must be positive.")
    threshold = float(cleaned["low_attendance_threshold"])
    if threshold < 0 or threshold > 100:
        raise ValueError("Low attendance threshold must be between 0 and 100.")
    cleaned["full_day_hours"] = full_hours
    cleaned["half_day_hours"] = half_hours
    cleaned["low_attendance_threshold"] = threshold
    cleaned["exclude_sundays"] = bool(cleaned["exclude_sundays"])
    cleaned["count_time_outside_schedule"] = bool(cleaned["count_time_outside_schedule"])
    for key in ("training_start", "training_end", "lunch_start", "lunch_end"):
        cleaned[key] = clocks[key].strftime("%H:%M")
    cleaned["scheduled_hours"] = round(scheduled_qualifying_minutes(cleaned) / 60, 2)
    return cleaned


# Local import avoided at class-body time; fallback mirrors config defaults.
DEFAULT_RULES_FALLBACK = {
    "training_start": "09:00",
    "training_end": "18:00",
    "lunch_start": "13:00",
    "lunch_end": "14:00",
    "full_day_hours": 6,
    "half_day_hours": 3,
    "exclude_sundays": True,
    "low_attendance_threshold": 75,
    "count_time_outside_schedule": True,
}


def is_inactive_status(status: Optional[str]) -> bool:
    text = (status or "").casefold()
    return any(word in text for word in INACTIVE_WORDS)


def enrollment_window(
    candidate: dict,
    batch_start: Optional[date],
) -> tuple[Optional[date], Optional[date]]:
    """Return (first eligible date, last eligible date).

    For an active candidate, Candidate Add/Remove Date is the addition date.
    For an inactive candidate, that same column is treated as the removal date
    and eligibility starts at the batch start.
    """
    marker = parse_date(candidate.get("add_remove_date"))
    if is_inactive_status(candidate.get("candidate_status")):
        return batch_start, marker
    return marker or batch_start, None


EXCLUDED_TRAINING_DAYS = {date(2026, 10, 19)}
# SMSE-DARSI BT26D023628 was closed on 20 Oct 2026. That day is left out like a Sunday.
# 25 Dec 2026 is also closed. The final classroom day is Saturday 26 Dec, day 64.
_CHRISTMAS_SANKRANTI = {
    date(2026, 12, 25), date(2026, 12, 26),
    date(2027, 1, 13), date(2027, 1, 14), date(2027, 1, 15),
}
BATCH_CLOSED_DAYS = {
    "BT26D023628": {date(2026, 10, 20), date(2026, 12, 25)},
    "BT26D023863": _CHRISTMAS_SANKRANTI,
    # KKERDS-GUNTUR batches.
    "BT26D023707": _CHRISTMAS_SANKRANTI,
    "BT26D023737": _CHRISTMAS_SANKRANTI,
    "BT26D024402": _CHRISTMAS_SANKRANTI,
    # SMSE GUNTUR batches.
    "BT26D024414": _CHRISTMAS_SANKRANTI,
    "BT26D024431": _CHRISTMAS_SANKRANTI,
    # SMSE-DARSI second batch.
    "BT26D024419": _CHRISTMAS_SANKRANTI,
}
BATCH_FINAL_DAY = {
    "BT26D023628": date(2026, 12, 26),
}
# Day 1 of this 64-day plan is 10 Oct 2026, so 21 Dec is day 60 and 26 Dec is day 64.
BATCH_PLAN_START = {
    "BT26D023628": date(2026, 10, 10),
}


def closed_training_days(batch_code: Optional[str] = None) -> set[date]:
    days = set(EXCLUDED_TRAINING_DAYS)
    code = (batch_code or "").strip()
    if code:
        days.update(BATCH_CLOSED_DAYS.get(code, ()))
    return days


def total_training_days(
    start: Optional[date],
    today: date,
    end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> list[date]:
    """Working days from the batch start through today, or through the batch end when sooner.

    Sundays and configured non-working days are excluded. Future dates are excluded.
    """
    if start is None or start > today:
        return []
    last = today if end is None or end > today else end
    if last < start:
        return []
    closed = closed_training_days(batch_code)
    days = [start + timedelta(days=offset) for offset in range((last - start).days + 1)]
    return [day for day in days if day.weekday() != 6 and day not in closed]


def batch_final_day(batch_code: Optional[str] = None) -> Optional[date]:
    return BATCH_FINAL_DAY.get((batch_code or "").strip())


def planned_day_number(day: date, batch_code: Optional[str] = None) -> Optional[int]:
    """Planned classroom day number for a batch that has a fixed final calendar."""
    code = (batch_code or "").strip()
    start = BATCH_PLAN_START.get(code)
    final = BATCH_FINAL_DAY.get(code)
    if start is None or final is None or day < start or day > final:
        return None
    if day.weekday() == 6 or day in closed_training_days(code):
        return None
    number = 0
    cursor = start
    while cursor <= day:
        if cursor.weekday() != 6 and cursor not in closed_training_days(code):
            number += 1
        cursor += timedelta(days=1)
    return number or None


def planned_training_days(
    start: Optional[date], batch_code: Optional[str] = None, count: int = 64
) -> list[date]:
    """The planned classroom dates (64 by default), retaining any configured batch calendar start."""
    code = (batch_code or "").strip()
    cursor = BATCH_PLAN_START.get(code, start)
    if cursor is None:
        return []
    closed = closed_training_days(code)
    days = []
    while len(days) < count:
        if cursor.weekday() != 6 and cursor not in closed:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def calculate_attendance(full_days: float, half_days: float, total_working_days: float) -> float:
    """Attendance % = ((full days + half days × 0.5) / class days) × 100.

    Rounded to the nearest whole number, the same way the Kaushal candidate
    list stores 81 and prints it as 81.00.
    """
    full = _non_negative(full_days)
    half = _non_negative(half_days)
    total = _non_negative(total_working_days)
    if total <= 0:
        return 0.0
    credits = min(full + half * Decimal("0.5"), total)
    return _percentage(credits, total)


def full_days_to_reach(credits: float, eligible_days: float, target_percent: float = 75) -> Optional[int]:
    """Full days still required so attendance reaches the target.

    Each future full day adds one credit and one class day:
    (credits + n) / (eligible + n) >= target.
    Returns None when there is no class day yet, the candidate is already
    at the target, or the target is 100% after a missed day.
    """
    eligible = _non_negative(eligible_days)
    if eligible <= 0:
        return None
    credit = min(_non_negative(credits), eligible)
    target = _non_negative(target_percent) / Decimal(100)
    if target <= 0 or credit / eligible >= target:
        return None
    if target >= 1:
        return None
    needed = (target * eligible - credit) / (Decimal(1) - target)
    if needed <= 0:
        return None
    return int(needed.to_integral_value(rounding=ROUND_CEILING))


def _non_negative(value: float) -> Decimal:
    try:
        number = Decimal(str(value))
    except Exception:
        return Decimal(0)
    if number.is_nan() or number < 0:
        return Decimal(0)
    return number


def _percentage(credits: Decimal, total: Decimal) -> float:
    percentage = (credits / total) * Decimal(100)
    whole = percentage.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return float(whole)


PLANNED_DAYS_NOT_SET = "Planned classroom days not set."


def parse_planned_classroom_days(value: object) -> Optional[int]:
    """Blank, or a positive whole number. Zero, fractions, and text are rejected."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("Planned classroom days must be a positive whole number.")
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return None
        if not text.isdigit():
            raise ValueError("Planned classroom days must be a positive whole number.")
        number = int(text)
    elif isinstance(value, int):
        number = value
    elif isinstance(value, float):
        if not value.is_integer():
            raise ValueError("Planned classroom days must be a positive whole number.")
        number = int(value)
    else:
        raise ValueError("Planned classroom days must be a positive whole number.")
    if number <= 0:
        raise ValueError("Planned classroom days must be a positive whole number.")
    return number


def format_day_count(value: Decimal) -> str:
    quantized = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    text = format(quantized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def is_ojt_attendance(record: Optional[dict]) -> bool:
    """True when the stored row is OJT attendance rather than a classroom day."""
    if not record:
        return False
    official = str(record.get("official_status") or "").strip().casefold()
    categories = {item.casefold() for item in _category_set(record)}
    if official == "ojt":
        return True
    return "ojt" in categories and not bool(categories & {"present", "half_day", "absent"})


def _portal_present_list(record: dict) -> bool:
    """True when Kaushal's present list included this classroom day.

    Hour recalculation rewrites the stored status, so a late arrival or an
    early exit can become half day or absent. The fetched present-list row
    stays in raw_json with category present, and that day counts as a full day.
    """
    raw = record.get("raw_json")
    if isinstance(raw, str):
        if not raw.strip():
            return False
        try:
            raw = json.loads(raw)
        except json.JSONDecodeError:
            return False
    rows = raw if isinstance(raw, list) else [raw]
    for row in rows:
        if isinstance(row, dict) and str(row.get("category") or "").strip().casefold() == "present":
            return True
    return False


def _classroom_punch_count(record: dict) -> int:
    """How many real punches this day has: check-in, check-out, or both.

    A blank clock, an invalid clock, and a 00:00 check-out are not a punch.
    """
    in_clock, in_invalid = parse_clock(record.get("in_time"))
    out_clock, out_invalid = parse_clock(record.get("out_time"))
    if out_clock == time(0, 0):
        out_clock = None
    count = 0
    if in_clock is not None and not in_invalid:
        count += 1
    if out_clock is not None and not out_invalid:
        count += 1
    return count


def classroom_day_credit(record: Optional[dict]) -> Decimal:
    """Credit for one classroom attendance row.

    Check-in and check-out together are one full day, even when the hour
    check marks the day half or absent. A check-in with no check-out is half
    a day, which is how Kaushal's percentage treats that day. A day on
    Kaushal's present list with no stored punch is one full day. A half day
    with no punch is 0.5. OJT and a day with no punch contribute nothing.
    """
    if not record or is_ojt_attendance(record):
        return Decimal(0)
    punches = _classroom_punch_count(record)
    if punches >= 2:
        return Decimal(1)
    if punches == 1:
        return Decimal("0.5")
    if _portal_present_list(record):
        return Decimal(1)
    _status, credit = _credit(record)
    if credit is None:
        return Decimal(0)
    return Decimal(str(credit))


def _record_candidate_key(record: dict):
    value = record.get("candidate_pk")
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return str(value)


def _is_classroom_date(
    day: date,
    *,
    enrollment: Optional[date] = None,
    removal: Optional[date] = None,
    batch_end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> bool:
    """Classroom dates follow the same calendar the attendance matrix already uses."""
    if day.weekday() == 6 or day in closed_training_days(batch_code):
        return False
    if batch_end and day > batch_end:
        return False
    if removal and day > removal:
        return False
    if enrollment and day < enrollment:
        return False
    return True


def credited_classroom_days(
    records: Iterable[dict],
    report_date: date,
    *,
    enrollment: Optional[date] = None,
    removal: Optional[date] = None,
    batch_end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> Decimal:
    """Classroom credit through the report date.

    Check-in and check-out together count as one full day even when local
    hours mark the day half or absent. A check-in with no check-out counts as
    half a day. A day Kaushal listed as present, with no stored punch, also
    counts as one full day. Each candidate and classroom date counts once. A
    later duplicate does not add another day. OJT rows, Sundays, and dates
    after the report date are left out. A day with no punch adds nothing.
    """
    chosen: dict[tuple, dict] = {}
    for record in records:
        if not isinstance(record, dict):
            continue
        day = parse_date(record.get("attendance_date"))
        if day is None or day > report_date or is_ojt_attendance(record):
            continue
        if not _is_classroom_date(
            day,
            enrollment=enrollment,
            removal=removal,
            batch_end=batch_end,
            batch_code=batch_code,
        ):
            continue
        key = (_record_candidate_key(record), day)
        if key in chosen:
            continue
        chosen[key] = record
    total = Decimal(0)
    for record in chosen.values():
        total += classroom_day_credit(record)
    return total


def planned_days_to_threshold(credited: Decimal, planned_days: int, target_percent: float = 75) -> int:
    """Full days still needed to reach the target share of the saved plan.

    The plan stays fixed, including future classroom days. A half credit
    rounds up to the next full day.
    """
    target_credits = (Decimal(str(target_percent)) / Decimal(100)) * Decimal(int(planned_days))
    shortfall = target_credits - credited
    if shortfall <= 0:
        return 0
    return int(shortfall.to_integral_value(rounding=ROUND_CEILING))


def planned_classroom_result(
    records: Iterable[dict],
    *,
    report_date: date,
    planned_days: Optional[int],
    enrollment: Optional[date] = None,
    removal: Optional[date] = None,
    batch_end: Optional[date] = None,
    target_percent: float = 75,
    batch_code: Optional[str] = None,
) -> dict:
    """Planned Classroom Attendance % for one candidate.

    Numerator is credited classroom days through the report date.
    Denominator is the batch's saved planned classroom days, including days
    that have not happened yet. This is not the official Kaushal percentage
    and it is not used for assessment eligibility.
    """
    report = report_date.isoformat() if isinstance(report_date, date) else None
    empty = {
        "planned_classroom_days": None,
        "credited_classroom_days": None,
        "planned_classroom_percent": None,
        "planned_classroom_summary": PLANNED_DAYS_NOT_SET,
        "planned_days_to_threshold": None,
        "planned_threshold": None,
        "planned_report_date": report,
    }
    if planned_days is None or int(planned_days) <= 0:
        return empty
    credited = credited_classroom_days(
        records,
        report_date,
        enrollment=enrollment,
        removal=removal,
        batch_end=batch_end,
        batch_code=batch_code,
    )
    percent = (credited / Decimal(int(planned_days))) * Decimal(100)
    percent = percent.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    credits_text = format_day_count(credited)
    return {
        "planned_classroom_days": int(planned_days),
        "credited_classroom_days": float(credited.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "planned_classroom_percent": float(percent),
        "planned_classroom_summary": (
            f"{credits_text} credited days / {int(planned_days)} planned classroom days."
        ),
        "planned_days_to_threshold": planned_days_to_threshold(credited, int(planned_days), target_percent),
        "planned_threshold": float(target_percent),
        "planned_report_date": report,
    }


def is_eligible_day(
    day: date,
    *,
    today: date,
    rules: dict,
    enrollment: Optional[date],
    removal: Optional[date],
) -> bool:
    if day > today:
        return False
    if rules.get("exclude_sundays", True) and day.weekday() == 6:
        return False
    if enrollment and day < enrollment:
        return False
    if removal and day > removal:
        return False
    return True


@dataclass
class AttendanceTotals:
    full_days: int = 0
    half_days: int = 0
    absent_days: int = 0
    insufficient_days: int = 0
    incomplete_days: int = 0
    unverified_days: int = 0
    eligible_days: int = 0
    verified_days: int = 0
    qualifying_minutes: int = 0
    attendance_credits: float = 0.0
    verified_percent: Optional[float] = None
    coverage_percent: Optional[float] = None
    days_to_threshold: Optional[int] = None

    def as_dict(self) -> dict:
        return {
            "full_days": self.full_days,
            "half_days": self.half_days,
            "absent_days": self.absent_days,
            "insufficient_days": self.insufficient_days,
            "incomplete_days": self.incomplete_days,
            "unverified_days": self.unverified_days,
            "eligible_days": self.eligible_days,
            "verified_days": self.verified_days,
            "qualifying_minutes": self.qualifying_minutes,
            "qualifying_hours": hours_decimal(self.qualifying_minutes),
            "qualifying_label": format_minutes(self.qualifying_minutes),
            "attendance_credits": self.attendance_credits,
            "verified_percent": self.verified_percent,
            "coverage_percent": self.coverage_percent,
            "days_to_threshold": self.days_to_threshold,
        }


def summarize_candidate(
    portal_days: Iterable[date],
    records_by_day: dict[date, dict],
    *,
    today: date,
    rules: dict,
    enrollment: Optional[date],
    removal: Optional[date],
    batch_end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> AttendanceTotals:
    """One attendance percentage for every screen.

    Attendance % = ((full days + half days × 0.5) / class days in the batch) × 100,
    rounded to the nearest whole number. The caller passes every weekday from
    the batch start through the batch end. Sundays, holidays, and future dates
    are excluded. A day before enrollment is absent. A class day with no punch
    is absent. A check-in without a check-out is a full day. Grace days stay
    full days. Today is left out until that day's attendance is finalized.
    """
    totals = AttendanceTotals()
    for day in portal_days:
        record = records_by_day.get(day)
        outcome = score_working_day(
            day,
            record,
            today=today,
            enrollment=enrollment,
            removal=removal,
            batch_end=batch_end,
            batch_code=batch_code,
        )
        if not outcome["include"]:
            if outcome["status"] == "incomplete":
                totals.incomplete_days += 1
            elif outcome["status"] == "not_verified":
                totals.unverified_days += 1
            continue
        totals.eligible_days += 1
        totals.verified_days += 1
        credit = outcome["credit"]
        totals.attendance_credits += credit
        status = outcome["status"]
        if status == "full_day":
            totals.full_days += 1
        elif status == "half_day":
            totals.half_days += 1
        elif status == "insufficient":
            totals.insufficient_days += 1
            totals.absent_days += 1
        else:
            totals.absent_days += 1
        minutes = (record or {}).get("qualifying_minutes")
        if isinstance(minutes, int):
            totals.qualifying_minutes += max(0, minutes)
    totals.verified_percent = (
        calculate_attendance(totals.full_days, totals.half_days, totals.eligible_days)
        if totals.eligible_days
        else None
    )
    totals.attendance_credits = float(totals.full_days + Decimal(totals.half_days) * Decimal("0.5"))
    try:
        threshold = float((rules or {}).get("low_attendance_threshold", 75))
    except (TypeError, ValueError):
        threshold = 75.0
    totals.days_to_threshold = full_days_to_reach(totals.attendance_credits, totals.eligible_days, threshold)
    if totals.verified_percent is not None and totals.verified_percent >= threshold:
        totals.days_to_threshold = None
    if totals.eligible_days:
        totals.coverage_percent = float(
            (Decimal(totals.verified_days) / Decimal(totals.eligible_days) * Decimal(100)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
        )
    else:
        totals.coverage_percent = 0.0
    return totals


def _calendar_block(
    day: date,
    *,
    today: date,
    enrollment: Optional[date],
    removal: Optional[date],
    batch_end: Optional[date],
    batch_code: Optional[str] = None,
) -> Optional[str]:
    if day > today:
        return "future"
    if batch_end and day > batch_end:
        return "not_eligible"
    if day.weekday() == 6:
        return "sunday"
    if day in closed_training_days(batch_code):
        return "not_eligible"
    del enrollment
    if removal and day > removal:
        return "not_eligible"
    return None


def _finalized(record: Optional[dict]) -> bool:
    if not record:
        return False
    official = record.get("official_status")
    status = record.get("calculated_status")
    if official in {"present", "half_day", "absent"}:
        return True
    return status in VERIFIED_STATUSES


def _unearned_full_day(record: dict) -> bool:
    """A stored full day with one punch, or out 00:00:00, did not earn the day.

    Newer syncs already store that case as absent. This catches rows saved
    while a missing check-out was still counted as a full day.
    """
    in_clock, in_invalid = parse_clock(record.get("in_time"))
    out_clock, out_invalid = parse_clock(record.get("out_time"))
    if in_invalid or out_invalid:
        return True
    if out_clock == time(0, 0):
        out_clock = None
    return (in_clock is None) != (out_clock is None)


def _category_set(record: dict) -> set[str]:
    raw = record.get("official_categories")
    if isinstance(raw, (list, tuple, set)):
        return {str(item) for item in raw}
    if not isinstance(raw, str) or not raw.strip():
        return set()
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        return set()
    if isinstance(parsed, list):
        return {str(item) for item in parsed}
    return set()


def _portal_credit(record: dict) -> Optional[tuple[str, float]]:
    """Fallback classroom mark from stored portal-style categories.

    Used only when SOP hours have not produced a calculated status yet.
    RF / OJT alone never count as a classroom present day.
    """
    official = record.get("official_status") or ""
    marks = _category_set(record)
    if not marks and official not in {"", "mixed", "unknown"}:
        marks = {official}
    if not marks:
        return None
    if "present" in marks:
        return "full_day", 1.0
    if "half_day" in marks:
        return "half_day", 0.5
    if "absent" in marks:
        return "absent", 0.0
    if marks & {"rf", "ojt"}:
        return "absent", 0.0
    return None


def _one_punch(record: dict) -> bool:
    """A check-in without a check-out, or a check-out without a check-in.

    Out 00:00:00 is a missing check-out. Invalid clocks are not a punch.
    """
    in_clock, in_invalid = parse_clock(record.get("in_time"))
    out_clock, out_invalid = parse_clock(record.get("out_time"))
    if in_invalid or out_invalid:
        return False
    if out_clock == time(0, 0):
        out_clock = None
    return (in_clock is None) != (out_clock is None)


def _credit(record: Optional[dict]) -> tuple[str, Optional[float]]:
    """Day credit for the Kaushal percentage.

    A single punch earns a full day. Two punches follow the timetable:
    full, half, or absent. A stored portal label cannot override that.
    """
    if not record:
        return "absent", 0.0
    if _one_punch(record):
        return "full_day", 1.0
    status = record.get("calculated_status") or ""
    if status == "full_day":
        return "full_day", 1.0
    if status == "half_day":
        return "half_day", 0.5
    if status == "absent":
        return "absent", 0.0
    if status == "insufficient":
        return "insufficient", 0.0
    if status == "incomplete":
        return "incomplete", None
    # No SOP status yet — fall back to stored present/half/absent categories.
    portal = _portal_credit(record)
    if portal is not None:
        return portal
    return "absent", 0.0


def score_working_day(
    day: date,
    record: Optional[dict],
    *,
    today: date,
    enrollment: Optional[date],
    removal: Optional[date],
    batch_end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> dict:
    blocked = _calendar_block(
        day,
        today=today,
        enrollment=enrollment,
        removal=removal,
        batch_end=batch_end,
        batch_code=batch_code,
    )
    if blocked:
        return {"include": False, "status": blocked, "credit": 0.0}
    if enrollment and day < enrollment:
        return {"include": True, "status": "absent", "credit": 0.0}
    if day == today and not _finalized(record):
        return {"include": False, "status": "not_verified", "credit": 0.0}
    status, credit = _credit(record)
    if credit is None:
        return {"include": False, "status": status, "credit": 0.0}
    return {"include": True, "status": status, "credit": credit}


def grace_occasion_from_record(record: Optional[dict], rules: dict) -> bool:
    """True when the stored day is still Full day and late/early is in the 16–60 min grace band."""
    if not record or (record.get("calculated_status") or "") != "full_day":
        return False
    if _unearned_full_day(record):
        return False
    schedule_start, _ = parse_clock(rules.get("training_start") or "09:00")
    schedule_end, _ = parse_clock(rules.get("training_end") or "18:00")
    if schedule_start is None or schedule_end is None:
        return False
    in_clock, _ = parse_clock(record.get("in_time"))
    out_clock, _ = parse_clock(record.get("out_time"))
    # Out 00:00:00 is not a check-out, same as calculate_hours.
    if out_clock == time(0, 0):
        out_clock = None
    late = 0
    early = 0
    if in_clock is not None:
        late = max(
            0,
            (in_clock.hour * 60 + in_clock.minute) - (schedule_start.hour * 60 + schedule_start.minute),
        )
    if out_clock is not None:
        early = max(
            0,
            (schedule_end.hour * 60 + schedule_end.minute) - (out_clock.hour * 60 + out_clock.minute),
        )
    if in_clock is None and out_clock is None:
        return False
    shift_minutes = max(0, _clock_minutes(schedule_start, schedule_end))
    _status, grace = sop_status(late, early, shift_minutes or 540)
    return bool(grace)


def cell_status(
    day: date,
    record: Optional[dict],
    *,
    today: date,
    rules: dict,
    enrollment: Optional[date],
    removal: Optional[date],
    batch_end: Optional[date] = None,
    batch_code: Optional[str] = None,
) -> dict:
    outcome = score_working_day(
        day,
        record,
        today=today,
        enrollment=enrollment,
        removal=removal,
        batch_end=batch_end,
        batch_code=batch_code,
    )
    status = outcome["status"]
    eligible = outcome["include"]
    return {
        "status": status,
        "label": STATUS_LABELS.get(status, status),
        "counts_toward_percent": bool(eligible and status in VERIFIED_STATUSES),
        "eligible": eligible,
        "official_status": (record or {}).get("official_status"),
        "official_label": OFFICIAL_LABELS.get((record or {}).get("official_status") or "", None),
        "qualifying_minutes": (record or {}).get("qualifying_minutes"),
        "has_record": record is not None,
        "grace": grace_occasion_from_record(record, rules),
        "warning": bool(
            record
            and record.get("official_status") not in (None, "", "unknown")
            and record.get("calculated_status")
            and _official_disagrees(record.get("official_status"), record.get("calculated_status"))
        ),
    }


def _official_disagrees(official: Optional[str], calculated: Optional[str]) -> bool:
    if official in {None, "", "unknown", "mixed"}:
        return official == "mixed"
    expected = {
        "present": {"full_day"},
        "half_day": {"half_day"},
        "absent": {"absent", "insufficient"},
        "rf": set(),
        "ojt": set(),
    }.get(official, set())
    if not expected:
        return False
    return calculated not in expected

