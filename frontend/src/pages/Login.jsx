import { useState } from "react";
import { api } from "../api";

export default function Login({ onSuccess }) {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const user = await api("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
      });
      onSuccess(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const field =
    "mt-1.5 w-full rounded-lg border border-slate-200 bg-white px-3.5 py-2.5 text-ink shadow-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-brand-100";
  return (
    <div className="grid min-h-screen bg-canvas lg:grid-cols-[1.1fr_1fr]">
      <aside
        className="relative hidden overflow-hidden bg-navy-950 p-12 text-white lg:flex lg:flex-col lg:justify-between"
        style={{ backgroundImage: "radial-gradient(ellipse at 100% 0%, rgba(47,187,170,0.35) 0%, transparent 55%), radial-gradient(ellipse at 0% 100%, rgba(13,132,120,0.3) 0%, transparent 50%)" }}
      >
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-700 text-sm font-bold">KK</div>
          <span className="text-lg font-semibold">Attendance</span>
        </div>
        <div className="max-w-md">
          <p className="text-[11px] font-semibold tracking-[0.16em] text-brand-300">DDU-GKY TRAINING CENTRES</p>
          <h2 className="mt-4 text-4xl font-bold leading-tight tracking-tight">Every batch, every candidate, every day.</h2>
          <p className="mt-4 text-sm leading-6 text-navy-400">Sync attendance from the Kaushal portal, track classroom days, and download reports for each training centre.</p>
        </div>
        <p className="text-xs text-navy-500">Read-only reports. Official Kaushal records are never edited here.</p>
      </aside>
      <div className="grid place-items-center px-4 py-10">
        <form onSubmit={submit} className="w-full max-w-sm">
          <div className="grid h-11 w-11 place-items-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-700 text-sm font-bold text-white lg:hidden">KK</div>
          <h1 className="mt-5 text-3xl font-bold tracking-tight text-ink lg:mt-0">Sign in</h1>
          <p className="mt-2 text-sm leading-6 text-slate-500">Administrator syncs attendance. Centre login (example <span className="font-medium text-slate-700">kkerdsongole</span> / <span className="font-medium text-slate-700">kkerdsongole@123</span>) only views that centre’s reports online.</p>
          {error && <p className="mt-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">{error}</p>}
          <label className="mt-6 block text-sm font-medium text-slate-700">
            Username
            <input className={field} value={username} onChange={(event) => setUsername(event.target.value)} autoComplete="username" />
          </label>
          <label className="mt-4 block text-sm font-medium text-slate-700">
            Password
            <input className={field} type="password" value={password} onChange={(event) => setPassword(event.target.value)} autoComplete="current-password" />
          </label>
          <button className="mt-6 w-full rounded-lg bg-brand-600 px-4 py-3 text-sm font-semibold text-white shadow-sm shadow-brand-900/20 transition hover:bg-brand-700 disabled:opacity-60" type="submit" disabled={busy}>
            {busy ? "Starting server…" : "Sign in"}
          </button>
        </form>
      </div>
    </div>
  );
}
