"""Accuracy tests for hours, matching, portal parsing, and the master workbook."""

from datetime import date, timedelta

import pytest

from app.calculator import (
    SessionSpan,
    calculate_attendance,
    full_days_to_reach,
    calculate_hours,
    grace_days_to_demote,
    parse_clock,
    sop_status,
    summarize_candidate,
    validate_rules,
)
from app.config import CANDIDATE_WORKBOOK, DEFAULT_RULES
from app.matching import match_candidate
from app.candidate_sync import build_date_payload, classify_day_rows, filter_dates, group_punches_by_date
from app.portal_parse import parse_candidate_punch_table, parse_detail_table, parse_summary_table
from app.reconcile import reconcile_date

RULES = validate_rules(DEFAULT_RULES)
DAY = date(2026, 11, 16)


def hours(start, end, *extra, clip=False):
    spans = []
    for begin, finish in ((start, end), *extra):
        in_clock, in_invalid = parse_clock(begin)
        if finish:
            out_clock, out_invalid = parse_clock(finish)
        else:
            out_clock, out_invalid = None, False
        spans.append(SessionSpan(in_clock, out_clock, invalid=in_invalid or out_invalid))
    return calculate_hours(
        DAY,
        spans,
        lunch_start=parse_clock(RULES["lunch_start"])[0],
        lunch_end=parse_clock(RULES["lunch_end"])[0],
        full_day_hours=RULES["full_day_hours"],
        half_day_hours=RULES["half_day_hours"],
        clip_start=parse_clock(RULES["training_start"])[0] if clip else None,
        clip_end=parse_clock(RULES["training_end"])[0] if clip else None,
        schedule_start=parse_clock(RULES["training_start"])[0],
        schedule_end=parse_clock(RULES["training_end"])[0],
    )


def test_full_schedule_follows_the_sop_and_does_not_subtract_lunch():
    result = hours("09:00", "18:00")
    assert (result.elapsed_minutes, result.lunch_deduction_minutes, result.qualifying_minutes) == (540, 0, 540)
    assert result.calculated_status == "full_day"
    assert result.grace_band is False
    assert RULES["scheduled_hours"] == 9


def test_koduri_example_duration_is_not_invented():
    result = hours("08:25:34", "18:14:38")
    assert result.elapsed_minutes == 589
    assert result.lunch_deduction_minutes == 0
    assert result.qualifying_minutes == 589
    assert result.calculated_status == "full_day"
    assert result.grace_band is False


def test_sop_late_and_early_limits():
    condoned = hours("09:10", "18:00")
    assert condoned.calculated_status == "full_day"
    assert condoned.grace_band is False
    grace = hours("09:20", "17:40")
    assert grace.calculated_status == "full_day"
    assert grace.grace_band is True
    half = hours("10:30", "18:00")
    assert half.calculated_status == "half_day"
    assert half.grace_band is False
    left_early = hours("09:00", "15:00")
    assert left_early.calculated_status == "half_day"
    assert hours("09:00", "12:00").calculated_status == "absent"
    assert hours("14:00", "18:00").calculated_status == "absent"


@pytest.mark.parametrize(
    "late,early,status,grace",
    [
        # 0–15 inclusive → Full day, no grace
        (0, 0, "full_day", False),
        (1, 0, "full_day", False),
        (14, 0, "full_day", False),
        (15, 0, "full_day", False),
        (0, 1, "full_day", False),
        (0, 14, "full_day", False),
        (0, 15, "full_day", False),
        (10, 15, "full_day", False),
        (15, 15, "full_day", False),
        # 16–60 inclusive → Full day + grace
        (16, 0, "full_day", True),
        (30, 0, "full_day", True),
        (59, 0, "full_day", True),
        (60, 0, "full_day", True),
        (0, 16, "full_day", True),
        (0, 45, "full_day", True),
        (0, 60, "full_day", True),
        (16, 10, "full_day", True),
        (20, 40, "full_day", True),
        # 61–240 inclusive → Half day
        (61, 0, "half_day", False),
        (90, 0, "half_day", False),
        (120, 0, "half_day", False),
        (180, 0, "half_day", False),
        (239, 0, "half_day", False),
        (240, 0, "half_day", False),
        (0, 61, "half_day", False),
        (0, 180, "half_day", False),
        (0, 240, "half_day", False),
        (60, 61, "half_day", False),
        # > 4 hrs (241+) → Absent
        (241, 0, "absent", False),
        (300, 0, "absent", False),
        (522, 0, "absent", False),
        (0, 241, "absent", False),
        (0, 300, "absent", False),
        (100, 241, "absent", False),
    ],
)
def test_sop_status_every_band_boundary(late, early, status, grace):
    assert sop_status(late, early, 540) == (status, grace)


@pytest.mark.parametrize(
    "inn,out,status,grace",
    [
        # On time / early arrival
        ("09:00", "18:00", "full_day", False),
        ("08:45", "18:00", "full_day", False),
        ("09:00", "18:10", "full_day", False),
        # 0–15 late/early
        ("09:15", "18:00", "full_day", False),
        ("09:00", "17:45", "full_day", False),
        ("09:15", "17:45", "full_day", False),
        # 16–60 late/early
        ("09:16", "18:00", "full_day", True),
        ("10:00", "18:00", "full_day", True),
        ("09:00", "17:44", "full_day", True),
        ("09:00", "17:00", "full_day", True),
        ("09:20", "17:40", "full_day", True),
        # 61–240 late/early
        ("10:01", "18:00", "half_day", False),
        ("13:00", "18:00", "half_day", False),
        ("09:00", "16:59", "half_day", False),
        ("09:00", "14:00", "half_day", False),
        ("10:30", "15:00", "half_day", False),
        # > 4 hrs
        ("13:01", "18:00", "absent", False),
        ("14:00", "18:00", "absent", False),
        ("09:00", "13:59", "absent", False),
        ("09:00", "12:00", "absent", False),
        # One punch, or out 00:00:00, is a missing check-out → absent
        ("09:00", None, "absent", False),
        ("09:15", None, "absent", False),
        ("09:16", None, "absent", False),
        ("10:00", None, "absent", False),
        ("10:01", None, "absent", False),
        ("13:00", None, "absent", False),
        ("13:01", None, "absent", False),
        ("17:42:23", None, "absent", False),
        ("08:37:13", "00:00:00", "absent", False),
        ("10:30", "00:00:00", "absent", False),
        ("14:00", "00:00:00", "absent", False),
    ],
)
def test_sop_clock_every_condition(inn, out, status, grace):
    result = hours(inn, out)
    assert result.calculated_status == status
    assert result.grace_band is grace


def test_overlapping_sessions_are_counted_once():
    merged = hours("09:00", "13:30", ("13:00", "18:00"))
    assert (merged.elapsed_minutes, merged.lunch_deduction_minutes, merged.qualifying_minutes) == (540, 0, 540)
    assert merged.calculated_status == "full_day"


def test_double_shift_uses_the_shorter_sop_table():
    assert sop_status(10, 0, 180) == ("full_day", False)
    assert sop_status(20, 0, 180) == ("full_day", True)
    assert sop_status(45, 0, 180)[0] == "half_day"
    assert sop_status(130, 0, 180)[0] == "absent"


def test_grace_days_stay_full_in_the_percentage():
    start = date(2026, 11, 2)
    days = [start + timedelta(days=offset) for offset in range(3)]
    records = {
        day: {"calculated_status": "full_day", "in_time": "09:20:00", "out_time": "18:00:00"}
        for day in days
    }
    totals = summarize_candidate(
        days,
        records,
        today=days[-1] + timedelta(days=1),
        rules=RULES,
        enrollment=days[0],
        removal=None,
    )
    assert totals.full_days == 3
    assert totals.half_days == 0
    assert totals.absent_days == 0
    assert totals.verified_percent == 100.0


def test_the_third_grace_day_in_fifteen_days_becomes_a_half_day():
    start = date(2026, 11, 2)
    flagged = [(start + timedelta(days=offset), True) for offset in (0, 1, 2)]
    assert grace_days_to_demote(flagged) == {start + timedelta(days=2)}
    assert grace_days_to_demote(flagged[:2]) == set()


def test_one_punch_without_checkout_is_absent():
    missing = hours("09:00", None)
    assert missing.calculated_status == "absent"
    assert missing.missing_checkout is True
    assert missing.qualifying_minutes is None
    assert missing.grace_band is False
    assert hours("09:05", None).calculated_status == "absent"
    assert hours("09:05", None).grace_band is False
    assert hours("09:20", None).calculated_status == "absent"
    assert hours("09:20", None).grace_band is False
    late_only = hours("17:42:23", None)
    assert late_only.calculated_status == "absent"
    assert late_only.missing_checkout is True
    midnight_out = hours("08:37:13", "00:00:00")
    assert midnight_out.calculated_status == "absent"
    assert midnight_out.missing_checkout is True
    backwards = hours("18:00", "09:00")
    assert backwards.calculated_status == "incomplete"
    assert backwards.invalid_time is True
    same_minute = hours("08:20:58", "08:20:58")
    assert same_minute.calculated_status == "absent"
    assert same_minute.missing_checkout is False


