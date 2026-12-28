import { useEffect, useState } from "react";
import { api } from "../api";

function roundedPercent(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "—";
  return `${Math.round(number)}%`;
}

function dayCount(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "—";
  return number.toFixed(2).replace(/\.?0+$/, "");
}

export const PLANNED_NOTE =
  "Planned Classroom Attendance % uses this batch’s saved classroom-day total, including future classroom days. It is not the official Kaushal percentage and it does not change assessment eligibility. Kaushal may show the same figure rounded to a whole number. The portal’s formula has not been confirmed.";

export function daysToThresholdLabel(row) {
  if (!row || row.planned_classroom_days == null || row.planned_days_to_threshold == null) {
    return "Planned classroom days not set.";
  }
  const target = row.planned_threshold ?? 75;
  const days = row.planned_days_to_threshold;
  if (days === 0) return `Already at ${target}%.`;
  const word = days === 1 ? "day" : "days";
  return `${days} full ${word} to reach ${target}%.`;
}

export function PlannedFigure({ row }) {
  if (!row || row.planned_classroom_days == null) {
    return <span className="text-slate-600">Planned classroom days not set.</span>;
  }
  const value = Math.max(0, Math.min(100, Number(row.planned_classroom_percent) || 0));
  const target = Number(row.planned_threshold ?? 75);
  const good = value >= target;
  return (
    <span className="block min-w-[11rem] max-w-[14rem] leading-tight">
      <span className="flex items-baseline gap-2">
        <span className={`text-lg font-extrabold tabular-nums ${good ? "text-brand-700" : "text-ink"}`}>{roundedPercent(row.planned_classroom_percent)}</span>
        <span className="text-sm font-bold tabular-nums text-ink">
          {dayCount(row.credited_classroom_days)}/{row.planned_classroom_days}
        </span>
      </span>
      <span className="relative mt-1.5 block h-1.5 overflow-hidden rounded-full bg-slate-100" aria-hidden="true">
        <span className={`absolute inset-y-0 left-0 rounded-full ${good ? "bg-brand-500" : "bg-amber-400"}`} style={{ width: `${value}%` }} />
        <span className="absolute inset-y-0 w-0.5 bg-slate-400" style={{ left: `${target}%` }} />
      </span>
      <span className={`mt-1.5 block whitespace-normal text-xs font-semibold ${good ? "text-brand-700" : "text-amber-700"}`}>{daysToThresholdLabel(row)}</span>
    </span>
  );
}

export function PlannedClassroomDaysField({ batchCode, value, onSaved }) {
  const [draft, setDraft] = useState(value ?? "");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setDraft(value ?? "");
  }, [value, batchCode]);

  async function save() {
    const text = String(draft).trim();
    if (text !== "" && !/^[1-9]\d*$/.test(text)) {
      setError("Enter a positive whole number, or leave the field blank.");
      return;
    }
    setSaving(true);
    setError("");
    try {
      const saved = await api(`/api/batches/${encodeURIComponent(batchCode)}/planned-classroom-days`, {
        method: "PUT",
        body: JSON.stringify({ planned_classroom_days: text === "" ? null : Number(text) }),
      });
      onSaved?.(saved);
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="mt-3">
      <label className="block text-sm text-slate-600">
        Planned Classroom Days
        <input
          className="mt-1 w-full max-w-xs rounded-lg border border-slate-200 px-3 py-2 text-ink shadow-sm outline-none focus:border-brand-500 focus:ring-2 focus:ring-brand-100"
          inputMode="numeric"
          value={draft}
          placeholder="Leave blank if unknown"
          onChange={(event) => setDraft(event.target.value)}
        />
      </label>
      <p className="mt-1 max-w-xl text-xs leading-5 text-slate-500">
        Optional. The full classroom plan for this batch only, including future classroom days. It is not calculated from the batch dates.
      </p>
      <button
        type="button"
        className="mt-2 rounded-lg bg-brand-600 px-3 py-1.5 text-sm font-semibold text-white disabled:opacity-40"
        onClick={save}
        disabled={saving}
      >
        {saving ? "Saving…" : "Save classroom days"}
      </button>
      {error && <p className="mt-2 text-sm text-red-700">{error}</p>}
    </div>
  );
}
