import { useCallback, useEffect, useState, type ReactNode } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  Code2,
  Database,
  FileCode2,
  FolderKanban,
  Gauge,
  Layers,
  ListChecks,
  MessageSquare,
  Pencil,
  Plus,
  RefreshCw,
  Save,
  Search,
  ShieldCheck,
  Sparkles,
  Trash2,
  Users,
  Wrench,
  Zap,
} from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx, formatDate, formatDateTime, formatMinutes, relativeTime } from "../lib/format";
import {
  Avatar,
  Badge,
  Button,
  Card,
  CardHeader,
  EmptyState,
  Metric,
  Modal,
  PageHeader,
  Progress,
  Skeleton,
  Switch,
  Tabs,
} from "../components/ui";
import { useToast } from "../context/Toast";

/* ------------------------------------------------------------------ Types */

type Tab = "overview" | "users" | "lessons" | "questions" | "problems" | "assessments" | "projects" | "diagnostics";

interface ContentIssue {
  day: number;
  title: string;
  questions: number;
  sections: number;
}

interface Overview {
  users: { total: number; active: number; admins: number; active_this_week: number };
  content: {
    lessons: number;
    published_lessons: number;
    sections: number;
    questions: number;
    problems: number;
    projects: number;
    assessments: number;
    content_health_issues: ContentIssue[];
  };
  learning: {
    lesson_completions: number;
    submissions: number;
    accepted_submissions: number;
    quiz_passes: number;
    mentor_conversations: number;
  };
  activity: { date: string; events: number; minutes: number; xp: number }[];
  recent_users: RecentUser[];
}

interface RecentUser {
  id: number;
  email: string;
  display_name: string;
  role: string;
  is_active: boolean;
  created_at: string;
  last_login_at: string | null;
}

interface AdminUser extends RecentUser {
  email_verified: boolean;
  xp: number;
  streak: number;
  lessons_completed: number;
  problems_solved: number;
}

interface AdminLesson {
  id: number;
  day: number;
  week: number | null;
  title: string;
  summary: string;
  goal: string;
  objectives: string[];
  skills: string[];
  is_published: boolean;
  study_date: string;
  section_count: number;
  question_count: number;
}

interface AdminSection {
  id: number;
  kind: string;
  title: string;
  body: string;
  code: string | null;
  output: string | null;
  language: string;
  order_index: number;
}

interface AdminQuestion {
  id: number;
  kind: string;
  prompt: string;
  options: string[];
  answer: Record<string, any>;
  explanation: string;
  misconception: string;
  concept: string;
  skill: string;
  difficulty: string;
  anchor_order: number;
  order_index: number;
  points: number;
}

interface AdminProblem {
  id: number;
  slug: string;
  title: string;
  category: string;
  difficulty: string;
  statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  examples: any[];
  starter_code: string;
  hints: string[];
  mode: string;
  function_name: string;
  time_limit_seconds: number;
  memory_limit_kb: number;
  skill: string;
  week_number: number | null;
  xp_reward: number;
  is_daily: boolean;
  is_practice: boolean;
  is_published: boolean;
  test_count: number;
  order_index: number;
  solution_code?: string;
  solution_explanation?: string;
  test_cases?: any[];
}

interface AdminAssessment {
  id: number;
  slug: string;
  week_number: number;
  title: string;
  description: string;
  duration_minutes: number;
  pass_threshold: number;
  question_count: number;
  coding_problem: string | null;
  is_published: boolean;
}

interface AdminProject {
  id: number;
  slug: string;
  title: string;
  subtitle: string;
  level: string;
  week_number: number;
  milestone_count: number;
  xp_reward: number;
  is_capstone: boolean;
}

interface Diagnostics {
  course: { seeded: boolean; start: string | null; end: string | null; total_days: number };
  database: { users: number; orphan_questions: number };
  runtime: {
    environment: string;
    generated_at: string;
    ai_configured: boolean;
    execution_provider: string;
  };
}

interface ConfirmState {
  title: string;
  description: string;
  label: string;
  run: () => Promise<void>;
}

/* -------------------------------------------------------------- Utilities */

function Field({
  label,
  hint,
  className,
  children,
}: {
  label: string;
  hint?: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <label className={cx("block", className)}>
      <span className="mb-1.5 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">{label}</span>
      {children}
      {hint ? <span className="mt-1 block text-[9.5px] leading-4 text-slate-600">{hint}</span> : null}
    </label>
  );
}

function PanelLoading({ rows = 4 }: { rows?: number }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, index) => (
          <Skeleton key={index} className="h-28" />
        ))}
      </div>
      <div className="space-y-2">
        {Array.from({ length: rows }).map((_, index) => (
          <Skeleton key={index} className="h-16" />
        ))}
      </div>
    </div>
  );
}

function splitLines(value: string): string[] {
  return value
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);
}