def _friday() -> date:
    cursor = date(2026, 10, 16)
    while cursor.weekday() != 4:
        cursor += timedelta(days=1)
    return cursor


def test_class_days_are_every_weekday_in_the_batch_window():
    from app.calculator import total_training_days
    from app.reporting import _total_days

    context = {
        "batch_start": date(2026, 1, 27),
        "today": date(2026, 11, 28),
        "batch": {"expected_end_date": "2026-05-15"},
        "dates": [{"attendance_date": "2026-01-28"}],
        "records": [{"attendance_date": "2026-01-28", "candidate_pk": 1}],
    }
    days = _total_days(context)
    assert days == total_training_days(date(2026, 1, 27), date(2026, 11, 28), date(2026, 5, 15))
    assert len(days) == 94
    assert date(2026, 1, 27) in days
    assert date(2026, 2, 1) not in days


def test_darsi_closed_day_is_left_out_like_sunday():
    from app.calculator import score_working_day, total_training_days
    from app.reporting import _total_days

    closed = date(2026, 10, 20)
    darsi = total_training_days(date(2026, 10, 12), date(2026, 10, 22), batch_code="BT26D023628")
    other = total_training_days(date(2026, 10, 12), date(2026, 10, 22), batch_code="BT26D023667")
    assert date(2026, 10, 19) not in darsi
    assert closed not in darsi
    assert closed in other
    context = {
        "batch_start": date(2026, 10, 12),
        "today": date(2026, 10, 22),
        "batch": {"batch_code": "BT26D023628", "expected_end_date": ""},
        "dates": [{"attendance_date": "2026-10-17"}],
        "records": [],
    }
    assert closed not in _total_days(context)
    outcome = score_working_day(
        closed,
        None,
        today=date(2026, 10, 22),
        enrollment=date(2026, 10, 12),
        removal=None,
        batch_code="BT26D023628",
    )
    assert outcome["include"] is False
    assert outcome["status"] == "not_eligible"


def test_darsi_final_matrix_ends_on_day_64_saturday():
    from app.calculator import planned_day_number
    from app.reporting import _matrix_days

    context = {
        "batch_start": date(2026, 10, 12),
        "today": date(2026, 12, 20),
        "batch": {"batch_code": "BT26D023628", "expected_end_date": ""},
        "dates": [{"attendance_date": "2026-12-19"}],
        "records": [],
    }
    elapsed = [date(2026, 12, 19)]
    days = _matrix_days(context, elapsed)
    assert date(2026, 12, 25) not in days
    assert days[-5:] == [
        date(2026, 12, 21),
        date(2026, 12, 22),
        date(2026, 12, 23),
        date(2026, 12, 24),
        date(2026, 12, 26),
    ]
    assert planned_day_number(date(2026, 12, 21), "BT26D023628") == 60
    assert planned_day_number(date(2026, 12, 22), "BT26D023628") == 61
    assert planned_day_number(date(2026, 12, 23), "BT26D023628") == 62
    assert planned_day_number(date(2026, 12, 24), "BT26D023628") == 63
    assert planned_day_number(date(2026, 12, 26), "BT26D023628") == 64
    assert planned_day_number(date(2026, 12, 25), "BT26D023628") is None


def test_percentage_uses_every_day_through_today():
    friday = _friday()
    saturday = friday + timedelta(days=1)
    sunday = friday + timedelta(days=2)
    monday = friday + timedelta(days=3)
    records = {
        friday: {"calculated_status": "full_day", "qualifying_minutes": 480},
        saturday: {"calculated_status": "half_day", "qualifying_minutes": 240},
        sunday: {"calculated_status": "full_day", "qualifying_minutes": 480},
        monday: {"calculated_status": "not_verified"},
    }
    totals = summarize_candidate(
        [friday, saturday, sunday, monday, monday + timedelta(days=10)],
        records,
        today=monday,
        rules=RULES,
        enrollment=saturday,
        removal=None,
    )
    assert totals.half_days == 1
    assert totals.full_days == 0
    assert totals.absent_days == 1
    assert totals.eligible_days == 2
    assert totals.verified_percent == 25.0


@pytest.mark.parametrize("centre", ["KKERDS-ONGOLE", "KKERS-ONGOLE", "K.K.E.R.D.S Ongole", "SMSE-DARSI"])
@pytest.mark.parametrize("code", ["BT26D099001", "BT26D099002"])
def test_all_ongole_and_darsi_batches_number_64_matrix_days(centre, code, monkeypatch):
    from app.reporting import matrix

    context = {
        "batch": {"batch_code": code, "training_center": centre},
        "batch_start": date(2026, 10, 17),
        "today": date(2026, 10, 21),
        "dates": [{"attendance_date": "2026-10-17"}],
        "records": [],
        "candidates": [],
        "rules": RULES,
    }
    monkeypatch.setattr("app.reporting.load_context", lambda conn: context)
    result = matrix(None)
    assert [column["day_number"] for column in result["dates"]] == list(range(1, 65))
    assert result["dates"][0]["date"] == "2026-10-17"
    assert result["dates"][1]["date"] == "2026-10-20"
    assert all(column["weekday"] != "Sun" for column in result["dates"])
    filtered = matrix(None, date_from="2026-10-20", date_to="2026-10-21")
    assert [column["day_number"] for column in filtered["dates"]] == [2, 3]


def test_matrix_plan_retains_darsi_calendar_and_scopes_centres():
    from app.reporting import _matrix_days, _matrix_plan

    context = {
        "batch": {"batch_code": "BT26D023628", "training_center": "SMSE-DARSI"},
        "batch_start": date(2026, 10, 12),
        "dates": [],
        "records": [],
    }
    plan = _matrix_plan(context)
    assert len(plan) == 64
    assert plan[0] == date(2026, 10, 10)
    assert plan[-1] == date(2026, 12, 26)
    assert date(2026, 12, 25) not in plan
    assert _matrix_days(context, []) == []
    context["batch"]["training_center"] = "SMSE GUNTUR"
    assert _matrix_plan(context) == []


def test_ongole_023863_christmas_holidays_are_excluded(monkeypatch):
    from app.calculator import planned_classroom_result
    from app.reporting import matrix

    context = {
        "batch": {"batch_code": "BT26D023863", "training_center": "KKERDS-ONGOLE"},
        "batch_start": date(2026, 10, 31),
        "today": date(2026, 12, 28),
        "dates": [{"attendance_date": "2026-12-25"}, {"attendance_date": "2026-12-26"}],
        "records": [],
        "candidates": [],
        "rules": RULES,
    }
    monkeypatch.setattr("app.reporting.load_context", lambda conn: context)
    columns = matrix(None)["dates"]
    assert len(columns) == 64
    assert [column["day_number"] for column in columns] == list(range(1, 65))
    assert not {"2026-12-25", "2026-12-26"} & {column["date"] for column in columns}
    assert not {"2027-01-13", "2027-01-14", "2027-01-15"} & {column["date"] for column in columns}
    assert [(column["day_number"], column["date"]) for column in columns[-3:]] == [
        (62, "2027-01-16"), (63, "2027-01-18"), (64, "2027-01-19"),
    ]
    assert next(column for column in columns if column["date"] == "2026-12-28")["day_number"] == 48
    records = [
        {"attendance_date": day, "calculated_status": "full_day"}
        for day in ["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-28"]
    ]
    result = planned_classroom_result(
        records, report_date=context["today"], planned_days=64, batch_code="BT26D023863"
    )
    assert result["credited_classroom_days"] == 2
    other = planned_classroom_result(
        records, report_date=context["today"], planned_days=64, batch_code="BT26D023667"
    )
    assert other["credited_classroom_days"] == 4


@pytest.mark.parametrize("end, credits, remaining", [
    ("2027-01-12", 34, 13),
    ("", 31, 16),
    ("2026-12-28", 47, 0),
])
def test_dashboard_projects_days_needed_for_every_candidate(end, credits, remaining):
    from app.reporting import _attendance_projection

    context = {
        "batch": {
            "batch_code": "BT26D023863", "training_center": "KKERDS-ONGOLE",
            "expected_end_date": end,
        },
        "batch_start": date(2026, 10, 31),
        "today": date(2026, 12, 28),
        "planned_classroom_days": 64,
        "rules": RULES,
        "candidates": [{"id": 1}, {"id": 2}, {"id": 3}],
    }
    stats = [
        {"id": i, "name": name, "candidate_id": str(i), "planned_classroom_days": 64,
         "credited_classroom_days": credit}
        for i, name, credit in [(1, "Cannot reach", credits), (2, "Exactly 75%", credits + 1), (3, "Already qualified", 48)]
    ]
    result = _attendance_projection(context, stats)
    assert result["available"] is True
    assert {row["name"] for row in result["candidates"]} == {"Cannot reach", "Exactly 75%", "Already qualified"}
    result["candidates"].sort(key=lambda row: row["id"])
    assert result["candidates"][0]["can_reach"] is False
    assert result["candidates"][0]["days_needed"] == remaining + 1
    assert result["candidates"][1]["can_reach"] is True
    assert result["candidates"][1]["days_needed"] == remaining
    assert result["candidates"][1]["shortfall_days"] == 0
    assert result["candidates"][2]["target_reached"] is True
    assert result["candidates"][2]["days_needed"] == 0
    assert result["candidates"][0]["remaining_days"] == remaining
    assert result["candidates"][0]["maximum_percent"] == 73.44
    assert result["candidates"][0]["shortfall_days"] == 1
    context["planned_classroom_days"] = None
    assert _attendance_projection(context, stats)["available"] is False


