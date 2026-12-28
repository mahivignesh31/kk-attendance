"""Background synchronization. Portal data is only written into the local database."""

from __future__ import annotations

import json
import logging
import queue
import threading
from datetime import timedelta

from .calculator import now_iso, parse_date, today_ist
from .db import transaction, upsert_batch
from .portal import PortalClient, PortalError, SyncCancelled
from .reconcile import reconcile_date

logger = logging.getLogger("attendance.sync")

PROGRESS_FIELDS = {
    "status",
    "finished_at",
    "progress_step",
    "progress_current",
    "progress_total",
    "dates_discovered",
    "dates_processed",
    "records_saved",
    "message",
    "error_log",
}


class SyncManager:
    def __init__(self):
        self.cancel_event = threading.Event()
        self.login_event = threading.Event()
        self.portal = PortalClient(self)
        self._lock = threading.Lock()
        self._busy = False
        self._jobs: queue.Queue = queue.Queue()
        self._browser_thread = threading.Thread(target=self._browser_loop, name="kaushal-browser", daemon=True)
        self._browser_thread.start()

    def start(
        self,
        mode: str,
        date_from: str | None,
        date_to: str | None,
        batch_code: str | None = None,
        batch_codes: list[str] | None = None,
    ) -> int:
        codes = [code for code in (batch_codes or []) if code]
        if not codes and batch_code:
            codes = [batch_code]
        with self._lock:
            if self._busy:
                raise RuntimeError("A sync is already running.")
            self._busy = True
        self.cancel_event.clear()
        self.login_event.clear()
        try:
            with transaction() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO sync_history (
                        started_at, status, mode, date_from, date_to, progress_step, message
                    ) VALUES (?, 'running', ?, ?, ?, 'connecting', 'Connecting to Portal')
                    """,
                    (now_iso(), mode, date_from, date_to),
                )
                sync_id = int(cursor.lastrowid)
            self._jobs.put((sync_id, mode, date_from, date_to, codes or None))
        except Exception:
            with self._lock:
                self._busy = False
            raise
        return sync_id

    def _browser_loop(self) -> None:
        """Playwright can only be used on the thread that started it. This thread never exits."""
        while True:
            job = self._jobs.get()
            if job and job[0] == "__open_live__":
                try:
                    from .config import PORTAL_CANDIDATE_DETAILS_URL

                    self.portal.open_browser(force=True)
                    try:
                        self.portal._goto(PORTAL_CANDIDATE_DETAILS_URL)
                    except Exception:
                        logger.info("Chromium live window opened — sign into Kaushal if the report is not visible yet")
                except Exception:
                    logger.exception("Could not open the Chromium live window")
                continue
            if job and job[0] == "__candidate_details__":
                try:
                    self._refresh_candidate_details(int(job[1]))
                except Exception:
                    logger.exception("Candidate ID refresh %s failed outside the handler", job[1])
                finally:
                    with self._lock:
                        self._busy = False
                continue
            sync_id, mode, date_from, date_to, batch_codes = job
            try:
                self._run(sync_id, mode, date_from, date_to, batch_codes)
            except Exception:
                logger.exception("Sync %s ended outside the normal handler", sync_id)
            finally:
                with self._lock:
                    self._busy = False

    def request_open_live_window(self) -> None:
        """Queue Chromium open on the Playwright browser thread (never from a request thread)."""
        self._jobs.put(("__open_live__", None, None, None, None))

    def start_candidate_details(self) -> int:
        """Read every member on the Candidate Attendance Report by Candidate ID."""
        with self._lock:
            if self._busy:
                raise RuntimeError("A sync is already running.")
            self._busy = True
        self.cancel_event.clear()
        self.login_event.clear()
        try:
            with transaction() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO sync_history (
                        started_at, status, mode, progress_step, message
                    ) VALUES (?, 'running', 'candidate_ids', 'connecting', ?)
                    """,
                    (
                        now_iso(),
                        "Opening the Candidate Attendance Report for every member",
                    ),
                )
                sync_id = int(cursor.lastrowid)
            self._jobs.put(("__candidate_details__", sync_id, None, None, None))
        except Exception:
            with self._lock:
                self._busy = False
            raise
        return sync_id

    def cancel(self) -> None:
        self.cancel_event.set()
        self.login_event.set()
        with transaction() as conn:
            row = conn.execute(
                """
                SELECT id FROM sync_history
                WHERE status IN ('running', 'awaiting_login', 'cancelling')
                ORDER BY id DESC LIMIT 1
                """
            ).fetchone()
            if row:
                conn.execute(
                    """
                    UPDATE sync_history
                    SET status = 'cancelling',
                        progress_step = 'cancelling',
                        message = 'Stopping sync…'
                    WHERE id = ?
                    """,
                    (row["id"],),
                )

    def notify_login(self) -> None:
        self.login_event.set()

    def update(self, sync_id: int, **fields) -> None:
        assignments = []
        values = []
        for key, value in fields.items():
            if key not in PROGRESS_FIELDS:
                continue
            assignments.append(f"{key} = ?")
            values.append(value)
        if not assignments:
            return
        values.append(sync_id)
        with transaction() as conn:
            conn.execute(f"UPDATE sync_history SET {', '.join(assignments)} WHERE id = ?", values)

    def log(self, sync_id: int, message: str) -> None:
        logger.info("sync %s: %s", sync_id, message)
        with transaction() as conn:
            current = conn.execute("SELECT error_log FROM sync_history WHERE id = ?", (sync_id,)).fetchone()
            text = ((current["error_log"] or "") + "\n" + message).strip()
            conn.execute("UPDATE sync_history SET error_log = ? WHERE id = ?", (text[-30000:], sync_id))

    def _refresh_candidate_details(self, sync_id: int) -> None:
        """Submit every member's Candidate ID on the Candidate Attendance Report."""
        from collections import defaultdict

        from .calculator import validate_rules
        from .candidate_sync import reconcile_punch_date
        from .config import PORTAL_CANDIDATE_DETAILS_URL
        from .db import get_json
        from .matching import clean_id
        from .portal_parse import punches_from_candidate_details
        from .reporting import recalculate_all

        saved = 0
        id_updates = 0
        failed = 0
        try:
            self.portal.sync_id = sync_id
            self.update(sync_id, status="running", progress_step="connecting", message="Opening Candidate Attendance Report")
            if not self.portal.alive():
                self.portal.open_browser()
            try:
                href = self.portal.page.evaluate("() => location.href") or ""
            except Exception:
                href = ""
            if "kaushal.dord.gov.in" not in href:
                self.portal._goto(PORTAL_CANDIDATE_DETAILS_URL)
                self.portal._wait_for_app()
            if not self.portal._login_ready():
                self.portal._wait_for_manual_login()

            with transaction() as conn:
                rules = validate_rules(get_json(conn, "rules") or {})
                candidates = [
                    dict(row)
                    for row in conn.execute(
                        """
                        SELECT * FROM candidates
                        ORDER BY batch_registration_number, sr_no, id
                        """
                    )
                ]
                batch_ids = {
                    row["batch_code"]: row["id"]
                    for row in conn.execute("SELECT id, batch_code FROM batches")
                }
            total = len(candidates)
            self.update(
                sync_id,
                status="running",
                progress_step="extracting_records",
                progress_current=0,
                progress_total=total,
                message=f"Reading Candidate IDs for {total} members",
            )
            if total == 0:
                raise PortalError("No candidates are stored yet.")

            step = 8
            for offset in range(0, total, step):
                if self.cancel_event.is_set():
                    raise SyncCancelled("Sync cancelled by the administrator.")
                group = candidates[offset : offset + step]
                pairs = [
                    (clean_id(item.get("candidate_id")), clean_id(item.get("attendance_id")))
                    for item in group
                ]
                payloads = self.portal.fetch_candidate_attendance_details(pairs)
                with transaction() as conn:
                    for candidate, payload in zip(group, payloads):
                        rows, problem = _detail_list(payload)
                        if problem:
                            failed += 1
                            self.log(sync_id, f"{candidate.get('candidate_id')}: {problem}")
                            continue
                        punches = punches_from_candidate_details(rows)
                        if _store_portal_ids(conn, candidate, punches):
                            id_updates += 1
                        batch_id = candidate.get("batch_id") or batch_ids.get(candidate.get("batch_registration_number"))
                        if not batch_id or not punches:
                            continue
                        by_day: dict[str, list[dict]] = defaultdict(list)
                        for punch in punches:
                            day = punch.get("attendance_date")
                            if day:
                                by_day[day].append(punch)
                        for day, day_punches in by_day.items():
                            _summary, result = reconcile_punch_date(
                                attendance_day=parse_date(day),
                                day_punches=day_punches,
                                candidates=[candidate],
                                rules=rules,
                            )
                            saved += _persist_date(
                                conn,
                                int(batch_id),
                                _summary,
                                result,
                                sync_id,
                                replace=False,
                                mark_date_synced=False,
                            )
                done = min(offset + step, total)
                self.update(
                    sync_id,
                    progress_current=done,
                    progress_total=total,
                    records_saved=saved,
                    message=f"Candidate IDs {done} of {total} · updated {id_updates} · saved {saved} attendance rows",
                )

            with transaction() as conn:
                recalculate_all(conn, rules)
            self.update(
                sync_id,
                status="completed",
                finished_at=now_iso(),
                progress_step="completed",
                progress_current=total,
                progress_total=total,
                records_saved=saved,
                message=(
                    f"Updated {id_updates} member IDs from the Candidate Attendance Report. "
                    f"Saved {saved} attendance rows."
                    + (f" {failed} could not be read." if failed else "")
                ),
            )
        except SyncCancelled:
            self.update(
                sync_id,
                status="cancelled",
                finished_at=now_iso(),
                progress_step="cancelled",
                records_saved=saved,
                message=f"Stopped. Updated {id_updates} member IDs and saved {saved} attendance rows.",
            )
        except Exception as exc:
            logger.exception("Candidate ID refresh %s failed", sync_id)
            message = _friendly_sync_error(exc)
            self.log(sync_id, message)
            self.update(
                sync_id,
                status="failed",
                finished_at=now_iso(),
                progress_step="failed",
                records_saved=saved,
                message=f"Candidate ID update failed: {message}",
            )

    def _run(
        self,
        sync_id: int,
        mode: str,
        date_from: str | None,
        date_to: str | None,
        batch_codes: list[str] | None = None,
    ) -> None:
        saved = 0
        processed = 0
        try:
            with transaction() as conn:
                from .db import get_json

                active = get_json(conn, "batch") or {}
                rules_base = dict(get_json(conn, "rules") or {})
                if batch_codes:
                    codes = list(batch_codes)
                else:
                    code = (active.get("batch_code") or "").strip()
                    if not code:
                        raise PortalError("Select a training centre (or batch) before syncing.")
                    codes = [code]
                batches: list[dict] = []
                for code in codes:
                    stored = conn.execute("SELECT * FROM batches WHERE batch_code = ?", (code,)).fetchone()
                    if stored is None:
                        raise PortalError(f"Batch {code} was not found.")
                    batches.append(dict(stored))
            if not batches:
                raise PortalError("No batches to sync for this training centre.")

            self._open_candidate_details_page(sync_id)

            batch_failures = 0
            candidate_failures = 0
            date_failures = 0
            dates_discovered = 0
            for batch_index, stored in enumerate(batches, start=1):
                if self.cancel_event.is_set():
                    raise SyncCancelled("Sync cancelled by the administrator.")
                code = stored["batch_code"]
                self.update(
                    sync_id,
                    status="running",
                    progress_step="extracting_records",
                    message=f"Syncing {code} ({batch_index} of {len(batches)})",
                )
                self.log(sync_id, f"Starting batch {code} ({batch_index}/{len(batches)})")
                try:
                    batch_saved, batch_processed, batch_discovered, cand_fail, day_fail = self._sync_one_batch_from_candidate_page(
                        sync_id=sync_id,
                        mode=mode,
                        date_from=date_from,
                        date_to=date_to,
                        stored=stored,
                        rules_base=rules_base,
                        batch_label=f"{code} ({batch_index}/{len(batches)})",
                    )
                except SyncCancelled:
                    raise
                except Exception as exc:
                    batch_failures += 1
                    self.log(sync_id, f"{code}: {_friendly_sync_error(exc)}")
                    logger.exception("Batch %s failed", code)
                    continue
                saved += batch_saved
                processed += batch_processed
                dates_discovered += batch_discovered
                candidate_failures += cand_fail
                date_failures += day_fail
                self.update(
                    sync_id,
                    dates_discovered=dates_discovered,
                    dates_processed=processed,
                    records_saved=saved,
                )

            if self.cancel_event.is_set():
                raise SyncCancelled("Sync cancelled by the administrator.")
            with transaction() as conn:
                from .reporting import recalculate_all

                recalculate_all(conn, rules_base)

            total_batches = len(batches)
            status = "completed"
            if batch_failures == total_batches:
                status = "failed"
            elif batch_failures or (date_failures and processed == 0 and saved == 0):
                status = "failed" if saved == 0 and processed == 0 else "completed"
            if candidate_failures and status == "completed":
                self.log(
                    sync_id,
                    f"{candidate_failures} candidate(s) could not be read; other records were saved.",
                )
            if batch_failures and status == "completed":
                self.log(sync_id, f"{batch_failures} batch(es) failed; other batches were saved.")
            centre_note = f" · {total_batches} batch(es)" if total_batches > 1 else ""
            self.update(
                sync_id,
                status=status,
                finished_at=now_iso(),
                progress_step="completed" if status == "completed" else "failed",
                message=(
                    f"Sync Completed{centre_note}"
                    if status == "completed"
                    else "Sync finished with errors. See the log."
                ),
                dates_discovered=dates_discovered,
                dates_processed=processed,
                records_saved=saved,
            )
        except SyncCancelled as exc:
            self.update(
                sync_id,
                status="cancelled",
                finished_at=now_iso(),
                progress_step="cancelled",
                message=f"Sync stopped. Saved {saved} records before cancel.",
                records_saved=saved,
            )
        except Exception as exc:
            logger.exception("Sync %s failed", sync_id)
            message = _friendly_sync_error(exc)
            self.log(sync_id, message)
            self.update(
                sync_id,
                status="failed",
                finished_at=now_iso(),
                progress_step="failed",
                message=f"Sync failed: {message}",
                records_saved=saved,
            )

    def _open_candidate_details_page(self, sync_id: int) -> None:
        """Open the Candidate ID / Attendance ID report the administrator selected."""
        from .config import PORTAL_CANDIDATE_DETAILS_URL

        self.portal.sync_id = sync_id
        self.update(
            sync_id,
            status="running",
            progress_step="loading_report",
            message="Opening the Candidate ID attendance page",
        )
        if not self.portal.alive():
            self.portal.open_browser()
        try:
            href = (self.portal.page.evaluate("() => location.href") or "").lower()
        except Exception:
            href = ""
        if "candidate-attendance-details" not in href:
            self.portal._goto(PORTAL_CANDIDATE_DETAILS_URL)
            self.portal._wait_for_app()
        if not self.portal._login_ready():
            self.portal._wait_for_manual_login()
        if not self.portal._candidate_id_form_visible():
            self.portal._goto(PORTAL_CANDIDATE_DETAILS_URL)
            self.portal._wait_for_app()
        if not self.portal._on_candidate_details():
            raise PortalError(
                "Open Kaushal → Candidate Attendance Report (Candidate ID or Attendance ID), then run sync again."
            )

    def _refresh_assessment_attendance(self, sync_id: int, batch: dict) -> None:
        from .portal_attendance import save_assessment_attendance

        try:
            portal_id, rows = self.portal.read_assessment_attendance(batch)
            with transaction() as conn:
                count = save_assessment_attendance(conn, batch["batch_code"], portal_id, rows)
            self.log(sync_id, f"{batch['batch_code']}: refreshed {count} server-calculated portal percentages.")
        except SyncCancelled:
            raise
        except Exception:
            self.log(sync_id, f"{batch['batch_code']}: portal percentages could not be refreshed; check their last refresh time.")
            logger.warning("Assessment attendance refresh failed for %s", batch.get("batch_code"))

    def _sync_one_batch_from_candidate_page(
        self,
        *,
        sync_id: int,
        mode: str,
        date_from: str | None,
        date_to: str | None,
        stored: dict,
        rules_base: dict,
        batch_label: str,
    ) -> tuple[int, int, int, int, int]:
        """Read this batch from the Candidate ID page, one member at a time."""
        from collections import defaultdict

        from .candidate_sync import filter_dates, reconcile_punch_date
        from .matching import clean_id
        from .portal_parse import punches_from_candidate_details

        rules = dict(rules_base)
        for key in ("training_start", "training_end", "lunch_start", "lunch_end"):
            if stored.get(key):
                rules[key] = stored[key]
        code = stored.get("batch_code")
        with transaction() as conn:
            batch_id = int(stored["id"])
            candidates = [
                dict(row)
                for row in conn.execute(
                    """
                    SELECT * FROM candidates
                    WHERE batch_id = ? OR batch_registration_number = ?
                    ORDER BY sr_no, id
                    """,
                    (batch_id, code),
                )
            ]
            existing = {
                row["attendance_date"]: dict(row)
                for row in conn.execute("SELECT * FROM attendance_dates WHERE batch_id = ?", (batch_id,))
            }
        if not candidates:
            raise PortalError(f"{batch_label}: import the master candidate workbook before syncing.")

        self._refresh_assessment_attendance(sync_id, stored)

        total = len(candidates)
        self.update(
            sync_id,
            status="running",
            progress_step="extracting_records",
            progress_current=0,
            progress_total=total,
            message=f"{batch_label} · reading {total} Candidate IDs",
        )
        punches_by_day: dict[str, list[dict]] = defaultdict(list)
        readable: list[dict] = []
        failed = 0
        step = 8
        for offset in range(0, total, step):
            if self.cancel_event.is_set():
                raise SyncCancelled("Sync cancelled by the administrator.")
            group = candidates[offset : offset + step]
            pairs = [
                (clean_id(item.get("candidate_id")), clean_id(item.get("attendance_id")))
                for item in group
            ]
            payloads = self.portal.fetch_candidate_attendance_details(pairs)
            for candidate, payload in zip(group, payloads):
                rows, problem = _detail_list(payload)
                if problem:
                    failed += 1
                    self.log(sync_id, f"{batch_label} · {candidate.get('candidate_id')}: {problem}")
                    continue
                readable.append(candidate)
                for punch in punches_from_candidate_details(rows):
                    day = punch.get("attendance_date")
                    if day:
                        punches_by_day[day].append(punch)
            done = min(offset + step, total)
            self.update(
                sync_id,
                progress_current=done,
                progress_total=total,
                message=f"{batch_label} · Candidate IDs {done} of {total}",
            )

        selected = filter_dates(
            list(punches_by_day),
            mode=mode,
            date_from=date_from,
            date_to=date_to,
            existing=existing,
        )
        saved = 0
        processed = 0
        failures = 0
        date_total = len(selected)
        self.update(
            sync_id,
            progress_step="processing_dates",
            progress_current=0,
            progress_total=date_total,
            dates_discovered=len(punches_by_day),
            message=f"{batch_label} · {date_total} dates from the Candidate ID page",
        )
        if date_total == 0:
            self.log(sync_id, f"{batch_label}: no attendance dates needed saving.")
            return saved, processed, len(punches_by_day), failed, failures

        mark_synced = failed == 0
        for index, day in enumerate(selected, start=1):
            if self.cancel_event.is_set():
                raise SyncCancelled("Sync cancelled by the administrator.")
            self.update(
                sync_id,
                progress_step="processing_dates",
                progress_current=index,
                progress_total=date_total,
                message=f"{batch_label} · saving {day} ({index} of {date_total})",
            )
            try:
                summary, result = reconcile_punch_date(
                    attendance_day=parse_date(day),
                    day_punches=punches_by_day.get(day, []),
                    candidates=readable,
                    rules=rules,
                )
                with transaction() as conn:
                    _upsert_summary(conn, batch_id, summary)
                    written = _persist_date(
                        conn,
                        batch_id,
                        summary,
                        result,
                        sync_id,
                        replace=mode in {"full", "range"},
                        mark_date_synced=mark_synced,
                    )
                saved += written
                processed += 1
            except SyncCancelled:
                raise
            except Exception as exc:
                failures += 1
                self.log(sync_id, f"{batch_label} · {day}: {exc}")
                logger.exception("Date %s failed", day)
        return saved, processed, len(punches_by_day), failed, failures

    def _sync_one_batch(
        self,
        *,
        sync_id: int,
        mode: str,
        date_from: str | None,
        date_to: str | None,
        stored: dict,
        rules_base: dict,
        batch_label: str,
    ) -> tuple[int, int, int, int, int]:
        """Sync one batch after the portal session is open. Returns saved, processed, discovered, candidate_failures, date_failures."""
        rules = dict(rules_base)
        batch = {
            "state": stored.get("state"),
            "pia": stored.get("pia"),
            "sanction_order": stored.get("sanction_order"),
            "training_center": stored.get("training_center"),
            "batch_code": stored.get("batch_code"),
            "batch_start_date": stored.get("batch_start_date"),
            "expected_end_date": stored.get("expected_end_date"),
        }
        for key in ("training_start", "training_end", "lunch_start", "lunch_end"):
            if stored.get(key):
                rules[key] = stored[key]

        with transaction() as conn:
            from .db import set_json

            set_json(conn, "batch", batch)
            batch_id = upsert_batch(conn, batch)
            candidates = [
                dict(row)
                for row in conn.execute(
                    """
                    SELECT * FROM candidates
                    WHERE batch_id = ? OR batch_registration_number = ?
                    ORDER BY sr_no, id
                    """,
                    (batch_id, batch.get("batch_code")),
                )
            ]
        if not candidates:
            raise PortalError(f"{batch_label}: import the master candidate workbook before syncing.")

        discovered, portal_batch_id = self.portal.read_report_dates(batch)
        fast_report = True
        discovered.sort(key=lambda item: item["date"])
        today = today_ist().isoformat()
        discovered = [row for row in discovered if row.get("date") and row["date"] <= today]
        with transaction() as conn:
            for row in discovered:
                _upsert_summary(conn, batch_id, row)
            existing = {
                row["attendance_date"]: dict(row)
                for row in conn.execute("SELECT * FROM attendance_dates WHERE batch_id = ?", (batch_id,))
            }
            stored_records = {
                row["attendance_date"]: row["n"]
                for row in conn.execute(
                    """
                    SELECT attendance_date, COUNT(*) AS n
                    FROM attendance_records
                    WHERE batch_id = ?
                    GROUP BY attendance_date
                    """,
                    (batch_id,),
                )
            }
        selected = [
            row
            for row in discovered
            if _should_process(
                row,
                existing.get(row["date"]),
                mode,
                date_from,
                date_to,
                stored_records=stored_records.get(row["date"], 0),
            )
        ]
        if mode == "range" and date_from and date_to:
            missing = _dates_not_on_portal(discovered, date_from, date_to)
            if missing:
                self.log(
                    sync_id,
                    f"{batch_label}: the Candidate Attendance Report did not list "
                    + ", ".join(missing[:40])
                    + ("…" if len(missing) > 40 else ""),
                )
        candidate_failures = 0

        saved = 0
        processed = 0
        failures = 0
        total = len(selected)
        self.update(
            sync_id,
            progress_step="processing_dates",
            progress_current=0,
            progress_total=total,
            dates_discovered=len(discovered),
            status="running",
            message=f"{batch_label} · Candidate Attendance Report has {len(discovered)} dates",
        )
        if total == 0:
            self.log(sync_id, f"{batch_label}: no attendance dates needed saving.")
            return saved, processed, len(discovered), candidate_failures, failures

        present_by_date: dict[str, list[dict]] = {}
        if fast_report:
            present_by_date = self.portal.read_present_rows(portal_batch_id, selected)

        for index, summary in enumerate(selected, start=1):
            if self.cancel_event.is_set():
                raise SyncCancelled("Sync cancelled by the administrator.")
            day = summary.get("date")
            self.update(
                sync_id,
                progress_step="processing_dates",
                progress_current=index,
                progress_total=total,
                message=f"{batch_label} · reading {day} ({index} of {total})",
            )
            try:
                if fast_report:
                    details = present_by_date.get(day, [])
                    opened = {"present"}
                    for category in ("half_day", "absent", "rf", "ojt"):
                        if not summary.get(category):
                            opened.add(category)
                    failed: set[str] = set()
                    notes = []
                else:
                    details, opened, failed, notes = self.portal.extract_date(summary)
                for note in notes:
                    self.log(sync_id, f"{batch_label}: {note}")
                result = reconcile_date(
                    attendance_day=parse_date(day),
                    summary=summary,
                    detail_rows=details,
                    candidates=candidates,
                    rules=rules,
                    opened_categories=opened,
                    failed_categories=failed,
                )
                with transaction() as conn:
                    written = _persist_date(
                        conn,
                        batch_id,
                        summary,
                        result,
                        sync_id,
                        replace=mode in {"full", "range"},
                    )
                saved += written
                processed += 1
            except SyncCancelled:
                raise
            except Exception as exc:
                failures += 1
                self.log(sync_id, f"{batch_label} · {day}: {exc}")
                logger.exception("Date %s failed", day)
            self.update(
                sync_id,
                progress_step="saving",
                progress_current=processed + failures,
                progress_total=total,
                records_saved=saved,
                message=f"{batch_label} · saving dates ({processed + failures} of {total}) · saved {saved}",
            )
        return saved, processed, len(discovered), candidate_failures, failures


