import { useEffect, useState } from "react";
import {
  Award,
  Bell,
  Check,
  Clock3,
  Flame,
  KeyRound,
  LogOut,
  Mail,
  Palette,
  Save,
  ShieldCheck,
  Sparkles,
  Target,
  Timer,
  Trophy,
  UserRound,
  Zap,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDate, formatMinutes } from "../lib/format";
import { Avatar, Badge, Button, Card, LinkButton, PageHeader, Progress, Switch } from "../components/ui";
import { useAuth } from "../context/Auth";
import { useToast } from "../context/Toast";

const TIMEZONES = [
  "Asia/Kolkata",
  "Asia/Dubai",
  "Asia/Singapore",
  "Asia/Tokyo",
  "Europe/London",
  "Europe/Berlin",
  "Europe/Lisbon",
  "America/New_York",
  "America/Chicago",
  "America/Denver",
  "America/Los_Angeles",
  "America/Sao_Paulo",
  "Australia/Sydney",
  "UTC",
];

const THEMES = [
  { value: "midnight", label: "Midnight", detail: "Deep navy glass, violet accent" },
  { value: "obsidian", label: "Obsidian", detail: "Near-black panels, mint accent" },
  { value: "aurora", label: "Aurora", detail: "Cool indigo glow, soft contrast" },
];