def test_a_day_with_no_attendance_mark_is_absent():
    friday = date(2026, 11, 6)
    saturday = friday + timedelta(days=1)
    monday = friday + timedelta(days=3)
    records = {
        friday: {"calculated_status": "full_day", "qualifying_minutes": 480},
        saturday: {"calculated_status": "insufficient", "qualifying_minutes": 90},
    }
    totals = summarize_candidate(
        [friday, saturday, monday],
        records,
        today=monday + timedelta(days=1),
        rules=RULES,
        enrollment=friday,
        removal=None,
    )
    assert totals.verified_percent == 33.0
    assert totals.absent_days == 2
    assert totals.insufficient_days == 1
    assert totals.unverified_days == 0


def test_sop_hours_win_over_portal_absent_label():
    """Classroom % follows SOP calculated_status, not a portal absent label."""
    friday = _friday()
    saturday = friday + timedelta(days=1)
    records = {
        friday: {"calculated_status": "full_day", "official_status": "present", "qualifying_minutes": 480},
        saturday: {"calculated_status": "full_day", "official_status": "absent", "qualifying_minutes": 480},
    }
    totals = summarize_candidate(
        [friday, saturday],
        records,
        today=saturday + timedelta(days=1),
        rules=RULES,
        enrollment=friday,
        removal=None,
    )
    assert totals.full_days == 2
    assert totals.absent_days == 0
    assert totals.verified_percent == 100.0


def test_four_full_and_one_half_out_of_nine_days_is_50_percent():
    start = date(2026, 11, 6)
    days = [start + timedelta(days=offset) for offset in range(11)]
    eligible = [day for day in days if day.weekday() != 6][:9]
    records = {}
    for day in eligible[:4]:
        records[day] = {"calculated_status": "full_day", "qualifying_minutes": 480}
    records[eligible[4]] = {"calculated_status": "half_day", "qualifying_minutes": 240}
    for day in eligible[5:]:
        records[day] = {"calculated_status": "absent", "official_status": "absent", "qualifying_minutes": 0}
    totals = summarize_candidate(
        eligible,
        records,
        today=eligible[-1],
        rules=RULES,
        enrollment=eligible[0],
        removal=None,
    )
    assert totals.eligible_days == 9
    assert totals.full_days == 4
    assert totals.half_days == 1
    assert totals.absent_days == 4
    assert totals.verified_percent == 50.0
    # 4.5 credits over 9 days is 50%. Nine more full days make (4.5 + 9) / 18 = 75%.
    assert totals.days_to_threshold == 9


def test_planned_days_to_reach_75_uses_the_fixed_plan():
    from decimal import Decimal

    from app.calculator import planned_days_to_threshold

    assert planned_days_to_threshold(Decimal("38"), 64, 75) == 10
    assert planned_days_to_threshold(Decimal("36.5"), 64, 75) == 12
    assert planned_days_to_threshold(Decimal("48"), 64, 75) == 0
    assert planned_days_to_threshold(Decimal("41"), 64, 75) == 7


def test_full_days_to_reach_75():
    assert full_days_to_reach(7, 10, 75) == 2
    assert full_days_to_reach(6.5, 10, 75) == 4
    assert full_days_to_reach(0, 10, 75) == 30
    assert full_days_to_reach(7.5, 11, 75) == 3
    assert full_days_to_reach(8, 10, 75) is None
    assert full_days_to_reach(7.5, 10, 75) is None
    assert full_days_to_reach(0, 0, 75) is None


def test_attendance_formula_rounds_to_a_whole_number():
    assert calculate_attendance(19, 1, 28) == 70.0
    assert calculate_attendance(20, 0, 28) == 71.0
    assert calculate_attendance(25, 0, 28) == 89.0
    assert calculate_attendance(15, 5, 25) == 70.0
    assert calculate_attendance(0, 0, 28) == 0.0
    assert calculate_attendance(28, 0, 28) == 100.0
    assert calculate_attendance(0, 0, 0) == 0.0
    # Kulli Sunny: 70 full days and 12 half days over 94 class days is 76 / 94.
    assert calculate_attendance(70, 12, 94) == 81.0


def test_batch_percentage_uses_the_same_formula():
    weighted = calculate_attendance(19 + 10, 1, 28 + 10)
    plain_average = (70 + 100) / 2
    assert weighted == 78.0
    assert weighted != plain_average