def _detail_list(payload: object) -> tuple[list[dict], str | None]:
    if not isinstance(payload, dict):
        return [], "Kaushal returned an unreadable response."
    status = payload.get("status")
    if status in (401, 403):
        raise PortalError("Kaushal session expired. Sign in again in Chrome, then run this again.")
    data = payload.get("data")
    if not isinstance(data, dict):
        return [], "Kaushal did not return attendance rows."
    code = data.get("responseCode")
    wrapped = data.get("wrappedList")
    if code not in (200, "200", None):
        message = data.get("errorMsg") or data.get("responseDesc") or f"response {code}"
        return [], str(message)
    if not isinstance(wrapped, list):
        return [], None
    return [row for row in wrapped if isinstance(row, dict)], None


def _store_portal_ids(conn, candidate: dict, punches: list[dict]) -> bool:
    from .matching import clean_id

    portal_cid = ""
    portal_aid = ""
    for punch in punches:
        if punch.get("candidate_id"):
            portal_cid = punch["candidate_id"]
        if punch.get("attendance_id"):
            portal_aid = punch["attendance_id"]
    changed = False
    local_cid = clean_id(candidate.get("candidate_id"))
    if portal_cid and portal_cid != local_cid:
        taken = conn.execute(
            "SELECT id FROM candidates WHERE candidate_id = ? AND id != ?",
            (portal_cid, candidate["id"]),
        ).fetchone()
        if taken is None:
            conn.execute("UPDATE candidates SET candidate_id = ? WHERE id = ?", (portal_cid, candidate["id"]))
            candidate["candidate_id"] = portal_cid
            changed = True
    local_aid = clean_id(candidate.get("attendance_id"))
    if portal_aid and portal_aid != local_aid:
        taken = conn.execute(
            "SELECT id FROM candidates WHERE attendance_id = ? AND id != ?",
            (portal_aid, candidate["id"]),
        ).fetchone()
        if taken is None:
            conn.execute("UPDATE candidates SET attendance_id = ? WHERE id = ?", (portal_aid, candidate["id"]))
            candidate["attendance_id"] = portal_aid
            changed = True
    return changed


