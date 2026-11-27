import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowRight,
  BarChart3,
  BookOpen,
  Brain,
  CheckCircle2,
  Code2,
  Compass,
  Flame,
  Gauge,
  Layers,
  RefreshCw,
  Sparkles,
  Target,
  TrendingUp,
  Trophy,
  Zap,
} from "lucide-react";
import { Link } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDate, formatMinutes, relativeTime, titleCase } from "../lib/format";
import type { AnalyticsData } from "../types";
import { AreaChart, BarChart, Heatmap, RadialGauge, RadarChart, SkillBar } from "../components/charts";
import { Badge, Button, Card, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress } from "../components/ui";
import { useToast } from "../context/Toast";

const priorityTone: Record<string, "danger" | "warn" | "neutral"> = {
  high: "danger",
  medium: "warn",
  low: "neutral",
};

const toneStyles: Record<string, string> = {
  positive: "border-emerald-400/20 bg-emerald-400/[0.055]",
  focus: "border-amber-400/20 bg-amber-400/[0.055]",
  neutral: "border-white/[0.07] bg-white/[0.025]",
};

export function Analytics() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const toast = useToast();

  const load = useCallback(
    async (soft = false) => {
      if (soft) setRefreshing(true);
      try {
        const payload = await api.get<AnalyticsData>("/analytics");
        setData(payload);
      } catch (err) {
        toast.error("Analytics could not load", errorMessage(err));
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [toast],
  );

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const weeklyMinutes = useMemo(
    () => (data?.daily_activity ?? []).reduce((sum, day) => sum + day.minutes, 0),
    [data],
  );

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<BarChart3 className="h-6 w-6" />}
        title="Analytics could not load"
        description="Check the API and try again."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  const { overview } = data;
  const goalPct = overview.weekly_goal_hours ? Math.min(100, Math.round((overview.weekly_hours / overview.weekly_goal_hours) * 100)) : 0;
  const strongSkills = data.skills.filter((skill) => skill.status === "strong").length;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Analytics"
        title={<>Evidence, <span className="gradient-text">not vibes</span></>}
        subtitle="Every number here comes from your lessons, answers, submissions and assessments. Use the weak areas to choose the next deliberate rep."
        actions={
          <Button variant="secondary" size="sm" onClick={() => load(true)} loading={refreshing} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Course completion" value={`${overview.completion_pct}%`} hint={`${overview.lessons_completed}/${overview.total_lessons} lessons · day ${overview.current_day}`} icon={<BookOpen className="h-4 w-4" />} tone="accent" />
        <Metric label="Learning hours" value={overview.learning_hours} hint={`${overview.activity_hours}h logged activity`} icon={<Activity className="h-4 w-4" />} tone="mint" />
        <Metric label="Question accuracy" value={`${overview.question_accuracy}%`} hint={`${overview.questions_answered} understanding checks`} icon={<Target className="h-4 w-4" />} tone="warn" />
        <Metric label="Problems solved" value={overview.problems_solved} hint={`${overview.submission_success_rate}% acceptance rate`} icon={<Code2 className="h-4 w-4" />} tone="success" />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="relative overflow-hidden p-5 lg:col-span-2">
          <div className="pointer-events-none absolute -right-20 -top-24 h-56 w-56 rounded-full bg-accent/12 blur-[80px]" />
          <div className="relative flex items-start justify-between gap-4">
            <div>
              <p className="eyebrow">This week</p>
              <h2 className="mt-1 text-[17px] font-semibold tracking-tight text-white">
                {overview.weekly_hours}h of {overview.weekly_goal_hours}h goal
              </h2>
              <p className="mt-1 text-[11px] text-slate-400">
                {goalPct >= 100 ? "Weekly goal met. Protect the rhythm." : `${Math.max(0, Math.round((overview.weekly_goal_hours - overview.weekly_hours) * 10) / 10)}h left to hit the weekly goal.`}
              </p>
            </div>
            <Badge tone={goalPct >= 100 ? "success" : "accent"}>{goalPct}%</Badge>
          </div>
          <Progress value={goalPct} className="mt-4" />
          <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Streak</p>
              <p className="mt-0.5 flex items-center gap-1 text-[15px] font-semibold text-white"><Flame className="h-3.5 w-3.5 text-warn" /> {overview.streak}d</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Longest</p>
              <p className="mt-0.5 text-[15px] font-semibold text-white">{overview.longest_streak}d</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Assessments</p>
              <p className="mt-0.5 text-[15px] font-semibold text-white">{overview.assessment_average}%</p>
            </div>
            <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2.5">
              <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Projects</p>
              <p className="mt-0.5 text-[15px] font-semibold text-white">{overview.projects_completed}/{overview.total_projects}</p>
            </div>
          </div>
        </Card>

        <Card className="flex flex-col items-center justify-center p-5">
          <RadialGauge value={overview.completion_pct} size={140} label={`${overview.completion_pct}%`} sublabel="complete" />
          <p className="mt-3 text-center text-[11px] font-semibold text-white">{overview.level.level_title} · Level {overview.level.level}</p>
          <p className="mt-0.5 text-[10px] text-slate-500">{overview.xp.toLocaleString()} XP · {overview.level.xp_for_next} to next level</p>
          <Progress value={overview.level.progress} className="mt-3 w-full" height="h-1.5" />
        </Card>
      </div>

      {data.insights.length ? (
        <div className="grid gap-2.5 md:grid-cols-2 xl:grid-cols-3">
          {data.insights.map((insight, index) => (
            <div key={index} className={cx("flex items-start gap-2.5 rounded-2xl border px-3.5 py-3", toneStyles[insight.tone] ?? toneStyles.neutral)}>
              {insight.tone === "positive" ? (
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
              ) : insight.tone === "focus" ? (
                <Target className="mt-0.5 h-4 w-4 shrink-0 text-amber-300" />
              ) : (
                <Sparkles className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
              )}
              <p className="text-[11px] leading-5 text-slate-300">{insight.text}</p>
            </div>
          ))}
        </div>
      ) : null}

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
        <Card className="p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-[14px] font-semibold text-white">Study minutes · last 28 days</h2>
              <p className="text-[10px] text-slate-500">{formatMinutes(weeklyMinutes)} logged in this window</p>
            </div>
            <Badge tone="neutral">Peak {formatMinutes(Math.max(0, ...data.daily_activity.map((day) => day.minutes)))}</Badge>
          </div>
          <div className="mt-4">
            <AreaChart data={data.daily_activity} height={190} />
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-[14px] font-semibold text-white">Weekly rhythm</h2>
            <span className="flex items-center gap-1 text-[9.5px] text-slate-500"><span className="h-1.5 w-3 rounded-full bg-warn/70" /> goal</span>
          </div>
          <div className="mt-3">
            <BarChart data={data.weekly_series} height={190} />
          </div>
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.35fr)_minmax(0,1fr)]">
        <Card className="p-5">
          <div className="flex items-center justify-between gap-2">
            <div>
              <h2 className="text-[14px] font-semibold text-white">Consistency heatmap</h2>
              <p className="text-[10px] text-slate-500">Last 12 weeks · Sundays are rest days</p>
            </div>
            <Badge tone="accent">{overview.streak}-day streak</Badge>
          </div>
          <div className="mt-4">
            <Heatmap data={data.heatmap} />
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center justify-between gap-2">
            <h2 className="text-[14px] font-semibold text-white">Skill mastery</h2>
            <span className="text-[9.5px] text-slate-500">{strongSkills}/{data.skills.length} strong</span>
          </div>
          {data.skills.length ? (
            <>
              <div className="mt-2 flex justify-center">
                <RadarChart skills={data.skills} size={240} />
              </div>
              <div className="mt-2 grid gap-2 sm:grid-cols-2">
                {data.skills.slice(0, 6).map((skill) => (
                  <SkillBar key={skill.skill} skill={skill} />
                ))}
              </div>
            </>
          ) : (
            <p className="mt-4 text-[11px] leading-5 text-slate-500">Answer lesson checks to start building a skill picture.</p>
          )}
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
              <Layers className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Module progress</h2>
              <p className="text-[10px] text-slate-500">Eight weeks, 45 study days</p>
            </div>
          </div>
          <div className="mt-4 space-y-3">
            {data.modules.map((module) => (
              <div key={module.week}>
                <div className="flex items-center justify-between gap-2 text-[11px]">
                  <span className="truncate text-slate-300">W{module.week} · {module.title}</span>
                  <span className="shrink-0 text-[10px] text-slate-500">{module.completed}/{module.total} · {formatMinutes(module.minutes)}</span>
                </div>
                <Progress value={module.percent} className="mt-1.5" height="h-1.5" barClassName={module.percent === 100 ? "bg-emerald-400" : undefined} />
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
              <Code2 className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Coding performance</h2>
              <p className="text-[10px] text-slate-500">{overview.submission_attempts} attempts · {overview.wrong_attempts} not accepted</p>
            </div>
          </div>
          {data.category_performance.length ? (
            <div className="mt-4 space-y-3">
              {data.category_performance.map((row) => (
                <div key={row.category}>
                  <div className="flex items-center justify-between gap-2 text-[11px]">
                    <span className="truncate text-slate-300">{row.category}</span>
                    <span className="shrink-0 text-[10px] text-slate-500">{row.solved} solved / {row.attempts} tries</span>
                  </div>
                  <div className="mt-1.5 flex items-center gap-2">
                    <Progress value={row.success_rate} height="h-1.5" className="flex-1" barClassName="bg-mint" />
                    <span className="w-8 text-right font-mono text-[9.5px] text-slate-500">{row.success_rate}%</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="mt-4 text-[11px] leading-5 text-slate-500">No submissions yet. The Arena turns each attempt into evidence.</p>
          )}
          <div className="mt-4 flex items-center justify-between rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2 text-[10px] text-slate-500">
            <span className="flex items-center gap-1.5"><Gauge className="h-3 w-3" /> Average runtime</span>
            <span className="font-semibold text-slate-300">{overview.average_runtime_ms} ms</span>
          </div>
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.2fr)_minmax(0,1fr)]">
        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-warn/20 bg-warn/10 text-warn">
              <Target className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Repair queue</h2>
              <p className="text-[10px] text-slate-500">Repeated mistakes, ranked by frequency</p>
            </div>
          </div>
          {data.weak_areas.length ? (
            <div className="mt-4 space-y-2">
              {data.weak_areas.map((area, index) => (
                <div key={`${area.concept}-${index}`} className="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-3.5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="text-[11.5px] font-semibold text-white">{area.concept}</p>
                      <p className="mt-0.5 text-[10px] text-slate-500">{area.mistakes} miss{area.mistakes === 1 ? "" : "es"}{area.day ? ` · Day ${area.day}` : ""}</p>
                    </div>
                    {area.day ? (
                      <Link to={`/lesson/${area.day}`} className="flex shrink-0 items-center gap-1 text-[9.5px] font-semibold text-accent hover:text-white">
                        Revisit <ArrowRight className="h-3 w-3" />
                      </Link>
                    ) : null}
                  </div>
                  <p className="mt-1.5 text-[10.5px] leading-5 text-slate-400">{area.recommendation}</p>
                </div>
              ))}
            </div>
          ) : (
            <div className="mt-4 rounded-2xl border border-emerald-400/15 bg-emerald-400/[0.05] p-4">
              <p className="text-[11px] leading-5 text-emerald-200">No repeated mistakes recorded yet. Keep answering checks honestly — the repair queue fills from real misses.</p>
            </div>
          )}
        </Card>

        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
              <Compass className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Next best actions</h2>
              <p className="text-[10px] text-slate-500">Ordered by where the gain is largest</p>
            </div>
          </div>
          <div className="mt-4 space-y-2">
            {data.recommendations.map((item, index) => (
              <Link
                key={`${item.kind}-${index}`}
                to={item.href}
                className="group flex items-start gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.02] px-3.5 py-3 transition hover:border-white/[0.16] hover:bg-white/[0.045]"
              >
                <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] font-mono text-[9px] text-slate-400">
                  {index + 1}
                </span>
                <span className="min-w-0 flex-1">
                  <span className="flex flex-wrap items-center gap-1.5">
                    <span className="text-[11.5px] font-semibold text-white">{item.title}</span>
                    <Badge tone={priorityTone[item.priority] ?? "neutral"}>{titleCase(item.priority)}</Badge>
                  </span>
                  <span className="mt-0.5 block text-[10px] leading-5 text-slate-500">{item.detail}</span>
                </span>
                <ArrowRight className="mt-1 h-3.5 w-3.5 shrink-0 text-slate-600 transition group-hover:text-accent" />
              </Link>
            ))}
          </div>
        </Card>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
              <TrendingUp className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Assessment trend</h2>
              <p className="text-[10px] text-slate-500">Weekly checks and mock interviews</p>
            </div>
          </div>
          {data.assessment_trend.length ? (
            <div className="mt-4 space-y-2">
              {data.assessment_trend.slice(-8).reverse().map((row, index) => (
                <div key={`${row.title}-${index}`} className="flex items-center gap-3 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2.5">
                  <span
                    className={cx(
                      "flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border",
                      row.passed ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300" : "border-amber-400/25 bg-amber-400/10 text-amber-200",
                    )}
                  >
                    {row.passed ? <CheckCircle2 className="h-3.5 w-3.5" /> : <Target className="h-3.5 w-3.5" />}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[11px] font-medium text-white">{row.title}</p>
                    <p className="text-[9px] text-slate-500">{titleCase(row.kind)} · {formatDate(row.date)}</p>
                  </div>
                  <span className="shrink-0 text-[11px] font-semibold text-slate-300">{row.accuracy}%</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="mt-4 text-[11px] leading-5 text-slate-500">Take a weekly check or mock interview to start this trend.</p>
          )}
        </Card>

        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
              <Brain className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Learning pace</h2>
              <p className="text-[10px] text-slate-500">{data.pace.length} lessons completed</p>
            </div>
          </div>
          {data.pace.length ? (
            <div className="scrollbar-thin mt-4 max-h-[290px] space-y-1.5 overflow-y-auto pr-1">
              {data.pace.slice().reverse().map((row) => (
                <div key={`${row.day}-${row.completed_at}`} className="flex items-center gap-2.5 rounded-xl border border-white/[0.05] bg-white/[0.018] px-3 py-2">
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md border border-white/10 bg-white/[0.04] font-mono text-[8.5px] text-slate-400">
                    D{row.day}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[10.5px] font-medium text-slate-200">{row.title}</p>
                    <p className="text-[9px] text-slate-600">Week {row.week} · {relativeTime(row.completed_at)}</p>
                  </div>
                  <span className="shrink-0 text-[9.5px] text-slate-500">{formatMinutes(row.minutes)}</span>
                </div>
              ))}
            </div>
          ) : (
            <p className="mt-4 text-[11px] leading-5 text-slate-500">Complete a lesson to start recording your pace.</p>
          )}
        </Card>
      </div>

      <Card className="flex flex-col items-start justify-between gap-3 p-5 sm:flex-row sm:items-center">
        <div className="flex items-start gap-3">
          <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-accent/25 bg-accent/10 text-accent">
            <Sparkles className="h-4 w-4" />
          </span>
          <div>
            <p className="text-[12.5px] font-semibold text-white">Turn the weakest signal into this week's win</p>
            <p className="mt-0.5 text-[10.5px] leading-5 text-slate-400">
              {data.weak_areas[0] ? `Start with ${data.weak_areas[0].concept}, then retake the related check.` : "Follow the repair queue or ask Maya to build a short drill."}
            </p>
          </div>
        </div>
        <div className="flex shrink-0 gap-2">
          <LinkButton to="/mentor" variant="secondary" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>Ask Maya</LinkButton>
          <LinkButton to="/arena" variant="primary" size="sm" icon={<Zap className="h-3.5 w-3.5" />}>Practice now</LinkButton>
        </div>
      </Card>

      <p className="text-center text-[9.5px] text-slate-600">
        Generated from your database activity{data.generated_at ? ` · ${relativeTime(data.generated_at)}` : ""}. Nothing is estimated.
      </p>
    </div>
  );
}