def test_sop_absent_wins_over_portal_present_label():
    """SOP calculated_status is the classroom mark; portal Present cannot override Absent."""
    day = date(2026, 11, 6)
    totals = summarize_candidate(
        [day],
        {day: {"calculated_status": "absent", "official_status": "present", "official_categories": ["present"], "in_time": "08:20:58", "out_time": "08:20:58"}},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert totals.full_days == 0
    assert totals.absent_days == 1
    assert totals.verified_percent == 0.0
    mixed = summarize_candidate(
        [day],
        {day: {"calculated_status": "half_day", "official_status": "mixed", "official_categories": ["present", "rf"]}},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert mixed.half_days == 1
    assert mixed.full_days == 0
    assert mixed.verified_percent == 50.0
    residential = summarize_candidate(
        [day],
        {day: {"calculated_status": "full_day", "official_status": "rf", "official_categories": ["rf"], "qualifying_minutes": 480}},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    # SOP hours win: RF label does not wipe a full-day punch day.
    assert residential.full_days == 1
    assert residential.absent_days == 0
    assert residential.verified_percent == 100.0
    on_job = summarize_candidate(
        [day],
        {day: {"calculated_status": "full_day", "official_status": "ojt", "official_categories": ["ojt"], "qualifying_minutes": 480}},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert on_job.full_days == 1
    assert on_job.absent_days == 0
    assert on_job.verified_percent == 100.0


def test_check_in_without_checkout_counts_as_a_full_day():
    from app.calculator import cell_status

    day = date(2026, 11, 6)
    midnight_row = {"calculated_status": "absent", "official_status": "absent", "in_time": "08:37:13", "out_time": "00:00:00"}
    totals = summarize_candidate(
        [day],
        {day: midnight_row},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert totals.full_days == 1
    assert totals.absent_days == 0
    assert totals.verified_percent == 100.0
    lone = summarize_candidate(
        [day],
        {day: {"calculated_status": "absent", "official_status": "absent", "in_time": "09:10:00", "out_time": None}},
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert lone.full_days == 1
    assert lone.absent_days == 0
    assert lone.verified_percent == 100.0
    cell = cell_status(
        day,
        midnight_row,
        today=day + timedelta(days=1),
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert cell["status"] == "full_day"
    assert cell["grace"] is False


def test_today_is_left_out_until_attendance_is_finalized():
    day = date(2026, 11, 6)
    totals = summarize_candidate(
        [day],
        {},
        today=day,
        rules=RULES,
        enrollment=day,
        removal=None,
    )
    assert totals.eligible_days == 0
    assert totals.verified_percent is None


def test_names_do_not_merge_on_similarity():
    candidates = [
        {"id": 1, "candidate_id": "2628772980", "attendance_id": "46334806", "name": "Koduri Sathireddy"},
        {"id": 2, "candidate_id": "2628752093", "attendance_id": "09372544", "name": "Badugu Mamatha"},
    ]
    exact = match_candidate({"candidate_id": "2628772980", "name": "KODURI  SATHIREDDY"}, candidates)
    assert exact.method == "candidate_id"
    assert exact.warning is None
    similar = match_candidate({"candidate_id": "", "attendance_id": "", "name": "Koduri Sathi Reddy"}, candidates)
    assert similar.candidate is None
    fallback = match_candidate({"name": "Koduri Sathireddy"}, candidates)
    assert fallback.method == "name_fallback"
    assert fallback.warning
    padded = match_candidate({"attendance_id": "9372544", "name": "Someone Else"}, candidates)
    assert padded.candidate is None


def test_summary_parser_does_not_invent_dates():
    headers = [
        "Sr No", "Date", "Number of Candidates Enrolled", "Present", "Half Day",
        "Absent", "RF Attendance", "OJT Attendance", "LogBook Status",
    ]
    rows, warnings = parse_summary_table(
        headers,
        [["1", "16/10/2026", "35", "30", "2", "3", "0", "0", "Completed"], ["2", "", "35", "1", "0", "0", "0", "0", ""]],
    )
    assert [row["date"] for row in rows] == ["2026-10-16"]
    assert rows[0]["present"] == 30
    assert rows[0]["half_day"] == 2
    assert warnings


def test_reconcile_uses_timestamps_and_does_not_double_count():
    candidates = [
        {"id": 19, "candidate_id": "2628772980", "attendance_id": "46334806", "name": "Koduri Sathireddy"},
        {"id": 6, "candidate_id": "2628752093", "attendance_id": "09372544", "name": "Badugu Mamatha"},
        {"id": 7, "candidate_id": "2628752463", "attendance_id": "36443683", "name": "Gangireddy Kalyani"},
    ]
    headers = [
        "Sr No", "Candidate Id", "Candidate Name", "Attendance Id", "Device Type",
        "Attendance Date", "In Time", "In Device Id", "Out Time", "Out Device Id",
    ]
    present_rows, _ = parse_detail_table(
        headers,
        [
            ["19", "2628772980", "Koduri Sathireddy", "46334806", "Biometric", "2026-11-16", "08:25:34", "IN1", "18:14:38", "OUT1"],
            ["6", "2628752093", "Badugu Mamatha", "09372544", "Biometric", "2026-11-16", "09:10:00", "IN1", "", ""],
        ],
        "present",
    )
    absent_rows, _ = parse_detail_table(
        headers,
        [["7", "2628752463", "Gangireddy Kalyani", "36443683", "", "2026-11-16", "", "", "", ""]],
        "absent",
    )
    result = reconcile_date(
        attendance_day=DAY,
        summary={"present": 2, "half_day": 0, "absent": 1, "rf": 0, "ojt": 0},
        detail_rows=present_rows + absent_rows,
        candidates=candidates,
        rules=RULES,
        opened_categories={"present", "half_day", "absent", "rf", "ojt"},
        failed_categories=set(),
    )
    by_id = {row.candidate_pk: row for row in result.records}
    assert result.complete is True
    assert by_id[19].calculated_status == "full_day"
    assert by_id[19].qualifying_minutes == 589
    assert by_id[19].official_status == "present"
    assert by_id[6].calculated_status == "absent"
    assert by_id[6].qualifying_minutes is None
    assert by_id[6].out_time is None
    assert len(by_id[6].sessions) == 1
    assert by_id[6].sessions[0].in_time == "09:10:00"
    assert by_id[7].calculated_status == "absent"
    assert by_id[7].sessions == []
    assert by_id[7].qualifying_minutes == 0
    assert len(result.records) == 3
    single = [issue for issue in result.issues if issue.issue_type == "single_punch" and issue.candidate_pk == 6]
    assert len(single) == 1
    assert single[0].local_value == "absent"
    differ = [issue for issue in result.issues if issue.issue_type == "hours_differ_from_official" and issue.candidate_pk == 6]
    assert len(differ) == 1
    assert differ[0].portal_value == "present"
    assert differ[0].local_value == "absent"


def test_summary_mismatch_blocks_a_complete_reconcile():
    candidates = [{"id": 1, "candidate_id": "2628772980", "attendance_id": "1", "name": "Koduri Sathireddy"}]
    result = reconcile_date(
        attendance_day=DAY,
        summary={"present": 5, "half_day": 0, "absent": 0, "rf": 0, "ojt": 0},
        detail_rows=[{
            "category": "present",
            "candidate_id": "2628772980",
            "name": "Koduri Sathireddy",
            "attendance_id": "1",
            "in_time": "09:00:00",
            "out_time": "18:00:00",
            "in_invalid": False,
            "out_invalid": False,
        }],
        candidates=candidates,
        rules=RULES,
        opened_categories={"present"},
        failed_categories=set(),
    )
    assert result.complete is False
    assert any(issue.issue_type == "summary_mismatch" for issue in result.issues)
    assert result.records[0].calculated_status == "full_day"


def test_master_workbook_imports_all_35_without_losing_leading_zeros(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "candidates.db"))
    from app.db import init_db, read_conn
    from app.importer import import_workbook

    init_db()
    first = import_workbook(CANDIDATE_WORKBOOK)
    assert first["inserted"] == 35
    assert first["total_candidates"] == 35
    assert first["errors"] == []
    with read_conn() as conn:
        mamatha = conn.execute(
            "SELECT attendance_id, name FROM candidates WHERE candidate_id = ?",
            ("2628752093",),
        ).fetchone()
        total = conn.execute("SELECT COUNT(*) AS count FROM candidates").fetchone()["count"]
        attendance_rows = conn.execute("SELECT COUNT(*) AS count FROM attendance_records").fetchone()["count"]
    assert mamatha["name"] == "Badugu Mamatha"
    assert mamatha["attendance_id"] == "09372544"
    assert total == 35
    assert attendance_rows == 0
    second = import_workbook(CANDIDATE_WORKBOOK)
    assert second["inserted"] == 0
    assert second["updated"] == 35


def test_recalculate_changes_local_status_only(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "rules.db"))
    from app.db import init_db, transaction
    from app.reporting import recalculate_all

    init_db()
    with transaction() as conn:
        conn.execute(
            """
            INSERT INTO candidates (
                candidate_id, attendance_id, name, sr_no, candidate_status, add_remove_date,
                created_at, updated_at
            ) VALUES ('2628772980', '46334806', 'Koduri Sathireddy', 19, 'Active', '2026-10-15', 'now', 'now')
            """
        )
        candidate_pk = conn.execute("SELECT id FROM candidates").fetchone()["id"]
        conn.execute(
            """
            INSERT INTO attendance_records (
                candidate_pk, attendance_date, official_status, official_categories, calculated_status,
                in_time, out_time, data_source, last_synced_at
            ) VALUES (?, '2026-11-16', 'present', '["present"]', 'full_day', '09:00:00', '15:00:00', 'kaushal_portal', 'now')
            """,
            (candidate_pk,),
        )
        record_id = conn.execute("SELECT id FROM attendance_records").fetchone()["id"]
        conn.execute(
            "INSERT INTO attendance_sessions (record_id, session_index, in_time, out_time, invalid) VALUES (?, 0, '09:00:00', '15:00:00', 0)",
            (record_id,),
        )
        recalculate_all(conn, RULES)
        stored = conn.execute(
            "SELECT calculated_status, official_status, qualifying_minutes FROM attendance_records"
        ).fetchone()
    # 09:00–15:00 vs 09:00–18:00 is 3 hours early → half day; official follows SOP too.
    assert stored["official_status"] == "half_day"
    assert stored["calculated_status"] == "half_day"
    assert stored["qualifying_minutes"] == 360


def test_recalculate_applies_sop_when_the_check_in_has_no_session_row(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "lone.db"))
    from app.db import init_db, transaction
    from app.reporting import recalculate_all

    init_db()
    with transaction() as conn:
        conn.execute(
            """
            INSERT INTO candidates (
                candidate_id, attendance_id, name, sr_no, candidate_status, add_remove_date,
                created_at, updated_at
            ) VALUES ('2628752093', '09372544', 'Badugu Mamatha', 6, 'Active', '2026-10-15', 'now', 'now')
            """
        )
        candidate_pk = conn.execute("SELECT id FROM candidates").fetchone()["id"]
        conn.execute(
            """
            INSERT INTO attendance_records (
                candidate_pk, attendance_date, official_status, official_categories, calculated_status,
                in_time, out_time, data_source, last_synced_at
            ) VALUES (?, '2026-11-16', 'present', '["present"]', 'full_day', '09:10:00', NULL, 'kaushal_portal', 'now')
            """,
            (candidate_pk,),
        )
        conn.execute(
            """
            INSERT INTO attendance_records (
                candidate_pk, attendance_date, official_status, official_categories, calculated_status,
                in_time, out_time, data_source, last_synced_at
            ) VALUES (?, '2026-11-17', 'absent', '["absent"]', 'absent', NULL, NULL, 'kaushal_portal', 'now')
            """,
            (candidate_pk,),
        )
        updated = recalculate_all(conn, RULES)
        punch = conn.execute(
            "SELECT calculated_status, official_status, qualifying_minutes FROM attendance_records WHERE attendance_date = '2026-11-16'"
        ).fetchone()
        blank = conn.execute(
            "SELECT calculated_status, official_status FROM attendance_records WHERE attendance_date = '2026-11-17'"
        ).fetchone()
    assert updated == 1
    assert punch["calculated_status"] == "absent"
    assert punch["official_status"] == "absent"
    assert punch["qualifying_minutes"] is None
    assert blank["calculated_status"] == "absent"
    assert blank["official_status"] == "absent"


def test_late_absent_keeps_the_punch_sessions():
    candidates = [{"id": 1, "candidate_id": "2628772980", "attendance_id": "1", "name": "Koduri Sathireddy"}]
    result = reconcile_date(
        attendance_day=DAY,
        summary={"present": 1, "half_day": 0, "absent": 0, "rf": 0, "ojt": 0},
        detail_rows=[{
            "category": "present",
            "candidate_id": "2628772980",
            "name": "Koduri Sathireddy",
            "attendance_id": "1",
            "in_time": "14:00:00",
            "out_time": "18:00:00",
            "in_invalid": False,
            "out_invalid": False,
        }],
        candidates=candidates,
        rules=RULES,
        opened_categories={"present"},
        failed_categories=set(),
    )
    record = result.records[0]
    assert record.calculated_status == "absent"
    assert len(record.sessions) == 1
    assert record.sessions[0].in_time == "14:00:00"
    assert record.sessions[0].out_time == "18:00:00"
    differ = [issue for issue in result.issues if issue.issue_type == "hours_differ_from_official"]
    assert len(differ) == 1
    assert differ[0].local_value == "absent"


def test_excel_import_ignores_dates_before_batch_start():
    from app.excel_sync import _drop_before_batch_start

    punches = [
        {"attendance_date": "2026-10-15", "candidate_id": "1"},
        {"attendance_date": "2026-10-16", "candidate_id": "1"},
        {"attendance_date": "2026-10-17", "candidate_id": "1"},
    ]
    kept, skipped = _drop_before_batch_start(punches, date(2026, 10, 16))
    assert skipped == 1
    assert [row["attendance_date"] for row in kept] == ["2026-10-16", "2026-10-17"]


def test_excel_punches_group_by_batch_reg_no():
    from app.excel_sync import _group_punches_by_batch

    punches = [
        {"batch_reg_no": "BT26D023667", "candidate_id": "1"},
        {"batch_reg_no": "BT26D023737", "candidate_id": "2"},
        {"batch_reg_no": "BT26D023667", "candidate_id": "3"},
        {"batch_reg_no": "", "candidate_id": "4"},
    ]
    grouped = _group_punches_by_batch(punches, fallback_batch="BT26D023863")
    assert set(grouped) == {"BT26D023667", "BT26D023737", "BT26D023863"}
    assert len(grouped["BT26D023667"]) == 2
    assert grouped["BT26D023863"][0]["candidate_id"] == "4"


def test_parse_candidate_punch_excel_skips_title_row(tmp_path):
    from openpyxl import Workbook

    from app.portal_parse import parse_candidate_punch_excel

    path = tmp_path / "Candidate_Attendance_Report.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.append(["Candidate Attendance Report"])
    ws.append(
        [
            "Sr. No.",
            "Candidate ID",
            "Attendance ID",
            "Batch Reg No.",
            "Consume Date",
            "Log Date",
            "In Time",
            "In Device ID",
            "Out Time",
            "Out Device ID",
            "Latitude",
            "Longitude",
            "Location",
        ]
    )
    ws.append(
        [
            1,
            "2628750937",
            "96055455",
            "BT26D023667",
            "16-10-2026",
            "16-10-2026",
            "16-10-2026 10:31:01",
            "146037",
            "16-10-2026 18:07:46",
            "146154",
            "15.5029",
            "80.0455",
            "KKERS",
        ]
    )
    wb.save(path)

    punches, warnings = parse_candidate_punch_excel(path)
    assert warnings == []
    assert len(punches) == 1
    assert punches[0]["candidate_id"] == "2628750937"
    assert punches[0]["attendance_date"] == "2026-10-16"
    assert punches[0]["in_time"] == "10:31:01"
    assert punches[0]["out_time"] == "18:07:46"


def test_candidate_id_punch_table_builds_present_and_absent():
    headers = [
        "Sr. No.",
        "Candidate ID",
        "Attendance ID",
        "Batch Reg No.",
        "Consume Date",
        "Log Date",
        "In Time",
        "In Device ID",
        "Out Time",
        "Out Device ID",
        "Latitude",
        "Longitude",
        "Location",
    ]
    rows = [
        [
            "1",
            "2628076517",
            "16190001",
            "BT26D023667",
            "16-10-2026",
            "16-10-2026",
            "16-10-2026 08:24:10",
            "146037",
            "16-10-2026 18:00:05",
            "146037",
            "15.5",
            "80.0",
            "KKEF",
        ],
        [
            "2",
            "2628076517",
            "16180856",
            "BT26D023667",
            "15-10-2026",
            "15-10-2026",
            "15-10-2026 16:27:52",
            "146037",
            "15-10-2026 18:19:35",
            "146037",
            "15.5",
            "80.0",
            "KKEF",
        ],
    ]
    punches, warnings = parse_candidate_punch_table(headers, rows)
    assert warnings == []
    assert punches[0]["attendance_date"] == "2026-10-16"
    by_date = group_punches_by_date(punches)
    assert set(by_date) == {"2026-10-15", "2026-10-16"}
    category, result = classify_day_rows(by_date["2026-10-16"], day=date(2026, 10, 16), rules=RULES)
    assert category == "present"
    assert result.calculated_status == "full_day"
    candidates = [
        {"id": 1, "candidate_id": "2628076517", "name": "Test One", "sr_no": 1},
        {"id": 2, "candidate_id": "9999999999", "name": "Test Two", "sr_no": 2},
    ]
    summary, details, opened, failed = build_date_payload(
        attendance_day=date(2026, 10, 16),
        day_punches=by_date["2026-10-16"],
        candidates=candidates,
        rules=RULES,
    )
    assert summary["present"] == 1
    assert summary["absent"] == 1
    assert summary["enrolled"] == 2
    assert failed == set()
    assert "present" in opened
    assert any(row["category"] == "absent" and row["candidate_id"] == "9999999999" for row in details)
    assert filter_dates(
        ["2026-10-15", "2026-10-16"],
        mode="incremental",
        date_from=None,
        date_to=None,
        existing={"2026-10-15": {"detail_synced": 1}},
    ) == ["2026-10-16"]
    assert filter_dates(
        ["2026-10-16"],
        mode="range",
        date_from="2026-10-15",
        date_to="2026-10-17",
        existing={},
    ) == ["2026-10-15", "2026-10-16", "2026-10-17"]
    assert filter_dates(
        [],
        mode="range",
        date_from="2026-11-01",
        date_to="2026-11-01",
        existing={},
    ) == ["2026-11-01"]


def test_sync_includes_today_and_skips_tomorrow(monkeypatch):
    from datetime import date as date_cls

    from app import calculator

    today = date_cls(2026, 11, 25)
    tomorrow = date_cls(2026, 11, 26)
    monkeypatch.setattr(calculator, "today_ist", lambda: today)
    assert filter_dates(
        [today.isoformat(), tomorrow.isoformat(), "2026-11-24"],
        mode="incremental",
        date_from=None,
        date_to=None,
        existing={today.isoformat(): {"detail_synced": 1}, "2026-11-24": {"detail_synced": 1}},
    ) == [today.isoformat()]
    assert filter_dates(
        [],
        mode="range",
        date_from=today.isoformat(),
        date_to=tomorrow.isoformat(),
        existing={},
    ) == [today.isoformat()]


def test_api_serves_candidates_exports_and_does_not_seed_attendance(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "api.db"))
    monkeypatch.setenv("ATTENDANCE_SKIP_SEED", "1")
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["writes_to_portal"] is False
        locked = client.get("/api/dashboard")
        assert locked.status_code == 401
        login = client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"})
        assert login.status_code == 200
        with CANDIDATE_WORKBOOK.open("rb") as handle:
            imported = client.post(
                "/api/candidates/import",
                files={"file": ("Candidate_Details.xlsx", handle, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")},
            )
        assert imported.status_code == 200, imported.text
        assert imported.json()["total_candidates"] == 35
        payload = client.get("/api/dashboard").json()
        assert payload["cards"]["total_candidates"] == 35
        assert payload["cards"]["full_day"] is None
        assert payload["portal_dates"] == []
        matrix = client.get("/api/matrix").json()
        assert matrix["candidate_count"] == 35
        assert matrix["dates"] == []
        names = [row["name"] for row in matrix["rows"]]
        assert "Koduri Sathireddy" in names
        exported = client.get("/api/export/daily", params={"date": "2026-10-16"})
        assert exported.status_code == 200
        assert exported.content[:2] == b"PK"
        rejected = client.post("/api/admin/reset", json={"confirmation": "delete the portal"})
        assert rejected.status_code == 400
        settings = client.get("/api/settings").json()
        settings["rules"]["half_day_hours"] = 8
        settings["rules"]["full_day_hours"] = 6
        invalid = client.put("/api/settings", json=settings)
        assert invalid.status_code == 400


def _classroom_dates(count, end=date(2026, 12, 5)):
    from app.calculator import EXCLUDED_TRAINING_DAYS

    days = []
    cursor = date(2026, 10, 16)
    while len(days) < count and cursor <= end:
        if cursor.weekday() != 6 and cursor not in EXCLUDED_TRAINING_DAYS:
            days.append(cursor)
        cursor += timedelta(days=1)
    assert len(days) == count
    return days


def _punch(day, **extra):
    row = {
        "candidate_pk": 1,
        "attendance_date": day.isoformat() if hasattr(day, "isoformat") else day,
        "calculated_status": "full_day",
        "official_status": "present",
        "official_categories": '["present"]',
        "in_time": "09:00:00",
        "out_time": "18:00:00",
    }
    row.update(extra)
    return row


def test_planned_classroom_attendance_for_pavani_is_64_point_06_percent():
    from decimal import Decimal, ROUND_HALF_UP

    from app.calculator import PLANNED_DAYS_NOT_SET, parse_planned_classroom_days, planned_classroom_result

    report = date(2026, 12, 5)
    days = _classroom_dates(41, report)
    records = [_punch(day) for day in days]
    result = planned_classroom_result(records, report_date=report, planned_days=64)
    assert result["credited_classroom_days"] == 41
    assert result["planned_classroom_percent"] == 64.06
    assert result["planned_classroom_summary"] == "41 credited days / 64 planned classroom days."
    assert result["planned_classroom_days"] == 64
    # Kaushal shows 64.00%, which is this figure rounded to a whole number.
    assert Decimal("64.06").quantize(Decimal("1"), rounding=ROUND_HALF_UP) == Decimal("64")
    # The existing attendance % still rounds to a whole number. It is a different figure.
    assert calculate_attendance(41, 0, 64) == 64.0

    half = _punch(
        date(2026, 12, 5),
        calculated_status="half_day",
        official_status="half_day",
        official_categories='["half_day"]',
        in_time="10:30:00",
        out_time="18:00:00",
    )
    assert date(2026, 12, 5) not in days
    with_half = planned_classroom_result(records + [half], report_date=report, planned_days=64)
    assert with_half["credited_classroom_days"] == 42
    assert with_half["planned_classroom_percent"] == 65.63
    assert with_half["planned_classroom_summary"] == "42 credited days / 64 planned classroom days."

    unmarked_half = _punch(
        date(2026, 12, 5),
        calculated_status="half_day",
        official_status="half_day",
        official_categories='["half_day"]',
        in_time="",
        out_time="",
    )
    label_only = planned_classroom_result(records + [unmarked_half], report_date=report, planned_days=64)
    assert label_only["credited_classroom_days"] == 41.5
    assert label_only["planned_classroom_percent"] == 64.84
    assert label_only["planned_classroom_summary"] == "41.5 credited days / 64 planned classroom days."

    present_list_half = _punch(
        date(2026, 12, 4),
        calculated_status="half_day",
        official_status="half_day",
        official_categories='["half_day"]',
        in_time="10:52:05",
        out_time="19:08:09",
        raw_json='[{"category": "present"}]',
    )
    present_list_absent = _punch(
        date(2026, 12, 5),
        calculated_status="absent",
        official_status="absent",
        official_categories='["absent"]',
        in_time="16:56:00",
        out_time="18:23:09",
        raw_json='[{"category": "present"}]',
    )
    assert date(2026, 12, 4) not in days
    assert date(2026, 12, 5) not in days
    matched = planned_classroom_result(
        records + [present_list_half, present_list_absent],
        report_date=report,
        planned_days=64,
    )
    assert matched["credited_classroom_days"] == 43
    assert matched["planned_classroom_percent"] == 67.19

    duplicated = planned_classroom_result(records + [dict(records[0])], report_date=report, planned_days=64)
    assert duplicated["credited_classroom_days"] == 41

    sunday = _punch(date(2026, 11, 1))
    assert sunday["attendance_date"] == "2026-11-01"
    assert date(2026, 11, 1).weekday() == 6
    ojt = _punch(
        date(2026, 12, 4),
        official_status="ojt",
        official_categories='["ojt"]',
        calculated_status="full_day",
    )
    after = _punch(date(2026, 12, 7))
    absent = _punch(
        date(2026, 12, 5),
        calculated_status="absent",
        official_status="absent",
        in_time="",
        out_time="",
    )
    punched_absent = _punch(
        date(2026, 12, 5),
        calculated_status="absent",
        official_status="absent",
        official_categories='["absent"]',
        in_time="14:53:12",
        out_time="18:13:41",
        raw_json="[]",
    )
    came_in = planned_classroom_result(records + [punched_absent], report_date=report, planned_days=64)
    assert came_in["credited_classroom_days"] == 42
    assert came_in["planned_classroom_percent"] == 65.63
    check_in_only = _punch(
        date(2026, 12, 5),
        calculated_status="absent",
        official_status="absent",
        official_categories='["absent"]',
        in_time="08:35:57",
        out_time="",
        raw_json='[{"category": "present"}]',
    )
    one_punch = planned_classroom_result(records + [check_in_only], report_date=report, planned_days=64)
    assert one_punch["credited_classroom_days"] == 41.5
    assert one_punch["planned_classroom_percent"] == 64.84
    assert date(2026, 12, 4) not in days
    assert date(2026, 12, 5) not in days
    unchanged = planned_classroom_result(
        records + [dict(records[0]), sunday, ojt, after, absent],
        report_date=report,
        planned_days=64,
    )
    assert unchanged["credited_classroom_days"] == 41
    assert unchanged["planned_classroom_percent"] == 64.06
    later = planned_classroom_result(records + [ojt, after], report_date=date(2026, 12, 7), planned_days=64)
    assert later["credited_classroom_days"] == 42
    assert later["planned_classroom_days"] == 64
    assert later["planned_classroom_percent"] == 65.63

    missing = planned_classroom_result(records, report_date=report, planned_days=None)
    assert missing["planned_classroom_percent"] is None
    assert missing["planned_classroom_summary"] == PLANNED_DAYS_NOT_SET
    assert missing["credited_classroom_days"] is None
    assert parse_planned_classroom_days("") is None
    assert parse_planned_classroom_days("64") == 64
    with pytest.raises(ValueError):
        parse_planned_classroom_days(0)
    with pytest.raises(ValueError):
        parse_planned_classroom_days(1.5)
    with pytest.raises(ValueError):
        parse_planned_classroom_days(-2)
    with pytest.raises(ValueError):
        parse_planned_classroom_days("no")


def _batch_settings(code, centre):
    return {
        "state": "ANDHRA PRADESH",
        "pia": "KK Educational and Rural Development Society",
        "sanction_order": "SO26D021933",
        "training_center": centre,
        "batch_code": code,
        "batch_start_date": "2026-10-16",
        "expected_end_date": "",
        "status": "active",
    }


def _insert_candidate(conn, *, name, candidate_id, batch_id, batch_code):
    conn.execute(
        """
        INSERT INTO candidates (
            candidate_id, attendance_id, name, sr_no, candidate_status, add_remove_date,
            batch_registration_number, batch_id, created_at, updated_at
        ) VALUES (?, '1', ?, 1, 'Active', '2026-10-16', ?, ?, 'now', 'now')
        """,
        (candidate_id, name, batch_code, batch_id),
    )
    return conn.execute("SELECT id FROM candidates WHERE candidate_id = ?", (candidate_id,)).fetchone()["id"]


def _insert_record(conn, candidate_pk, batch_id, row):
    conn.execute(
        """
        INSERT INTO attendance_records (
            candidate_pk, attendance_date, batch_id, official_status, official_categories,
            calculated_status, in_time, out_time, data_source, last_synced_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'kaushal_portal', 'now')
        """,
        (
            candidate_pk,
            row["attendance_date"],
            batch_id,
            row["official_status"],
            row["official_categories"],
            row["calculated_status"],
            row["in_time"],
            row["out_time"],
        ),
    )


def test_planned_days_follow_the_batch_code_and_a_saved_edit_survives_reload(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "planned.db"))
    from app.db import init_db, read_conn, set_planned_classroom_days, transaction, upsert_batch

    init_db()
    with transaction() as conn:
        upsert_batch(conn, _batch_settings("BT26D099999", "KKERS-ONGOLE"))
        upsert_batch(conn, _batch_settings("bt26d023667", "KKERS-ONGOLE"))
        upsert_batch(conn, _batch_settings("BT26D023667", "Some Other Centre"))
    with read_conn() as conn:
        stored = {
            row["batch_code"]: row["planned_classroom_days"]
            for row in conn.execute("SELECT batch_code, planned_classroom_days FROM batches")
        }
    assert stored["BT26D023667"] == 64
    assert stored["BT26D099999"] is None
    assert stored["bt26d023667"] is None

    with transaction() as conn:
        set_planned_classroom_days(conn, "BT26D023667", 70)
        set_planned_classroom_days(conn, "BT26D099999", 40)
    init_db()
    with read_conn() as conn:
        stored = {
            row["batch_code"]: row["planned_classroom_days"]
            for row in conn.execute("SELECT batch_code, planned_classroom_days FROM batches")
        }
    assert stored["BT26D023667"] == 70
    assert stored["BT26D099999"] == 40

    with transaction() as conn:
        set_planned_classroom_days(conn, "BT26D023667", None)
        upsert_batch(conn, _batch_settings("BT26D023667", "Some Other Centre"))
    init_db()
    with read_conn() as conn:
        ongole = conn.execute(
            "SELECT planned_classroom_days FROM batches WHERE batch_code = 'BT26D023667'"
        ).fetchone()
        other = conn.execute(
            "SELECT planned_classroom_days FROM batches WHERE batch_code = 'BT26D099999'"
        ).fetchone()
    assert ongole["planned_classroom_days"] is None
    assert other["planned_classroom_days"] == 40


def test_planned_attendance_excel_lists_one_batch(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "planned-export.db"))
    from app.db import init_db, read_conn, set_planned_classroom_days, transaction, upsert_batch
    from app.reporting import planned_attendance_export_rows

    init_db()
    with transaction() as conn:
        batch_id = upsert_batch(conn, _batch_settings("BT26D023667", "KKERS-ONGOLE"))
        set_planned_classroom_days(conn, "BT26D023667", 64)
        other_id = upsert_batch(conn, _batch_settings("BT26D099999", "Other Centre"))
        set_planned_classroom_days(conn, "BT26D099999", 30)
        person = _insert_candidate(
            conn, name="Pavani", candidate_id="2628000001", batch_id=batch_id, batch_code="BT26D023667"
        )
        _insert_record(conn, person, batch_id, _punch(date(2026, 10, 16)))
        other = _insert_candidate(
            conn, name="Other Person", candidate_id="2628000002", batch_id=other_id, batch_code="BT26D099999"
        )
        _insert_record(conn, other, other_id, _punch(date(2026, 10, 16)))
    with read_conn() as conn:
        rows = planned_attendance_export_rows(conn, "BT26D023667")
    assert [row["Candidate"] for row in rows] == ["Pavani"]
    assert rows[0]["Total planned days"] == 64
    assert rows[0]["Credited days"] == 1.0
    assert rows[0]["Percentage"] == 2
    assert rows[0]["Full days to reach 75%"] == 47


def test_dashboard_and_exports_share_planned_classroom_attendance(tmp_path, monkeypatch):
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "metric.db"))
    fixed = date(2026, 12, 5)
    monkeypatch.setattr("app.reporting.today_ist", lambda: fixed)
    from app.calculator import full_days_to_reach
    from app.db import init_db, read_conn, set_json, set_planned_classroom_days, transaction, upsert_batch
    from app.reporting import candidate_export_sheets, daily_export_rows, dashboard, low_attendance_rows

    init_db()
    present_days = _classroom_dates(41, fixed)
    with transaction() as conn:
        ongole_id = upsert_batch(conn, _batch_settings("BT26D023667", "Some Other Centre"))
        other_id = upsert_batch(conn, {**_batch_settings("BT26D077777", "KKERS-ONGOLE"), "batch_start_date": "2026-12-01"})
        blank_id = upsert_batch(conn, _batch_settings("BT26D066666", "KKERS-ONGOLE"))
        set_planned_classroom_days(conn, "BT26D077777", 30)
        pavani_id = _insert_candidate(
            conn, name="Pavani", candidate_id="2628000001", batch_id=ongole_id, batch_code="BT26D023667"
        )
        for day in present_days:
            _insert_record(conn, pavani_id, ongole_id, _punch(day, candidate_pk=pavani_id))
        _insert_record(
            conn,
            pavani_id,
            ongole_id,
            _punch(
                date(2026, 12, 4),
                candidate_pk=pavani_id,
                official_status="ojt",
                official_categories='["ojt"]',
                calculated_status="full_day",
            ),
        )
        _insert_record(conn, pavani_id, ongole_id, _punch(date(2026, 12, 7), candidate_pk=pavani_id))
        other_id_candidate = _insert_candidate(
            conn, name="Other Batch", candidate_id="2628000002", batch_id=other_id, batch_code="BT26D077777"
        )
        for day in (date(2026, 12, 1), date(2026, 12, 2), date(2026, 12, 3), date(2026, 12, 4)):
            _insert_record(conn, other_id_candidate, other_id, _punch(day, candidate_pk=other_id_candidate))
        _insert_candidate(
            conn, name="Unset Batch", candidate_id="2628000003", batch_id=blank_id, batch_code="BT26D066666"
        )
        set_json(
            conn,
            "batch",
            {
                "state": "ANDHRA PRADESH",
                "pia": "PIA",
                "sanction_order": "SO",
                "training_center": "Some Other Centre",
                "batch_code": "BT26D023667",
                "batch_start_date": "2026-10-16",
                "expected_end_date": "",
            },
        )

    with read_conn() as conn:
        payload = dashboard(conn, "2026-12-05")
        pavani = next(row for row in payload["planned_attendance"] if row["name"] == "Pavani")
        assert pavani["planned_classroom_percent"] == 64.06
        assert pavani["planned_classroom_summary"] == "41 credited days / 64 planned classroom days."
        assert payload["batch"]["planned_classroom_days"] == 64
        sheets = candidate_export_sheets(conn)
        exported = next(row for row in sheets[0][1] if row["Candidate Name"] == "Pavani")
        assert exported["Planned Classroom Attendance %"] == 64.06
        assert exported["Planned classroom day counts"] == pavani["planned_classroom_summary"]
        assert exported["Attendance %"] == calculate_attendance(
            exported["Full Days"], exported["Half Days"], exported["Total Working Days"]
        )
        daily = daily_export_rows(conn, "2026-12-05")
        daily_row = next(row for row in daily if row["Candidate Name"] == "Pavani")
        assert daily_row["Planned Classroom Attendance %"] == 64.06
        assert daily_row["Attendance %"] == exported["Attendance %"]
        later_daily = daily_export_rows(conn, "2026-12-07")
        later_row = next(row for row in later_daily if row["Candidate Name"] == "Pavani")
        assert later_row["Planned Classroom Attendance %"] == 65.63
        assert later_row["Planned classroom day counts"].startswith("42 credited days / 64 ")
        assert later_row["Attendance %"] == exported["Attendance %"]
        low = low_attendance_rows(conn)
        if exported["Attendance %"] is not None and exported["Attendance %"] < 75:
            low_row = next(row for row in low if row["Candidate Name"] == "Pavani")
            assert low_row["Attendance %"] == exported["Attendance %"]
            assert low_row["Planned Classroom Attendance %"] == 64.06
            assert low_row["Full days to reach threshold"] == full_days_to_reach(
                exported["Full Days"] + exported["Half Days"] * 0.5,
                exported["Total Working Days"],
                75,
            )
        else:
            assert all(row["Candidate Name"] != "Pavani" for row in low)
        assert exported["Attendance %"] != exported["Planned Classroom Attendance %"]

    def show(code, start):
        with transaction() as conn:
            set_json(
                conn,
                "batch",
                {
                    "state": "ANDHRA PRADESH",
                    "pia": "PIA",
                    "sanction_order": "SO",
                    "training_center": "KKERS-ONGOLE",
                    "batch_code": code,
                    "batch_start_date": start,
                    "expected_end_date": "",
                },
            )

    show("BT26D077777", "2026-12-01")
    with read_conn() as conn:
        other_dash = dashboard(conn, "2026-12-05")
        assert [row["name"] for row in other_dash["planned_attendance"]] == ["Other Batch"]
        other = other_dash["planned_attendance"][0]
        assert other["planned_classroom_days"] == 30
        assert other["credited_classroom_days"] == 4
        assert other["planned_classroom_percent"] == 13.33
        assert other["planned_classroom_summary"] == "4 credited days / 30 planned classroom days."
        assert low_attendance_rows(conn) == []
        assert other_dash["below_threshold"] == []
        stats = candidate_export_sheets(conn)[0][1][0]
        # 5 Dec is still today, so the existing percentage leaves it out. Four finalized
        # class days are all present: 100%. Planned attendance stays 4 / 30.
        assert stats["Attendance %"] == 100.0
        assert stats["Planned Classroom Attendance %"] == 13.33

    show("BT26D066666", "2026-10-16")
    with read_conn() as conn:
        blank = dashboard(conn, "2026-12-05")
        person = blank["planned_attendance"][0]
        assert person["name"] == "Unset Batch"
        assert person["planned_classroom_percent"] is None
        assert person["planned_classroom_summary"] == "Planned classroom days not set."
        exported_blank = candidate_export_sheets(conn)[0][1][0]
        assert exported_blank["Planned Classroom Attendance %"] == "Planned classroom days not set."
        assert exported_blank["Attendance %"] == ""


def test_api_saves_planned_classroom_days_without_changing_other_batches(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "api-planned.db"))
    monkeypatch.setenv("ATTENDANCE_SKIP_SEED", "1")
    from fastapi.testclient import TestClient

    from app.db import init_db, transaction, upsert_batch
    from app.main import app

    init_db()
    with transaction() as conn:
        upsert_batch(conn, _batch_settings("BT26D023667", "Not Ongole"))
        upsert_batch(conn, _batch_settings("BT26D088888", "KKERS-ONGOLE"))

    def listed(client):
        payload = client.get("/api/batches")
        assert payload.status_code == 200
        return {row["batch_code"]: row["planned_classroom_days"] for row in payload.json()["batches"]}

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"})
        assert login.status_code == 200
        assert listed(client) == {"BT26D023667": 64, "BT26D088888": None}
        rejected = client.put(
            "/api/batches/BT26D088888/planned-classroom-days",
            json={"planned_classroom_days": 1.5},
        )
        assert rejected.status_code == 400
        assert client.put(
            "/api/batches/BT26D088888/planned-classroom-days",
            json={"planned_classroom_days": 0},
        ).status_code == 400
        saved = client.put(
            "/api/batches/BT26D088888/planned-classroom-days",
            json={"planned_classroom_days": 22},
        )
        assert saved.status_code == 200
        assert saved.json()["planned_classroom_days"] == 22
        assert listed(client)["BT26D023667"] == 64
        assert listed(client)["BT26D088888"] == 22
        edited = client.put(
            "/api/batches/BT26D023667/planned-classroom-days",
            json={"planned_classroom_days": 80},
        )
        assert edited.status_code == 200
        assert edited.json()["planned_classroom_days"] == 80

    init_db()
    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"}).status_code == 200
        assert listed(client) == {"BT26D023667": 80, "BT26D088888": 22}
        cleared = client.put(
            "/api/batches/BT26D023667/planned-classroom-days",
            json={"planned_classroom_days": None},
        )
        assert cleared.status_code == 200
        assert cleared.json()["planned_classroom_days"] is None
        assert listed(client)["BT26D088888"] == 22

    init_db()
    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"}).status_code == 200
        assert listed(client) == {"BT26D023667": None, "BT26D088888": 22}