def _friendly_sync_error(exc: Exception) -> str:
    text = str(exc)
    lowered = text.lower()
    if "cannot switch to a different thread" in lowered or "has been closed" in lowered or "targetclosed" in lowered:
        return "The Chromium window closed before the portal finished loading. Start the sync again and leave that window open."
    return text


def _should_process(
    summary: dict,
    existing: dict | None,
    mode: str,
    date_from: str | None,
    date_to: str | None,
    stored_records: int = 0,
) -> bool:
    if mode == "range":
        if date_from and summary["date"] < date_from:
            return False
        if date_to and summary["date"] > date_to:
            return False
        return True
    if mode == "full":
        return True
    if existing is None or not existing.get("detail_synced"):
        return True
    comparisons = (
        ("enrolled_count", "enrolled"),
        ("present_count", "present"),
        ("half_day_count", "half_day"),
        ("absent_count", "absent"),
        ("rf_attendance_count", "rf"),
        ("ojt_attendance_count", "ojt"),
    )
    for column, key in comparisons:
        if existing.get(column) != summary.get(key):
            return True
    old_log = existing.get("logbook_status") or None
    new_log = summary.get("logbook") or None
    if old_log != new_log:
        return True
    # The date table can be saved while the present-list names are still missing.
    return stored_records == 0 and int(summary.get("present") or 0) > 0