function splitSkills(value: string): string[] {
  return value
    .split(/[,\n]/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function parseJsonField(value: string, field: string): any {
  try {
    return value.trim() ? JSON.parse(value) : null;
  } catch {
    throw new Error(`${field} is not valid JSON. Fix the syntax and try again.`);
  }
}

function successRate(accepted: number, total: number): number {
  return total ? Math.round((accepted / total) * 100) : 0;
}

/* -------------------------------------------------------------- Overview */

function OverviewPanel() {
  const [data, setData] = useState<Overview | null>(null);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setData(await api.get<Overview>("/admin/overview"));
    } catch (err) {
      toast.error("Overview could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading && !data) return <PanelLoading />;
  if (!data) {
    return (
      <Card>
        <EmptyState
          icon={<Gauge className="h-6 w-6" />}
          title="Platform overview unavailable"
          description="The admin overview endpoint did not respond. Check the API and try again."
          action={<Button variant="primary" size="sm" onClick={() => load()}>Retry</Button>}
        />
      </Card>
    );
  }

  const { users, content, learning, activity, recent_users } = data;
  const completionRate = successRate(learning.lesson_completions, content.lessons * Math.max(1, users.total));
  const acceptance = successRate(learning.accepted_submissions, learning.submissions);
  const maxEvents = Math.max(1, ...activity.map((day) => day.events));
  const totalMinutes = activity.reduce((sum, day) => sum + day.minutes, 0);

  return (
    <div className="space-y-5">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric
          label="Learners"
          value={users.total}
          hint={`${users.active_this_week} active this week · ${users.admins} admins`}
          icon={<Users className="h-4 w-4" />}
          tone="accent"
        />
        <Metric
          label="Content coverage"
          value={`${content.published_lessons}/${content.lessons}`}
          hint={`${content.sections} sections · ${content.questions} checks`}
          icon={<BookOpen className="h-4 w-4" />}
          tone="mint"
        />
        <Metric
          label="Lesson completions"
          value={learning.lesson_completions}
          hint={`${completionRate}% of possible learner-days`}
          icon={<CheckCircle2 className="h-4 w-4" />}
          tone="success"
        />
        <Metric
          label="Submission acceptance"
          value={`${acceptance}%`}
          hint={`${learning.accepted_submissions} accepted of ${learning.submissions}`}
          icon={<Code2 className="h-4 w-4" />}
          tone="warn"
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.5fr)_minmax(0,1fr)]">
        <Card className="p-5">
          <CardHeader
            title="Platform activity"
            subtitle="Events, study minutes and XP logged over the last 14 days."
            icon={<Activity className="h-4 w-4" />}
            action={<Badge tone="neutral" dot>{formatMinutes(totalMinutes)} studied</Badge>}
          />
          {activity.length ? (
            <div className="mt-5">
              <div className="flex h-36 items-end gap-1.5">
                {activity.map((day) => (
                  <div key={day.date} className="group flex h-full min-w-0 flex-1 flex-col items-center justify-end gap-1.5">
                    <div className="relative flex w-full flex-1 items-end">
                      <div
                        className="w-full rounded-t-md bg-gradient-to-t from-accent/25 to-accent transition group-hover:to-white"
                        style={{ height: `${Math.max(4, (day.events / maxEvents) * 100)}%` }}
                        title={`${day.date}: ${day.events} events · ${day.minutes} min · ${day.xp} XP`}
                      />
                    </div>
                    <span className="w-full truncate text-center text-[8px] text-slate-600">{day.date.slice(5)}</span>
                  </div>
                ))}
              </div>
              <div className="mt-3 flex flex-wrap gap-x-5 gap-y-1 text-[10px] text-slate-500">
                <span><span className="font-semibold text-slate-300">{activity.reduce((sum, day) => sum + day.events, 0)}</span> events</span>
                <span><span className="font-semibold text-slate-300">{activity.reduce((sum, day) => sum + day.xp, 0).toLocaleString()}</span> XP</span>
                <span><span className="font-semibold text-slate-300">{activity.length}</span> active days</span>
              </div>
            </div>
          ) : (
            <p className="mt-6 rounded-2xl border border-white/[0.06] bg-white/[0.02] px-4 py-6 text-center text-[11px] text-slate-500">
              No learning activity has been logged in the last 14 days.
            </p>
          )}
        </Card>

        <Card className="p-5">
          <CardHeader
            title="Content health"
            subtitle="Lessons must keep all 16 teaching elements and 5 checks."
            icon={<Gauge className="h-4 w-4" />}
            action={
              <Badge tone={content.content_health_issues.length ? "warn" : "success"} dot>
                {content.content_health_issues.length ? "Needs review" : "Healthy"}
              </Badge>
            }
          />
          {content.content_health_issues.length ? (
            <div className="mt-4 max-h-64 space-y-2 overflow-y-auto pr-1 scrollbar-thin">
              {content.content_health_issues.map((issue) => (
                <div key={issue.day} className="rounded-xl border border-amber-400/20 bg-amber-400/[0.05] px-3 py-2.5">
                  <div className="flex items-center justify-between gap-2">
                    <p className="truncate text-[10.5px] font-semibold text-amber-100">Day {issue.day} · {issue.title}</p>
                    <AlertTriangle className="h-3 w-3 shrink-0 text-amber-300" />
                  </div>
                  <p className="mt-0.5 text-[9px] text-amber-200/70">
                    {issue.sections} sections · {issue.questions} questions
                  </p>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-4 rounded-2xl border border-emerald-400/20 bg-emerald-400/[0.05] p-4">
              <p className="flex items-center gap-2 text-[11px] text-emerald-200">
                <CheckCircle2 className="h-4 w-4" /> All 45 lessons pass the structural check.
              </p>
            </div>
          )}
          <div className="mt-4 grid grid-cols-3 gap-2">
            {[
              { label: "Problems", value: content.problems, icon: FileCode2 },
              { label: "Projects", value: content.projects, icon: FolderKanban },
              { label: "Assessments", value: content.assessments, icon: ClipboardCheck },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.label} className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <Icon className="h-3.5 w-3.5 text-slate-500" />
                  <p className="mt-1 text-[15px] font-semibold text-white">{item.value}</p>
                  <p className="text-[8.5px] uppercase tracking-[0.1em] text-slate-500">{item.label}</p>
                </div>
              );
            })}
          </div>
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="p-5">
          <CardHeader title="Learning activity" subtitle="Cumulative evidence of real work." icon={<Zap className="h-4 w-4" />} />
          <div className="mt-4 space-y-3">
            {[
              { label: "Daily checks passed", value: learning.quiz_passes, max: Math.max(1, learning.lesson_completions), icon: ClipboardCheck },
              { label: "Coding submissions", value: learning.submissions, max: Math.max(1, learning.submissions), icon: Code2 },
              { label: "Mentor conversations", value: learning.mentor_conversations, max: Math.max(1, users.total * 3), icon: MessageSquare },
            ].map((row) => {
              const Icon = row.icon;
              return (
                <div key={row.label}>
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="flex items-center gap-1.5 text-slate-400"><Icon className="h-3 w-3" /> {row.label}</span>
                    <span className="font-semibold text-slate-200">{row.value}</span>
                  </div>
                  <Progress value={(row.value / row.max) * 100} className="mt-1.5" height="h-1.5" />
                </div>
              );
            })}
          </div>
        </Card>

        <Card className="p-5 lg:col-span-2">
          <CardHeader
            title="Newest accounts"
            subtitle="The last eight registrations on the platform."
            icon={<Users className="h-4 w-4" />}
            action={<Button variant="ghost" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3 w-3" />}>Refresh</Button>}
          />
          <div className="mt-3 divide-y divide-white/[0.05]">
            {recent_users.map((user) => (
              <div key={user.id} className="flex items-center justify-between gap-3 py-2.5">
                <div className="flex min-w-0 items-center gap-2.5">
                  <Avatar name={user.display_name || user.email} size={30} />
                  <div className="min-w-0">
                    <p className="truncate text-[11px] font-medium text-slate-200">{user.display_name || user.email}</p>
                    <p className="truncate text-[9px] text-slate-500">{user.email}</p>
                  </div>
                </div>
                <div className="flex shrink-0 items-center gap-2">
                  {user.role === "admin" ? <Badge tone="accent">Admin</Badge> : <Badge tone="neutral">Student</Badge>}
                  <span className="hidden text-[9px] text-slate-600 sm:block">{user.last_login_at ? relativeTime(user.last_login_at) : "never signed in"}</span>
                </div>
              </div>
            ))}
            {!recent_users.length ? <p className="py-6 text-center text-[11px] text-slate-500">No accounts yet.</p> : null}
          </div>
        </Card>
      </div>
    </div>
  );
}

/* ----------------------------------------------------------------- Users */

function UsersPanel() {
  const toast = useToast();
  const [items, setItems] = useState<AdminUser[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [role, setRole] = useState("");
  const [busyId, setBusyId] = useState<number | null>(null);
  const [detail, setDetail] = useState<any>(null);
  const [detailOpen, setDetailOpen] = useState(false);
  const [detailName, setDetailName] = useState("");
  const [detailLoading, setDetailLoading] = useState(false);

  const load = useCallback(
    async (search = "", roleFilter = "") => {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        if (search.trim()) params.set("search", search.trim());
        if (roleFilter) params.set("role", roleFilter);
        params.set("limit", "100");
        const payload = await api.get<{ items: AdminUser[]; total: number }>(`/admin/users?${params.toString()}`);
        setItems(payload.items);
        setTotal(payload.total);
      } catch (err) {
        toast.error("Users could not load", errorMessage(err));
      } finally {
        setLoading(false);
      }
    },
    [toast],
  );

  useEffect(() => {
    void load();
  }, [load]);

  const patchUser = async (user: AdminUser, payload: Record<string, unknown>, message: string) => {
    setBusyId(user.id);
    try {
      await api.patch(`/admin/users/${user.id}`, payload);
      setItems((current) =>
        current.map((item) =>
          item.id === user.id
            ? {
                ...item,
                is_active: typeof payload.is_active === "boolean" ? payload.is_active : item.is_active,
                role: typeof payload.role === "string" ? payload.role : item.role,
                display_name: typeof payload.display_name === "string" ? payload.display_name : item.display_name,
              }
            : item,
        ),
      );
      if (detail?.user?.id === user.id && typeof payload.display_name === "string") {
        setDetail((current: any) => ({ ...current, user: { ...current.user, display_name: payload.display_name } }));
      }
      toast.success("User updated", message);
    } catch (err) {
      toast.error("Could not update the user", errorMessage(err));
    } finally {
      setBusyId(null);
    }
  };

  const openDetail = async (user: AdminUser) => {
    setDetailOpen(true);
    setDetailLoading(true);
    setDetail(null);
    try {
      const payload = await api.get<any>(`/admin/users/${user.id}`);
      setDetail(payload);
      setDetailName(payload.user?.display_name ?? user.display_name);
    } catch (err) {
      toast.error("User detail could not load", errorMessage(err));
      setDetailOpen(false);
    } finally {
      setDetailLoading(false);
    }
  };

  const saveName = async () => {
    if (!detail?.user) return;
    const next = detailName.trim();
    if (!next) {
      toast.error("Display name cannot be empty");
      return;
    }
    await patchUser(
      {
        ...(detail.user as AdminUser),
        id: detail.user.id,
        email: detail.user.email,
      } as AdminUser,
      { display_name: next },
      "Display name saved.",
    );
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <form
          className="flex flex-col gap-2.5 sm:flex-row sm:items-center"
          onSubmit={(event) => {
            event.preventDefault();
            void load(query, role);
          }}
        >
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
            <input
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              placeholder="Search by email or display name"
              className="input pl-10"
            />
          </div>
          <select value={role} onChange={(event) => setRole(event.target.value)} className="input sm:w-40">
            <option value="">All roles</option>
            <option value="student">Students</option>
            <option value="admin">Admins</option>
          </select>
          <div className="flex gap-2">
            <Button type="submit" variant="primary" size="md" loading={loading} icon={<Search className="h-4 w-4" />}>
              Search
            </Button>
            <Button
              type="button"
              variant="secondary"
              size="md"
              onClick={() => {
                setQuery("");
                setRole("");
                void load("", "");
              }}
              icon={<RefreshCw className="h-4 w-4" />}
            >
              Reset
            </Button>
          </div>
        </form>
        <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-[10px] text-slate-500">
          <span><span className="font-semibold text-slate-300">{items.length}</span> shown</span>
          <span><span className="font-semibold text-slate-300">{total}</span> total accounts</span>
          <span className="flex items-center gap-1 text-slate-600"><ShieldCheck className="h-3 w-3" /> Admins can disable accounts and change roles.</span>
        </div>
      </Card>

      <Card className="overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[860px] text-left">
            <thead>
              <tr className="border-b border-white/[0.07] text-[9px] uppercase tracking-[0.12em] text-slate-500">
                <th className="px-4 py-3 font-semibold">Learner</th>
                <th className="px-3 py-3 font-semibold">Role</th>
                <th className="px-3 py-3 font-semibold">Progress</th>
                <th className="px-3 py-3 font-semibold">XP</th>
                <th className="px-3 py-3 font-semibold">Last login</th>
                <th className="px-3 py-3 text-center font-semibold">Active</th>
                <th className="px-4 py-3 text-right font-semibold">Detail</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/[0.05]">
              {items.map((user) => (
                <tr key={user.id} className="transition hover:bg-white/[0.02]">
                  <td className="px-4 py-3">
                    <div className="flex min-w-0 items-center gap-2.5">
                      <Avatar name={user.display_name || user.email} size={32} />
                      <div className="min-w-0">
                        <p className="truncate text-[11.5px] font-medium text-slate-100">{user.display_name || "Unnamed learner"}</p>
                        <p className="truncate text-[9.5px] text-slate-500">{user.email}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-3 py-3">
                    <select
                      value={user.role}
                      disabled={busyId === user.id}
                      onChange={(event) => void patchUser(user, { role: event.target.value }, `Role changed to ${event.target.value}.`)}
                      className="rounded-lg border border-white/10 bg-[#0b0f1a] px-2 py-1 text-[10px] font-semibold text-slate-300 outline-none transition focus:border-accent/40"
                    >
                      <option value="student">Student</option>
                      <option value="admin">Admin</option>
                    </select>
                  </td>
                  <td className="px-3 py-3">
                    <p className="text-[10px] text-slate-300">{user.lessons_completed}/45 lessons</p>
                    <p className="text-[9px] text-slate-500">{user.problems_solved} problems solved</p>
                  </td>
                  <td className="px-3 py-3">
                    <p className="text-[10.5px] font-semibold text-accent">{user.xp.toLocaleString()}</p>
                    <p className="text-[9px] text-slate-500">{user.streak}d streak</p>
                  </td>
                  <td className="px-3 py-3">
                    <p className="text-[10px] text-slate-300">{user.last_login_at ? relativeTime(user.last_login_at) : "Never"}</p>
                    <p className="text-[9px] text-slate-600">Joined {formatDate(user.created_at)}</p>
                  </td>
                  <td className="px-3 py-3">
                    <div className="flex justify-center">
                      <Switch
                        checked={user.is_active}
                        disabled={busyId === user.id}
                        onChange={(checked) =>
                          void patchUser(user, { is_active: checked }, checked ? "Account enabled." : "Account disabled.")
                        }
                        label={`Account active for ${user.email}`}
                      />
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Button variant="ghost" size="sm" onClick={() => void openDetail(user)} icon={<Pencil className="h-3 w-3" />}>
                      Open
                    </Button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!items.length && !loading ? (
          <EmptyState
            icon={<Users className="h-6 w-6" />}
            title="No users match this filter"
            description="Try a different search term or role, or reset the filters."
            action={<Button variant="secondary" size="sm" onClick={() => { setQuery(""); setRole(""); void load("", ""); }}>Reset filters</Button>}
          />
        ) : null}
        {loading && !items.length ? (
          <div className="space-y-2 p-4">
            {Array.from({ length: 6 }).map((_, index) => <Skeleton key={index} className="h-12" />)}
          </div>
        ) : null}
      </Card>

      <Modal
        open={detailOpen}
        onClose={() => setDetailOpen(false)}
        title="Learner detail"
        description="Profile, activity counts and account controls."
        size="lg"
        footer={
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-[10px] text-slate-500">Changes are audited by the API and apply immediately.</p>
            <Button variant="secondary" size="sm" onClick={() => setDetailOpen(false)}>Close</Button>
          </div>
        }
      >
        {detailLoading ? (
          <div className="space-y-3">
            <Skeleton className="h-20" />
            <Skeleton className="h-28" />
          </div>
        ) : detail?.user ? (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.025] p-4">
              <div className="flex min-w-0 items-center gap-3">
                <Avatar name={detail.user.display_name || detail.user.email} size={44} />
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="truncate text-[14px] font-semibold text-white">{detail.user.display_name}</p>
                    {detail.user.role === "admin" ? <Badge tone="accent">Admin</Badge> : <Badge tone="neutral">Student</Badge>}
                  </div>
                  <p className="truncate text-[10px] text-slate-500">{detail.user.email}</p>
                  <p className="mt-0.5 text-[9px] text-slate-600">
                    {detail.user.target_role} · {detail.user.timezone} · joined {formatDate(detail.user.created_at, { year: "numeric" })}
                  </p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-[10px] text-slate-500">Level {detail.user.level?.level ?? 1} · {detail.user.level?.level_title ?? "Explorer"}</p>
                <p className="text-[18px] font-semibold text-white">{detail.user.xp.toLocaleString()} XP</p>
              </div>
            </div>

            <div className="grid gap-2 sm:grid-cols-4">
              {[
                { label: "Activity events", value: detail.activity },
                { label: "Quiz attempts", value: detail.attempts },
                { label: "Question attempts", value: detail.questions },
                { label: "Study streak", value: `${detail.user.streak}d` },
              ].map((item) => (
                <div key={item.label} className="rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2.5">
                  <p className="text-[8.5px] uppercase tracking-[0.1em] text-slate-500">{item.label}</p>
                  <p className="mt-0.5 text-[15px] font-semibold text-white">{item.value}</p>
                </div>
              ))}
            </div>

            <div className="grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-end">
              <Field label="Display name" hint="Shown on the dashboard, tutor and leaderboards.">
                <input value={detailName} onChange={(event) => setDetailName(event.target.value)} className="input" />
              </Field>
              <Button
                variant="primary"
                size="md"
                onClick={() => void saveName()}
                disabled={!detailName.trim() || detailName.trim() === detail.user.display_name}
                loading={busyId === detail.user.id}
                icon={<Save className="h-4 w-4" />}
              >
                Save name
              </Button>
            </div>

            <div className="grid gap-2 text-[10px] text-slate-500 sm:grid-cols-2">
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                Daily plan: <span className="font-semibold text-slate-300">{formatMinutes(detail.user.daily_minutes)}</span>
              </div>
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                Weekly goal: <span className="font-semibold text-slate-300">{detail.user.weekly_goal_hours}h</span>
              </div>
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                Onboarding: <span className="font-semibold text-slate-300">{detail.user.onboarding_completed ? "complete" : "pending"}</span>
              </div>
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                Last login: <span className="font-semibold text-slate-300">{detail.user.last_login_at ? formatDateTime(detail.user.last_login_at) : "never"}</span>
              </div>
            </div>
          </div>
        ) : (
          <p className="text-[11px] text-slate-500">No detail available.</p>
        )}
      </Modal>
    </div>
  );
}

/* --------------------------------------------------------------- Lessons */

interface LessonEditor {
  day: number;
  title: string;
  summary: string;
  goal: string;
  objectives: string;
  skills: string;
  is_published: boolean;
  sections: AdminSection[];
}

function LessonsPanel() {
  const toast = useToast();
  const [items, setItems] = useState<AdminLesson[]>([]);
  const [loading, setLoading] = useState(true);
  const [editor, setEditor] = useState<LessonEditor | null>(null);
  const [drafts, setDrafts] = useState<Record<number, { title: string; body: string; code: string; output: string }>>({});
  const [openSection, setOpenSection] = useState<number | null>(null);
  const [opening, setOpening] = useState<number | null>(null);
  const [saving, setSaving] = useState(false);
  const [savingSection, setSavingSection] = useState<number | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const payload = await api.get<{ items: AdminLesson[] }>("/admin/lessons");
      setItems(payload.items);
    } catch (err) {
      toast.error("Lessons could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  const openEditor = async (lesson: AdminLesson) => {
    setOpening(lesson.day);
    try {
      const detail = await api.get<any>(`/lessons/${lesson.day}`);
      const sections: AdminSection[] = detail.sections ?? [];
      setEditor({
        day: lesson.day,
        title: detail.title ?? lesson.title,
        summary: detail.summary ?? "",
        goal: detail.goal ?? "",
        objectives: (detail.objectives ?? []).join("\n"),
        skills: (detail.skills ?? []).join(", "),
        is_published: Boolean(detail.is_published),
        sections,
      });
      const next: Record<number, { title: string; body: string; code: string; output: string }> = {};
      for (const section of sections) {
        next[section.id] = {
          title: section.title,
          body: section.body,
          code: section.code ?? "",
          output: section.output ?? "",
        };
      }
      setDrafts(next);
      setOpenSection(sections[0]?.id ?? null);
    } catch (err) {
      toast.error("Lesson editor could not load", errorMessage(err));
    } finally {
      setOpening(null);
    }
  };

  const saveLesson = async () => {
    if (!editor) return;
    if (!editor.title.trim()) {
      toast.error("A lesson title is required");
      return;
    }
    setSaving(true);
    try {
      await api.patch(`/admin/lessons/${editor.day}`, {
        title: editor.title.trim(),
        summary: editor.summary,
        goal: editor.goal,
        objectives: splitLines(editor.objectives),
        skills: splitSkills(editor.skills),
        is_published: editor.is_published,
      });
      setItems((current) =>
        current.map((item) =>
          item.day === editor.day
            ? {
                ...item,
                title: editor.title.trim(),
                summary: editor.summary,
                goal: editor.goal,
                objectives: splitLines(editor.objectives),
                skills: splitSkills(editor.skills),
                is_published: editor.is_published,
              }
            : item,
        ),
      );
      toast.success(`Day ${editor.day} saved`, "Content version incremented.");
    } catch (err) {
      toast.error("Lesson could not be saved", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const saveSection = async (section: AdminSection) => {
    if (!editor) return;
    const draft = drafts[section.id];
    if (!draft) return;
    setSavingSection(section.id);
    try {
      await api.patch(`/admin/lessons/${editor.day}/sections/${section.id}`, {
        title: draft.title,
        body: draft.body,
        code: draft.code,
        output: draft.output,
      });
      setEditor({
        ...editor,
        sections: editor.sections.map((item) =>
          item.id === section.id ? { ...item, title: draft.title, body: draft.body, code: draft.code, output: draft.output } : item,
        ),
      });
      toast.success("Section saved", `${section.kind} · ordered ${section.order_index + 1}`);
    } catch (err) {
      toast.error("Section could not be saved", errorMessage(err));
    } finally {
      setSavingSection(null);
    }
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[14px] font-semibold text-white">Lesson library</h2>
            <p className="text-[10px] text-slate-500">All 45 days are authored from zero. Edit structural fields and any section body.</p>
          </div>
          <Button variant="secondary" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        </div>
      </Card>

      {loading && !items.length ? (
        <div className="space-y-2">
          {Array.from({ length: 8 }).map((_, index) => <Skeleton key={index} className="h-16" />)}
        </div>
      ) : (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[820px] text-left">
              <thead>
                <tr className="border-b border-white/[0.07] text-[9px] uppercase tracking-[0.12em] text-slate-500">
                  <th className="px-4 py-3 font-semibold">Day</th>
                  <th className="px-3 py-3 font-semibold">Lesson</th>
                  <th className="px-3 py-3 font-semibold">Week</th>
                  <th className="px-3 py-3 font-semibold">Structure</th>
                  <th className="px-3 py-3 font-semibold">Study date</th>
                  <th className="px-3 py-3 font-semibold">Status</th>
                  <th className="px-4 py-3 text-right font-semibold">Edit</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.05]">
                {items.map((lesson) => {
                  const healthy = lesson.section_count >= 9 && lesson.question_count === 5;
                  return (
                    <tr key={lesson.day} className="transition hover:bg-white/[0.02]">
                      <td className="px-4 py-3">
                        <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] font-mono text-[10px] font-semibold text-slate-300">
                          {String(lesson.day).padStart(2, "0")}
                        </span>
                      </td>
                      <td className="px-3 py-3">
                        <p className="max-w-[360px] truncate text-[11.5px] font-medium text-slate-100">{lesson.title}</p>
                        <p className="max-w-[360px] truncate text-[9px] text-slate-500">{lesson.goal}</p>
                      </td>
                      <td className="px-3 py-3 text-[10px] text-slate-400">Week {lesson.week}</td>
                      <td className="px-3 py-3">
                        <p className={cx("text-[10px]", healthy ? "text-slate-300" : "text-amber-200")}>
                          {lesson.section_count} sections · {lesson.question_count} checks
                        </p>
                        <div className="mt-1 flex gap-1">
                          <span className={cx("h-1 w-8 rounded-full", lesson.section_count >= 9 ? "bg-emerald-400/70" : "bg-amber-400/70")} />
                          <span className={cx("h-1 w-8 rounded-full", lesson.question_count === 5 ? "bg-emerald-400/70" : "bg-amber-400/70")} />
                        </div>
                      </td>
                      <td className="px-3 py-3 text-[10px] text-slate-400">{formatDate(lesson.study_date)}</td>
                      <td className="px-3 py-3">
                        {lesson.is_published ? <Badge tone="success">Published</Badge> : <Badge tone="warn">Draft</Badge>}
                      </td>
                      <td className="px-4 py-3 text-right">
                        <Button
                          variant="ghost"
                          size="sm"
                          loading={opening === lesson.day}
                          onClick={() => void openEditor(lesson)}
                          icon={<Pencil className="h-3 w-3" />}
                        >
                          Edit
                        </Button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      <Modal
        open={Boolean(editor)}
        onClose={() => setEditor(null)}
        title={editor ? `Edit day ${editor.day}` : "Edit lesson"}
        description="Lesson metadata and all teaching sections. Saving a section bumps the content version."
        size="xl"
        footer={
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="text-[10px] text-slate-500">{editor ? `${editor.sections.length} sections loaded` : ""}</p>
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" onClick={() => setEditor(null)}>Cancel</Button>
              <Button variant="primary" size="sm" loading={saving} onClick={() => void saveLesson()} icon={<Save className="h-3.5 w-3.5" />}>
                Save lesson details
              </Button>
            </div>
          </div>
        }
      >
        {editor ? (
          <div className="space-y-5">
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Title" className="sm:col-span-2">
                <input value={editor.title} onChange={(event) => setEditor({ ...editor, title: event.target.value })} className="input" />
              </Field>
              <Field label="Summary" className="sm:col-span-2">
                <textarea value={editor.summary} onChange={(event) => setEditor({ ...editor, summary: event.target.value })} rows={2} className="input" />
              </Field>
              <Field label="Goal" className="sm:col-span-2">
                <textarea value={editor.goal} onChange={(event) => setEditor({ ...editor, goal: event.target.value })} rows={2} className="input" />
              </Field>
              <Field label="Objectives" hint="One per line.">
                <textarea value={editor.objectives} onChange={(event) => setEditor({ ...editor, objectives: event.target.value })} rows={4} className="input" />
              </Field>
              <Field label="Skills" hint="Comma or newline separated. Mapped to canonical dashboard skills.">
                <textarea value={editor.skills} onChange={(event) => setEditor({ ...editor, skills: event.target.value })} rows={4} className="input" />
              </Field>
              <div className="flex items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.025] px-4 py-3 sm:col-span-2">
                <div>
                  <p className="text-[11.5px] font-semibold text-white">Published</p>
                  <p className="text-[9.5px] text-slate-500">Draft lessons stay hidden from students but remain editable here.</p>
                </div>
                <Switch checked={editor.is_published} onChange={(checked) => setEditor({ ...editor, is_published: checked })} label="Lesson published" />
              </div>
            </div>

            <div className="divider" />

            <div className="space-y-2.5">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-[12px] font-semibold uppercase tracking-[0.14em] text-slate-400">Teaching sections</h3>
                <Badge tone="neutral">{editor.sections.length} sections</Badge>
              </div>
              {editor.sections.map((section) => {
                const draft = drafts[section.id];
                if (!draft) return null;
                const open = openSection === section.id;
                return (
                  <div key={section.id} className="overflow-hidden rounded-2xl border border-white/[0.07] bg-white/[0.02]">
                    <button
                      onClick={() => setOpenSection(open ? null : section.id)}
                      className="flex w-full items-center justify-between gap-3 px-3.5 py-2.5 text-left"
                    >
                      <span className="flex min-w-0 items-center gap-2">
                        <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-white/10 bg-white/[0.04] font-mono text-[9px] text-slate-400">
                          {section.order_index + 1}
                        </span>
                        <span className="min-w-0">
                          <span className="block truncate text-[11px] font-medium text-slate-200">{draft.title || section.kind}</span>
                          <span className="block text-[8.5px] uppercase tracking-[0.1em] text-slate-600">{section.kind}</span>
                        </span>
                      </span>
                      <span className="shrink-0 text-[9px] text-slate-500">{open ? "Close" : "Edit"}</span>
                    </button>
                    {open ? (
                      <div className="space-y-3 border-t border-white/[0.06] p-3.5">
                        <Field label="Section title">
                          <input
                            value={draft.title}
                            onChange={(event) => setDrafts({ ...drafts, [section.id]: { ...draft, title: event.target.value } })}
                            className="input"
                          />
                        </Field>
                        <Field label="Body" hint="Markdown supported, including fenced code blocks.">
                          <textarea
                            value={draft.body}
                            onChange={(event) => setDrafts({ ...drafts, [section.id]: { ...draft, body: event.target.value } })}
                            rows={7}
                            className="input font-mono text-[12px]"
                          />
                        </Field>
                        <div className="grid gap-3 sm:grid-cols-2">
                          <Field label="Code example">
                            <textarea
                              value={draft.code}
                              onChange={(event) => setDrafts({ ...drafts, [section.id]: { ...draft, code: event.target.value } })}
                              rows={5}
                              className="input font-mono text-[12px]"
                            />
                          </Field>
                          <Field label="Expected output">
                            <textarea
                              value={draft.output}
                              onChange={(event) => setDrafts({ ...drafts, [section.id]: { ...draft, output: event.target.value } })}
                              rows={5}
                              className="input font-mono text-[12px]"
                            />
                          </Field>
                        </div>
                        <div className="flex justify-end">
                          <Button
                            variant="secondary"
                            size="sm"
                            loading={savingSection === section.id}
                            onClick={() => void saveSection(section)}
                            icon={<Save className="h-3 w-3" />}
                          >
                            Save section
                          </Button>
                        </div>
                      </div>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </div>
        ) : null}
      </Modal>
    </div>
  );
}

/* ------------------------------------------------------------- Questions */

interface QuestionDraft {
  id?: number;
  kind: string;
  prompt: string;
  options: string;
  answer: string;
  explanation: string;
  misconception: string;
  concept: string;
  skill: string;
  difficulty: string;
  anchor_order: string;
}

function emptyQuestionDraft(anchor = 1): QuestionDraft {
  return {
    kind: "mcq",
    prompt: "",
    options: "",
    answer: '{\n  "index": 0\n}',
    explanation: "",
    misconception: "",
    concept: "",
    skill: "Python",
    difficulty: "easy",
    anchor_order: String(anchor),
  };
}

function QuestionsPanel() {
  const toast = useToast();
  const [lessons, setLessons] = useState<AdminLesson[]>([]);
  const [day, setDay] = useState(1);
  const [questions, setQuestions] = useState<AdminQuestion[]>([]);
  const [loading, setLoading] = useState(true);
  const [draft, setDraft] = useState<QuestionDraft | null>(null);
  const [creating, setCreating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [confirm, setConfirm] = useState<ConfirmState | null>(null);

  useEffect(() => {
    const loadLessons = async () => {
      try {
        const payload = await api.get<{ items: AdminLesson[] }>("/admin/lessons");
        setLessons(payload.items);
      } catch (err) {
        toast.error("Lesson list could not load", errorMessage(err));
      }
    };
    void loadLessons();
  }, [toast]);

  const loadQuestions = useCallback(
    async (targetDay: number) => {
      setLoading(true);
      try {
        const payload = await api.get<{ items: AdminQuestion[] }>(`/admin/lessons/${targetDay}/questions`);
        setQuestions(payload.items);
      } catch (err) {
        toast.error(`Questions for day ${targetDay} could not load`, errorMessage(err));
      } finally {
        setLoading(false);
      }
    },
    [toast],
  );

  useEffect(() => {
    void loadQuestions(day);
  }, [day, loadQuestions]);

  const openEdit = (question: AdminQuestion) => {
    setCreating(false);
    setDraft({
      id: question.id,
      kind: question.kind,
      prompt: question.prompt,
      options: (question.options ?? []).join("\n"),
      answer: JSON.stringify(question.answer ?? {}, null, 2),
      explanation: question.explanation ?? "",
      misconception: question.misconception ?? "",
      concept: question.concept ?? "",
      skill: question.skill ?? "",
      difficulty: question.difficulty ?? "easy",
      anchor_order: String(question.anchor_order ?? 1),
    });
  };

  const openCreate = () => {
    setCreating(true);
    setDraft(emptyQuestionDraft(Math.min(8, questions.length + 1)));
  };

  const saveQuestion = async () => {
    if (!draft) return;
    if (!draft.prompt.trim()) {
      toast.error("A question prompt is required");
      return;
    }
    let answer: any;
    try {
      answer = parseJsonField(draft.answer, "Answer");
      if (!answer || typeof answer !== "object" || Array.isArray(answer)) throw new Error("Answer must be a JSON object.");
    } catch (err) {
      toast.error("Answer JSON is invalid", errorMessage(err));
      return;
    }
    setSaving(true);
    try {
      const options = splitLines(draft.options);
      if (creating) {
        await api.post(`/admin/lessons/${day}/questions`, {
          lesson_day: day,
          kind: draft.kind,
          prompt: draft.prompt.trim(),
          options,
          answer,
          explanation: draft.explanation,
          misconception: draft.misconception,
          concept: draft.concept || "General",
          skill: draft.skill || "Python",
          difficulty: draft.difficulty,
          anchor_order: Number(draft.anchor_order) || 0,
        });
        toast.success("Question created", `Day ${day} now has ${questions.length + 1} checks.`);
      } else {
        await api.patch(`/admin/questions/${draft.id}`, {
          prompt: draft.prompt.trim(),
          options,
          answer,
          explanation: draft.explanation,
          misconception: draft.misconception,
          concept: draft.concept,
          skill: draft.skill,
          difficulty: draft.difficulty,
        });
        toast.success("Question updated", "Students will see the new version.");
      }
      setDraft(null);
      await loadQuestions(day);
    } catch (err) {
      toast.error(creating ? "Question could not be created" : "Question could not be saved", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const removeQuestion = async (question: AdminQuestion) => {
    await api.del(`/admin/questions/${question.id}`);
    setQuestions((current) => current.filter((item) => item.id !== question.id));
    toast.success("Question deleted", `Day ${day} still keeps its remaining checks.`);
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-end">
            <Field label="Lesson day" className="sm:w-64">
              <select value={day} onChange={(event) => setDay(Number(event.target.value))} className="input">
                {(lessons.length ? lessons : [{ day, title: `Day ${day}` }]).map((lesson: any) => (
                  <option key={lesson.day} value={lesson.day}>
                    Day {lesson.day} — {lesson.title}
                  </option>
                ))}
              </select>
            </Field>
            <Badge tone={questions.length === 5 ? "success" : "warn"} dot className="mb-2">
              {questions.length}/5 checks
            </Badge>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" onClick={() => void loadQuestions(day)} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>
              Refresh
            </Button>
            <Button variant="primary" size="sm" onClick={openCreate} icon={<Plus className="h-3.5 w-3.5" />}>
              Add question
            </Button>
          </div>
        </div>
      </Card>

      {loading && !questions.length ? (
        <div className="space-y-2">
          {Array.from({ length: 5 }).map((_, index) => <Skeleton key={index} className="h-20" />)}
        </div>
      ) : (
        <div className="space-y-2.5">
          {questions.map((question, index) => (
            <Card key={question.id} className="p-4">
              <div className="flex items-start justify-between gap-3">
                <div className="flex min-w-0 items-start gap-3">
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] font-mono text-[10px] text-slate-400">
                    {index + 1}
                  </span>
                  <div className="min-w-0">
                    <p className="text-[12px] font-medium leading-5 text-slate-100">{question.prompt}</p>
                    <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                      <Badge tone="neutral">{question.kind.replace(/_/g, " ")}</Badge>
                      <Badge tone="accent">{question.concept || "General"}</Badge>
                      <Badge tone="neutral">{question.skill || "Python"}</Badge>
                      <Badge tone={question.difficulty === "hard" ? "danger" : question.difficulty === "medium" ? "warn" : "success"}>
                        {question.difficulty}
                      </Badge>
                      <span className="text-[9px] text-slate-600">anchor {question.anchor_order} · {question.points} pts</span>
                    </div>
                    {question.options?.length ? (
                      <p className="mt-1.5 line-clamp-1 text-[9.5px] text-slate-500">{question.options.join(" · ")}</p>
                    ) : null}
                  </div>
                </div>
                <div className="flex shrink-0 gap-1">
                  <Button variant="ghost" size="sm" onClick={() => openEdit(question)} icon={<Pencil className="h-3 w-3" />}>
                    Edit
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-rose-300 hover:bg-rose-500/10"
                    onClick={() =>
                      setConfirm({
                        title: "Delete this question?",
                        description: "Attempts already recorded stay in analytics, but the question disappears from the lesson.",
                        label: "Delete question",
                        run: () => removeQuestion(question),
                      })
                    }
                    icon={<Trash2 className="h-3 w-3" />}
                  >
                    Delete
                  </Button>
                </div>
              </div>
            </Card>
          ))}
          {!questions.length ? (
            <Card>
              <EmptyState
                icon={<ListChecks className="h-6 w-6" />}
                title="No checks for this day"
                description="Every lesson should carry five checks to gate completion and feed remediation."
                action={<Button variant="primary" size="sm" onClick={openCreate} icon={<Plus className="h-3.5 w-3.5" />}>Add the first question</Button>}
              />
            </Card>
          ) : null}
        </div>
      )}

      <Modal
        open={Boolean(draft)}
        onClose={() => setDraft(null)}
        title={creating ? `New check for day ${day}` : "Edit understanding check"}
        description="Options are one per line. Answer is stored as JSON so any question kind stays supported."
        size="lg"
        footer={
          <div className="flex items-center justify-between gap-2">
            <p className="text-[10px] text-slate-500">Anchor order decides where the check appears inline.</p>
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" onClick={() => setDraft(null)}>Cancel</Button>
              <Button variant="primary" size="sm" loading={saving} onClick={() => void saveQuestion()} icon={<Save className="h-3.5 w-3.5" />}>
                {creating ? "Create question" : "Save question"}
              </Button>
            </div>
          </div>
        }
      >
        {draft ? (
          <div className="space-y-3">
            <div className="grid gap-3 sm:grid-cols-3">
              <Field label="Kind">
                <select value={draft.kind} onChange={(event) => setDraft({ ...draft, kind: event.target.value })} className="input">
                  {["mcq", "predict_output", "find_error", "short_answer", "true_false"].map((kind) => (
                    <option key={kind} value={kind}>{kind.replace(/_/g, " ")}</option>
                  ))}
                </select>
              </Field>
              <Field label="Difficulty">
                <select value={draft.difficulty} onChange={(event) => setDraft({ ...draft, difficulty: event.target.value })} className="input">
                  <option value="easy">Easy</option>
                  <option value="medium">Medium</option>
                  <option value="hard">Hard</option>
                </select>
              </Field>
              <Field label="Anchor order" hint="1, 2, 4, 5 or 8 typically.">
                <input
                  type="number"
                  min={0}
                  max={9}
                  value={draft.anchor_order}
                  onChange={(event) => setDraft({ ...draft, anchor_order: event.target.value })}
                  className="input"
                  disabled={!creating}
                />
              </Field>
            </div>
            <Field label="Prompt">
              <textarea value={draft.prompt} onChange={(event) => setDraft({ ...draft, prompt: event.target.value })} rows={3} className="input" />
            </Field>
            <Field label="Options" hint="One option per line. Leave empty for short answer.">
              <textarea value={draft.options} onChange={(event) => setDraft({ ...draft, options: event.target.value })} rows={4} className="input font-mono text-[12px]" />
            </Field>
            <Field label="Answer JSON" hint='Multiple choice: {"index": 0}. Short answer: {"accept":[...],"keywords":[...]}.'>
              <textarea value={draft.answer} onChange={(event) => setDraft({ ...draft, answer: event.target.value })} rows={5} className="input font-mono text-[12px]" />
            </Field>
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Concept">
                <input value={draft.concept} onChange={(event) => setDraft({ ...draft, concept: event.target.value })} className="input" />
              </Field>
              <Field label="Skill">
                <input value={draft.skill} onChange={(event) => setDraft({ ...draft, skill: event.target.value })} className="input" />
              </Field>
            </div>
            <Field label="Explanation" hint="Shown after submission to teach the reasoning.">
              <textarea value={draft.explanation} onChange={(event) => setDraft({ ...draft, explanation: event.target.value })} rows={3} className="input" />
            </Field>
            <Field label="Misconception">
              <textarea value={draft.misconception} onChange={(event) => setDraft({ ...draft, misconception: event.target.value })} rows={2} className="input" />
            </Field>
          </div>
        ) : null}
      </Modal>

      <Modal
        open={Boolean(confirm)}
        onClose={() => setConfirm(null)}
        title={confirm?.title ?? ""}
        description={confirm?.description}
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="secondary" size="sm" onClick={() => setConfirm(null)}>Cancel</Button>
            <Button
              variant="danger"
              size="sm"
              onClick={async () => {
                if (!confirm) return;
                const action = confirm;
                setConfirm(null);
                try {
                  await action.run();
                } catch (err) {
                  toast.error("Action failed", errorMessage(err));
                }
              }}
              icon={<Trash2 className="h-3.5 w-3.5" />}
            >
              {confirm?.label ?? "Delete"}
            </Button>
          </div>
        }
      >
        <p className="text-[11px] leading-5 text-slate-400">This change is permanent. Consider exporting content before destructive edits.</p>
      </Modal>
    </div>
  );
}

/* -------------------------------------------------------------- Problems */

interface ProblemDraft {
  id?: number;
  slug: string;
  title: string;
  category: string;
  difficulty: string;
  statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  examples: string;
  starter_code: string;
  solution_code: string;
  solution_explanation: string;
  hints: string;
  test_cases: string;
  mode: string;
  function_name: string;
  skill: string;
  week_number: string;
  xp_reward: string;
  is_practice: boolean;
  is_daily: boolean;
  is_published: boolean;
}

function emptyProblemDraft(): ProblemDraft {
  return {
    slug: "",
    title: "",
    category: "Python fundamentals",
    difficulty: "beginner",
    statement: "",
    input_format: "",
    output_format: "",
    constraints: "",
    examples: "[]",
    starter_code: "",
    solution_code: "",
    solution_explanation: "",
    hints: "",
    test_cases: "[]",
    mode: "function",
    function_name: "solve",
    skill: "Python",
    week_number: "",
    xp_reward: "15",
    is_practice: false,
    is_daily: false,
    is_published: true,
  };
}

function ProblemsPanel() {
  const toast = useToast();
  const [items, setItems] = useState<AdminProblem[]>([]);
  const [loading, setLoading] = useState(true);
  const [draft, setDraft] = useState<ProblemDraft | null>(null);
  const [creating, setCreating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [confirm, setConfirm] = useState<ConfirmState | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const payload = await api.get<{ items: AdminProblem[] }>("/admin/problems");
      setItems(payload.items);
    } catch (err) {
      toast.error("Problems could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  const openEdit = (problem: AdminProblem) => {
    setCreating(false);
    setDraft({
      id: problem.id,
      slug: problem.slug,
      title: problem.title,
      category: problem.category,
      difficulty: problem.difficulty,
      statement: problem.statement,
      input_format: problem.input_format,
      output_format: problem.output_format,
      constraints: problem.constraints,
      examples: JSON.stringify(problem.examples ?? [], null, 2),
      starter_code: problem.starter_code ?? "",
      solution_code: problem.solution_code ?? "",
      solution_explanation: problem.solution_explanation ?? "",
      hints: (problem.hints ?? []).join("\n"),
      test_cases: JSON.stringify(problem.test_cases ?? [], null, 2),
      mode: problem.mode,
      function_name: problem.function_name,
      skill: problem.skill,
      week_number: problem.week_number ? String(problem.week_number) : "",
      xp_reward: String(problem.xp_reward),
      is_practice: problem.is_practice,
      is_daily: problem.is_daily,
      is_published: problem.is_published,
    });
  };

  const saveProblem = async () => {
    if (!draft) return;
    if (!draft.title.trim()) {
      toast.error("A problem title is required");
      return;
    }
    if (creating && !/^[a-z0-9-]+$/.test(draft.slug)) {
      toast.error("Slug must be lowercase letters, numbers and hyphens");
      return;
    }
    let examples: any;
    let testCases: any;
    try {
      examples = parseJsonField(draft.examples, "Examples") ?? [];
      testCases = parseJsonField(draft.test_cases, "Test cases") ?? [];
    } catch (err) {
      toast.error("JSON field is invalid", errorMessage(err));
      return;
    }
    const payload = {
      title: draft.title.trim(),
      category: draft.category,
      difficulty: draft.difficulty,
      statement: draft.statement,
      input_format: draft.input_format,
      output_format: draft.output_format,
      constraints: draft.constraints,
      examples,
      starter_code: draft.starter_code,
      solution_code: draft.solution_code,
      solution_explanation: draft.solution_explanation,
      hints: splitLines(draft.hints),
      test_cases: testCases,
      mode: draft.mode,
      function_name: draft.function_name,
      skill: draft.skill,
      week_number: draft.week_number ? Number(draft.week_number) : null,
      xp_reward: Number(draft.xp_reward) || 0,
      is_practice: draft.is_practice,
      is_daily: draft.is_daily,
      is_published: draft.is_published,
    };
    setSaving(true);
    try {
      if (creating) {
        await api.post("/admin/problems", { ...payload, slug: draft.slug });
        toast.success("Problem created", "It is now available in the coding arena.");
      } else {
        await api.patch(`/admin/problems/${draft.id}`, payload);
        toast.success("Problem saved", "The arena picks up the new version immediately.");
      }
      setDraft(null);
      await load();
    } catch (err) {
      toast.error(creating ? "Problem could not be created" : "Problem could not be saved", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const deleteProblem = async (problem: AdminProblem) => {
    await api.del(`/admin/problems/${problem.id}`);
    setItems((current) => current.filter((item) => item.id !== problem.id));
    toast.success("Problem deleted", "Related submissions are removed by the API.");
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[14px] font-semibold text-white">Coding arena library</h2>
            <p className="text-[10px] text-slate-500">Judged problems with hidden tests. Solutions stay server-side until a problem is accepted.</p>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>
              Refresh
            </Button>
            <Button
              variant="primary"
              size="sm"
              onClick={() => {
                setCreating(true);
                setDraft(emptyProblemDraft());
              }}
              icon={<Plus className="h-3.5 w-3.5" />}
            >
              New problem
            </Button>
          </div>
        </div>
      </Card>

      {loading && !items.length ? (
        <div className="space-y-2">
          {Array.from({ length: 6 }).map((_, index) => <Skeleton key={index} className="h-24" />)}
        </div>
      ) : (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {items.map((problem) => (
            <Card key={problem.id} className="flex flex-col p-4" hover>
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="truncate text-[12.5px] font-semibold text-white">{problem.title}</p>
                  <p className="mt-0.5 font-mono text-[9px] text-slate-600">{problem.slug}</p>
                </div>
                {problem.is_published ? <Badge tone="success">Live</Badge> : <Badge tone="warn">Draft</Badge>}
              </div>
              <p className="mt-2 line-clamp-2 text-[10px] leading-5 text-slate-400">{problem.statement}</p>
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <Badge tone="neutral">{problem.category}</Badge>
                <Badge tone={problem.difficulty === "hard" ? "danger" : problem.difficulty === "medium" ? "warn" : "success"}>
                  {problem.difficulty}
                </Badge>
                <Badge tone="accent">{problem.test_count} tests</Badge>
                {problem.is_daily ? <Badge tone="mint">Daily</Badge> : null}
                {problem.is_practice ? <Badge tone="neutral">Practice</Badge> : null}
              </div>
              <div className="mt-auto flex items-center justify-between gap-2 pt-3">
                <span className="text-[9.5px] text-slate-500">{problem.xp_reward} XP · week {problem.week_number ?? "—"}</span>
                <div className="flex gap-1">
                  <Button variant="ghost" size="sm" onClick={() => openEdit(problem)} icon={<Pencil className="h-3 w-3" />}>Edit</Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="text-rose-300 hover:bg-rose-500/10"
                    onClick={() =>
                      setConfirm({
                        title: "Delete this problem?",
                        description: "Submissions and assessment links referencing this problem are removed.",
                        label: "Delete problem",
                        run: () => deleteProblem(problem),
                      })
                    }
                    icon={<Trash2 className="h-3 w-3" />}
                  >
                    Delete
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={Boolean(draft)}
        onClose={() => setDraft(null)}
        title={creating ? "Create coding problem" : "Edit coding problem"}
        description="Test cases and examples are JSON. Keep hidden test inputs out of the statement."
        size="xl"
        footer={
          <div className="flex items-center justify-between gap-2">
            <p className="text-[10px] text-slate-500">{creating ? "Slug must be unique." : "Slug is immutable after creation."}</p>
            <div className="flex gap-2">
              <Button variant="secondary" size="sm" onClick={() => setDraft(null)}>Cancel</Button>
              <Button variant="primary" size="sm" loading={saving} onClick={() => void saveProblem()} icon={<Save className="h-3.5 w-3.5" />}>
                {creating ? "Create problem" : "Save problem"}
              </Button>
            </div>
          </div>
        }
      >
        {draft ? (
          <div className="space-y-3">
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Title">
                <input value={draft.title} onChange={(event) => setDraft({ ...draft, title: event.target.value })} className="input" />
              </Field>
              <Field label="Slug" hint="Lowercase letters, numbers and hyphens.">
                <input
                  value={draft.slug}
                  onChange={(event) => setDraft({ ...draft, slug: event.target.value.toLowerCase() })}
                  className="input font-mono text-[12px]"
                  disabled={!creating}
                />
              </Field>
              <Field label="Category">
                <input value={draft.category} onChange={(event) => setDraft({ ...draft, category: event.target.value })} className="input" />
              </Field>
              <Field label="Difficulty">
                <select value={draft.difficulty} onChange={(event) => setDraft({ ...draft, difficulty: event.target.value })} className="input">
                  <option value="beginner">Beginner</option>
                  <option value="easy">Easy</option>
                  <option value="medium">Medium</option>
                  <option value="hard">Hard</option>
                </select>
              </Field>
            </div>
            <Field label="Statement">
              <textarea value={draft.statement} onChange={(event) => setDraft({ ...draft, statement: event.target.value })} rows={4} className="input" />
            </Field>
            <div className="grid gap-3 sm:grid-cols-3">
              <Field label="Input format">
                <textarea value={draft.input_format} onChange={(event) => setDraft({ ...draft, input_format: event.target.value })} rows={2} className="input" />
              </Field>
              <Field label="Output format">
                <textarea value={draft.output_format} onChange={(event) => setDraft({ ...draft, output_format: event.target.value })} rows={2} className="input" />
              </Field>
              <Field label="Constraints">
                <textarea value={draft.constraints} onChange={(event) => setDraft({ ...draft, constraints: event.target.value })} rows={2} className="input" />
              </Field>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Examples JSON">
                <textarea value={draft.examples} onChange={(event) => setDraft({ ...draft, examples: event.target.value })} rows={6} className="input font-mono text-[12px]" />
              </Field>
              <Field label="Test cases JSON" hint="Each case needs input, expected output and hidden flag.">
                <textarea value={draft.test_cases} onChange={(event) => setDraft({ ...draft, test_cases: event.target.value })} rows={6} className="input font-mono text-[12px]" />
              </Field>
            </div>
            <Field label="Hints" hint="One per line.">
              <textarea value={draft.hints} onChange={(event) => setDraft({ ...draft, hints: event.target.value })} rows={3} className="input" />
            </Field>
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Starter code">
                <textarea value={draft.starter_code} onChange={(event) => setDraft({ ...draft, starter_code: event.target.value })} rows={5} className="input font-mono text-[12px]" />
              </Field>
              <Field label="Solution code" hint="Never sent to students before acceptance.">
                <textarea value={draft.solution_code} onChange={(event) => setDraft({ ...draft, solution_code: event.target.value })} rows={5} className="input font-mono text-[12px]" />
              </Field>
            </div>
            <Field label="Solution explanation">
              <textarea value={draft.solution_explanation} onChange={(event) => setDraft({ ...draft, solution_explanation: event.target.value })} rows={3} className="input" />
            </Field>
            <div className="grid gap-3 sm:grid-cols-4">
              <Field label="Mode">
                <select value={draft.mode} onChange={(event) => setDraft({ ...draft, mode: event.target.value })} className="input">
                  <option value="function">Function</option>
                  <option value="stdin">Stdin</option>
                </select>
              </Field>
              <Field label="Function name">
                <input value={draft.function_name} onChange={(event) => setDraft({ ...draft, function_name: event.target.value })} className="input font-mono text-[12px]" />
              </Field>
              <Field label="Skill">
                <input value={draft.skill} onChange={(event) => setDraft({ ...draft, skill: event.target.value })} className="input" />
              </Field>
              <Field label="Week">
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={draft.week_number}
                  onChange={(event) => setDraft({ ...draft, week_number: event.target.value })}
                  className="input"
                />
              </Field>
              <Field label="XP reward">
                <input
                  type="number"
                  min={0}
                  max={500}
                  value={draft.xp_reward}
                  onChange={(event) => setDraft({ ...draft, xp_reward: event.target.value })}
                  className="input"
                />
              </Field>
            </div>
            <div className="grid gap-2 sm:grid-cols-3">
              {[
                { key: "is_published" as const, label: "Published" },
                { key: "is_daily" as const, label: "Daily problem" },
                { key: "is_practice" as const, label: "Practice set" },
              ].map((toggle) => (
                <div key={toggle.key} className="flex items-center justify-between gap-3 rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2.5">
                  <span className="text-[10.5px] font-medium text-slate-300">{toggle.label}</span>
                  <Switch checked={draft[toggle.key]} onChange={(checked) => setDraft({ ...draft, [toggle.key]: checked })} label={toggle.label} />
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </Modal>

      <Modal
        open={Boolean(confirm)}
        onClose={() => setConfirm(null)}
        title={confirm?.title ?? ""}
        description={confirm?.description}
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="secondary" size="sm" onClick={() => setConfirm(null)}>Cancel</Button>
            <Button
              variant="danger"
              size="sm"
              onClick={async () => {
                if (!confirm) return;
                const action = confirm;
                setConfirm(null);
                try {
                  await action.run();
                } catch (err) {
                  toast.error("Action failed", errorMessage(err));
                }
              }}
              icon={<Trash2 className="h-3.5 w-3.5" />}
            >
              {confirm?.label ?? "Delete"}
            </Button>
          </div>
        }
      >
        <p className="text-[11px] leading-5 text-slate-400">This change is permanent. Consider exporting content before destructive edits.</p>
      </Modal>
    </div>
  );
}

/* ----------------------------------------------------------- Assessments */

function AssessmentsPanel() {
  const toast = useToast();
  const [items, setItems] = useState<AdminAssessment[]>([]);
  const [loading, setLoading] = useState(true);
  const [draft, setDraft] = useState<AdminAssessment | null>(null);
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const payload = await api.get<{ items: AdminAssessment[] }>("/admin/assessments");
      setItems(payload.items);
    } catch (err) {
      toast.error("Assessments could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  const save = async () => {
    if (!draft) return;
    setSaving(true);
    try {
      await api.patch(`/admin/assessments/${draft.id}`, {
        title: draft.title,
        description: draft.description,
        duration_minutes: draft.duration_minutes,
        pass_threshold: draft.pass_threshold,
        is_published: draft.is_published,
      });
      setItems((current) => current.map((item) => (item.id === draft.id ? draft : item)));
      toast.success("Assessment saved", `Week ${draft.week_number} gate updated.`);
      setDraft(null);
    } catch (err) {
      toast.error("Assessment could not be saved", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[14px] font-semibold text-white">Weekly gates</h2>
            <p className="text-[10px] text-slate-500">Each week ends with a timed assessment. The linked coding challenge must be accepted.</p>
          </div>
          <Button variant="secondary" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        </div>
      </Card>

      {loading && !items.length ? (
        <div className="space-y-2">
          {Array.from({ length: 6 }).map((_, index) => <Skeleton key={index} className="h-20" />)}
        </div>
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {items.map((assessment) => (
            <Card key={assessment.id} className="p-4" hover>
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="text-[9px] uppercase tracking-[0.14em] text-slate-500">Week {assessment.week_number}</p>
                  <p className="mt-0.5 truncate text-[13px] font-semibold text-white">{assessment.title}</p>
                </div>
                {assessment.is_published ? <Badge tone="success">Live</Badge> : <Badge tone="warn">Draft</Badge>}
              </div>
              <p className="mt-1.5 line-clamp-2 text-[10px] leading-5 text-slate-400">{assessment.description}</p>
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <Badge tone="neutral">{assessment.question_count} questions</Badge>
                <Badge tone="accent">{assessment.duration_minutes} min</Badge>
                <Badge tone="mint">{Math.round(assessment.pass_threshold * 100)}% to pass</Badge>
              </div>
              <div className="mt-3 flex items-center justify-between gap-2">
                <span className="truncate text-[9px] text-slate-500">{assessment.coding_problem || "No coding challenge linked"}</span>
                <Button variant="ghost" size="sm" onClick={() => setDraft({ ...assessment })} icon={<Pencil className="h-3 w-3" />}>
                  Edit
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={Boolean(draft)}
        onClose={() => setDraft(null)}
        title={draft ? `Edit week ${draft.week_number} assessment` : "Edit assessment"}
        description="Threshold is stored between 0.1 and 1.0. Mastery defaults to 75%."
        size="md"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="secondary" size="sm" onClick={() => setDraft(null)}>Cancel</Button>
            <Button variant="primary" size="sm" loading={saving} onClick={() => void save()} icon={<Save className="h-3.5 w-3.5" />}>
              Save assessment
            </Button>
          </div>
        }
      >
        {draft ? (
          <div className="space-y-3">
            <Field label="Title">
              <input value={draft.title} onChange={(event) => setDraft({ ...draft, title: event.target.value })} className="input" />
            </Field>
            <Field label="Description">
              <textarea value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} rows={3} className="input" />
            </Field>
            <div className="grid gap-3 sm:grid-cols-2">
              <Field label="Duration (minutes)">
                <input
                  type="number"
                  min={5}
                  max={180}
                  value={draft.duration_minutes}
                  onChange={(event) => setDraft({ ...draft, duration_minutes: Number(event.target.value) })}
                  className="input"
                />
              </Field>
              <Field label="Pass threshold" hint="0.75 means 75% mastery.">
                <input
                  type="number"
                  min={0.1}
                  max={1}
                  step={0.05}
                  value={draft.pass_threshold}
                  onChange={(event) => setDraft({ ...draft, pass_threshold: Number(event.target.value) })}
                  className="input"
                />
              </Field>
            </div>
            <div className="flex items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.025] px-4 py-3">
              <div>
                <p className="text-[11.5px] font-semibold text-white">Published</p>
                <p className="text-[9.5px] text-slate-500">Draft gates are hidden from students.</p>
              </div>
              <Switch checked={draft.is_published} onChange={(checked) => setDraft({ ...draft, is_published: checked })} label="Assessment published" />
            </div>
          </div>
        ) : null}
      </Modal>
    </div>
  );
}

/* -------------------------------------------------------------- Projects */

function ProjectsPanel() {
  const toast = useToast();
  const [items, setItems] = useState<AdminProject[]>([]);
  const [loading, setLoading] = useState(true);
  const [draft, setDraft] = useState<{ id: number; title: string; subtitle: string; description: string; xp_reward: number; requirements: string } | null>(null);
  const [saving, setSaving] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const payload = await api.get<{ items: AdminProject[] }>("/admin/projects");
      setItems(payload.items);
    } catch (err) {
      toast.error("Projects could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  const openEdit = async (project: AdminProject) => {
    try {
      const payload = await api.get<any>(`/projects/${project.slug}`);
      setDraft({
        id: project.id,
        title: payload.title ?? project.title,
        subtitle: payload.subtitle ?? project.subtitle,
        description: payload.description ?? "",
        xp_reward: payload.xp_reward ?? project.xp_reward,
        requirements: (payload.requirements ?? []).join("\n"),
      });
    } catch (err) {
      toast.error("Project detail could not load", errorMessage(err));
    }
  };

  const save = async () => {
    if (!draft) return;
    setSaving(true);
    try {
      await api.patch(`/admin/projects/${draft.id}`, {
        title: draft.title,
        subtitle: draft.subtitle,
        description: draft.description,
        xp_reward: draft.xp_reward,
        requirements: splitLines(draft.requirements),
      });
      setItems((current) =>
        current.map((item) =>
          item.id === draft.id
            ? { ...item, title: draft.title, subtitle: draft.subtitle, xp_reward: draft.xp_reward }
            : item,
        ),
      );
      toast.success("Project saved", "Students see the updated brief immediately.");
      setDraft(null);
    } catch (err) {
      toast.error("Project could not be saved", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card className="p-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[14px] font-semibold text-white">Portfolio projects</h2>
            <p className="text-[10px] text-slate-500">Six build briefs from week one to the capstone. Milestones gate completion.</p>
          </div>
          <Button variant="secondary" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        </div>
      </Card>

      {loading && !items.length ? (
        <div className="space-y-2">
          {Array.from({ length: 4 }).map((_, index) => <Skeleton key={index} className="h-24" />)}
        </div>
      ) : (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {items.map((project) => (
            <Card key={project.id} className="flex flex-col p-4" hover>
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <p className="flex items-center gap-1.5 text-[9px] uppercase tracking-[0.12em] text-slate-500">
                    Week {project.week_number}
                    {project.is_capstone ? <span className="rounded-full border border-accent/25 bg-accent/10 px-1.5 py-0.5 text-[8px] font-semibold text-accent">Capstone</span> : null}
                  </p>
                  <p className="mt-0.5 truncate text-[12.5px] font-semibold text-white">{project.title}</p>
                  <p className="truncate text-[9.5px] text-slate-500">{project.subtitle}</p>
                </div>
                <FolderKanban className="h-4 w-4 shrink-0 text-slate-500" />
              </div>
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                <Badge tone="neutral">{project.level}</Badge>
                <Badge tone="accent">{project.milestone_count} milestones</Badge>
                <Badge tone="mint">{project.xp_reward} XP</Badge>
              </div>
              <div className="mt-auto flex justify-end pt-3">
                <Button variant="ghost" size="sm" onClick={() => void openEdit(project)} icon={<Pencil className="h-3 w-3" />}>
                  Edit brief
                </Button>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal
        open={Boolean(draft)}
        onClose={() => setDraft(null)}
        title="Edit project brief"
        description="Requirements are one per line. Milestone structure is authored in seed content."
        size="lg"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="secondary" size="sm" onClick={() => setDraft(null)}>Cancel</Button>
            <Button variant="primary" size="sm" loading={saving} onClick={() => void save()} icon={<Save className="h-3.5 w-3.5" />}>
              Save project
            </Button>
          </div>
        }
      >
        {draft ? (
          <div className="space-y-3">
            <Field label="Title">
              <input value={draft.title} onChange={(event) => setDraft({ ...draft, title: event.target.value })} className="input" />
            </Field>
            <Field label="Subtitle">
              <input value={draft.subtitle} onChange={(event) => setDraft({ ...draft, subtitle: event.target.value })} className="input" />
            </Field>
            <Field label="Description">
              <textarea value={draft.description} onChange={(event) => setDraft({ ...draft, description: event.target.value })} rows={5} className="input" />
            </Field>
            <Field label="Requirements" hint="One per line.">
              <textarea value={draft.requirements} onChange={(event) => setDraft({ ...draft, requirements: event.target.value })} rows={6} className="input" />
            </Field>
            <Field label="XP reward">
              <input
                type="number"
                min={0}
                max={5000}
                value={draft.xp_reward}
                onChange={(event) => setDraft({ ...draft, xp_reward: Number(event.target.value) })}
                className="input"
              />
            </Field>
          </div>
        ) : null}
      </Modal>
    </div>
  );
}

/* ----------------------------------------------------------- Diagnostics */

function DiagnosticsPanel() {
  const [data, setData] = useState<Diagnostics | null>(null);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setData(await api.get<Diagnostics>("/admin/diagnostics"));
    } catch (err) {
      toast.error("Diagnostics could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
  }, [load]);

  if (loading && !data) return <PanelLoading rows={3} />;
  if (!data) {
    return (
      <Card>
        <EmptyState
          icon={<Wrench className="h-6 w-6" />}
          title="Diagnostics unavailable"
          description="The diagnostics endpoint did not respond."
          action={<Button variant="primary" size="sm" onClick={() => load()}>Retry</Button>}
        />
      </Card>
    );
  }

  const checks = [
    { label: "Course seeded", ok: data.course.seeded, detail: `${data.course.total_days} study days` },
    { label: "AI provider configured", ok: data.runtime.ai_configured, detail: data.runtime.ai_configured ? "Tutor enrichment enabled" : "Offline curriculum coach only" },
    { label: "Execution provider", ok: Boolean(data.runtime.execution_provider), detail: data.runtime.execution_provider },
    { label: "No orphan questions", ok: data.database.orphan_questions === 0, detail: `${data.database.orphan_questions} orphaned` },
  ];

  return (
    <div className="space-y-4">
      <Card className="p-5">
        <CardHeader
          title="Runtime diagnostics"
          subtitle={`Generated ${formatDateTime(data.runtime.generated_at)}`}
          icon={<Wrench className="h-4 w-4" />}
          action={<Button variant="secondary" size="sm" onClick={() => load()} loading={loading} icon={<RefreshCw className="h-3.5 w-3.5" />}>Run again</Button>}
        />
        <div className="mt-4 grid gap-2 sm:grid-cols-2">
          {checks.map((check) => (
            <div
              key={check.label}
              className={cx(
                "flex items-start justify-between gap-3 rounded-2xl border px-3.5 py-3",
                check.ok ? "border-emerald-400/20 bg-emerald-400/[0.05]" : "border-amber-400/20 bg-amber-400/[0.05]",
              )}
            >
              <div className="min-w-0">
                <p className="text-[11.5px] font-semibold text-white">{check.label}</p>
                <p className="mt-0.5 truncate text-[9.5px] text-slate-400">{check.detail}</p>
              </div>
              {check.ok ? <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-300" /> : <AlertTriangle className="h-4 w-4 shrink-0 text-amber-300" />}
            </div>
          ))}
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card className="p-5">
          <CardHeader title="Course window" subtitle="Configured schedule for the current cohort." icon={<BookOpen className="h-4 w-4" />} />
          <div className="mt-4 space-y-2 text-[10.5px]">
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Start</span>
              <span className="font-semibold text-slate-200">{formatDate(data.course.start, { year: "numeric" })}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">End</span>
              <span className="font-semibold text-slate-200">{formatDate(data.course.end, { year: "numeric" })}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Total study days</span>
              <span className="font-semibold text-slate-200">{data.course.total_days}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Seed status</span>
              <span className={cx("font-semibold", data.course.seeded ? "text-emerald-300" : "text-rose-300")}>{data.course.seeded ? "Seeded" : "Missing"}</span>
            </div>
          </div>
        </Card>

        <Card className="p-5">
          <CardHeader title="Database & runtime" subtitle="Read-only snapshot for operators." icon={<Database className="h-4 w-4" />} />
          <div className="mt-4 space-y-2 text-[10.5px]">
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Users</span>
              <span className="font-semibold text-slate-200">{data.database.users}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Orphan questions</span>
              <span className={cx("font-semibold", data.database.orphan_questions ? "text-rose-300" : "text-emerald-300")}>{data.database.orphan_questions}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Environment</span>
              <span className="font-semibold text-slate-200">{data.runtime.environment}</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Execution provider</span>
              <span className="font-semibold text-slate-200">{data.runtime.execution_provider}</span>
            </div>
          </div>
          <div className="mt-4 rounded-xl border border-accent/15 bg-accent/[0.05] px-3 py-2.5">
            <p className="flex items-start gap-2 text-[9.5px] leading-5 text-slate-300">
              <ShieldCheck className="mt-0.5 h-3.5 w-3.5 shrink-0 text-accent" />
              Student code never runs on the app server in production. Judge0 handles isolated execution with quotas.
            </p>
          </div>
        </Card>
      </div>

      <Card className="flex flex-col items-start justify-between gap-3 p-5 sm:flex-row sm:items-center">
        <p className="text-[11px] leading-5 text-slate-400">
          Content health is recalculated live from the database. Any lesson with fewer than nine sections or five checks appears on the overview tab.
        </p>
        <Button variant="secondary" size="sm" onClick={() => load()} icon={<RefreshCw className="h-3.5 w-3.5" />}>
          Reload diagnostics
        </Button>
      </Card>
    </div>
  );
}

/* ------------------------------------------------------------------ Admin */

export function Admin() {
  const [tab, setTab] = useState<Tab>("overview");

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Admin console"
        title={<>Operate <span className="gradient-text">AI Engineer 60</span></>}
        subtitle="Manage learners, author content, tune the arena and inspect runtime health. Every mutation validates on the server and preserves per-user isolation."
        actions={
          <>
            <Badge tone="accent" dot>Administrator</Badge>
            <Badge tone="neutral"><Sparkles className="h-3 w-3" /> 45 study days</Badge>
          </>
        }
      />

      <Tabs<Tab>
        value={tab}
        onChange={setTab}
        tabs={[
          { value: "overview", label: "Overview" },
          { value: "users", label: "Users" },
          { value: "lessons", label: "Lessons" },
          { value: "questions", label: "Questions" },
          { value: "problems", label: "Problems" },
          { value: "assessments", label: "Assessments" },
          { value: "projects", label: "Projects" },
          { value: "diagnostics", label: "Diagnostics" },
        ]}
      />

      {tab === "overview" ? <OverviewPanel /> : null}
      {tab === "users" ? <UsersPanel /> : null}
      {tab === "lessons" ? <LessonsPanel /> : null}
      {tab === "questions" ? <QuestionsPanel /> : null}
      {tab === "problems" ? <ProblemsPanel /> : null}
      {tab === "assessments" ? <AssessmentsPanel /> : null}
      {tab === "projects" ? <ProjectsPanel /> : null}
      {tab === "diagnostics" ? <DiagnosticsPanel /> : null}
    </div>
  );
}
