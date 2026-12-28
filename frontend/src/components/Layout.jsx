import { Suspense, useEffect, useState } from "react";
import { NavLink, Outlet, Link, useLocation } from "react-router-dom";
import { Building2, ClipboardList, Grid3X3, LayoutDashboard, LogOut, Menu, RefreshCw, Settings, Users, X } from "lucide-react";
import { api } from "../api";

const LINKS = [
  ["/", "Dashboard", LayoutDashboard, "Overview"],
  ["/matrix", "Attendance", Grid3X3, "Overview"],
  ["/candidates", "Candidates", Users, "Overview"],
  ["/centres", "Training Centres", Building2, "Training"],
  ["/assessments", "Assessments", ClipboardList, "Training"],
  ["/sync", "Sync Attendance", RefreshCw, "Admin"],
  ["/settings", "Settings", Settings, "Admin"],
];
const GROUPS = ["Overview", "Training", "Admin"];

const SELECT =
  "block w-full min-w-0 appearance-none rounded-lg border border-slate-200 bg-white bg-[length:14px] bg-[right_0.6rem_center] bg-no-repeat py-2 pl-3 pr-8 text-sm font-semibold text-ink shadow-sm outline-none transition hover:border-slate-300 focus:border-brand-500 focus:ring-2 focus:ring-brand-100";
const CHEVRON = {
  backgroundImage:
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='%2364748B'%3E%3Cpath d='M5.3 7.3a1 1 0 0 1 1.4 0L10 10.6l3.3-3.3a1 1 0 1 1 1.4 1.4l-4 4a1 1 0 0 1-1.4 0l-4-4a1 1 0 0 1 0-1.4z'/%3E%3C/svg%3E\")",
};

