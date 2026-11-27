import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Bug,
  Check,
  CheckCircle2,
  ChevronRight,
  Clock3,
  Code2,
  Dumbbell,
  Flag,
  Layers,
  Lightbulb,
  ListChecks,
  Lock,
  Play,
  RefreshCw,
  Sparkles,
  Target,
  Terminal,
  Trophy,
  X,
} from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ApiError, api, errorMessage } from "../lib/api";
import { cx, formatDate, formatSeconds, statusTone } from "../lib/format";
import type { AnswerValue } from "../components/QuestionCard";
import { AssessmentQuestionCard, LessonQuestionCard, isAnswered } from "../components/QuestionCard";
import type { LessonDetail, RunResult } from "../types";
import { Badge, Button, Card, EmptyState, LinkButton, Modal, PageSkeleton, Progress } from "../components/ui";
import { CodeBlock, Markdown } from "../components/Markdown";
import { OutputConsole } from "../components/code";
import { useToast } from "../context/Toast";
import { useTutor } from "../context/Tutor";
import { useAuth } from "../context/Auth";

const SECTION_META: Record<string, { label: string; icon: typeof BookOpen; tone: string }> = {
  concept: { label: "Concept", icon: BookOpen, tone: "text-accent border-accent/25 bg-accent/10" },
  analogy: { label: "Analogy", icon: Lightbulb, tone: "text-amber-200 border-amber-400/25 bg-amber-400/10" },
  mechanics: { label: "How it works", icon: Layers, tone: "text-sky-300 border-sky-400/25 bg-sky-400/10" },
  syntax: { label: "Syntax", icon: Code2, tone: "text-mint border-mint/25 bg-mint/10" },
  example: { label: "Worked example", icon: Play, tone: "text-emerald-300 border-emerald-400/25 bg-emerald-400/10" },
  mistakes: { label: "Common mistakes", icon: AlertTriangle, tone: "text-rose-200 border-rose-400/25 bg-rose-400/10" },
  debug: { label: "Debugging", icon: Bug, tone: "text-orange-200 border-orange-400/25 bg-orange-400/10" },
  practice: { label: "Practice", icon: Dumbbell, tone: "text-[#c7bfff] border-white/15 bg-white/[0.06]" },
  summary: { label: "Revision", icon: Trophy, tone: "text-amber-200 border-amber-400/25 bg-amber-400/10" },
};

function sectionMeta(kind: string) {
  return SECTION_META[kind] ?? { label: kind, icon: BookOpen, tone: "text-slate-300 border-white/10 bg-white/5" };
}