def _dates_not_on_portal(discovered: list[dict], date_from: str, date_to: str) -> list[str]:
    present = {row["date"] for row in discovered}
    start = parse_date(date_from)
    end = parse_date(date_to)
    if start is None or end is None:
        return []
    missing = []
    cursor = start
    while cursor <= end:
        iso = cursor.isoformat()
        if iso not in present:
            missing.append(iso)
        cursor += timedelta(days=1)
    return missing


def _upsert_summary(conn, batch_id: int, row: dict) -> None:
    conn.execute(
        """
        INSERT INTO attendance_dates (
            batch_id, attendance_date, enrolled_count, present_count, half_day_count,
            absent_count, rf_attendance_count, ojt_attendance_count, logbook_status,
            portal_date_text, detail_synced, portal_synced_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
        ON CONFLICT(batch_id, attendance_date) DO UPDATE SET
            enrolled_count = excluded.enrolled_count,
            present_count = excluded.present_count,
            half_day_count = excluded.half_day_count,
            absent_count = excluded.absent_count,
            rf_attendance_count = excluded.rf_attendance_count,
            ojt_attendance_count = excluded.ojt_attendance_count,
            logbook_status = excluded.logbook_status,
            portal_date_text = excluded.portal_date_text,
            portal_synced_at = excluded.portal_synced_at
        """,
        (
            batch_id,
            row["date"],
            row.get("enrolled"),
            row.get("present"),
            row.get("half_day"),
            row.get("absent"),
            row.get("rf"),
            row.get("ojt"),
            row.get("logbook"),
            row.get("portal_date"),
            now_iso(),
        ),
    )