export default function Layout({ onSignedOut }) {
  const [boot, setBoot] = useState(null);
  const [offline, setOffline] = useState(false);
  const [open, setOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    let active = true;
    const load = () => {
      api("/api/bootstrap")
        .then(async (data) => {
          if (!active) return;
          const fromBoot = data.centres || [];
          const byId = new Map();
          fromBoot.forEach((row) => {
            if (row?.id == null) return;
            byId.set(Number(row.id), { id: row.id, name: row.name, code: row.code });
          });
          const centres = Array.from(byId.values()).sort((a, b) =>
            String(a.name).localeCompare(String(b.name))
          );
          let next = { ...data, centres };
          if (data.active_centre_id == null && centres.length) {
            const pick =
              centres.find((c) => c.name === (data.active_centre?.name || data.batch?.training_center)) ||
              centres[0];
            try {
              const activated = await api("/api/centres/activate", {
                method: "POST",
                body: JSON.stringify({ centre_id: Number(pick.id) }),
              });
              const refreshed = await api("/api/bootstrap");
              next = { ...refreshed, centres, active_centre_id: pick.id, active_centre: activated.centre };
            } catch {
              /* keep bootstrap payload */
            }
          }
          if (!active) return;
          setBoot(next);
          setOffline(false);
        })
        .catch((err) => {
          if (!active) return;
          if (err.status === 401) onSignedOut();
          else setOffline(true);
        });
    };
    load();
    const timer = setInterval(load, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const running = ["running", "awaiting_login", "cancelling"].includes(boot?.sync?.status);
  const centreLogin = boot?.user?.role === "centre";
  const centreOptions = boot?.centres || [];
  const headerCentreId = (() => {
    if (
      boot?.active_centre_id != null &&
      centreOptions.some((c) => String(c.id) === String(boot.active_centre_id))
    ) {
      return String(boot.active_centre_id);
    }
    const byName = centreOptions.find(
      (c) => c.name === boot?.active_centre?.name || c.name === boot?.batch?.training_center
    );
    if (byName) return String(byName.id);
    return centreOptions[0] ? String(centreOptions[0].id) : "";
  })();
  const headerBatches = boot?.batches || [];
  // Centres view reports only — no Settings, Centres admin list, or Sync.
  const openBatch = boot?.batch?.batch_code || "";
  const openCentre = `${boot?.active_centre?.name || ""} ${boot?.batch?.training_center || ""} ${boot?.user?.centre_name || ""}`;
  const ongolePapers =
    (openBatch === "BT26D023667" || openBatch === "BT26D023863") &&
    /ongole/i.test(openCentre);
  const darsiPapers =
    (openBatch === "BT26D023628" || openBatch === "BT26D024419") &&
    /darsi/i.test(openCentre);
  const gunturPapers =
    (openBatch === "BT26D023707" || openBatch === "BT26D023737" || openBatch === "BT26D024402") &&
    /kkerds/i.test(openCentre) &&
    /guntur/i.test(openCentre);
  const smseGunturPapers =
    (openBatch === "BT26D024414" || openBatch === "BT26D024431") && /smse/i.test(openCentre) && /guntur/i.test(openCentre);
  const centrePapers = ongolePapers || darsiPapers || gunturPapers || smseGunturPapers;
  const links = (centreLogin
    ? LINKS.filter(([to]) => to !== "/settings" && to !== "/centres" && to !== "/sync")
    : LINKS
  ).filter(([to]) => to !== "/assessments" || centrePapers);

  const centreName = boot?.user?.centre_name || boot?.active_centre?.name || boot?.batch?.training_center || "";
  const page =
    LINKS.filter(([to]) => (to === "/" ? location.pathname === "/" : location.pathname.startsWith(to)))
      .map(([, label]) => label)[0] || "Attendance";
  const userName = boot?.user?.username || "Administrator";

  return (
    <div className="min-h-screen bg-canvas text-ink">
      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-64 flex-col bg-navy-950 text-navy-400 transition-transform duration-200 md:translate-x-0 ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <div className="flex items-center gap-3 px-5 pb-6 pt-6">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-brand-400 to-brand-700 text-sm font-bold text-white shadow-lg shadow-brand-900/40">
            KK
          </div>
          <div className="min-w-0">
            <div className="truncate text-[15px] font-semibold leading-tight text-white">Attendance</div>
            <div className="truncate text-xs text-navy-400">{centreName || (centreLogin ? "Training centre" : "All centres")}</div>
          </div>
        </div>
        <nav className="nav-scroll flex-1 space-y-6 overflow-y-auto px-3 pb-6">
          {GROUPS.map((group) => {
            const items = links.filter((link) => link[3] === group);
            if (!items.length) return null;
            return (
              <div key={group}>
                <div className="px-3 pb-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-navy-500">{group}</div>
                <div className="space-y-0.5">
                  {items.map(([to, label, Icon]) => (
                    <NavLink
                      key={label}
                      to={to}
                      end={to === "/"}
                      onClick={() => setOpen(false)}
                      className={({ isActive }) =>
                        `group relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                          isActive ? "bg-white/[0.07] text-white" : "hover:bg-white/[0.04] hover:text-white"
                        }`
                      }
                    >
                      {({ isActive }) => (
                        <>
                          {isActive && <span className="absolute inset-y-2 left-0 w-[3px] rounded-r-full bg-brand-400" />}
                          <Icon size={18} className={isActive ? "text-brand-300" : "text-navy-500 group-hover:text-navy-400"} />
                          <span>{label}</span>
                        </>
                      )}
                    </NavLink>
                  ))}
                </div>
              </div>
            );
          })}
        </nav>
        <div className="border-t border-white/[0.06] p-3">
          <div className="flex items-center gap-3 rounded-lg px-2 py-2">
            <div className="grid h-9 w-9 shrink-0 place-items-center rounded-full bg-navy-700 text-xs font-semibold uppercase text-white">
              {userName.slice(0, 2)}
            </div>
            <div className="min-w-0 flex-1">
              <div className="truncate text-sm font-medium text-white">{userName}</div>
              <div className="truncate text-[11px] text-navy-500">{centreLogin ? "Centre login · reports" : "Administrator"}</div>
            </div>
            <button
              type="button"
              title="Sign out"
              aria-label="Sign out"
              className="rounded-lg p-2 text-navy-400 transition hover:bg-white/[0.06] hover:text-white"
              onClick={async () => {
                await api("/api/auth/logout", { method: "POST" });
                onSignedOut();
              }}
            >
              <LogOut size={16} />
            </button>
          </div>
          <p className="px-2 pt-2 text-[11px] leading-4 text-navy-500">Read-only reports. Official Kaushal records are never edited here.</p>
        </div>
      </aside>
      {open && <button className="fixed inset-0 z-20 bg-ink/50 backdrop-blur-[2px] md:hidden" aria-label="Close menu" onClick={() => setOpen(false)} />}
      <div className="md:pl-64">
        <header className="sticky top-0 z-10 border-b border-slate-200/80 bg-white/85 backdrop-blur-md">
          <div className="flex flex-wrap items-center gap-x-4 gap-y-3 px-4 py-3 md:px-8">
            <button type="button" className="-ml-1 rounded-lg p-2 text-slate-600 hover:bg-slate-100 md:hidden" onClick={() => setOpen((value) => !value)} aria-label="Open menu">
              {open ? <X size={20} /> : <Menu size={20} />}
            </button>
            <div className="min-w-0 flex-1 md:flex-none">
              <div className="text-[11px] font-medium uppercase tracking-wider text-slate-400">{centreName || "Attendance"}</div>
              <div className="truncate text-lg font-semibold leading-tight">{page}</div>
            </div>
            <div className="order-last flex w-full min-w-0 items-end gap-2 sm:order-none sm:w-auto md:ml-4">
              {!centreLogin && (
                <label className="min-w-0 flex-1 text-[11px] font-medium text-slate-500 sm:w-48 sm:flex-none">
                  <span className="mb-1 block">Training centre</span>
                  <select
                    name="kk-header-training-centre"
                    autoComplete="off"
                    className={SELECT}
                    style={CHEVRON}
                    value={headerCentreId}
                    onChange={async (event) => {
                      const id = event.target.value;
                      if (!id) return;
                      await api("/api/centres/activate", {
                        method: "POST",
                        body: JSON.stringify({ centre_id: Number(id) }),
                      });
                      const data = await api("/api/bootstrap");
                      const centrePayload = await api("/api/centres").catch(() => ({ centres: data.centres || [] }));
                      const byId = new Map();
                      [...(data.centres || []), ...(centrePayload.centres || [])].forEach((row) => {
                        if (row?.id == null) return;
                        byId.set(Number(row.id), { id: row.id, name: row.name, code: row.code });
                      });
                      setBoot({
                        ...data,
                        centres: Array.from(byId.values()).sort((a, b) =>
                          String(a.name).localeCompare(String(b.name))
                        ),
                      });
                    }}
                  >
                    {(boot?.centres || []).map((centre) => (
                      <option key={centre.id} value={String(centre.id)}>
                        {centre.name}
                      </option>
                    ))}
                  </select>
                </label>
              )}
              <label className="min-w-0 flex-1 text-[11px] font-medium text-slate-500 sm:w-72 sm:flex-none">
                <span className="mb-1 block">Batch</span>
                <select className={SELECT} style={CHEVRON} value={boot?.batch?.batch_code || ""} onChange={async (event) => {
                      const code = event.target.value;
                      if (!code) return;
                      await api("/api/batches/activate", { method: "POST", body: JSON.stringify({ batch_code: code }) });
                      const data = await api("/api/bootstrap");
                      setBoot({ ...data, centres: boot?.centres || data.centres || [] });
                    }}>
                  {headerBatches.length === 0 && <option value="">No batch yet</option>}
                  {headerBatches.map((batch) => (
                    <option key={batch.batch_code} value={batch.batch_code}>
                      {batch.batch_code} · {batch.candidate_count} candidates
                    </option>
                  ))}
                </select>
              </label>
            </div>
            <div className="ml-auto flex items-center gap-2">
              {!centreLogin && (
                <Link
                  to="/sync"
                  title={running ? boot?.sync?.message || "Sync in progress" : "Sync portal"}
                  className="inline-flex max-w-[min(24rem,50vw)] items-center gap-2 rounded-lg bg-brand-600 px-3.5 py-2 text-sm font-semibold text-white shadow-sm shadow-brand-900/20 transition hover:bg-brand-700"
                >
                  <RefreshCw size={16} className={running ? "animate-spin shrink-0" : "shrink-0"} />
                  <span className="truncate">{running ? boot?.sync?.message || "Sync in progress" : "Sync portal"}</span>
                </Link>
              )}
              {centreLogin && (
                <span className="rounded-lg bg-brand-50 px-3 py-2 text-xs font-medium text-brand-800">Reports only · sync is admin</span>
              )}
            </div>
          </div>
        </header>
        {offline && (
          <div className="mx-4 mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 md:mx-8">
            The local API is not responding. Start the backend on port 8000, then refresh this page.
          </div>
        )}
        <main className="px-4 py-6 md:px-8 md:py-8">
          <Suspense fallback={<p className="text-sm text-ink-soft">Loading…</p>}>
            <Outlet key={boot?.batch?.batch_code || "none"} />
          </Suspense>
        </main>
      </div>
    </div>
  );
}
