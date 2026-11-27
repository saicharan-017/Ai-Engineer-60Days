import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import type { ReactNode } from "react";
import { Loader2 } from "lucide-react";
import { AppShell } from "./components/layout";
import { useAuth } from "./context/Auth";
import { AuthPage } from "./pages/AuthPage";
import { Dashboard } from "./pages/Dashboard";
import { Roadmap } from "./pages/Roadmap";
import { CurriculumPage } from "./pages/Curriculum";
import { LessonPage } from "./pages/Lesson";
import { Lab } from "./pages/Lab";
import { Arena } from "./pages/Arena";
import { ArenaProblem } from "./pages/ArenaProblem";
import { Assessments } from "./pages/Assessments";
import { AssessmentDetail } from "./pages/AssessmentDetail";
import { Projects } from "./pages/Projects";
import { ProjectDetail } from "./pages/ProjectDetail";
import { Mentor } from "./pages/Mentor";
import { Interview } from "./pages/Interview";
import { InterviewSession } from "./pages/InterviewSession";
import { Analytics } from "./pages/Analytics";
import { Achievements } from "./pages/Achievements";
import { Profile } from "./pages/Profile";
import { Admin } from "./pages/Admin";
import { NotFound } from "./pages/NotFound";

function Booting() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4">
      <div className="relative flex h-14 w-14 items-center justify-center rounded-2xl accent-gradient shadow-[0_10px_40px_-8px_rgba(139,124,255,0.8)]">
        <svg viewBox="0 0 100 100" className="h-7 w-7" aria-hidden="true">
          <path d="M24 72 50 24l26 48H24Z" fill="#090b12" opacity="0.9" />
          <path d="M38 64 50 42l12 22H38Z" fill="#8B7CFF" opacity="0.55" />
        </svg>
      </div>
      <div className="flex items-center gap-2 text-xs text-slate-500">
        <Loader2 className="h-4 w-4 animate-spin text-accent" /> Restoring your session…
      </div>
    </div>
  );
}

function Protected({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <Booting />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <>{children}</>;
}

function AdminOnly({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <Booting />;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== "admin") return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage />} />
      <Route path="/register" element={<AuthPage />} />

      <Route
        element={
          <Protected>
            <AppShell />
          </Protected>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/roadmap" element={<Roadmap />} />
        <Route path="/curriculum" element={<CurriculumPage />} />
        <Route path="/lesson/:day" element={<LessonPage />} />
        <Route path="/lab" element={<Lab />} />
        <Route path="/arena" element={<Arena />} />
        <Route path="/arena/:slug" element={<ArenaProblem />} />
        <Route path="/assessments" element={<Assessments />} />
        <Route path="/assessments/:slug" element={<AssessmentDetail />} />
        <Route path="/projects" element={<Projects />} />
        <Route path="/projects/:slug" element={<ProjectDetail />} />
        <Route path="/mentor" element={<Mentor />} />
        <Route path="/interview" element={<Interview />} />
        <Route path="/interview/:id" element={<InterviewSession />} />
        <Route path="/analytics" element={<Analytics />} />
        <Route path="/achievements" element={<Achievements />} />
        <Route path="/profile" element={<Profile />} />
        <Route
          path="/admin"
          element={
            <AdminOnly>
              <Admin />
            </AdminOnly>
          }
        />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
