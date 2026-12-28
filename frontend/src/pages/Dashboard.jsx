import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { AlertTriangle, ArrowDownToLine, ArrowUpRight, Building2, CalendarDays, Check, CircleHelp, Clock3, FileSpreadsheet, RefreshCw, TrendingUp, Users, X } from "lucide-react";
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Cell, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, apiUrl } from "../api";
import { longDate, percent, stamp } from "../utils";

const TOOLTIP_STYLE = { borderRadius: 10, border: "1px solid #E2E8F0", boxShadow: "0 8px 24px rgba(15,23,42,0.08)", fontSize: 12, color: "#0F172A" };
const TEAL = "#0D8478";
const GRID = "#EEF2F6";
const AXIS_STYLE = { fontSize: 11, fill: "#64748B" };

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [date, setDate] = useState("");
  const skipDateReload = useRef(false);

  useEffect(() => {
    if (skipDateReload.current) {
      skipDateReload.current = false;
      return;
    }
    let active = true;
    const query = date ? `?date=${date}` : "";
    api(`/api/dashboard${query}`)
      .then((payload) => {
        if (!active) return;
        setData(payload);
        setError("");
        if (!date && payload.selected_date) {
          skipDateReload.current = true;
          setDate(payload.selected_date);
        }
      })
      .catch((err) => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [date]);

  if (error) return <div role="alert" className="rounded-2xl border border-red-200 bg-red-50 p-5 text-sm text-red-700">{error}</div>;
  if (!data) return <div className="animate-pulse space-y-5" aria-label="Loading dashboard"><div className="h-48 rounded-3xl bg-brand-100" /><div className="grid grid-cols-2 gap-4 lg:grid-cols-4">{[0, 1, 2, 3].map((item) => <div key={item} className="h-32 rounded-2xl bg-white" />)}</div><p className="text-sm text-slate-500">Loading attendance…</p></div>;

  const cards = data.cards;
  const synced = data.selected_detail_synced;
  const summary = cards.portal_summary;
  const threshold = data.rules.low_attendance_threshold;
  const percentSeries = data.daily.filter((item) => item.verified_percent !== null);
  const portalSeries = data.daily.filter((item) => item.portal_present !== null || item.portal_absent !== null);
  const month = data.selected_date ? data.selected_date.slice(0, 7) : "";
  const reportQuery = data.selected_date ? `&date=${encodeURIComponent(data.selected_date)}` : "";
  const reportHref = (report) => `/api/export/dashboard-attendance?report=${report}${reportQuery}`;

  return (
    <div className="mx-auto max-w-[1600px] space-y-6">
      <section className="relative overflow-hidden rounded-2xl bg-navy-900 p-6 text-white shadow-lift sm:p-8" style={{ backgroundImage: "radial-gradient(ellipse at 100% 0%, rgba(47,187,170,0.35) 0%, transparent 55%), radial-gradient(ellipse at 0% 100%, rgba(13,132,120,0.25) 0%, transparent 50%)" }}>
        <div className="flex flex-wrap items-start justify-between gap-6">
          <div>
            <div className="mb-3 flex items-center gap-2 text-[11px] font-semibold tracking-[0.16em] text-brand-300"><span className="h-1.5 w-1.5 animate-pulse rounded-full bg-brand-300" /> ATTENDANCE OVERVIEW</div>
            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">Your batch, at a glance.</h1>
            <p className="mt-3 text-sm text-navy-400">{data.batch.training_center || "Training centre"}<span className="mx-2 text-navy-600">/</span>{data.batch.batch_code || "Choose a batch"}</p>
          </div>
          <div className="flex flex-wrap items-end gap-3">
            <label className="text-xs font-medium text-navy-400">
              Report date
              <select className="mt-2 block max-w-full rounded-lg border border-white/10 bg-white/10 px-3 py-2.5 text-sm font-medium text-white outline-none backdrop-blur focus:ring-2 focus:ring-brand-300 [&>option]:text-ink" value={date} onChange={(event) => setDate(event.target.value)}>
                {data.portal_dates.length === 0 && <option value="">No dates yet</option>}
                {data.portal_dates.map((item) => <option key={item} value={item}>{longDate(item)}</option>)}
              </select>
            </label>
            {data.batch?.batch_code && <a className="inline-flex items-center gap-2 rounded-lg bg-brand-400 px-4 py-2.5 text-sm font-semibold text-navy-950 transition hover:bg-brand-300 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-white" href={apiUrl(reportHref("all"))}><ArrowDownToLine size={16} /> Download Excel</a>}
          </div>
        </div>
        <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-4 text-xs text-navy-400">
          <div className="flex flex-wrap gap-x-5 gap-y-2"><span className="inline-flex items-center gap-2"><Building2 size={14} /> {cards.training_centres ?? 0} centres</span><span>{cards.active_batches ?? 0} active batches</span></div>
          <span className="inline-flex items-center gap-2"><RefreshCw size={13} /> {cards.last_sync ? `Last synced ${stamp(cards.last_sync.finished_at)}` : "Ready for your first sync"}</span>
        </div>
      </section>

      <section aria-label="Batch summary" className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
        <StatCard label="Total candidates" value={cards.total_candidates} hint="Enrolled in this batch" icon={Users} tone="purple" />
        <StatCard label="Local attendance" value={percent(cards.average_verified_percent)} hint="Calculated from classroom records" icon={TrendingUp} tone="green" />
        <StatCard label={`Below ${threshold}%`} value={cards.below_threshold ?? 0} hint="Candidates needing attention" icon={AlertTriangle} tone="amber" />
        <StatCard label="Classroom days" value={cards.verified_training_days} hint="Sundays and holidays excluded" icon={CalendarDays} tone="slate" />
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card sm:p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
          <div><h2 className="font-semibold">Daily attendance</h2><p className="mt-1 text-xs text-slate-500">{data.selected_date ? longDate(data.selected_date) : "Select a report date"}</p></div>
          <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium ${synced ? "bg-emerald-50 text-emerald-700" : "bg-amber-50 text-amber-700"}`}>{synced ? <Check size={13} /> : <Clock3 size={13} />}{synced ? "Details synced" : "Awaiting details"}</span>
        </div>
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <DayStat label="Present" value={synced ? cards.full_day : null} icon={Check} tone="green" hint={dayHint(synced, summary, "present", data.selected_date)} />
          <DayStat label="Half day" value={synced ? cards.half_day : null} icon={Clock3} tone="amber" hint={dayHint(synced, summary, "half_day", data.selected_date)} />
          <DayStat label="Absent" value={synced ? cards.absent : null} icon={X} tone="red" hint={dayHint(synced, summary, "absent", data.selected_date)} />
          <DayStat label="Unverified" value={synced ? cards.not_verified : null} icon={CircleHelp} tone="slate" hint={synced ? "Candidates without a reconciled row" : "Waiting for candidate-level sync"} />
        </div>
      </section>

      <section className="grid gap-5 xl:grid-cols-2">
        <ChartCard title="Attendance over time" note="Daily classroom attendance from local records." badge="DAILY TREND">
          {percentSeries.length === 0 ? <Empty /> : <ResponsiveContainer width="100%" height="100%"><AreaChart data={percentSeries} margin={{ top: 12, right: 12, left: -24, bottom: 0 }}>
            <defs><linearGradient id="attendanceFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor={TEAL} stopOpacity={0.22} /><stop offset="100%" stopColor={TEAL} stopOpacity={0} /></linearGradient></defs>
            <CartesianGrid stroke={GRID} vertical={false} /><XAxis dataKey="label" tick={AXIS_STYLE} axisLine={false} tickLine={false} minTickGap={32} /><YAxis domain={[0, 100]} tick={AXIS_STYLE} axisLine={false} tickLine={false} unit="%" /><Tooltip contentStyle={TOOLTIP_STYLE} /><ReferenceLine y={threshold} stroke="#F59E0B" strokeDasharray="4 4" label={{ value: `${threshold}% target`, position: "insideTopRight", fill: "#B45309", fontSize: 11 }} /><Area type="monotone" dataKey="verified_percent" name="Attendance %" stroke={TEAL} strokeWidth={2} activeDot={{ r: 5, stroke: "#fff", strokeWidth: 2 }} fill="url(#attendanceFill)" />
          </AreaChart></ResponsiveContainer>}
        </ChartCard>
        <ChartCard title="Daily headcount" note="Present, half day and absent from portal summaries." badge="PORTAL SUMMARY">
          {portalSeries.length === 0 ? <Empty /> : <ResponsiveContainer width="100%" height="100%"><BarChart data={portalSeries} margin={{ top: 12, right: 12, left: -24, bottom: 0 }}>
            <CartesianGrid stroke={GRID} vertical={false} /><XAxis dataKey="label" tick={AXIS_STYLE} axisLine={false} tickLine={false} minTickGap={32} /><YAxis allowDecimals={false} tick={AXIS_STYLE} axisLine={false} tickLine={false} /><Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "#F1F5F9" }} /><Bar dataKey="portal_present" name="Present" fill="#16A34A" stroke="#fff" strokeWidth={1} stackId="day" maxBarSize={20} /><Bar dataKey="portal_half_day" name="Half day" fill="#F59E0B" stroke="#fff" strokeWidth={1} stackId="day" maxBarSize={20} /><Bar dataKey="portal_absent" name="Absent" fill="#E11D48" stroke="#fff" strokeWidth={1} stackId="day" radius={[4, 4, 0, 0]} maxBarSize={20} />
          </BarChart></ResponsiveContainer>}
        </ChartCard>
        <ChartCard title="Candidate distribution" note="Candidates grouped by their local attendance percentage." badge="BY ATTENDANCE">
          <ResponsiveContainer width="100%" height="100%"><BarChart data={data.distribution} margin={{ top: 12, right: 12, left: -24, bottom: 0 }}>
            <CartesianGrid stroke={GRID} vertical={false} /><XAxis dataKey="bucket" tick={AXIS_STYLE} axisLine={false} tickLine={false} interval={0} /><YAxis allowDecimals={false} tick={AXIS_STYLE} axisLine={false} tickLine={false} /><Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "#F1F5F9" }} /><Bar dataKey="count" name="Candidates" radius={[4, 4, 0, 0]} maxBarSize={50}>{data.distribution.map((entry) => <Cell key={entry.bucket} fill={entry.bucket.startsWith("Below") || entry.bucket.startsWith("50") ? "#F59E0B" : TEAL} />)}</Bar>
          </BarChart></ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Monthly progress" note="Average daily attendance for each month." badge="MONTHLY TREND">
          {data.monthly.length === 0 ? <Empty /> : <ResponsiveContainer width="100%" height="100%"><BarChart data={data.monthly} margin={{ top: 12, right: 12, left: -24, bottom: 0 }}>
            <CartesianGrid stroke={GRID} vertical={false} /><XAxis dataKey="label" tick={AXIS_STYLE} axisLine={false} tickLine={false} /><YAxis domain={[0, 100]} tick={AXIS_STYLE} axisLine={false} tickLine={false} unit="%" /><Tooltip contentStyle={TOOLTIP_STYLE} cursor={{ fill: "#F1F5F9" }} /><Bar dataKey="verified_percent" name="Attendance %" fill={TEAL} radius={[4, 4, 0, 0]} maxBarSize={56} />
          </BarChart></ResponsiveContainer>}
        </ChartCard>
      </section>

      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-card">
        <div className="flex flex-wrap items-center justify-between gap-3 p-5 sm:p-6">
          <div className="flex items-center gap-3"><div className="rounded-xl bg-amber-50 p-2.5 text-amber-600"><AlertTriangle size={19} /></div><div><h2 className="font-semibold">Candidates needing attention <span className="ml-1 text-slate-400">({data.below_threshold.length})</span></h2><p className="mt-1 text-xs text-slate-500">Below {threshold}% local classroom attendance</p></div></div>
          <a className="inline-flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-xs font-semibold text-brand-800 hover:bg-brand-50" href={apiUrl("/api/export/low-attendance")}><ArrowDownToLine size={14} /> Download report</a>
        </div>
        {data.below_threshold.length === 0 ? <div className="mx-6 mb-6 flex items-center gap-3 rounded-xl bg-emerald-50 p-4 text-sm text-emerald-800"><Check size={18} /> No candidates are currently below the target.</div> : <div className="max-h-[420px] overflow-auto">
          <table className="w-full whitespace-nowrap text-left text-sm"><thead className="sticky top-0 bg-slate-50 text-xs text-slate-500"><tr><th className="px-6 py-3 font-medium">Candidate</th><th className="px-4 py-3 font-medium">Attendance</th><th className="px-4 py-3 font-medium">Full days</th><th className="px-4 py-3 font-medium">Half days</th><th className="px-4 py-3 font-medium">Absent</th><th className="px-6 py-3 font-medium">Full days to {threshold}%</th></tr></thead>
            <tbody>{data.below_threshold.map((row) => <tr key={row.id} className="border-t border-slate-100 transition hover:bg-brand-50/50"><td className="px-6 py-3.5"><Link className="font-medium text-brand-800" to={`/candidates/${row.id}`}>{row.name}</Link><p className="mt-1 text-[11px] text-slate-400">{row.candidate_id}</p></td><td className="px-4 py-3.5"><span className="rounded-md bg-amber-50 px-2 py-1 text-xs font-semibold text-amber-700">{percent(row.verified_percent)}</span></td><td className="px-4 py-3.5 text-slate-600">{row.full_days}</td><td className="px-4 py-3.5 text-slate-600">{row.half_days}</td><td className="px-4 py-3.5 text-slate-600">{row.absent_days}</td><td className="px-6 py-3.5 font-medium">{row.days_to_threshold ?? "—"}</td></tr>)}</tbody>
          </table>
        </div>}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-card sm:p-6">
        <div className="mb-4 flex items-center gap-3"><span className="rounded-lg bg-brand-50 p-2.5 text-brand-700"><FileSpreadsheet size={19} /></span><div><h2 className="font-semibold">Reports & downloads</h2><p className="mt-1 text-xs text-slate-500">Excel reports for {data.batch.batch_code || "the selected batch"}</p></div></div>
        <div className="grid gap-3 sm:grid-cols-2">
          <ReportLink href={reportHref("planned")} title="Planned classroom attendance" note="Credited days, attendance and your target" />
          <ReportLink href={reportHref("projection")} title="Days needed to reach target" note="Remaining classes and each candidate’s outlook" />
        </div>
        <details className="mt-5 border-t border-slate-100 pt-4"><summary className="cursor-pointer text-xs font-medium text-slate-500 hover:text-brand-700">More attendance reports</summary><div className="mt-3 flex flex-wrap gap-2">
          <Export href={data.selected_date ? `/api/export/daily?date=${data.selected_date}` : ""} label="Daily attendance" />
          <Export href={month ? `/api/export/monthly?month=${month}` : ""} label="Monthly attendance" />
          <Export href="/api/export/candidates" label="Candidate-wise attendance" />
          <Export href="/api/export/matrix" label="Full attendance matrix" />
          <Export href="/api/export/low-attendance" label="Low attendance" />
        </div></details>
      </section>
    </div>
  );
}

function dayHint(synced, summary, key, selected) {
  if (!selected) return "No portal date has been read";
  if (!synced) {
    const value = summary?.[key];
    if (value == null) return "Waiting for candidate details";
    return `Portal summary: ${value}. Details not verified yet.`;
  }
  return "Candidate-level attendance";
}

const TONES = {
  purple: "bg-brand-50 text-brand-700", green: "bg-emerald-50 text-emerald-600",
  amber: "bg-amber-50 text-amber-600", red: "bg-rose-50 text-rose-500", slate: "bg-slate-100 text-slate-500",
};

function StatCard({ label, value, hint, icon: Icon, tone }) {
  return (
    <article className="group relative overflow-hidden rounded-2xl border border-slate-200 bg-white p-5 shadow-card transition hover:-translate-y-0.5 hover:shadow-lift">
      <span className={`absolute inset-x-0 top-0 h-1 ${BARS[tone]}`} />
      <div className="flex items-start justify-between gap-3">
        <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</p>
        <span className={`rounded-lg p-2 ${TONES[tone]}`}><Icon size={18} /></span>
      </div>
      <p className="mt-3 text-4xl font-bold tracking-tight tabular-nums text-ink">{value ?? "—"}</p>
      <p className="mt-2 text-xs text-slate-500">{hint}</p>
    </article>
  );
}

const BARS = { purple: "bg-brand-500", green: "bg-emerald-500", amber: "bg-amber-400", red: "bg-rose-500", slate: "bg-slate-300" };

function DayStat({ label, value, icon: Icon, tone, hint }) {
  return <div title={hint} className="flex items-center gap-3 rounded-xl border border-slate-100 bg-slate-50/70 p-4"><span className={`rounded-lg p-2 ${TONES[tone]}`}><Icon size={16} /></span><div><p className="text-[11px] text-slate-500">{label}</p><p className="mt-0.5 text-2xl font-bold tabular-nums">{value ?? "—"}</p></div></div>;
}

function ChartCard({ title, note, badge, children }) {
  return <article className="min-w-0 rounded-2xl border border-slate-200 bg-white p-5 shadow-card sm:p-6"><div className="mb-1 flex flex-wrap items-center justify-between gap-2"><h2 className="text-sm font-semibold">{title}</h2><span className="rounded-md bg-brand-50 px-2 py-1 text-[9px] font-semibold tracking-wider text-brand-700">{badge}</span></div><p className="mb-5 text-xs leading-5 text-slate-400">{note}</p><div className="h-64" aria-label={title}>{children}</div></article>;
}

function Empty() {
  return <div className="flex h-full flex-col items-center justify-center gap-3 rounded-xl bg-slate-50 px-6 text-center text-xs text-slate-400"><TrendingUp size={24} className="text-slate-300" /><span>Sync attendance to see this chart.</span></div>;
}

function ReportLink({ href, title, note }) {
  return <a href={apiUrl(href)} className="group flex min-w-0 items-center gap-3 rounded-xl border border-slate-200 p-4 transition hover:border-brand-200 hover:bg-brand-50/60 focus-visible:outline focus-visible:outline-2 focus-visible:outline-brand-700"><span className="rounded-xl bg-brand-50 p-2.5 text-brand-700"><FileSpreadsheet size={19} /></span><div className="min-w-0 flex-1"><p className="text-xs font-semibold text-brand-800">{title}</p><p className="mt-1 text-[11px] leading-5 text-slate-400">{note}</p></div><ArrowUpRight size={16} className="shrink-0 text-slate-300 transition group-hover:text-brand-700" /></a>;
}

function Export({ href, label }) {
  if (!href) return null;
  return <a className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-2 text-xs font-medium text-brand-800 hover:bg-brand-50" href={apiUrl(href)}><ArrowDownToLine size={12} />{label}</a>;
}
