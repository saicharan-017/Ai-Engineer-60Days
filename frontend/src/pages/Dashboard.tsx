import { useCallback, useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  BookOpen,
  Brain,
  CalendarDays,
  Check,
  ChevronRight,
  Circle,
  Clock3,
  Code2,
  Flame,
  Layers,
  Lock,
  Play,
  Plus,
  RefreshCw,
  Sparkles,
  Target,
  Trophy,
  Zap,
} from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { formatDate, formatMinutes, greeting, relativeTime, statusTone } from "../lib/format";
import type { DashboardData, SkillRow } from "../types";
import { Badge, Button, Card, CardHeader, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress } from "../components/ui";
import { AreaChart, RadialGauge, SkillBar } from "../components/charts";
import { achievementIcon } from "../lib/icons";
import { useAuth } from "../context/Auth";
import { useTutor } from "../context/Tutor";
import { useToast } from "../context/Toast";

function assetLink(skill: string): string {
  const value = skill.toLowerCase();
  if (value.includes("sql")) return "/lab?starter=sql";
  if (value.includes("agent") || value.includes("rag") || value.includes("llm")) return "/arena";
  return "/curriculum";
}

export function Dashboard() {
  const { user } = useAuth();
  const { openTutor } = useTutor();
  const toast = useToast();
  const navigate = useNavigate();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(
    async (soft = false) => {
      if (soft) setRefreshing(true);
      try {
        const payload = await api.get<DashboardData>("/dashboard");
        setData(payload);
      } catch (err) {
        toast.error("Dashboard unavailable", errorMessage(err));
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

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<Brain className="h-6 w-6" />}
        title="Dashboard could not load"
        description="The API may be starting. Try again in a moment."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  const mission = data.today_mission;
  const lesson = data.continue_learning ?? mission.lesson;
  const metrics = data.metrics;
  const nextAssessment = data.weekly_assessment;
  const dailyProblem = data.daily_problem;
  const project = data.featured_project;
  const greetingText = greeting();

  const missionSteps = [
    { label: "Study the lesson", done: Boolean(lesson && lesson.status === "completed"), detail: lesson ? `Day ${lesson.day}` : "—" },
    { label: "Pass the checks", done: mission.daily_check_passed, detail: mission.daily_check_passed ? "Passed" : "75% to pass" },
    { label: "Apply in code", done: mission.practice_done, detail: mission.practice_done ? "Solved today" : "One problem" },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow={formatDate(data.course.today, { weekday: "long", month: "long", day: "numeric" })}
        title={
          <span>
            {greetingText}, <span className="gradient-text">{user?.display_name?.split(" ")[0] ?? "learner"}</span>
          </span>
        }
        subtitle={
          data.course.is_rest_day
            ? "It is Sunday — a scheduled rest day. Optional review only; recovery is part of the plan."
            : "One focused session today. Understand it, apply it, then let the evidence update your mastery."
        }
        actions={
          <>
            <Button
              variant="ghost"
              size="sm"
              icon={<RefreshCw className={`h-3.5 w-3.5 ${refreshing ? "animate-spin" : ""}`} />}
              onClick={() => load(true)}
              disabled={refreshing}
            >
              Refresh
            </Button>
            <Button
              variant="secondary"
              size="sm"
              icon={<Sparkles className="h-3.5 w-3.5 text-accent" />}
              onClick={() => openTutor({ lessonDay: lesson?.day ?? null })}
            >
              Ask Maya
            </Button>
          </>
        }
      />

      {/* Hero mission */}
      <Card className="relative overflow-hidden p-0">
        <div className="pointer-events-none absolute -right-24 -top-28 h-80 w-80 rounded-full bg-accent/20 blur-[90px]" />
        <div className="pointer-events-none absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-mint/10 blur-[80px]" />
        <div className="relative grid gap-0 lg:grid-cols-[1.55fr_0.75fr]">
          <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="accent" dot>
                Day {mission.day} of {data.course.total_days}
              </Badge>
              <Badge tone="neutral">Week {mission.week}</Badge>
              {data.course.is_rest_day ? <Badge tone="warn">Rest day</Badge> : <Badge tone="mint">Study day</Badge>}
              {mission.daily_check_passed ? <Badge tone="success"><Check className="h-3 w-3" /> Checks passed</Badge> : null}
            </div>

            <h2 className="mt-4 max-w-2xl text-balance text-[26px] font-semibold leading-tight tracking-[-0.02em] text-white sm:text-[32px]">
              {lesson ? lesson.title : "Your next lesson"}
            </h2>
            <p className="mt-2 max-w-2xl text-[13px] leading-6 text-slate-400">{lesson?.goal}</p>

            {mission.objectives.length ? (
              <div className="mt-4 grid gap-2 sm:grid-cols-2">
                {mission.objectives.slice(0, 4).map((objective) => (
                  <div key={objective} className="flex items-start gap-2 text-[11.5px] leading-5 text-slate-300">
                    <Target className="mt-0.5 h-3.5 w-3.5 shrink-0 text-mint" />
                    {objective}
                  </div>
                ))}
              </div>
            ) : null}

            <div className="mt-5 flex flex-wrap items-center gap-4 text-[11px] text-slate-500">
              <span className="flex items-center gap-1.5">
                <Clock3 className="h-3.5 w-3.5" /> {mission.estimated_minutes || 120} min session
              </span>
              <span className="flex items-center gap-1.5">
                <BookOpen className="h-3.5 w-3.5" /> {lesson?.section_count ?? 9} teaching sections
              </span>
              <span className="flex items-center gap-1.5">
                <Target className="h-3.5 w-3.5" /> {lesson?.question_count ?? 5} understanding checks
              </span>
            </div>

            <div className="mt-6 flex flex-wrap gap-2.5">
              <Button
                variant="primary"
                icon={<Play className="h-4 w-4" />}
                onClick={() => lesson && navigate(`/lesson/${lesson.day}`)}
                disabled={!lesson}
              >
                {lesson?.status === "completed" ? "Review the lesson" : `Continue Day ${lesson?.day ?? ""}`}
              </Button>
              <LinkButton to="/lab" variant="secondary" icon={<Code2 className="h-4 w-4" />}>
                Open practice lab
              </LinkButton>
              {nextAssessment ? (
                <LinkButton to={`/assessments/${nextAssessment.slug}`} variant="ghost" icon={<Layers className="h-4 w-4" />}>
                  Week {nextAssessment.week_number} check
                </LinkButton>
              ) : null}
            </div>

            <div className="mt-6 space-y-2">
              {missionSteps.map((step) => (
                <div key={step.label} className="flex items-center gap-3 rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2">
                  <span
                    className={`flex h-5 w-5 items-center justify-center rounded-full border ${
                      step.done ? "border-emerald-400/30 bg-emerald-400/15 text-emerald-300" : "border-white/15 bg-white/[0.04] text-slate-600"
                    }`}
                  >
                    {step.done ? <Check className="h-3 w-3" /> : <Circle className="h-2.5 w-2.5" />}
                  </span>
                  <span className={`flex-1 text-[11.5px] ${step.done ? "text-slate-400 line-through decoration-white/20" : "text-slate-200"}`}>
                    {step.label}
                  </span>
                  <span className="text-[10px] text-slate-500">{step.detail}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="flex flex-col justify-between gap-5 bg-white/[0.018] p-5 sm:p-7">
            <div className="flex items-center justify-between">
              <div>
                <p className="eyebrow">Course completion</p>
                <p className="mt-1 text-[13px] font-medium text-white">
                  {data.course.days_completed} of {data.course.total_days} days
                </p>
              </div>
              <RadialGauge value={data.course.completion_pct} size={98} stroke={8} sublabel="complete" />
            </div>

            <div className="space-y-3">
              <div className="rounded-2xl border border-white/[0.08] bg-gradient-to-br from-accent/12 to-transparent p-3.5">
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-1.5 text-[10px] uppercase tracking-[0.14em] text-slate-400">
                    <Flame className="h-3 w-3 text-warn" /> Streak
                  </span>
                  <span className="text-lg font-semibold text-white">{metrics.streak}</span>
                </div>
                <div className="mt-2 flex flex-wrap gap-1">
                  {data.streak_calendar.slice(-21).map((day) => (
                    <span
                      key={day.date}
                      title={`${day.date} · ${formatMinutes(day.minutes)}`}
                      className={`h-2.5 flex-1 rounded-[3px] ${
                        day.is_rest ? "border border-dashed border-white/10" : day.minutes > 0 ? "bg-mint/80" : "bg-white/[0.07]"
                      }`}
                    />
                  ))}
                </div>
                <p className="mt-2 text-[10px] text-slate-500">
                  Longest streak {metrics.longest_streak} · {metrics.weekly_hours}h this week
                </p>
              </div>

              <div className="rounded-2xl border border-white/[0.08] bg-white/[0.03] p-3.5">
                <div className="flex items-center justify-between text-[10px] uppercase tracking-[0.14em] text-slate-400">
                  <span className="flex items-center gap-1.5"><Zap className="h-3 w-3 text-accent" /> Level {data.level.level}</span>
                  <span>{data.level.level_title}</span>
                </div>
                <div className="mt-2 flex items-end justify-between">
                  <span className="text-lg font-semibold text-white">{metrics.xp} XP</span>
                  <span className="text-[10px] text-slate-500">{data.level.xp_for_next - data.level.xp_into_level} to next</span>
                </div>
                <Progress value={data.level.progress} className="mt-2" height="h-1.5" />
              </div>
            </div>

            <div className="rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3.5">
              <p className="text-[10px] uppercase tracking-[0.14em] text-slate-500">Maya's coaching note</p>
              <p className="mt-1.5 text-[11.5px] leading-5 text-slate-300">
                {data.coach_note ?? "Start with one section, run one line of code, and answer one check."}
              </p>
              <button
                onClick={() => openTutor({ lessonDay: lesson?.day ?? null })}
                className="mt-2.5 flex items-center gap-1 text-[10.5px] font-semibold text-[#c7bfff] hover:text-white"
              >
                Talk it through <ArrowRight className="h-3 w-3" />
              </button>
            </div>
          </div>
        </div>
      </Card>

      {/* Metrics */}
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric
          label="Lessons complete"
          value={`${metrics.lessons_completed}/${data.course.total_days}`}
          hint={`${metrics.completion_pct}% of the course`}
          icon={<BookOpen className="h-4 w-4" />}
          tone="accent"
        />
        <Metric
          label="Learning time"
          value={`${metrics.learning_hours}h`}
          hint={`${metrics.weekly_hours}h / ${metrics.weekly_goal_hours}h weekly goal`}
          icon={<Clock3 className="h-4 w-4" />}
          tone="mint"
        />
        <Metric
          label="Problems solved"
          value={metrics.problems_solved}
          hint={`${metrics.coding_solved_today} accepted today`}
          icon={<Code2 className="h-4 w-4" />}
          tone="warn"
        />
        <Metric
          label="Assessment average"
          value={`${metrics.assessment_average}%`}
          hint="75% mastery threshold"
          icon={<Trophy className="h-4 w-4" />}
          tone="success"
        />
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.6fr_1fr]">
        <div className="space-y-5">
          {/* Activity */}
          <Card className="p-5 sm:p-6">
            <CardHeader
              title="Study rhythm"
              subtitle="Minutes of real activity over the last 14 days — not planned time."
              icon={<Activity className="h-4 w-4" />}
              action={
                <div className="flex items-center gap-3 text-[10px] text-slate-500">
                  <span className="flex items-center gap-1.5"><span className="h-1.5 w-1.5 rounded-full bg-accent" /> minutes</span>
                  <Link to="/analytics" className="flex items-center gap-1 text-slate-400 hover:text-white">
                    Full analytics <ArrowUpRight className="h-3 w-3" />
                  </Link>
                </div>
              }
            />
            <div className="mt-4">
              <AreaChart data={data.activity} height={170} />
            </div>
            <div className="mt-3 grid grid-cols-3 divide-x divide-white/[0.06] rounded-xl border border-white/[0.06] bg-white/[0.02]">
              <div className="px-3 py-2.5">
                <p className="text-[9px] uppercase tracking-[0.14em] text-slate-500">Weekly goal</p>
                <p className="mt-0.5 text-[13px] font-semibold text-white">{metrics.weekly_goal_pct}%</p>
              </div>
              <div className="px-3 py-2.5">
                <p className="text-[9px] uppercase tracking-[0.14em] text-slate-500">Questions</p>
                <p className="mt-0.5 text-[13px] font-semibold text-white">{data.skills.reduce((sum, skill) => sum + skill.attempts, 0)} attempts</p>
              </div>
              <div className="px-3 py-2.5">
                <p className="text-[9px] uppercase tracking-[0.14em] text-slate-500">Assessments</p>
                <p className="mt-0.5 text-[13px] font-semibold text-white">{data.assessment_history.length} recorded</p>
              </div>
            </div>
          </Card>

          {/* Week plan */}
          {data.week_plan ? (
            <Card className="p-5 sm:p-6">
              <CardHeader
                title={`Week ${data.week_plan.week} · ${data.week_plan.title}`}
                subtitle={data.week_plan.summary}
                icon={<CalendarDays className="h-4 w-4" />}
                action={
                  <LinkButton to="/curriculum" size="sm" variant="ghost">
                    Full path <ChevronRight className="h-3.5 w-3.5" />
                  </LinkButton>
                }
              />
              <div className="mt-4 space-y-1.5">
                {data.week_plan.lessons.map((item) => {
                  const locked = item.status === "locked";
                  const completed = item.status === "completed";
                  return (
                    <div
                      key={item.day}
                      className={`flex items-center gap-3 rounded-xl border px-3 py-2.5 transition ${
                        item.day === mission.day
                          ? "border-accent/25 bg-accent/[0.07]"
                          : "border-white/[0.055] bg-white/[0.02] hover:bg-white/[0.045]"
                      }`}
                    >
                      <span className={`flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border text-[10px] font-bold ${statusTone(item.status)}`}>
                        {completed ? <Check className="h-3.5 w-3.5" /> : locked ? <Lock className="h-3 w-3" /> : item.day}
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className={`truncate text-[12px] font-medium ${locked ? "text-slate-500" : "text-slate-200"}`}>{item.title}</p>
                        <p className="text-[9.5px] text-slate-500">{formatDate(item.study_date)} · {item.estimated_minutes} min</p>
                      </div>
                      {locked ? (
                        <span className="text-[9px] uppercase tracking-[0.12em] text-slate-600">Locked</span>
                      ) : (
                        <Link
                          to={`/lesson/${item.day}`}
                          className="rounded-lg px-2 py-1 text-[10px] font-semibold text-[#c7bfff] transition hover:bg-accent/10 hover:text-white"
                        >
                          {completed ? "Review" : item.status === "in_progress" ? "Resume" : "Open"}
                        </Link>
                      )}
                    </div>
                  );
                })}
              </div>
            </Card>
          ) : null}

          <div className="grid gap-5 sm:grid-cols-2">
            {dailyProblem ? (
              <Card className="flex flex-col p-5" hover>
                <CardHeader
                  title="Daily arena problem"
                  subtitle={`${dailyProblem.category} · ${dailyProblem.xp_reward} XP`}
                  icon={<Code2 className="h-4 w-4" />}
                  action={<Badge tone={dailyProblem.solved ? "success" : "accent"}>{dailyProblem.solved ? "Solved" : dailyProblem.difficulty}</Badge>}
                />
                <h4 className="mt-3 text-[14px] font-semibold text-white">{dailyProblem.title}</h4>
                <p className="mt-1 line-clamp-3 text-[11.5px] leading-5 text-slate-400">{dailyProblem.statement}</p>
                <div className="mt-auto pt-4">
                  <LinkButton to={`/arena/${dailyProblem.slug}`} size="sm" variant="primary" className="w-full">
                    {dailyProblem.solved ? "Review solution" : "Solve problem"} <ArrowRight className="h-3.5 w-3.5" />
                  </LinkButton>
                </div>
              </Card>
            ) : null}

            {nextAssessment ? (
              <Card className="flex flex-col p-5" hover>
                <CardHeader
                  title={`Week ${nextAssessment.week_number} assessment`}
                  subtitle={`${nextAssessment.question_count} questions · ${nextAssessment.duration_minutes} min`}
                  icon={<Layers className="h-4 w-4" />}
                  action={<Badge tone={nextAssessment.passed ? "success" : "warn"}>{nextAssessment.passed ? "Passed" : "Mastery"}</Badge>}
                />
                <p className="mt-3 line-clamp-2 text-[11.5px] leading-5 text-slate-400">{nextAssessment.description}</p>
                <div className="mt-3 flex items-center gap-3 text-[10px] text-slate-500">
                  <span>Best {nextAssessment.best_accuracy}%</span>
                  <span>{nextAssessment.attempt_count} attempts</span>
                  <span>Pass at {Math.round(nextAssessment.pass_threshold * 100)}%</span>
                </div>
                <div className="mt-auto pt-4">
                  <LinkButton to={`/assessments/${nextAssessment.slug}`} size="sm" variant="secondary" className="w-full">
                    {nextAssessment.passed ? "Review attempt" : "Start weekly check"} <ArrowRight className="h-3.5 w-3.5" />
                  </LinkButton>
                </div>
              </Card>
            ) : null}
          </div>
        </div>

        <div className="space-y-5">
          {/* Skills */}
          <Card className="p-5">
            <CardHeader
              title="Skill mastery"
              subtitle="Weighted evidence from checks and code."
              icon={<Brain className="h-4 w-4" />}
              action={<Link to="/analytics" className="text-[10px] text-slate-400 hover:text-white">Details</Link>}
            />
            <div className="mt-2 flex justify-center">
              <SkillRadar skills={data.skills} />
            </div>
            <div className="mt-3 space-y-3">
              {data.skills
                .filter((skill) => skill.attempts > 0)
                .slice(0, 4)
                .map((skill) => (
                  <SkillBar key={skill.skill} skill={skill} />
                ))}
              {data.skills.every((skill) => skill.attempts === 0) ? (
                <p className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2.5 text-[10.5px] leading-5 text-slate-500">
                  Your skill map fills in as you answer checks. Start Day 1 to create the first evidence.
                </p>
              ) : null}
            </div>
          </Card>

          {/* Weak areas */}
          <Card className="p-5">
            <CardHeader
              title="Repair queue"
              subtitle="Concepts that need another pass."
              icon={<Target className="h-4 w-4" />}
              action={<Badge tone={data.weak_areas.length ? "warn" : "success"}>{data.weak_areas.length ? `${data.weak_areas.length} open` : "Clear"}</Badge>}
            />
            <div className="mt-3 space-y-2">
              {data.weak_areas.length ? (
                data.weak_areas.slice(0, 4).map((area) => (
                  <div key={area.concept} className="rounded-xl border border-white/[0.06] bg-white/[0.025] p-3">
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-[11.5px] font-medium text-slate-200">{area.concept}</p>
                      <span className="text-[9.5px] text-rose-300">{area.mistakes} miss{area.mistakes === 1 ? "" : "es"}</span>
                    </div>
                    <p className="mt-1 text-[10px] leading-4 text-slate-500">{area.recommendation}</p>
                    <div className="mt-2 flex items-center justify-between">
                      <span className="text-[9px] text-slate-600">{area.lesson_title ? `Day ${area.day} · ${area.lesson_title}` : "Targeted practice"}</span>
                      {area.day ? (
                        <Link to={`/lesson/${area.day}`} className="text-[9.5px] font-semibold text-[#c7bfff] hover:text-white">
                          Revisit →
                        </Link>
                      ) : null}
                    </div>
                  </div>
                ))
              ) : (
                <div className="rounded-xl border border-emerald-400/15 bg-emerald-400/[0.05] p-3 text-[10.5px] leading-5 text-emerald-200/80">
                  No repeated misconceptions recorded. Keep answering checks honestly — the repair queue grows from real mistakes.
                </div>
              )}
            </div>
          </Card>

          {/* Recent activity */}
          <Card className="p-5">
            <CardHeader title="Recent evidence" subtitle="Last 10 learning events." icon={<Activity className="h-4 w-4" />} />
            <div className="mt-3 space-y-1">
              {data.recent_activity.length ? (
                data.recent_activity.slice(0, 7).map((item) => (
                  <div key={item.id} className="flex items-start gap-2.5 rounded-lg px-1.5 py-2">
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] text-[9px] uppercase text-slate-500">
                      {item.kind.slice(0, 2)}
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-[11px] font-medium text-slate-200">{item.title}</p>
                      <p className="text-[9.5px] text-slate-500">
                        {relativeTime(item.occurred_at)} {item.xp ? `· +${item.xp} XP` : ""} {item.accuracy != null ? `· ${Math.round(item.accuracy * 100)}%` : ""}
                      </p>
                    </div>
                  </div>
                ))
              ) : (
                <p className="py-4 text-center text-[10.5px] text-slate-500">Your activity timeline starts with the first lesson.</p>
              )}
            </div>
          </Card>
        </div>
      </div>

      {/* Achievements + project */}
      <div className="grid gap-5 lg:grid-cols-[1.2fr_0.8fr]">
        <Card className="p-5 sm:p-6">
          <CardHeader
            title="Achievements"
            subtitle={`${data.achievements.length} earned so far`}
            icon={<Trophy className="h-4 w-4" />}
            action={<LinkButton to="/achievements" size="sm" variant="ghost">View all <ChevronRight className="h-3.5 w-3.5" /></LinkButton>}
          />
          <div className="mt-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3">
            {data.achievements.slice(0, 6).map((achievement) => {
              const Icon = achievementIcon(achievement.icon);
              return (
                <div key={achievement.slug} className="flex items-center gap-2.5 rounded-xl border border-white/[0.07] bg-white/[0.025] p-2.5">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                    <Icon className="h-3.5 w-3.5" />
                  </span>
                  <span className="min-w-0">
                    <span className="block truncate text-[10.5px] font-medium text-slate-200">{achievement.title}</span>
                    <span className="block text-[8.5px] uppercase tracking-[0.1em] text-slate-500">{achievement.tier}</span>
                  </span>
                </div>
              );
            })}
            {data.achievements.length === 0 ? (
              <div className="col-span-full rounded-xl border border-white/[0.06] bg-white/[0.02] p-4 text-[10.5px] leading-5 text-slate-500">
                Complete Day 1 to unlock <span className="text-slate-300">First Step</span> and begin the achievement track.
              </div>
            ) : null}
          </div>
        </Card>

        {project ? (
          <Card className="flex flex-col p-5 sm:p-6" hover>
            <div className="flex items-center gap-2">
              <Badge tone={project.is_capstone ? "accent" : "neutral"}>{project.is_capstone ? "Capstone" : `Week ${project.week_number}`}</Badge>
              <Badge tone="mint">{project.level}</Badge>
            </div>
            <h3 className="mt-3 text-[16px] font-semibold tracking-tight text-white">{project.title}</h3>
            <p className="mt-1 text-[11.5px] leading-5 text-slate-400">{project.subtitle}</p>
            <div className="mt-3 flex items-center justify-between text-[10px] text-slate-500">
              <span>{project.progress.completed_milestones.length}/{project.progress.milestone_count} milestones</span>
              <span>{project.xp_reward} XP</span>
            </div>
            <Progress value={project.progress.percent} className="mt-2" height="h-1.5" />
            <div className="mt-auto flex gap-2 pt-4">
              <LinkButton to={`/projects/${project.slug}`} size="sm" variant="secondary" className="flex-1">
                Open brief <ArrowRight className="h-3.5 w-3.5" />
              </LinkButton>
              <LinkButton to="/projects" size="sm" variant="ghost" className="px-2.5">
                <Plus className="h-3.5 w-3.5" />
              </LinkButton>
            </div>
          </Card>
        ) : null}
      </div>
    </div>
  );
}

function SkillRadar({ skills }: { skills: SkillRow[] }) {
  // Radar is intentionally lightweight; the full chart lives on Analytics.
  const active = skills.filter((skill) => skill.attempts > 0).slice(0, 6);
  if (!active.length) {
    return (
      <div className="flex h-40 w-full items-center justify-center rounded-2xl border border-dashed border-white/10 bg-white/[0.015]">
        <div className="text-center">
          <Brain className="mx-auto h-6 w-6 text-slate-600" />
          <p className="mt-2 text-[10px] text-slate-500">No mastery evidence yet</p>
        </div>
      </div>
    );
  }
  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="w-full">
      <div className="grid grid-cols-2 gap-x-4 gap-y-3">
        {active.map((skill) => (
          <div key={skill.skill}>
            <div className="mb-1 flex items-center justify-between text-[10px]">
              <span className="truncate text-slate-400">{skill.skill}</span>
              <span className="font-mono text-slate-500">{skill.mastery}%</span>
            </div>
            <div className="h-1.5 overflow-hidden rounded-full bg-white/[0.07]">
              <div
                className={`h-full rounded-full ${skill.mastery >= 75 ? "bg-emerald-400" : skill.mastery >= 40 ? "bg-amber-400" : "bg-rose-400"}`}
                style={{ width: `${skill.mastery}%` }}
              />
            </div>
          </div>
        ))}
      </div>
      <p className="mt-3 text-[9.5px] leading-4 text-slate-600">
        A compact view. Open Analytics for the full radar, module progress and assessment trends.
      </p>
    </motion.div>
  );
}