export function LessonPage() {
  const { day: dayParam } = useParams();
  const day = Number(dayParam);
  const navigate = useNavigate();
  const toast = useToast();
  const { openTutor } = useTutor();
  const { refresh } = useAuth();

  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [locked, setLocked] = useState(false);

  const [activeSection, setActiveSection] = useState(0);
  const [maxSection, setMaxSection] = useState(0);
  const activeRef = useRef(0);
  const maxRef = useRef(0);

  const [runKey, setRunKey] = useState<string | null>(null);
  const [runResult, setRunResult] = useState<Record<string, RunResult>>({});
  const [runError, setRunError] = useState<Record<string, string>>({});

  const [dailyOpen, setDailyOpen] = useState(false);
  const [dailyAnswers, setDailyAnswers] = useState<Record<number, AnswerValue>>({});
  const [dailySubmitting, setDailySubmitting] = useState(false);
  const [dailyResult, setDailyResult] = useState<any>(null);
  const dailyStarted = useRef<number>(0);

  const [completing, setCompleting] = useState(false);
  const [completeOpen, setCompleteOpen] = useState(false);
  const [completeResult, setCompleteResult] = useState<any>(null);

  const load = useCallback(
    async (soft = false) => {
      if (!soft) setLoading(true);
      setLoadError(null);
      setLocked(false);
      try {
        const payload = await api.get<LessonDetail>(`/lessons/${day}`);
        setLesson(payload);
        const currentIndex = Math.max(
          0,
          payload.sections.findIndex((section) => section.kind === payload.progress.last_section),
        );
        setActiveSection(currentIndex);
        activeRef.current = currentIndex;
        setMaxSection(currentIndex);
        maxRef.current = currentIndex;
        document.title = `Day ${payload.day} · ${payload.title} · AI Engineer 60`;
      } catch (err) {
        if (err instanceof ApiError && err.status === 403) {
          setLocked(true);
          setLoadError(err.detail);
        } else if (err instanceof ApiError && err.status === 404) {
          setLoadError(err.detail);
        } else {
          setLoadError(errorMessage(err));
        }
      } finally {
        setLoading(false);
      }
    },
    [day],
  );

  useEffect(() => {
    void load();
    return () => {
      document.title = "AI Engineer 60";
    };
  }, [load]);

  /* Reading position + heartbeat */
  useEffect(() => {
    if (!lesson) return;
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const index = Number((entry.target as HTMLElement).dataset.sectionIndex ?? 0);
          setActiveSection(index);
          activeRef.current = index;
          setMaxSection((current) => {
            const next = Math.max(current, index);
            maxRef.current = next;
            return next;
          });
        });
      },
      { rootMargin: "-20% 0px -62% 0px", threshold: 0 },
    );
    document.querySelectorAll("[data-lesson-section]").forEach((element) => observer.observe(element));
    return () => observer.disconnect();
  }, [lesson]);

  useEffect(() => {
    if (!lesson) return;
    let stopped = false;
    const send = async () => {
      if (stopped || document.visibilityState !== "visible") return;
      const section = lesson.sections[activeRef.current];
      const pct = Math.min(99, Math.round(((maxRef.current + 1) / Math.max(1, lesson.sections.length)) * 100));
      try {
        await api.post(`/lessons/${lesson.day}/heartbeat`, {
          seconds: 30,
          section: section?.kind ?? null,
          progress_pct: pct,
        });
      } catch {
        /* heartbeats are best-effort */
      }
    };
    const timer = window.setInterval(send, 30000);
    return () => {
      stopped = true;
      window.clearInterval(timer);
    };
  }, [lesson]);

  const attemptedChecks = useMemo(() => {
    if (!lesson) return 0;
    return lesson.question_activity.filter((row) => row.answered).length;
  }, [lesson]);

  const requiredChecks = lesson ? Math.min(3, lesson.questions.length) : 3;
  const checksReady = attemptedChecks >= requiredChecks;

  const runInline = async (code: string, key: string) => {
    if (runKey) return;
    setRunKey(key);
    setRunError((current) => ({ ...current, [key]: "" }));
    try {
      const result = await api.post<RunResult>("/code/run", { code, lesson_day: day });
      setRunResult((current) => ({ ...current, [key]: result }));
    } catch (err) {
      setRunError((current) => ({ ...current, [key]: errorMessage(err) }));
    } finally {
      setRunKey(null);
    }
  };

  const openDaily = () => {
    setDailyAnswers({});
    setDailyResult(null);
    dailyStarted.current = Date.now();
    setDailyOpen(true);
  };

  const submitDaily = async () => {
    if (!lesson) return;
    const answers = Object.entries(dailyAnswers)
      .filter(([questionId, value]) => {
        const question = lesson.questions.find((item) => item.id === Number(questionId));
        return question ? isAnswered(question, value) : false;
      })
      .map(([questionId, answer]) => ({ question_id: Number(questionId), answer }));
    if (!answers.length) {
      toast.info("Answer at least one question", "The check needs your reasoning before it can grade you.");
      return;
    }
    setDailySubmitting(true);
    try {
      const result = await api.post<any>(`/lessons/${day}/submit`, {
        answers,
        time_taken_seconds: Math.max(0, Math.round((Date.now() - dailyStarted.current) / 1000)),
      });
      setDailyResult(result);
      if (result.passed) {
        toast.xp("Daily check passed", result.xp_awarded ? `+${result.xp_awarded} XP` : `${result.accuracy}% accuracy`);
      } else {
        toast.info("Not at mastery yet", "Read the explanations and retake the check.");
      }
      await load(true);
      void refresh();
    } catch (err) {
      toast.error("Could not submit the check", errorMessage(err));
    } finally {
      setDailySubmitting(false);
    }
  };

  const completeLesson = async () => {
    if (!lesson) return;
    setCompleting(true);
    try {
      const result = await api.post<any>(`/lessons/${day}/complete`);
      setCompleteResult(result);
      setCompleteOpen(true);
      toast.success(result.message || "Lesson complete", `${result.xp_awarded ? `+${result.xp_awarded} XP` : "Progress saved"}`);
      await load(true);
      void refresh();
    } catch (err) {
      toast.error("Could not complete the lesson", errorMessage(err));
    } finally {
      setCompleting(false);
    }
  };

  const onAnswered = (questionId: number, response: any) => {
    setLesson((current) => {
      if (!current) return current;
      const existing = current.question_activity.find((row) => row.question_id === questionId);
      const nextRow = {
        question_id: questionId,
        answered: true,
        correct: Boolean(response.correct),
        attempts: (existing?.attempts ?? 0) + 1,
      };
      return {
        ...current,
        question_activity: existing
          ? current.question_activity.map((row) => (row.question_id === questionId ? nextRow : row))
          : [...current.question_activity, nextRow],
      };
    });
    if (response.correct) void refresh();
  };

  if (loading) return <PageSkeleton />;

  if (!lesson) {
    if (locked) {
      return (
        <div className="mx-auto max-w-2xl py-10">
          <Card className="overflow-hidden p-8 text-center">
            <span className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl border border-amber-400/25 bg-amber-400/10 text-amber-200">
              <Lock className="h-6 w-6" />
            </span>
            <h1 className="mt-4 text-xl font-semibold text-white">Day {day} is still locked</h1>
            <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-400">{loadError}</p>
            <div className="mt-6 flex flex-wrap justify-center gap-2">
              <LinkButton to={`/lesson/${Math.max(1, day - 1)}`} variant="primary" icon={<ArrowLeft className="h-4 w-4" />}>
                Go to Day {Math.max(1, day - 1)}
              </LinkButton>
              <LinkButton to="/curriculum" variant="secondary">
                Back to the curriculum
              </LinkButton>
            </div>
          </Card>
        </div>
      );
    }
    return (
      <EmptyState
        icon={<BookOpen className="h-6 w-6" />}
        title="This lesson could not load"
        description={loadError ?? "The study day may not exist yet."}
        action={
          <div className="flex gap-2">
            <Button variant="primary" onClick={() => load()}>
              Retry
            </Button>
            <LinkButton to="/curriculum" variant="secondary">
              Curriculum
            </LinkButton>
          </div>
        }
      />
    );
  }

  const meta = sectionMeta(lesson.sections[activeSection]?.kind ?? "concept");
  const scrollToSection = (index: number) => {
    document.getElementById(`section-${index}`)?.scrollIntoView({ behavior: "smooth", block: "start" });
  };
  const completed = lesson.progress.status === "completed";

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
        <Link to="/curriculum" className="flex items-center gap-1 hover:text-white">
          <ArrowLeft className="h-3 w-3" /> Curriculum
        </Link>
        <ChevronRight className="h-3 w-3 text-slate-700" />
        <span>Week {lesson.week}</span>
        <ChevronRight className="h-3 w-3 text-slate-700" />
        <span className="text-slate-300">Day {lesson.day}</span>
      </div>

      <Card className="relative overflow-hidden p-0">
        <div className="pointer-events-none absolute -right-16 -top-20 h-64 w-64 rounded-full bg-accent/15 blur-[70px]" />
        <div className="relative grid gap-0 lg:grid-cols-[1.6fr_0.7fr]">
          <div className="p-5 sm:p-6">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="accent" dot>
                Day {lesson.day} · Week {lesson.week}
              </Badge>
              <Badge tone={completed ? "success" : "neutral"}>{completed ? "Completed" : lesson.status === "in_progress" ? "In progress" : "Available"}</Badge>
              <span className="text-[10px] text-slate-500">{formatDate(lesson.study_date, { weekday: "short" })}</span>
              {lesson.daily_check?.passed ? <Badge tone="mint"><Check className="h-3 w-3" /> Check passed</Badge> : null}
            </div>
            <h1 className="mt-3 text-balance text-[25px] font-semibold leading-tight tracking-[-0.02em] text-white sm:text-[30px]">
              {lesson.title}
            </h1>
            <p className="mt-2 max-w-2xl text-[13px] leading-6 text-slate-400">{lesson.goal}</p>
            <div className="mt-4 flex flex-wrap items-center gap-4 text-[11px] text-slate-500">
              <span className="flex items-center gap-1.5"><Clock3 className="h-3.5 w-3.5" /> {lesson.estimated_minutes} min</span>
              <span className="flex items-center gap-1.5"><Layers className="h-3.5 w-3.5" /> {lesson.sections.length} sections</span>
              <span className="flex items-center gap-1.5"><ListChecks className="h-3.5 w-3.5" /> {lesson.questions.length} checks</span>
              <span className="flex items-center gap-1.5"><Terminal className="h-3.5 w-3.5" /> {formatSeconds(lesson.progress.time_spent_seconds)} studied</span>
            </div>
            <div className="mt-5 flex flex-wrap gap-2">
              <Button
                variant="primary"
                size="sm"
                icon={<Sparkles className="h-3.5 w-3.5" />}
                onClick={() => openTutor({ lessonDay: lesson.day, prompt: `I am starting Day ${lesson.day}: ${lesson.title}. Give me a one-minute orienting explanation, then ask me one question to check my starting point.`, contextLabel: `Day ${lesson.day}` })}
              >
                Ask Maya
              </Button>
              <Button variant="secondary" size="sm" icon={<Flag className="h-3.5 w-3.5" />} onClick={openDaily}>
                {lesson.daily_check ? "Retake daily check" : "Daily knowledge check"}
              </Button>
              <LinkButton to={`/lab?day=${lesson.day}`} variant="ghost" size="sm" icon={<Code2 className="h-3.5 w-3.5" />}>
                Practice lab
              </LinkButton>
            </div>
          </div>

          <div className="border-t border-white/[0.06] bg-white/[0.018] p-5 sm:p-6 lg:border-l lg:border-t-0">
            <div className="flex items-center justify-between">
              <p className="eyebrow">Lesson progress</p>
              <Badge tone={completed ? "success" : "accent"}>{completed ? 100 : Math.max(lesson.progress.progress_pct, Math.round(((maxSection + 1) / Math.max(1, lesson.sections.length)) * 100))}%</Badge>
            </div>
            <Progress
              value={completed ? 100 : Math.max(lesson.progress.progress_pct, Math.round(((maxSection + 1) / Math.max(1, lesson.sections.length)) * 100))}
              className="mt-2.5"
            />
            <div className="mt-4 space-y-2 text-[10.5px] text-slate-500">
              <div className="flex items-center justify-between">
                <span>Reading position</span>
                <span className="text-slate-300">{meta.label}</span>
              </div>
              <div className="flex items-center justify-between">
                <span>Checks attempted</span>
                <span className={cx(checksReady ? "text-emerald-300" : "text-slate-300")}>{attemptedChecks}/{requiredChecks} required</span>
              </div>
              <div className="flex items-center justify-between">
                <span>Daily check</span>
                <span className={lesson.daily_check?.passed ? "text-emerald-300" : "text-slate-300"}>
                  {lesson.daily_check ? `${lesson.daily_check.accuracy}%` : "not taken"}
                </span>
              </div>
            </div>
            <div className="mt-4 rounded-xl border border-white/[0.06] bg-white/[0.025] p-3">
              <p className="text-[9.5px] uppercase tracking-[0.14em] text-slate-500">Learning objectives</p>
              <ul className="mt-2 space-y-1.5">
                {lesson.objectives.slice(0, 4).map((objective) => (
                  <li key={objective} className="flex items-start gap-1.5 text-[10.5px] leading-4 text-slate-400">
                    <Target className="mt-0.5 h-3 w-3 shrink-0 text-mint" /> {objective}
                  </li>
                ))}
              </ul>
            </div>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {lesson.skills.map((skill) => (
                <span key={skill} className="chip px-2 py-0.5 text-[9.5px]">{skill}</span>
              ))}
            </div>
          </div>
        </div>
      </Card>

      <div className="grid gap-5 lg:grid-cols-[250px_1fr]">
        {/* Sticky section rail */}
        <aside className="hidden lg:block">
          <div className="sticky top-24 space-y-3">
            <Card className="p-2.5">
              <p className="px-2 pb-1.5 pt-1 text-[9px] font-semibold uppercase tracking-[0.18em] text-slate-500">Lesson map</p>
              <div className="space-y-0.5">
                {lesson.sections.map((section, index) => {
                  const info = sectionMeta(section.kind);
                  const Icon = info.icon;
                  const active = activeSection === index;
                  return (
                    <button
                      key={section.id}
                      onClick={() => scrollToSection(index)}
                      className={cx(
                        "flex w-full items-center gap-2.5 rounded-xl px-2 py-2 text-left transition",
                        active ? "bg-white/[0.07] text-white" : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-200",
                      )}
                    >
                      <span className={cx("flex h-6 w-6 shrink-0 items-center justify-center rounded-lg border", info.tone)}>
                        <Icon className="h-3 w-3" />
                      </span>
                      <span className="min-w-0 flex-1 truncate text-[11px] font-medium">{section.title}</span>
                      <span className="text-[9px] text-slate-600">{section.est_minutes}m</span>
                    </button>
                  );
                })}
              </div>
            </Card>

            <Card className="p-3.5">
              <p className="text-[9px] font-semibold uppercase tracking-[0.18em] text-slate-500">Understanding checks</p>
              <div className="mt-2.5 space-y-1.5">
                {lesson.questions.map((question, index) => {
                  const activity = lesson.question_activity.find((row) => row.question_id === question.id);
                  const anchorIndex = Math.max(0, question.anchor_order - 1);
                  return (
                    <button
                      key={question.id}
                      onClick={() => scrollToSection(anchorIndex)}
                      className="flex w-full items-center gap-2 rounded-lg px-1.5 py-1 text-left text-[10.5px] text-slate-400 transition hover:text-white"
                    >
                      <span
                        className={cx(
                          "flex h-4.5 w-4.5 h-[18px] w-[18px] shrink-0 items-center justify-center rounded-full border text-[8px] font-bold",
                          activity?.correct
                            ? "border-emerald-400/40 bg-emerald-400/15 text-emerald-300"
                            : activity?.answered
                              ? "border-amber-400/35 bg-amber-400/10 text-amber-200"
                              : "border-white/15 text-slate-600",
                        )}
                      >
                        {activity?.correct ? <Check className="h-2.5 w-2.5" /> : index + 1}
                      </span>
                      <span className="truncate">{question.concept}</span>
                    </button>
                  );
                })}
              </div>
            </Card>
          </div>
        </aside>

        {/* Content */}
        <div className="min-w-0 space-y-4">
          {lesson.sections.map((section, index) => {
            const info = sectionMeta(section.kind);
            const Icon = info.icon;
            const anchored = lesson.questions.filter((question) => question.anchor_order === section.order_index + 1);
            const key = `section-${section.id}`;
            return (
              <div key={section.id} className="space-y-4">
                <Card
                  id={`section-${index}`}
                  data-lesson-section
                  data-section-index={index}
                  className="scroll-mt-24 overflow-hidden"
                >
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.06] px-4 py-3 sm:px-5">
                    <div className="flex items-center gap-2.5">
                      <span className={cx("flex h-8 w-8 items-center justify-center rounded-xl border", info.tone)}>
                        <Icon className="h-4 w-4" />
                      </span>
                      <div>
                        <p className="text-[9px] font-semibold uppercase tracking-[0.18em] text-slate-500">
                          Section {index + 1} · {info.label}
                        </p>
                        <h2 className="text-[15px] font-semibold tracking-tight text-white">{section.title}</h2>
                      </div>
                    </div>
                    <span className="flex items-center gap-1 text-[10px] text-slate-500">
                      <Clock3 className="h-3 w-3" /> {section.est_minutes} min
                    </span>
                  </div>
                  <div className="px-4 py-4 sm:px-5 sm:py-5">
                    <Markdown content={section.body} onRunCode={(code) => runInline(code, key)} />
                    {section.code ? (
                      <div className="mt-4">
                        <CodeBlock
                          code={section.code}
                          language={section.language || "python"}
                          output={section.output}
                          onRun={(code) => runInline(code, key)}
                          title={`${lesson.title} · ${section.title}`}
                        />
                      </div>
                    ) : null}
                    {runResult[key] || runError[key] || runKey === key ? (
                      <div className="mt-3">
                        <OutputConsole
                          result={runResult[key] ?? null}
                          running={runKey === key}
                          error={runError[key] || null}
                          onClear={() =>
                            setRunResult((current) => {
                              const next = { ...current };
                              delete next[key];
                              return next;
                            })
                          }
                        />
                      </div>
                    ) : null}
                  </div>
                </Card>

                {anchored.map((question) => (
                  <div key={question.id} id={`check-${question.id}`} className="scroll-mt-24">
                    <LessonQuestionCard
                      question={question}
                      day={lesson.day}
                      index={lesson.questions.findIndex((item) => item.id === question.id)}
                      activity={lesson.question_activity.find((row) => row.question_id === question.id)}
                      onAnswered={(response) => onAnswered(question.id, response)}
                    />
                  </div>
                ))}
              </div>
            );
          })}

          {/* Daily check + completion */}
          <div className="grid gap-4 md:grid-cols-2">
            <Card className="flex flex-col justify-between p-4 sm:p-5">
              <div>
                <div className="flex items-center justify-between">
                  <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-accent/25 bg-accent/10 text-accent">
                    <ListChecks className="h-4 w-4" />
                  </span>
                  {lesson.daily_check ? (
                    <Badge tone={lesson.daily_check.passed ? "success" : "warn"}>{lesson.daily_check.passed ? "Passed" : "Retake"}</Badge>
                  ) : (
                    <Badge tone="neutral">Not taken</Badge>
                  )}
                </div>
                <h3 className="mt-3 text-sm font-semibold text-white">Daily knowledge check</h3>
                <p className="mt-1 text-[11px] leading-5 text-slate-400">
                  All {lesson.questions.length} questions in one pass. 75% is mastery. Retakes are unlimited and
                  explanations unlock only after submission.
                </p>
                {lesson.daily_check ? (
                  <div className="mt-3 rounded-xl border border-white/[0.06] bg-white/[0.025] p-2.5 text-[10.5px] text-slate-400">
                    <div className="flex items-center justify-between">
                      <span>Best attempt</span>
                      <span className={lesson.daily_check.passed ? "text-emerald-300" : "text-amber-200"}>
                        {lesson.daily_check.score}/{lesson.daily_check.max_score} · {lesson.daily_check.accuracy}%
                      </span>
                    </div>
                    {lesson.daily_check.weak_topics.length ? (
                      <p className="mt-1.5 text-[10px] text-amber-200/80">Repair: {lesson.daily_check.weak_topics.join(", ")}</p>
                    ) : null}
                  </div>
                ) : null}
              </div>
              <Button variant="secondary" size="sm" className="mt-4 w-full" onClick={openDaily}>
                {lesson.daily_check ? "Retake the check" : "Start the check"}
              </Button>
            </Card>

            <Card className={cx("flex flex-col justify-between p-4 sm:p-5", completed && "border-emerald-400/20")}>
              <div>
                <div className="flex items-center justify-between">
                  <span className={cx("flex h-9 w-9 items-center justify-center rounded-xl border", completed ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300" : "border-mint/25 bg-mint/10 text-mint")}>
                    {completed ? <CheckCircle2 className="h-4 w-4" /> : <Trophy className="h-4 w-4" />}
                  </span>
                  <Badge tone={completed ? "success" : checksReady ? "mint" : "warn"}>
                    {completed ? "Complete" : checksReady ? "Ready" : `${attemptedChecks}/${requiredChecks} checks`}
                  </Badge>
                </div>
                <h3 className="mt-3 text-sm font-semibold text-white">{completed ? "Day complete" : "Mark this day complete"}</h3>
                <p className="mt-1 text-[11px] leading-5 text-slate-400">
                  {completed
                    ? "Your progress and XP are saved. Continue to the next unlocked study day."
                    : `Answer at least ${requiredChecks} understanding checks, then complete the day to unlock Day ${lesson.navigation.next ?? "—"}.`}
                </p>
                {!completed ? (
                  <div className="mt-3 flex items-center gap-2">
                    <Progress value={(attemptedChecks / requiredChecks) * 100} className="flex-1" height="h-1.5" />
                    <span className="text-[10px] text-slate-500">{attemptedChecks}/{requiredChecks}</span>
                  </div>
                ) : null}
              </div>
              <Button
                variant={completed ? "secondary" : "primary"}
                size="sm"
                className="mt-4 w-full"
                loading={completing}
                disabled={!completed && !checksReady}
                icon={completed ? <RefreshCw className="h-3.5 w-3.5" /> : <Check className="h-3.5 w-3.5" />}
                onClick={completeLesson}
              >
                {completed ? "Review complete" : "Complete Day " + lesson.day}
              </Button>
            </Card>
          </div>

          {/* Prev / next */}
          <div className="flex flex-col items-stretch justify-between gap-2 sm:flex-row">
            {lesson.navigation.previous ? (
              <LinkButton to={`/lesson/${lesson.navigation.previous}`} variant="secondary" size="sm" icon={<ArrowLeft className="h-3.5 w-3.5" />}>
                Day {lesson.navigation.previous}
              </LinkButton>
            ) : (
              <span />
            )}
            {lesson.navigation.next ? (
              <LinkButton
                to={`/lesson/${lesson.navigation.next}`}
                variant={completed || lesson.navigation.next_unlocked ? "primary" : "secondary"}
                size="sm"
                className={cx(!completed && !lesson.navigation.next_unlocked && "pointer-events-none opacity-45")}
              >
                {lesson.navigation.next_unlocked || completed ? `Next: Day ${lesson.navigation.next}` : `Day ${lesson.navigation.next} locked`}
                <ArrowRight className="h-3.5 w-3.5" />
              </LinkButton>
            ) : (
              <LinkButton to="/projects" variant="primary" size="sm">
                Open the capstone <ArrowRight className="h-3.5 w-3.5" />
              </LinkButton>
            )}
          </div>
        </div>
      </div>

      {/* Daily check modal */}
      <Modal
        open={dailyOpen}
        onClose={() => setDailyOpen(false)}
        title={dailyResult ? (dailyResult.passed ? "Daily check passed" : "Review and retake") : `Day ${lesson.day} knowledge check`}
        description={
          dailyResult
            ? `${dailyResult.score}/${dailyResult.max_score} correct · ${dailyResult.accuracy}%`
            : `${lesson.questions.length} questions · 75% to pass · explanations unlock after submission`
        }
        size="lg"
        footer={
          dailyResult ? (
            <div className="flex flex-wrap justify-end gap-2">
              <Button variant="secondary" onClick={() => setDailyOpen(false)}>Close</Button>
              <Button
                variant="primary"
                icon={<RefreshCw className="h-3.5 w-3.5" />}
                onClick={() => {
                  setDailyResult(null);
                  setDailyAnswers({});
                  dailyStarted.current = Date.now();
                }}
              >
                Retake
              </Button>
            </div>
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-[10px] text-slate-500">Unanswered questions count as incorrect.</span>
              <Button variant="primary" loading={dailySubmitting} onClick={submitDaily}>
                Submit check
              </Button>
            </div>
          )
        }
      >
        {dailyResult ? (
          <div className="space-y-3">
            <div className={cx("rounded-2xl border p-4", dailyResult.passed ? "border-emerald-400/25 bg-emerald-400/[0.06]" : "border-rose-400/20 bg-rose-400/[0.05]")}>
              <div className="flex items-center justify-between gap-2">
                <p className={cx("flex items-center gap-1.5 text-sm font-semibold", dailyResult.passed ? "text-emerald-300" : "text-rose-200")}>
                  {dailyResult.passed ? <CheckCircle2 className="h-4 w-4" /> : <AlertTriangle className="h-4 w-4" />}
                  {dailyResult.passed ? "Mastery reached" : "Not at mastery yet"}
                </p>
                {dailyResult.xp_awarded ? <Badge tone="accent">+{dailyResult.xp_awarded} XP</Badge> : null}
              </div>
              <p className="mt-1.5 text-[11.5px] leading-5 text-slate-300">{dailyResult.feedback}</p>
              {dailyResult.weak_topics?.length ? (
                <p className="mt-2 text-[10.5px] text-amber-200/80">Repair focus: {dailyResult.weak_topics.join(", ")}</p>
              ) : null}
            </div>
            {lesson.questions.map((question, index) => {
              const row = dailyResult.questions?.find((item: any) => item.question_id === question.id);
              return (
                <div key={question.id} className="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-3.5">
                  <div className="flex items-start justify-between gap-3">
                    <p className="text-[12px] leading-5 text-slate-200">
                      <span className="mr-1.5 font-mono text-[10px] text-slate-500">{index + 1}.</span>
                      {question.prompt}
                    </p>
                    <Badge tone={row?.correct ? "success" : row?.answered ? "danger" : "neutral"}>
                      {row?.correct ? "Correct" : row?.answered ? "Incorrect" : "Skipped"}
                    </Badge>
                  </div>
                  {row ? (
                    <div className="mt-2 space-y-1 text-[10.5px] leading-5">
                      {!row.correct && question.options[row.correct_index] ? (
                        <p className="text-emerald-300/80">Correct answer: {question.options[row.correct_index]}</p>
                      ) : null}
                      {!row.correct && row.accepted_answer ? (
                        <p className="text-emerald-300/80">Accepted answer: {Array.isArray(row.accepted_answer) ? row.accepted_answer.join(" / ") : row.accepted_answer}</p>
                      ) : null}
                      <p className="text-slate-400">{row.explanation}</p>
                      {!row.correct && row.misconception ? <p className="text-amber-200/75">Watch out: {row.misconception}</p> : null}
                    </div>
                  ) : null}
                </div>
              );
            })}
          </div>
        ) : (
          <div className="space-y-3">
            {lesson.questions.map((question, index) => (
              <AssessmentQuestionCard
                key={question.id}
                question={question}
                index={index}
                value={dailyAnswers[question.id]}
                onChange={(value) => setDailyAnswers((current) => ({ ...current, [question.id]: value }))}
              />
            ))}
          </div>
        )}
      </Modal>

      {/* Completion modal */}
      <Modal
        open={completeOpen}
        onClose={() => setCompleteOpen(false)}
        title="Day complete"
        description={completeResult?.message}
        size="sm"
        footer={
          <div className="flex flex-wrap justify-end gap-2">
            <Button variant="secondary" onClick={() => setCompleteOpen(false)}>Stay here</Button>
            {completeResult?.next_day ? (
              <Button
                variant="primary"
                onClick={() => {
                  setCompleteOpen(false);
                  navigate(`/lesson/${completeResult.next_day}`);
                }}
              >
                Day {completeResult.next_day} <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            ) : (
              <Button variant="primary" onClick={() => navigate("/projects")}>
                Open capstone <ArrowRight className="h-3.5 w-3.5" />
              </Button>
            )}
          </div>
        }
      >
        <div className="text-center">
          <span className="mx-auto flex h-16 w-16 items-center justify-center rounded-3xl border border-emerald-400/25 bg-emerald-400/10 text-emerald-300">
            <CheckCircle2 className="h-8 w-8" />
          </span>
          <p className="mt-4 text-[13px] text-slate-300">{completeResult?.message}</p>
          {completeResult?.xp_awarded ? (
            <div className="mt-3 inline-flex items-center gap-2 rounded-full border border-accent/25 bg-accent/10 px-3 py-1.5 text-xs font-semibold text-[#c7bfff]">
              <Sparkles className="h-3.5 w-3.5" /> +{completeResult.xp_awarded} XP
            </div>
          ) : null}
          {completeResult?.new_achievements?.length ? (
            <div className="mt-4 space-y-2 text-left">
              {completeResult.new_achievements.map((achievement: any) => (
                <div key={achievement.slug} className="flex items-center gap-2 rounded-xl border border-amber-400/20 bg-amber-400/[0.06] px-3 py-2">
                  <Trophy className="h-4 w-4 text-amber-300" />
                  <span className="text-[11.5px] text-amber-100">{achievement.title}</span>
                  <Badge tone="warn" className="ml-auto capitalize">{achievement.tier}</Badge>
                </div>
              ))}
            </div>
          ) : null}
        </div>
      </Modal>

      {/* Mobile section chips */}
      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-white/10 bg-[#080b13]/92 px-3 py-2 backdrop-blur-xl lg:hidden">
        <div className="no-scrollbar flex items-center gap-1.5 overflow-x-auto">
          <span className="flex shrink-0 items-center gap-1 text-[9px] uppercase tracking-[0.12em] text-slate-500">
            <BookOpen className="h-3 w-3" /> {activeSection + 1}/{lesson.sections.length}
          </span>
          {lesson.sections.map((section, index) => {
            const info = sectionMeta(section.kind);
            const Icon = info.icon;
            return (
              <button
                key={section.id}
                onClick={() => scrollToSection(index)}
                className={cx(
                  "flex shrink-0 items-center gap-1 rounded-full border px-2 py-1 text-[9.5px]",
                  activeSection === index ? "border-accent/30 bg-accent/15 text-white" : "border-white/10 bg-white/[0.04] text-slate-400",
                )}
              >
                <Icon className="h-2.5 w-2.5" /> {info.label}
              </button>
            );
          })}
        </div>
      </div>
      <div className="h-12 lg:hidden" />
    </div>
  );
}