def test_report_api_rows_match_the_date_table():
    from app.portal_parse import pick_portal_row, present_rows_from_report_api, summaries_from_report_api

    state = pick_portal_row(
        [{"stateCode": "AP", "stateName": "Andhra Pradesh"}, {"stateCode": "TS", "stateName": "Telangana"}],
        "ANDHRA PRADESH",
        "stateName",
        "stateCode",
    )
    center = pick_portal_row(
        [
            {"id": 1, "trainingCenterName": "KKERDS-Guntur"},
            {"id": 2, "trainingCenterName": "KKERDS-Ongole, Prakasam"},
        ],
        "KKERDS-ONGOLE",
        "trainingCenterName",
        "id",
    )
    dotted = pick_portal_row(
        [{"id": 9, "trainingCenterName": "K.K.E.R.D.S ONGOLE"}],
        "KKERDS-ONGOLE",
        "trainingCenterName",
    )
    assert state["stateCode"] == "AP"
    assert center["id"] == 2
    assert dotted["id"] == 9
    exact = pick_portal_row(
        [{"id": 1, "trainingCenterName": "KKERDS-Ongole"}, {"id": 2, "trainingCenterName": "KKERDS Ongole Centre"}],
        "KKERDS-ONGOLE",
        "trainingCenterName",
    )
    assert exact["id"] == 1
    assert pick_portal_row(
        [
            {"id": 1, "trainingCenterName": "KKERDS Ongole North"},
            {"id": 2, "trainingCenterName": "KKERDS Ongole South"},
        ],
        "KKERDS-ONGOLE",
        "trainingCenterName",
    ) is None

    summaries, warnings = summaries_from_report_api(
        [
            {
                "batch_id": 4059,
                "log_date": "16-10-2026",
                "candidate_enrolled": 30,
                "present_no": 22,
                "half_day": 3,
                "absent_no": 5,
                "rf_attendance": 0,
                "total_candiddate_ojt": 0,
                "is_log_fill": "Y",
            }
        ]
    )
    assert warnings == []
    assert summaries[0]["date"] == "2026-10-16"
    assert summaries[0]["present"] == 22
    assert summaries[0]["half_day"] == 3
    assert summaries[0]["logbook"] == "Completed"
    assert summaries[0]["log_date"] == "16-10-2026"

    rows = present_rows_from_report_api(
        [{"org_emp_code": "2628000001", "candidate_name": "Pavani", "IN_TIME": "09:05:00", "OUT_TIME": "18:01:00"}],
        "2026-10-16",
    )
    assert rows[0]["category"] == "present"
    assert rows[0]["candidate_id"] == "2628000001"
    assert rows[0]["in_time"] == "09:05:00"
    assert rows[0]["out_time"] == "18:01:00"

    from app.portal_parse import punches_from_candidate_details

    punches = punches_from_candidate_details(
        [
            {
                "candidateid": "2628756283",
                "attendanceid": "12345678",
                "batchregno": "BT26D023667",
                "consumedate": "07-12-2026",
                "intime": "08:54:08",
                "outtime": "18:03:28",
            }
        ]
    )
    assert punches[0]["candidate_id"] == "2628756283"
    assert punches[0]["attendance_id"] == "12345678"
    assert punches[0]["attendance_date"] == "2026-12-07"