def _persist_date(
    conn,
    batch_id: int,
    summary: dict,
    result,
    sync_id: int,
    replace: bool,
    mark_date_synced: bool = True,
) -> int:
    unmatched = any(issue.issue_type == "unmatched_portal_candidate" for issue in result.issues)
    complete = bool(result.complete) and not unmatched
    if replace and complete:
        keep = [record.candidate_pk for record in result.records]
        counts_empty = all((summary.get(key) or 0) == 0 for key in ("present", "half_day", "absent", "rf", "ojt"))
        if keep:
            marks = ",".join("?" for _ in keep)
            conn.execute(
                f"""
                DELETE FROM attendance_records
                WHERE batch_id = ? AND attendance_date = ? AND candidate_pk NOT IN ({marks})
                """,
                [batch_id, summary["date"], *keep],
            )
        elif counts_empty:
            conn.execute(
                "DELETE FROM attendance_records WHERE batch_id = ? AND attendance_date = ?",
                (batch_id, summary["date"]),
            )
    now = now_iso()
    for record in result.records:
        conn.execute(
            """
            INSERT INTO attendance_records (
                candidate_pk, attendance_date, batch_id, official_status, official_categories,
                calculated_status, in_time, out_time, elapsed_minutes, lunch_deduction_minutes,
                qualifying_minutes, device_type, in_device_id, out_device_id, portal_candidate_name,
                data_source, last_synced_at, raw_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(candidate_pk, attendance_date) DO UPDATE SET
                batch_id = excluded.batch_id,
                official_status = excluded.official_status,
                official_categories = excluded.official_categories,
                calculated_status = excluded.calculated_status,
                in_time = excluded.in_time,
                out_time = excluded.out_time,
                elapsed_minutes = excluded.elapsed_minutes,
                lunch_deduction_minutes = excluded.lunch_deduction_minutes,
                qualifying_minutes = excluded.qualifying_minutes,
                device_type = excluded.device_type,
                in_device_id = excluded.in_device_id,
                out_device_id = excluded.out_device_id,
                portal_candidate_name = excluded.portal_candidate_name,
                data_source = excluded.data_source,
                last_synced_at = excluded.last_synced_at,
                raw_json = excluded.raw_json
            """,
            (
                record.candidate_pk,
                summary["date"],
                batch_id,
                record.official_status,
                json.dumps(record.official_categories),
                record.calculated_status,
                record.in_time,
                record.out_time,
                record.elapsed_minutes,
                record.lunch_deduction_minutes,
                record.qualifying_minutes,
                record.device_type,
                record.in_device_id,
                record.out_device_id,
                record.portal_name,
                record.data_source,
                now,
                json.dumps(record.raw),
            ),
        )
        stored = conn.execute(
            "SELECT id FROM attendance_records WHERE candidate_pk = ? AND attendance_date = ?",
            (record.candidate_pk, summary["date"]),
        ).fetchone()
        conn.execute("DELETE FROM attendance_sessions WHERE record_id = ?", (stored["id"],))
        for index, session in enumerate(record.sessions):
            conn.execute(
                """
                INSERT INTO attendance_sessions (
                    record_id, session_index, in_time, out_time, device_type,
                    in_device_id, out_device_id, portal_attendance_id, invalid
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    stored["id"],
                    index,
                    session.in_time,
                    session.out_time,
                    session.device_type,
                    session.in_device_id,
                    session.out_device_id,
                    session.portal_attendance_id,
                    1 if session.invalid else 0,
                ),
            )
    if mark_date_synced:
        conn.execute(
            "DELETE FROM reconciliation_issues WHERE attendance_date = ? AND resolved = 0",
            (summary["date"],),
        )
        present_expected = int(summary.get("present") or 0)
        detail_synced = 0 if present_expected > 0 and not result.records else 1
        conn.execute(
            """
            UPDATE attendance_dates
            SET detail_synced = ?, portal_synced_at = ?
            WHERE batch_id = ? AND attendance_date = ?
            """,
            (detail_synced, now, batch_id, summary["date"]),
        )
    return len(result.records)


manager = SyncManager()