export function Profile() {
  const { user, summary, updateProfile, logout, refresh } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();

  const [displayName, setDisplayName] = useState("");
  const [targetRole, setTargetRole] = useState("");
  const [dailyMinutes, setDailyMinutes] = useState("120");
  const [weeklyGoal, setWeeklyGoal] = useState("10");
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [theme, setTheme] = useState("midnight");
  const [reminders, setReminders] = useState(true);
  const [saving, setSaving] = useState(false);

  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [changing, setChanging] = useState(false);

  useEffect(() => {
    if (!user) return;
    setDisplayName(user.display_name ?? "");
    setTargetRole(user.target_role ?? "");
    setDailyMinutes(String(user.daily_minutes ?? 120));
    setWeeklyGoal(String(user.weekly_goal_hours ?? 10));
    setTimezone(user.timezone ?? "Asia/Kolkata");
    setTheme((user.preferences?.theme as string) || "midnight");
    setReminders(user.preferences?.reminders !== false);
  }, [user]);

  if (!user) return null;

  const dirty =
    displayName !== user.display_name ||
    targetRole !== user.target_role ||
    Number(dailyMinutes) !== user.daily_minutes ||
    Number(weeklyGoal) !== user.weekly_goal_hours ||
    timezone !== user.timezone ||
    theme !== ((user.preferences?.theme as string) || "midnight") ||
    reminders !== (user.preferences?.reminders !== false);

  const saveProfile = async () => {
    if (saving) return;
    const minutes = Number(dailyMinutes);
    const hours = Number(weeklyGoal);
    if (!displayName.trim()) {
      toast.error("A display name is required", "This is how Maya and your dashboard address you.");
      return;
    }
    if (!Number.isFinite(minutes) || minutes < 15 || minutes > 600) {
      toast.error("Daily minutes must be between 15 and 600", "Two hours is the plan default.");
      return;
    }
    if (!Number.isFinite(hours) || hours < 2 || hours > 40) {
      toast.error("Weekly goal must be between 2 and 40 hours", "Choose a sustainable target.");
      return;
    }
    setSaving(true);
    try {
      await updateProfile({
        display_name: displayName.trim(),
        target_role: targetRole.trim() || "AI Engineer",
        daily_minutes: Math.round(minutes),
        weekly_goal_hours: Math.round(hours * 10) / 10,
        timezone,
        preferences: { theme, reminders },
      });
      toast.success("Profile saved", "Your goals and preferences are updated.");
    } catch (err) {
      toast.error("Could not save your profile", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const changePassword = async () => {
    if (changing) return;
    if (newPassword.length < 8) {
      toast.error("Password is too short", "Use at least 8 characters with a letter and a number.");
      return;
    }
    if (newPassword !== confirmPassword) {
      toast.error("Passwords do not match", "Re-enter the new password carefully.");
      return;
    }
    setChanging(true);
    try {
      const payload = await api.post<{ ok: boolean; message: string }>("/auth/password", {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      toast.success("Password updated", payload.message);
      void refresh();
    } catch (err) {
      toast.error("Could not change your password", errorMessage(err));
    } finally {
      setChanging(false);
    }
  };

  const signOut = async () => {
    await logout();
    toast.info("Signed out", "Your progress is saved on the server.");
    navigate("/login");
  };

  const accessSummary = [
    { label: "Lessons completed", value: summary?.lessons_completed ?? 0, icon: Trophy, tone: "text-accent" },
    { label: "Question accuracy", value: `${summary?.question_accuracy ?? 0}%`, icon: Target, tone: "text-mint" },
    { label: "Assessments taken", value: summary?.assessments_taken ?? 0, icon: Award, tone: "text-warn" },
    { label: "Completion", value: `${summary?.completion_pct ?? 0}%`, icon: Zap, tone: "text-emerald-300" },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Profile & settings"
        title={<>Your study <span className="gradient-text">operating system</span></>}
        subtitle="Set the pace you can actually keep. Everything here changes the dashboard, the reminders and how Maya frames explanations."
        actions={
          <Button variant="secondary" size="sm" onClick={signOut} icon={<LogOut className="h-3.5 w-3.5" />}>
            Sign out
          </Button>
        }
      />

      <Card className="relative overflow-hidden p-5 sm:p-6">
        <div className="pointer-events-none absolute -right-20 -top-24 h-64 w-64 rounded-full bg-accent/15 blur-[90px]" />
        <div className="relative flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-start gap-4">
            <Avatar name={user.display_name} size={62} className="text-lg" />
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h2 className="text-xl font-semibold tracking-tight text-white">{user.display_name}</h2>
                {user.role === "admin" ? <Badge tone="accent">Admin</Badge> : <Badge tone="neutral">Student</Badge>}
              </div>
              <p className="mt-0.5 flex items-center gap-1.5 text-[11px] text-slate-400">
                <Mail className="h-3 w-3" /> {user.email}
              </p>
              <p className="mt-1 text-[10.5px] text-slate-500">
                {user.target_role} · {timezone} · joined {formatDate(user.created_at, { year: "numeric" })}
              </p>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 lg:min-w-[420px]">
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Level</p>
              <p className="mt-0.5 text-[14px] font-semibold text-white">{user.level.level} · {user.level.level_title}</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">XP</p>
              <p className="mt-0.5 text-[14px] font-semibold text-white">{user.xp.toLocaleString()}</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Streak</p>
              <p className="mt-0.5 flex items-center gap-1 text-[14px] font-semibold text-white"><Flame className="h-3.5 w-3.5 text-warn" /> {user.streak}d</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Longest</p>
              <p className="mt-0.5 text-[14px] font-semibold text-white">{user.longest_streak}d</p>
            </div>
          </div>
        </div>
        <div className="relative mt-5">
          <div className="mb-1 flex items-center justify-between text-[10px] text-slate-500">
            <span>Level {user.level.level} progress</span>
            <span>{user.level.xp_into_level}/{user.level.xp_for_next} XP · {user.level.xp_for_next - user.level.xp_into_level} to next</span>
          </div>
          <Progress value={user.level.progress} />
        </div>
      </Card>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {accessSummary.map((item) => {
          const Icon = item.icon;
          return (
            <Card key={item.label} className="flex items-center gap-3 p-4">
              <span className={cx("flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-white/[0.08] bg-white/[0.035]", item.tone)}>
                <Icon className="h-4 w-4" />
              </span>
              <div>
                <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">{item.label}</p>
                <p className="mt-0.5 text-[16px] font-semibold text-white">{item.value}</p>
              </div>
            </Card>
          );
        })}
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)]">
        <div className="space-y-4">
          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                <UserRound className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[14px] font-semibold text-white">Study profile</h2>
                <p className="text-[10px] text-slate-500">How the course should fit your real life.</p>
              </div>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Display name</span>
                <input value={displayName} onChange={(event) => setDisplayName(event.target.value)} className="input" placeholder="Your name" />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Target role</span>
                <input value={targetRole} onChange={(event) => setTargetRole(event.target.value)} className="input" placeholder="AI Engineer" />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Daily study minutes</span>
                <div className="relative">
                  <Clock3 className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
                  <input
                    type="number"
                    min={15}
                    max={600}
                    step={15}
                    value={dailyMinutes}
                    onChange={(event) => setDailyMinutes(event.target.value)}
                    className="input pl-9"
                  />
                </div>
                <span className="mt-1 block text-[9px] text-slate-600">Plan default is 120 minutes ({formatMinutes(Number(dailyMinutes) || 0)}).</span>
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Weekly goal hours</span>
                <div className="relative">
                  <Timer className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
                  <input
                    type="number"
                    min={2}
                    max={40}
                    step={0.5}
                    value={weeklyGoal}
                    onChange={(event) => setWeeklyGoal(event.target.value)}
                    className="input pl-9"
                  />
                </div>
                <span className="mt-1 block text-[9px] text-slate-600">Used for the weekly goal bar and analytics.</span>
              </label>
              <label className="block sm:col-span-2">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Timezone</span>
                <select value={timezone} onChange={(event) => setTimezone(event.target.value)} className="input">
                  {Array.from(new Set([timezone, ...TIMEZONES])).map((zone) => (
                    <option key={zone} value={zone}>{zone}</option>
                  ))}
                </select>
                <span className="mt-1 block text-[9px] text-slate-600">Rest days and daily resets follow your configured schedule.</span>
              </label>
            </div>
          </Card>

          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
                <Palette className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[14px] font-semibold text-white">Experience</h2>
                <p className="text-[10px] text-slate-500">Preferences are stored on your account.</p>
              </div>
            </div>
            <div className="mt-4 grid gap-2 sm:grid-cols-3">
              {THEMES.map((option) => {
                const active = theme === option.value;
                return (
                  <button
                    key={option.value}
                    onClick={() => setTheme(option.value)}
                    className={cx(
                      "relative rounded-2xl border p-3 text-left transition",
                      active ? "border-accent/35 bg-accent/[0.09]" : "border-white/[0.07] bg-white/[0.025] hover:border-white/[0.15]",
                    )}
                  >
                    <span className="flex items-center justify-between">
                      <span className="text-[11.5px] font-semibold text-white">{option.label}</span>
                      {active ? <Check className="h-3.5 w-3.5 text-accent" /> : null}
                    </span>
                    <span className="mt-0.5 block text-[9.5px] leading-4 text-slate-500">{option.detail}</span>
                  </button>
                );
              })}
            </div>
            <div className="mt-4 flex items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.025] px-3.5 py-3">
              <button
                type="button"
                onClick={() => setReminders(!reminders)}
                aria-label={`Study reminders: ${reminders ? "on" : "off"}. Toggle.`}
                className="flex min-w-0 flex-1 items-start gap-2.5 text-left"
              >
                <Bell className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
                <span className="min-w-0">
                  <span className="block text-[11.5px] font-semibold text-white">Study reminders</span>
                  <span className="mt-0.5 block text-[9.5px] leading-4 text-slate-500">Show gentle nudges for the next study day. Sundays stay quiet.</span>
                </span>
              </button>
              <Switch checked={reminders} onChange={setReminders} label="Study reminders" />
            </div>
            <div className="mt-4 flex flex-wrap items-center justify-between gap-2">
              <p className="text-[10px] text-slate-500">{dirty ? "You have unsaved changes." : "Profile is up to date."}</p>
              <Button variant="primary" size="sm" onClick={saveProfile} loading={saving} disabled={!dirty} icon={<Save className="h-3.5 w-3.5" />}>
                Save changes
              </Button>
            </div>
          </Card>
        </div>

        <div className="space-y-4">
          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                <KeyRound className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[14px] font-semibold text-white">Security</h2>
                <p className="text-[10px] text-slate-500">Passwords are hashed with Argon2.</p>
              </div>
            </div>
            <div className="mt-4 space-y-3">
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Current password</span>
                <input
                  type="password"
                  value={currentPassword}
                  onChange={(event) => setCurrentPassword(event.target.value)}
                  className="input"
                  autoComplete="current-password"
                  placeholder="••••••••"
                />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">New password</span>
                <input
                  type="password"
                  value={newPassword}
                  onChange={(event) => setNewPassword(event.target.value)}
                  className="input"
                  autoComplete="new-password"
                  placeholder="At least 8 characters, letter + number"
                />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Confirm new password</span>
                <input
                  type="password"
                  value={confirmPassword}
                  onChange={(event) => setConfirmPassword(event.target.value)}
                  className="input"
                  autoComplete="new-password"
                  placeholder="Repeat the new password"
                />
              </label>
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                onClick={changePassword}
                loading={changing}
                disabled={!currentPassword || !newPassword || !confirmPassword}
                icon={<ShieldCheck className="h-3.5 w-3.5" />}
              >
                Update password
              </Button>
            </div>
          </Card>

          <Card className="p-5">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-mint" />
              <h2 className="text-[14px] font-semibold text-white">Current plan</h2>
            </div>
            <div className="mt-3 space-y-2 text-[10.5px]">
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Daily minutes</span>
                <span className="font-semibold text-slate-200">{formatMinutes(user.daily_minutes)}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Weekly goal</span>
                <span className="font-semibold text-slate-200">{user.weekly_goal_hours}h</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Course window</span>
                <span className="font-semibold text-slate-200">Dec 10 → Jan 30</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Study days</span>
                <span className="font-semibold text-slate-200">45 · Sundays rest</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Last login</span>
                <span className="font-semibold text-slate-200">{user.last_login_at ? formatDate(user.last_login_at) : "—"}</span>
              </div>
            </div>
            <div className="mt-4 rounded-xl border border-mint/15 bg-mint/[0.05] px-3 py-2.5">
              <p className="text-[10px] leading-5 text-mint/90">
                Sessions use an httpOnly cookie. Signing out clears it; your learning data stays on the server.
              </p>
            </div>
            <div className="mt-3 flex flex-wrap gap-2">
              <LinkButton to="/analytics" variant="secondary" size="sm">View analytics</LinkButton>
              <LinkButton to="/achievements" variant="ghost" size="sm">Achievements</LinkButton>
            </div>
          </Card>

          {user.role === "admin" ? (
            <Card className="p-5">
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-4 w-4 text-accent" />
                <h2 className="text-[14px] font-semibold text-white">Administrator access</h2>
              </div>
              <p className="mt-2 text-[10.5px] leading-5 text-slate-400">
                You can manage users, lessons, questions, problems and platform diagnostics from the admin console.
              </p>
              <LinkButton to="/admin" variant="secondary" size="sm" className="mt-3 w-full">
                Open admin console
              </LinkButton>
            </Card>
          ) : null}
        </div>
      </div>
    </div>
  );
}