def test_delete_batch_removes_its_candidates_and_leaves_other_batches(tmp_path, monkeypatch):
    pytest.importorskip("fastapi")
    monkeypatch.setenv("ATTENDANCE_DB", str(tmp_path / "api-delete-batch.db"))
    monkeypatch.setenv("ATTENDANCE_SKIP_SEED", "1")
    from fastapi.testclient import TestClient

    from app.db import init_db, set_json, transaction, upsert_batch
    from app.main import app

    init_db()
    with transaction() as conn:
        keep_id = upsert_batch(conn, _batch_settings("BT26D023667", "Keep Centre"))
        drop_id = upsert_batch(conn, _batch_settings("SO26D021932", "Drop Centre"))
        _insert_candidate(
            conn, name="Mekala Mersi", candidate_id="2628088917", batch_id=drop_id, batch_code="SO26D021932"
        )
        conn.execute(
            """
            INSERT INTO attendance_dates (batch_id, attendance_date, present_count)
            VALUES (?, '2026-11-20', 0)
            """,
            (drop_id,),
        )
        set_json(conn, "batch", {"batch_code": "SO26D021932", "training_center": "Drop Centre"})
        assert keep_id != drop_id

    with TestClient(app) as client:
        assert client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"}).status_code == 200
        missing = client.delete("/api/batches/NO-SUCH-BATCH")
        assert missing.status_code == 404
        deleted = client.delete("/api/batches/SO26D021932")
        assert deleted.status_code == 200
        assert deleted.json()["batch_code"] == "SO26D021932"
        listed = client.get("/api/batches")
        assert listed.status_code == 200
        codes = [row["batch_code"] for row in listed.json()["batches"]]
        assert codes == ["BT26D023667"]
        assert listed.json()["active_batch_code"] == "BT26D023667"


