import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  CalendarCheck,
  Check,
  ChevronRight,
  Eye,
  EyeOff,
  Flame,
  GraduationCap,
  Loader2,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
  UserRound,
} from "lucide-react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/Auth";
import { useToast } from "../context/Toast";
import { authApi, errorMessage } from "../lib/api";
import { cx } from "../lib/format";

const highlights = [
  { icon: GraduationCap, title: "45 structured study days", detail: "Dec 10 → Jan 30 · Sundays rest" },
  { icon: CalendarCheck, title: "2 focused hours a day", detail: "Lessons, checks, code, and review" },
  { icon: Sparkles, title: "Socratic AI tutor", detail: "Asks, waits, evaluates, re-teaches" },
  { icon: ShieldCheck, title: "Real judging, real projects", detail: "Hidden tests, assessments, capstone" },
];

const journey = [
  { label: "Python foundations", weeks: "Weeks 1–3" },
  { label: "OOP, Git & SQL", weeks: "Week 4–5" },
  { label: "Backend engineering", weeks: "Week 6" },
  { label: "LLMs, RAG & agents", weeks: "Week 7–8" },
];

function GoogleIcon() {
  return (
    <svg viewBox="0 0 24 24" className="h-4 w-4" aria-hidden="true">
      <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" />
      <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" />
      <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" />
      <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" />
    </svg>
  );
}

