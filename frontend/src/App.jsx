import { lazy, useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Login from "./pages/Login";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const Centres = lazy(() => import("./pages/Centres"));
const CentreDetail = lazy(() => import("./pages/CentreDetail"));
const Matrix = lazy(() => import("./pages/Matrix"));
const Candidates = lazy(() => import("./pages/Candidates"));
const CandidateProfile = lazy(() => import("./pages/CandidateProfile"));
const SyncPage = lazy(() => import("./pages/SyncPage"));
const Settings = lazy(() => import("./pages/Settings"));
const Assessments = lazy(() => import("./pages/Assessments"));
import { api } from "./api";

export default function App() {
  const [user, setUser] = useState(undefined);

  useEffect(() => {
    api("/api/auth/me").then(setUser).catch(() => setUser(null));
  }, []);

  if (user === undefined) {
    return <p className="p-8 text-sm text-slate-500">Checking administrator session…</p>;
  }
  if (!user) return <Login onSuccess={setUser} />;

  return (
    <Routes>
      <Route element={<Layout onSignedOut={() => setUser(null)} />}>
        <Route index element={<Dashboard />} />
        <Route path="centres" element={<Centres />} />
        <Route path="centres/:id" element={<CentreDetail />} />
        <Route path="matrix" element={<Matrix />} />
        <Route path="candidates" element={<Candidates />} />
        <Route path="candidates/:id" element={<CandidateProfile />} />
        <Route path="sync" element={<SyncPage />} />
        <Route path="assessments" element={<Assessments />} />
        <Route path="settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