def test_incremental_sync_rereads_a_date_whose_present_names_were_not_saved():
    from app.sync_service import _should_process

    summary = {"date": "2026-10-12", "enrolled": 30, "present": 28, "half_day": 0, "absent": 2, "rf": 0, "ojt": 0, "logbook": "Completed"}
    existing = {
        "detail_synced": 1,
        "enrolled_count": 30,
        "present_count": 28,
        "half_day_count": 0,
        "absent_count": 2,
        "rf_attendance_count": 0,
        "ojt_attendance_count": 0,
        "logbook_status": "Completed",
    }
    assert _should_process(summary, existing, "incremental", None, None, stored_records=0) is True
    assert _should_process(summary, existing, "incremental", None, None, stored_records=28) is False
    absent_day = {**summary, "present": 0, "absent": 30}
    absent_saved = {**existing, "present_count": 0, "absent_count": 30}
    assert _should_process(absent_day, absent_saved, "incremental", None, None, stored_records=0) is False


def test_turso_reconnects_after_the_remote_stream_expires(monkeypatch):
    import sys
    import types

    from app import db

    class Raw:
        def __init__(self):
            self.fail = False
            self.closed = False

        def execute(self, sql, params=()):
            if self.fail:
                raise ValueError('Hrana: `api error: `status=404 Not Found, body={"error":"stream not found: abc"}``')

            class Cursor:
                description = [("1",)]

                def fetchone(self):
                    return (1,)

                def fetchall(self):
                    return [(1,)]

            return Cursor()

        def close(self):
            self.closed = True

    created = []

    def connect(**_kwargs):
        raw = Raw()
        created.append(raw)
        return raw

    monkeypatch.setenv("TURSO_DATABASE_URL", "libsql://example.turso.io")
    monkeypatch.setenv("TURSO_AUTH_TOKEN", "token")
    monkeypatch.setitem(sys.modules, "libsql", types.SimpleNamespace(connect=connect))
    monkeypatch.setattr(db, "_remote_conn", None)

    conn = db.connect()
    created[0].fail = True
    row = conn.execute("SELECT 1").fetchone()
    assert row["1"] == 1
    assert len(created) == 2
    assert created[0].closed is True
    db._remote_conn = None
