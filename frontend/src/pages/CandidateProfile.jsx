import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { PlannedFigure } from "../components/PlannedClassroomAttendance";
import { hours, longDate, percent } from "../utils";
import StatusMark from "../components/StatusMark";
import CellDialog from "../components/CellDialog";

export default function CandidateProfile() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [cell, setCell] = useState(null);

  useEffect(() => {
    api(`/api/candidates/${id}`).then(setData).catch((err) => setError(err.message));
  }, [id]);

  if (error) return <p className="text-sm text-red-700">{error}</p>;
  if (!data) return <p className="text-sm text-slate-500">Loading profile…</p>;
  const person = data.candidate;

  return (
    <div className="space-y-6">
      <Link to="/candidates" className="text-sm font-medium text-brand-700">All candidates</Link>
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-ink">{person.name}</h1>
            <p className="mt-1 text-sm text-slate-500">{person.candidate_status || "Status unknown"} · Batch {person.batch_registration_number || "—"}</p>
          </div>
          <div className="flex flex-wrap justify-end gap-6 text-right">
            <div>
              <div className="text-3xl font-semibold text-brand-800">{percent(person.verified_percent)}</div>
              <div className="text-xs text-slate-500">Classroom attendance %</div>
              {person.days_to_threshold != null && (
                <div className="mt-1 max-w-xs text-sm font-medium text-amber-800">
                  Attend {person.days_to_threshold} more full {person.days_to_threshold === 1 ? "day" : "days"} to reach {data.low_attendance_threshold ?? 75}%.
                </div>
              )}
            </div>
            <div>
              <div className="text-xs text-slate-500">Planned Classroom Attendance %</div>
              <div className="mt-1"><PlannedFigure row={person} /></div>
            </div>
          </div>
        </div>
        <dl className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Info label="KP Id" value={person.candidate_id} />
          <Info label="Enrollment date" value={longDate(person.enrollment_date)} />
          <Info label="OJT start date" value={longDate(person.ojt_start_date)} />
          <Info label="Full days" value={person.full_days} />
          <Info label="Half days" value={person.half_days} />
          <Info label="Absent days" value={person.absent_days} />
          <Info label="Insufficient hours" value={person.insufficient_days} />
          <Info label="Incomplete records" value={person.incomplete_days} />
          <Info label="Not yet verified" value={person.unverified_days} />
          <Info label="Qualifying hours" value={person.qualifying_label || hours(person.qualifying_minutes)} />
          <Info label="Total working days" value={person.eligible_days} />
          <Info label="Attendance credits" value={person.attendance_credits} />
        </dl>
        <p className="mt-4 text-xs leading-5 text-slate-500">
          Classroom attendance % = (full days + half days × 0.5) / class days in the batch × 100, rounded to the nearest whole number. Class days are the weekdays from the batch start through the batch end. 0–60 minutes late or early is a full day. 61–240 minutes is a half day. More than 4 hours off, or a punch that is not a real session, is absent. A check-in without a check-out counts as a full day. A class day with no punch is absent.
        </p>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
        <h2 className="font-semibold">Monthly summary</h2>
        {data.monthly.length === 0 ? <p className="mt-3 text-sm text-slate-500">No verified month yet.</p> : (
          <div className="mt-3 grid gap-3 sm:grid-cols-3">
            {data.monthly.map((month) => (
              <article key={month.month} className="rounded-xl bg-brand-50 p-3">
                <div className="text-sm text-slate-500">{month.label}</div>
                <div className="mt-1 text-xl font-semibold">{percent(month.verified_percent)}</div>
                <div className="text-xs text-slate-500">{month.verified_days} verified days · {month.qualifying_hours || 0} hours</div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card">
        <h2 className="mb-3 font-semibold">Date-wise timeline</h2>
        {data.timeline.length === 0 ? <p className="text-sm text-slate-500">The portal date list is empty.</p> : (
          <div className="overflow-auto">
            <table className="w-full min-w-[680px] text-left text-sm">
              <thead className="text-slate-500">
                <tr>
                  {["Date", "Status", "In", "Out", "Qualifying", "Official"].map((heading) => <th key={heading} className="py-2 font-medium">{heading}</th>)}
                </tr>
              </thead>
              <tbody>
                {data.timeline.map((row) => (
                  <tr key={row.date} className="border-t border-slate-100">
                    <td className="py-2">{longDate(row.date)}</td>
                    <td className="py-2"><StatusMark status={row.status} warning={row.warning} grace={row.grace} onClick={() => setCell(row.date)} /></td>
                    <td className="py-2">{row.in_time || "—"}</td>
                    <td className="py-2">{row.out_time || "—"}</td>
                    <td className="py-2">{row.qualifying_label || "—"}</td>
                    <td className="py-2">{row.official_label || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      {cell && <CellDialog candidatePk={person.id} date={cell} onClose={() => setCell(null)} />}
    </div>
  );
}

function Info({ label, value }) {
  return (
    <div className="rounded-xl bg-brand-50 px-3 py-2">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 font-medium">{value}</div>
    </div>
  );
}
