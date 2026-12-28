"""Excel datasets for the attendance reports available on the dashboard."""


def dashboard_report_sheets(data: dict, report: str = "all") -> list[tuple[str, list[dict]]]:
    if report not in {"all", "portal", "planned", "projection"}:
        raise ValueError("Choose portal, planned, projection, or all reports.")
    batch = data["batch"]
    portal = data["portal_attendance"]
    projection = data["attendance_projection"]
    sheets = []
    if report in {"all", "portal"}:
        sheets.append(("Portal Attendance", [{
            "Candidate Name": row["name"], "Candidate Id": row["candidate_id"],
            "Portal Attendance %": row["percent"],
            "Status": "Available" if row["percent"] is not None else "Not returned by portal",
        } for row in portal["candidates"]]))
    if report in {"all", "planned"}:
        sheets.append(("Planned Attendance", [{
            "Candidate Name": row["name"], "Candidate Id": row["candidate_id"],
            "Credited Days": row["credited_classroom_days"],
            "Planned Classroom Days": row["planned_classroom_days"],
            "Planned Classroom Attendance %": row["planned_classroom_percent"],
            "Full Days Needed": row["planned_days_to_threshold"],
            "Target %": row["planned_threshold"],
        } for row in sorted(data["planned_attendance"], key=lambda row: row["name"].casefold())]))
    if report in {"all", "projection"}:
        rows = [{
            "Candidate Name": row["name"], "Candidate Id": row["candidate_id"],
            "Credited Days": row["credited_days"], "Planned Classroom Days": row["planned_days"],
            "Full Days Needed": row["days_needed"], "Classes Remaining": row["remaining_days"],
            "Maximum Attendance %": row["maximum_percent"], "Days Short of Target": row["shortfall_days"],
            "Can Reach Target?": "Already reached" if row["target_reached"] else "Yes" if row["can_reach"] else "No",
        } for row in projection["candidates"]]
        if not projection["available"]:
            rows = [{"Message": "Set the batch end date and planned classroom days to calculate this report."}]
        sheets.append(("Days Needed", rows))
    sheets.append(("Report Details", [{
        "Batch": batch.get("batch_code"), "Training Centre": batch.get("training_center"),
        "Local Report Date": data["planned_report_date"],
        "Classroom Plan End Date": projection["end_date"],
        "Registered Batch End Date": batch.get("expected_end_date"),
        "Portal Last Read": portal["fetched_at"],
        "Target %": projection["threshold"],
        "Notes": "Portal percentages are Kaushal's latest synced values. Planned attendance and days needed use local classroom calculations and the selected report date.",
    }]))
    return sheets
