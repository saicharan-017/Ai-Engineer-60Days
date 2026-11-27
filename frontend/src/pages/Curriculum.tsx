import { useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  CalendarDays,
  Check,
  ChevronDown,
  Circle,
  Clock3,
  Flag,
  Layers,
  Lock,
  Play,
  Route,
  Target,
} from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDate, statusTone } from "../lib/format";
import type { Curriculum, LessonSummary } from "../types";
import { Badge, Button, Card, EmptyState, LinkButton, PageHeader, PageSkeleton, Progress, Tabs } from "../components/ui";
import { useToast } from "../context/Toast";

type Filter = "all" | "open" | "completed" | "locked";

export function CurriculumPage() {
  const [data, setData] = useState<Curriculum | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<Filter>("all");
  const [openWeeks, setOpenWeeks] = useState<Set<number>>(new Set());
  const toast = useToast();
  const navigate = useNavigate();

  useEffect(() => {
    (async () => {
      try {
        const payload = await api.get<Curriculum>("/curriculum");
        setData(payload);
        setOpenWeeks(new Set([payload.course.current_day <= 6 ? 1 : Math.ceil(payload.course.current_day / 6)]));
      } catch (err) {
        toast.error("Curriculum unavailable", errorMessage(err));
      } finally {
        setLoading(false);
      }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const totals = useMemo(() => {
    if (!data) return { completed: 0, available: 0, locked: 0 };
    const lessons = data.weeks.flatMap((week) => week.lessons);
    return {
      completed: lessons.filter((lesson) => lesson.status === "completed").length,
      available: lessons.filter((lesson) => lesson.status === "available" || lesson.status === "in_progress").length,
      locked: lessons.filter((lesson) => lesson.status === "locked").length,
    };
  }, [data]);

  if (loading) return <PageSkeleton />;
  if (!data) {
    return <EmptyState icon={<BookOpen className="h-6 w-6" />} title="The curriculum could not load" description="Check the API and try again." />;
  }

  const matches = (lesson: LessonSummary) => {
    if (filter === "all") return true;
    if (filter === "open") return lesson.status === "available" || lesson.status === "in_progress";
    if (filter === "completed") return lesson.status === "completed";
    return lesson.status === "locked";
  };

  const toggleWeek = (week: number) => {
    setOpenWeeks((current) => {
      const next = new Set(current);
      if (next.has(week)) next.delete(week);
      else next.add(week);
      return next;
    });
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="The path"
        title={<>Eight weeks, <span className="gradient-text">45 study days</span></>}
        subtitle={`${formatDate(data.course.start_date, { year: "numeric" })} → ${formatDate(data.course.end_date, { year: "numeric" })}. Sundays are rest days. Each day is a complete lesson with checks and applied code.`}
        actions={
          <>
            <Button
              variant="primary"
              size="sm"
              icon={<Play className="h-3.5 w-3.5" />}
              onClick={() => navigate(`/lesson/${data.course.current_day}`)}
            >
              Continue Day {data.course.current_day}
            </Button>
          </>
        }
      />

      <Card className="overflow-hidden p-0">
        <div className="grid gap-0 sm:grid-cols-[1.35fr_1fr]">
          <div className="p-5 sm:p-6">
            <div className="flex items-center gap-3">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl border border-accent/20 bg-accent/10 text-accent">
                <Route className="h-5 w-5" />
              </span>
              <div>
                <p className="text-[13px] font-semibold text-white">{data.course.title}</p>
                <p className="text-[10.5px] text-slate-500">{data.course.planned_hours} planned hours · 2 hours per study day</p>
              </div>
            </div>
            <p className="mt-4 max-w-2xl text-[12px] leading-6 text-slate-400">{data.course.description}</p>
            <div className="mt-5 grid grid-cols-3 gap-2">
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] p-3">
                <p className="text-lg font-semibold text-white">{totals.completed}</p>
                <p className="text-[9.5px] uppercase tracking-[0.12em] text-slate-500">Completed</p>
              </div>
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] p-3">
                <p className="text-lg font-semibold text-white">{totals.available}</p>
                <p className="text-[9.5px] uppercase tracking-[0.12em] text-slate-500">Available</p>
              </div>
              <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] p-3">
                <p className="text-lg font-semibold text-white">{totals.locked}</p>
                <p className="text-[9.5px] uppercase tracking-[0.12em] text-slate-500">Locked</p>
              </div>
            </div>
          </div>
          <div className="border-t border-white/[0.06] bg-white/[0.018] p-5 sm:border-l sm:border-t-0 sm:p-6">
            <div className="flex items-end justify-between">
              <div>
                <p className="eyebrow">Course progress</p>
                <p className="mt-1 text-[26px] font-semibold tracking-tight text-white">{data.total_completed}<span className="text-base text-slate-500">/{data.total_lessons}</span></p>
              </div>
              <Badge tone="accent">{Math.round((data.total_completed / data.total_lessons) * 100)}%</Badge>
            </div>
            <Progress value={(data.total_completed / data.total_lessons) * 100} className="mt-3" />
            <div className="mt-4 space-y-2 text-[10.5px] text-slate-500">
              <div className="flex items-center justify-between"><span>Current day</span><span className="text-slate-300">Day {data.course.current_day}</span></div>
              <div className="flex items-center justify-between"><span>Study days</span><span className="text-slate-300">{data.course.total_days}</span></div>
              <div className="flex items-center justify-between"><span>Weekly checks</span><span className="text-slate-300">{data.weeks.length}</span></div>
            </div>
          </div>
        </div>
      </Card>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <Tabs
          value={filter}
          onChange={setFilter}
          tabs={[
            { value: "all", label: "All days" },
            { value: "open", label: "Available", count: totals.available },
            { value: "completed", label: "Completed", count: totals.completed },
            { value: "locked", label: "Locked", count: totals.locked },
          ]}
        />
        <p className="text-[10px] text-slate-500">Complete a day to unlock the next. Sundays never break a streak.</p>
      </div>

      <div className="relative space-y-4">
        <div className="pointer-events-none absolute bottom-6 left-[19px] top-6 hidden w-px bg-gradient-to-b from-accent/30 via-white/[0.08] to-transparent sm:block" />
        {data.weeks.map((week) => {
          const lessons = week.lessons.filter(matches);
          const open = openWeeks.has(week.week);
          const isCurrentWeek = week.lessons.some((lesson) => lesson.day === data.course.current_day);
          if (filter !== "all" && lessons.length === 0) return null;
          return (
            <div key={week.week} className="relative sm:pl-12">
              <span
                className={cx(
                  "absolute left-0 top-5 hidden h-10 w-10 items-center justify-center rounded-2xl border text-[12px] font-bold sm:flex",
                  week.completed_count === week.lesson_count
                    ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                    : isCurrentWeek
                      ? "border-accent/35 bg-accent/15 text-[#c7bfff] shadow-glow"
                      : "border-white/10 bg-[#0c101c] text-slate-500",
                )}
              >
                {week.completed_count === week.lesson_count ? <Check className="h-4 w-4" /> : week.week}
              </span>

              <Card className={cx("overflow-hidden", isCurrentWeek && "border-accent/20")}>
                <button onClick={() => toggleWeek(week.week)} className="flex w-full items-start justify-between gap-4 p-4 text-left sm:p-5">
                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Week {week.week}</span>
                      {isCurrentWeek ? <Badge tone="accent" dot>Current</Badge> : null}
                      {week.completed_count === week.lesson_count ? <Badge tone="success">Complete</Badge> : null}
                      <span className="text-[10px] text-slate-600">
                        {week.date_range.start ? `${formatDate(week.date_range.start)} – ${formatDate(week.date_range.end)}` : ""}
                      </span>
                    </div>
                    <h3 className="mt-1.5 text-[17px] font-semibold tracking-tight text-white">{week.title}</h3>
                    <p className="mt-1 max-w-2xl text-[11.5px] leading-5 text-slate-400">{week.summary}</p>
                    <div className="mt-3 flex items-center gap-3">
                      <div className="h-1.5 w-40 max-w-full overflow-hidden rounded-full bg-white/[0.08]">
                        <div className="accent-gradient h-full rounded-full" style={{ width: `${week.progress_pct}%` }} />
                      </div>
                      <span className="text-[10px] text-slate-500">{week.completed_count}/{week.lesson_count} days</span>
                    </div>
                  </div>
                  <ChevronDown className={cx("mt-1 h-4 w-4 shrink-0 text-slate-500 transition-transform", open && "rotate-180")} />
                </button>

                <AnimatePresence initial={false}>
                  {open ? (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
                    >
                      <div className="border-t border-white/[0.06] p-4 sm:p-5">
                        {week.objectives.length ? (
                          <div className="mb-4 grid gap-1.5 sm:grid-cols-2">
                            {week.objectives.map((objective) => (
                              <div key={objective} className="flex items-start gap-1.5 text-[10.5px] leading-4 text-slate-400">
                                <Target className="mt-0.5 h-3 w-3 shrink-0 text-mint" /> {objective}
                              </div>
                            ))}
                          </div>
                        ) : null}

                        <div className="grid gap-2 md:grid-cols-2">
                          {lessons.map((lesson) => (
                            <LessonCard key={lesson.day} lesson={lesson} currentDay={data.course.current_day} />
                          ))}
                        </div>

                        {week.assessment ? (
                          <div className="mt-4 flex flex-col items-start justify-between gap-3 rounded-2xl border border-accent/15 bg-accent/[0.055] p-3.5 sm:flex-row sm:items-center">
                            <div className="flex items-center gap-2.5">
                              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/25 bg-accent/10 text-accent">
                                <Flag className="h-3.5 w-3.5" />
                              </span>
                              <div>
                                <p className="text-[11.5px] font-semibold text-white">{week.assessment.title}</p>
                                <p className="text-[9.5px] text-slate-500">
                                  {week.assessment.question_count} questions · {week.assessment.duration_minutes} minutes · retakes allowed
                                </p>
                              </div>
                            </div>
                            <LinkButton to={`/assessments/${week.assessment.slug}`} size="sm" variant="secondary">
                              Open check <ArrowRight className="h-3 w-3" />
                            </LinkButton>
                          </div>
                        ) : null}
                      </div>
                    </motion.div>
                  ) : null}
                </AnimatePresence>
              </Card>
            </div>
          );
        })}
      </div>

      <Card className="flex flex-col items-start justify-between gap-3 p-4 sm:flex-row sm:items-center">
        <div className="flex items-center gap-2 text-[10.5px] text-slate-500">
          <Layers className="h-3.5 w-3.5 text-accent" />
          Every day includes concept, analogy, mechanics, syntax, worked example, mistakes, debugging, practice and revision.
        </div>
        <LinkButton to="/analytics" size="sm" variant="ghost">
          See your evidence <ArrowRight className="h-3 w-3" />
        </LinkButton>
      </Card>
    </div>
  );
}

function LessonCard({ lesson, currentDay }: { lesson: LessonSummary; currentDay: number }) {
  const completed = lesson.status === "completed";
  const locked = lesson.status === "locked";
  const current = lesson.day === currentDay;

  return (
    <div
      className={cx(
        "group flex items-center gap-3 rounded-2xl border p-3 transition",
        current ? "border-accent/25 bg-accent/[0.07]" : "border-white/[0.06] bg-white/[0.02] hover:bg-white/[0.045]",
      )}
    >
      <span className={cx("flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border text-[11px] font-bold", statusTone(lesson.status))}>
        {completed ? <Check className="h-4 w-4" /> : locked ? <Lock className="h-3.5 w-3.5" /> : `D${lesson.day}`}
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-1.5">
          <p className={cx("truncate text-[12px] font-medium", locked ? "text-slate-500" : "text-slate-200")}>{lesson.title}</p>
          {current ? <span className="h-1 w-1 shrink-0 rounded-full bg-accent" /> : null}
        </div>
        <p className="mt-0.5 flex items-center gap-2 text-[9.5px] text-slate-500">
          <CalendarDays className="h-2.5 w-2.5" /> {formatDate(lesson.study_date)}
          <Clock3 className="ml-1 h-2.5 w-2.5" /> {lesson.estimated_minutes}m
          <Circle className="ml-1 h-2 w-2" /> {lesson.question_count} checks
        </p>
      </div>
      {locked ? (
        <span className="shrink-0 text-[9px] uppercase tracking-[0.12em] text-slate-600">Locked</span>
      ) : (
        <Link
          to={`/lesson/${lesson.day}`}
          className="shrink-0 rounded-lg px-2.5 py-1.5 text-[10px] font-semibold text-[#c7bfff] transition hover:bg-accent/10 hover:text-white"
        >
          {completed ? "Review" : lesson.status === "in_progress" ? "Resume" : "Start"}
        </Link>
      )}
    </div>
  );
}