export function AuthPage() {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const toast = useToast();
  const isRegister = location.pathname === "/register";
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [googleEnabled, setGoogleEnabled] = useState(false);

  useEffect(() => {
    if (user) navigate("/dashboard", { replace: true });
  }, [user, navigate]);

  useEffect(() => {
    let active = true;
    authApi
      .providers()
      .then((payload) => {
        if (active) setGoogleEnabled(payload.google);
      })
      .catch(() => {
        if (active) setGoogleEnabled(false);
      });
    const reason = new URLSearchParams(location.search).get("error");
    if (reason === "google_denied") setError("Google sign-in was cancelled. You can use the form below instead.");
    if (reason === "google_unavailable") setError("Google sign-in is temporarily unavailable. Please try again shortly.");
    return () => {
      active = false;
    };
  }, [location.search]);

  const submit = async (event: React.FormEvent) => {
    event.preventDefault();
    setError(null);
    setLoading(true);
    try {
      if (isRegister) {
        await register({ email, password, display_name: displayName });
        toast.success("Account created", "Day 1 is unlocked. Your path starts now.");
      } else {
        await login(email, password);
        toast.success("Welcome back", "Your progress is exactly where you left it.");
      }
      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const useDemo = async (kind: "demo" | "admin") => {
    setError(null);
    setLoading(true);
    setEmail(kind === "demo" ? "demo@aiengineer60.dev" : "admin@aiengineer60.dev");
    setPassword(kind === "demo" ? "DemoPass123!" : "AdminPass123!");
    try {
      await login(
        kind === "demo" ? "demo@aiengineer60.dev" : "admin@aiengineer60.dev",
        kind === "demo" ? "DemoPass123!" : "AdminPass123!",
      );
      toast.success(kind === "demo" ? "Signed in as the demo learner" : "Signed in as administrator");
      navigate("/dashboard", { replace: true });
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const startGoogle = () => {
    window.location.assign("/api/auth/google/start");
  };

  const passwordChecks = [
    { label: "At least 8 characters", valid: password.length >= 8 },
    { label: "Contains a letter", valid: /[a-zA-Z]/.test(password) },
    { label: "Contains a number", valid: /\d/.test(password) },
  ];

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0 bg-grid opacity-40" />
      <div className="relative mx-auto grid min-h-screen max-w-[1500px] lg:grid-cols-[1.08fr_0.92fr]">
        <section className="relative hidden flex-col justify-between overflow-hidden p-10 lg:flex xl:p-14">
          <div className="absolute -left-24 -top-32 h-[420px] w-[420px] rounded-full bg-accent/15 blur-[110px]" />
          <div className="absolute -bottom-32 right-0 h-[380px] w-[380px] rounded-full bg-mint/10 blur-[110px]" />

          <div className="relative">
            <div className="flex items-center gap-3">
              <span className="flex h-11 w-11 items-center justify-center rounded-2xl accent-gradient shadow-[0_14px_40px_-12px_rgba(139,124,255,0.9)]">
                <svg viewBox="0 0 100 100" className="h-6 w-6">
                  <path d="M24 72 50 24l26 48H24Z" fill="#090b12" opacity="0.9" />
                  <path d="M38 64 50 42l12 22H38Z" fill="#8B7CFF" opacity="0.55" />
                </svg>
              </span>
              <div>
                <p className="text-sm font-bold tracking-tight text-white">
                  AI ENGINEER <span className="text-mint">60</span>
                </p>
                <p className="text-[10px] uppercase tracking-[0.22em] text-slate-500">Beginner → entry-level AI Engineer</p>
              </div>
            </div>

            <h1 className="mt-12 max-w-xl text-balance text-[44px] font-semibold leading-[1.06] tracking-[-0.03em] xl:text-[54px]">
              <span className="gradient-text">Sixty days.</span>
              <br />
              Eight weeks of evidence.
              <br />
              One employable engineer.
            </h1>
            <p className="mt-5 max-w-lg text-[14px] leading-7 text-slate-400">
              A guided, interactive curriculum that teaches every concept from zero, checks understanding before
              moving on, and repairs weak spots with an AI tutor that remembers your mistakes.
            </p>

            <div className="mt-9 grid max-w-xl grid-cols-2 gap-3">
              {highlights.map((item) => {
                const Icon = item.icon;
                return (
                  <div key={item.title} className="rounded-2xl border border-white/[0.07] bg-white/[0.03] p-3.5">
                    <Icon className="h-4 w-4 text-accent" />
                    <p className="mt-2.5 text-[12px] font-semibold text-white">{item.title}</p>
                    <p className="mt-0.5 text-[10px] text-slate-500">{item.detail}</p>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="relative mt-10 max-w-xl">
            <p className="mb-3 text-[10px] font-semibold uppercase tracking-[0.2em] text-slate-600">The sequence</p>
            <div className="space-y-2">
              {journey.map((item, index) => (
                <div key={item.label} className="flex items-center gap-3">
                  <span className="flex h-6 w-6 items-center justify-center rounded-full border border-white/10 bg-white/[0.04] text-[9px] font-bold text-slate-400">
                    {index + 1}
                  </span>
                  <span className="flex-1 text-[11.5px] text-slate-300">{item.label}</span>
                  <span className="text-[10px] text-slate-600">{item.weeks}</span>
                  {index === 0 ? <ChevronRight className="h-3 w-3 text-accent" /> : null}
                </div>
              ))}
            </div>
            <div className="mt-6 flex items-center gap-2 text-[10px] text-slate-600">
              <Flame className="h-3 w-3 text-warn" />
              Daily streaks, XP, levels and mastery — measured from real activity, never invented.
            </div>
          </div>
        </section>

        <section className="flex items-center justify-center p-4 sm:p-8 lg:p-10">
          <motion.div
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
            className="glass-strong w-full max-w-[460px] rounded-[32px] p-6 sm:p-8"
          >
            <div className="mb-7 flex items-center justify-between lg:hidden">
              <div className="flex items-center gap-2.5">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl accent-gradient text-[#090b12]">
                  <Sparkles className="h-4 w-4" />
                </span>
                <span className="text-xs font-bold tracking-tight text-white">
                  AI ENGINEER <span className="text-mint">60</span>
                </span>
              </div>
              <span className="chip">45 days</span>
            </div>

            <div className="mb-6">
              <p className="eyebrow">{isRegister ? "Start your path" : "Welcome back"}</p>
              <h2 className="mt-2 text-[26px] font-semibold tracking-tight text-white">
                {isRegister ? "Create your learner account" : "Continue where you stopped"}
              </h2>
              <p className="mt-2 text-xs leading-6 text-slate-400">
                {isRegister
                  ? "Day 1 starts from zero. No prior AI experience required."
                  : "Your lessons, mistakes, mastery and streak are waiting."}
              </p>
            </div>

            {googleEnabled ? (
              <>
                <button
                  type="button"
                  onClick={startGoogle}
                  className="btn-secondary mb-5 w-full justify-center gap-2.5 py-3 text-[12px] font-semibold"
                >
                  <GoogleIcon /> Continue with Google
                </button>
                <div className="mb-5 flex items-center gap-3">
                  <div className="divider" />
                  <span className="shrink-0 text-[9px] uppercase tracking-[0.18em] text-slate-600">or with email</span>
                  <div className="divider" />
                </div>
              </>
            ) : null}

            <form onSubmit={submit} className="space-y-4">
              <AnimatePresence mode="wait">
                {isRegister ? (
                  <motion.div
                    key="name"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: "auto" }}
                    exit={{ opacity: 0, height: 0 }}
                    className="overflow-hidden"
                  >
                    <label className="label" htmlFor="display-name">
                      Display name
                    </label>
                    <div className="relative">
                      <UserRound className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                      <input
                        id="display-name"
                        value={displayName}
                        onChange={(event) => setDisplayName(event.target.value)}
                        required
                        maxLength={80}
                        placeholder="Ada Lovelace"
                        className="input pl-10"
                        autoComplete="name"
                      />
                    </div>
                  </motion.div>
                ) : null}
              </AnimatePresence>

              <div>
                <label className="label" htmlFor="email">
                  Email
                </label>
                <div className="relative">
                  <Mail className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    required
                    placeholder="you@example.com"
                    className="input pl-10"
                    autoComplete="email"
                  />
                </div>
              </div>

              <div>
                <label className="label" htmlFor="password">
                  Password
                </label>
                <div className="relative">
                  <LockKeyhole className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                  <input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    required
                    minLength={8}
                    placeholder={isRegister ? "At least 8 characters" : "Your password"}
                    className="input px-10"
                    autoComplete={isRegister ? "new-password" : "current-password"}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword((value) => !value)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1 text-slate-500 transition hover:text-white"
                    aria-label={showPassword ? "Hide password" : "Show password"}
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
                {isRegister ? (
                  <div className="mt-2 flex flex-wrap gap-x-3 gap-y-1">
                    {passwordChecks.map((check) => (
                      <span
                        key={check.label}
                        className={cx("flex items-center gap-1 text-[10px]", check.valid ? "text-emerald-400" : "text-slate-600")}
                      >
                        <Check className={cx("h-2.5 w-2.5", !check.valid && "opacity-30")} />
                        {check.label}
                      </span>
                    ))}
                  </div>
                ) : null}
              </div>

              {error ? (
                <motion.div
                  initial={{ opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="rounded-2xl border border-rose-400/25 bg-rose-500/10 px-3.5 py-2.5 text-[11.5px] leading-5 text-rose-200"
                >
                  {error}
                </motion.div>
              ) : null}

              <button type="submit" disabled={loading} className="btn-primary w-full py-3">
                {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ArrowRight className="h-4 w-4" />}
                {isRegister ? "Create account & start Day 1" : "Sign in"}
              </button>
            </form>

            {import.meta.env.DEV ? (
              <>
                <div className="my-5 flex items-center gap-3">
                  <div className="divider" />
                  <span className="shrink-0 text-[9px] uppercase tracking-[0.18em] text-slate-600">or explore</span>
                  <div className="divider" />
                </div>

                <div className="grid gap-2">
                  <button
                    onClick={() => useDemo("demo")}
                    disabled={loading}
                    className="btn-secondary w-full justify-between px-3.5 py-2.5 text-[11.5px]"
                  >
                    <span className="flex items-center gap-2">
                      <Sparkles className="h-3.5 w-3.5 text-mint" /> Seeded demo learner
                    </span>
                    <span className="text-[10px] text-slate-500">with real progress →</span>
                  </button>
                  <button
                    onClick={() => useDemo("admin")}
                    disabled={loading}
                    className="btn-ghost w-full justify-between px-3.5 py-2.5 text-[11.5px]"
                  >
                    <span className="flex items-center gap-2">
                      <ShieldCheck className="h-3.5 w-3.5 text-accent" /> Administrator demo
                    </span>
                    <span className="text-[10px] text-slate-600">content console →</span>
                  </button>
                </div>
              </>
            ) : null}

            <p className="mt-6 text-center text-[11px] text-slate-500">
              {isRegister ? "Already have an account?" : "New to AI Engineer 60?"}{" "}
              <Link to={isRegister ? "/login" : "/register"} className="font-semibold text-[#c7bfff] hover:text-white">
                {isRegister ? "Sign in" : "Create an account"}
              </Link>
            </p>

            <div className="mt-5 flex items-start gap-2 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2.5 text-[9.5px] leading-4 text-slate-600">
              <LockKeyhole className="mt-0.5 h-3 w-3 shrink-0 text-slate-500" />
              Sessions use an httpOnly cookie. Passwords are hashed with Argon2. AI keys and code execution credentials never reach the browser.
            </div>
          </motion.div>
        </section>
      </div>
    </div>
  );
}
