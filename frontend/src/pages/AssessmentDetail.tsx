import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Check,
  CheckCircle2,
  Clock3,
  Code2,
  Flag,
  Layers,
  ListChecks,
  Lock,
  RefreshCw,
  RotateCcw,
  Send,
  Target,
  Timer,
  Trophy,
  X,
} from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime } from "../lib/format";
import type { Assessment, Question } from "../types";
import type { AnswerValue } from "../components/QuestionCard";
import { AssessmentQuestionCard, isAnswered } from "../components/QuestionCard";
import { Badge, Button, Card, EmptyState, LinkButton, Modal, PageSkeleton, Progress } from "../components/ui";
import { useToast } from "../context/Toast";
import { useAuth } from "../context/Auth";

type Phase = "intro" | "active" | "result";

interface StartPayload extends Assessment {
  started_at?: string;
  deadline?: string;
}

function clock(total: number): string {
  const seconds = Math.max(0, total);
  const minutes = Math.floor(seconds / 60);
  const rest = seconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(rest).padStart(2, "0")}`;
}

export function AssessmentDetail() {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const { refresh } = useAuth();

  const [assessment, setAssessment] = useState<Assessment | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [phase, setPhase] = useState<Phase>("intro");
  const [starting, setStarting] = useState(false);
  const [answers, setAnswers] = useState<Record<number, AnswerValue>>({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [deadline, setDeadline] = useState<number | null>(null);
  const [secondsLeft, setSecondsLeft] = useState(0);
  const [expired, setExpired] = useState(false);
  const [reviewOpen, setReviewOpen] = useState(false);
  const startedRef = useRef<number>(0);

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const payload = await api.get<Assessment>(`/assessments/${slug}`);
      setAssessment(payload);
      document.title = `${payload.title} · Assessments`;
    } catch (err) {
      setLoadError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [slug]);

  useEffect(() => {
    void load();
    return () => {
      document.title = "AI Engineer 60";
    };
  }, [load]);

  const questions = assessment?.questions ?? [];
  const answeredCount = useMemo(
    () => questions.filter((question) => isAnswered(question, answers[question.id])).length,
    [questions, answers],
  );
  const minimum = Math.max(1, Math.floor(questions.length / 2));

  const submit = useCallback(
    async (auto = false) => {
      if (!assessment || submitting) return;
      const payloadAnswers = Object.entries(answers)
        .filter(([, value]) => value)
        .map(([questionId, answer]) => ({ question_id: Number(questionId), answer }));
      if (payloadAnswers.length < minimum) {
        toast.error("Answer more questions", `At least ${minimum} of ${questions.length} questions are required to submit.`);
        return;
      }
      setSubmitting(true);
      try {
        const response = await api.post<any>(`/assessments/${slug}/submit`, {
          answers: payloadAnswers,
          time_taken_seconds: Math.max(1, Math.round((Date.now() - (startedRef.current || Date.now())) / 1000)),
        });
        setResult(response);
        setPhase("result");
        setDeadline(null);
        setReviewOpen(false);
        void refresh();
        if (response.passed) toast.xp("Mastery check passed", `${response.accuracy}% · +${response.xp_awarded} XP`);
        else toast.info("Not at mastery yet", "Read every explanation, then retake without penalty.");
      } catch (err) {
        toast.error(auto ? "Automatic submission failed" : "Could not submit the assessment", errorMessage(err));
      } finally {
        setSubmitting(false);
      }
    },
    [assessment, answers, minimum, questions.length, refresh, slug, submitting, toast],
  );

  useEffect(() => {
    if (phase !== "active" || !deadline) return;
    const tick = () => {
      const remaining = Math.max(0, Math.round((deadline - Date.now()) / 1000));
      setSecondsLeft(remaining);
      if (remaining === 0) setExpired(true);
    };
    tick();
    const timer = window.setInterval(tick, 1000);
    return () => window.clearInterval(timer);
  }, [phase, deadline]);

  const start = async () => {
    setStarting(true);
    try {
      const payload = await api.post<StartPayload>(`/assessments/${slug}/start`);
      setAssessment(payload);
      setAnswers({});
      setResult(null);
      setExpired(false);
      startedRef.current = Date.now();
      const deadlineValue = payload.deadline ? new Date(payload.deadline).getTime() : Date.now() + payload.duration_minutes * 60000;
      setDeadline(deadlineValue);
      setSecondsLeft(Math.max(0, Math.round((deadlineValue - Date.now()) / 1000)));
      setPhase("active");
    } catch (err) {
      toast.error("Could not start the assessment", errorMessage(err));
    } finally {
      setStarting(false);
    }
  };

  const retake = async () => {
    setPhase("intro");
    setResult(null);
    setAnswers({});
    setExpired(false);
    await load();
  };

  if (loading) return <PageSkeleton />;
  if (!assessment) {
    return (
      <EmptyState
        icon={<Layers className="h-6 w-6" />}
        title="Assessment not found"
        description={loadError ?? "This check may have been unpublished."}
        action={<LinkButton to="/assessments" variant="primary">Back to assessments</LinkButton>}
      />
    );
  }

  const graded = new Map<number, any>(
    (result?.questions ?? []).map((row: any) => [Number(row.question_id), row]),
  );
  const timerTone = secondsLeft <= 60 ? "text-rose-300 border-rose-400/25 bg-rose-400/10" : secondsLeft <= 300 ? "text-amber-200 border-amber-400/25 bg-amber-400/10" : "text-slate-300 border-white/10 bg-white/[0.04]";

  /* ------------------------------------------------------------------ Intro */
  if (phase === "intro") {
    return (
      <div className="space-y-5">
        <div className="flex items-center justify-between gap-3">
          <button
            onClick={() => navigate("/assessments")}
            className="flex items-center gap-2 text-[11px] font-medium text-slate-400 transition hover:text-white"
          >
            <ArrowLeft className="h-3.5 w-3.5" /> All assessments
          </button>
          <Badge tone={assessment.passed ? "success" : "neutral"}>
            {assessment.passed ? "Already passed" : `Week ${assessment.week_number}`}
          </Badge>
        </div>

        <Card className="relative overflow-hidden p-0">
          <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent/20 blur-[90px]" />
          <div className="relative grid gap-0 lg:grid-cols-[1.5fr_0.8fr]">
            <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
              <p className="eyebrow">Week {assessment.week_number} · {assessment.week_title ?? "Mastery check"}</p>
              <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-[28px]">{assessment.title}</h1>
              <p className="mt-2 max-w-2xl text-[12.5px] leading-6 text-slate-400">{assessment.description}</p>
              <div className="mt-5 flex flex-wrap items-center gap-2">
                <span className="chip"><ListChecks className="h-3 w-3 text-accent" /> {questions.length} questions</span>
                <span className="chip"><Clock3 className="h-3 w-3 text-mint" /> {assessment.duration_minutes} minutes</span>
                <span className="chip"><Target className="h-3 w-3 text-warn" /> Pass at {Math.round(assessment.pass_threshold * 100)}%</span>
                {assessment.coding_problem ? <span className="chip"><Code2 className="h-3 w-3 text-mint" /> Coding required</span> : null}
              </div>
              <div className="mt-6 flex flex-wrap gap-2.5">
                <Button variant="primary" icon={<Flag className="h-4 w-4" />} onClick={start} loading={starting}>
                  {assessment.passed ? "Retake the check" : "Begin the check"}
                </Button>
                {assessment.coding_problem ? (
                  <LinkButton to={`/arena/${assessment.coding_problem.slug}`} variant="secondary" icon={<Code2 className="h-4 w-4" />}>
                    {assessment.coding_problem.solved ? "Review linked problem" : "Solve linked problem first"}
                  </LinkButton>
                ) : null}
              </div>
            </div>
            <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
              <div>
                <p className="eyebrow">Your history</p>
                <div className="mt-3 flex items-end justify-between">
                  <span className="text-[28px] font-semibold tracking-tight text-white">{assessment.best_accuracy}%</span>
                  <span className="text-[10px] text-slate-500">best score</span>
                </div>
                <Progress
                  value={assessment.best_accuracy}
                  className="mt-2"
                  barClassName={assessment.passed ? "bg-emerald-400" : undefined}
                />
                <div className="mt-3 grid grid-cols-2 gap-2 text-[10.5px]">
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                    <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Attempts</p>
                    <p className="mt-0.5 font-semibold text-white">{assessment.attempt_count}</p>
                  </div>
                  <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                    <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Last</p>
                    <p className="mt-0.5 font-semibold text-white">{assessment.last_attempt ? formatDateTime(assessment.last_attempt) : "—"}</p>
                  </div>
                </div>
              </div>
              <div className="space-y-1.5">
                {assessment.attempts.length ? (
                  assessment.attempts.slice(0, 4).map((attempt) => (
                    <div key={attempt.id} className="flex items-center justify-between text-[10px] text-slate-500">
                      <span className="flex items-center gap-1.5">
                        {attempt.passed ? <CheckCircle2 className="h-3 w-3 text-emerald-400" /> : <X className="h-3 w-3 text-rose-300" />}
                        {attempt.accuracy}%
                      </span>
                      <span>{formatDateTime(attempt.completed_at)}</span>
                    </div>
                  ))
                ) : (
                  <p className="text-[10.5px] leading-5 text-slate-500">No attempts yet. This is a low-stakes first measurement.</p>
                )}
              </div>
            </div>
          </div>
        </Card>

        <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                <ListChecks className="h-4 w-4" />
              </span>
              <h2 className="text-[14px] font-semibold text-white">How this check works</h2>
            </div>
            <div className="mt-3 space-y-2">
              {(assessment.instructions ?? []).map((line, index) => (
                <div key={index} className="flex items-start gap-2 text-[11.5px] leading-5 text-slate-300">
                  <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-white/10 bg-white/[0.04] font-mono text-[8.5px] text-slate-400">
                    {index + 1}
                  </span>
                  {line}
                </div>
              ))}
            </div>
          </Card>

          {assessment.coding_problem ? (
            <Card className="p-5">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
                  <Code2 className="h-4 w-4" />
                </span>
                <h2 className="text-[14px] font-semibold text-white">Linked coding challenge</h2>
              </div>
              <p className="mt-2 text-[13px] font-medium text-white">{assessment.coding_problem.title}</p>
              <p className="mt-1 line-clamp-3 text-[11px] leading-5 text-slate-400">{assessment.coding_problem.statement}</p>
              <div className="mt-3 flex items-center justify-between text-[10px] text-slate-500">
                <span>{assessment.coding_problem.xp_reward} XP · {assessment.coding_problem.test_count} tests</span>
                <Badge tone={assessment.coding_problem.solved ? "success" : "warn"}>
                  {assessment.coding_problem.solved ? "Accepted" : "Not accepted"}
                </Badge>
              </div>
              <LinkButton to={`/arena/${assessment.coding_problem.slug}`} variant="secondary" size="sm" className="mt-3 w-full">
                {assessment.coding_problem.solved ? "Review problem" : "Open in Arena"} <ArrowRight className="h-3 w-3" />
              </LinkButton>
            </Card>
          ) : (
            <Card className="p-5">
              <div className="flex items-center gap-2">
                <Lock className="h-4 w-4 text-slate-500" />
                <h2 className="text-[14px] font-semibold text-white">Integrity</h2>
              </div>
              <p className="mt-2 text-[11px] leading-5 text-slate-400">
                Questions are graded on the server. Explanations are withheld until submission, and every retake is recorded honestly.
              </p>
            </Card>
          )}
        </div>
      </div>
    );
  }

  /* ----------------------------------------------------------------- Active */
  if (phase === "active") {
    return (
      <div className="space-y-4">
        <Card className="sticky top-[68px] z-20 flex flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex min-w-0 items-center gap-3">
            <div className="min-w-0">
              <p className="truncate text-[13px] font-semibold text-white">{assessment.title}</p>
              <p className="text-[9.5px] text-slate-500">Week {assessment.week_number} · {questions.length} questions · 5 coding points available</p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="hidden items-center gap-1.5 text-[10px] text-slate-400 sm:flex">
              {answeredCount}/{questions.length} answered
            </span>
            <div className={cx("flex items-center gap-1.5 rounded-xl border px-2.5 py-1.5 font-mono text-[12px] font-semibold", timerTone)}>
              <Timer className="h-3.5 w-3.5" /> {clock(secondsLeft)}
            </div>
            <Button variant="primary" size="sm" onClick={() => setReviewOpen(true)} loading={submitting} icon={<Send className="h-3.5 w-3.5" />}>
              Submit
            </Button>
          </div>
        </Card>

        {expired ? (
          <div className="flex items-start gap-2 rounded-2xl border border-rose-400/20 bg-rose-400/[0.06] px-4 py-3 text-[11.5px] leading-5 text-rose-200">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
            Time is up. Submit now to record what you have. Unanswered questions score zero.
          </div>
        ) : null}

        <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_260px]">
          <div className="space-y-3">
            {questions.map((question, index) => (
              <div key={question.id} id={`question-${question.id}`}>
                <AssessmentQuestionCard
                  question={question}
                  index={index}
                  value={answers[question.id]}
                  onChange={(value) => setAnswers((current) => ({ ...current, [question.id]: value }))}
                />
              </div>
            ))}
            <Card className="flex flex-col items-start justify-between gap-3 p-4 sm:flex-row sm:items-center">
              <p className="text-[10.5px] text-slate-500">At least {minimum} answers are required. You can change answers before submitting.</p>
              <Button variant="primary" size="sm" onClick={() => setReviewOpen(true)} icon={<Send className="h-3.5 w-3.5" />}>
                Review & submit
              </Button>
            </Card>
          </div>

          <div className="space-y-3 xl:sticky xl:top-[136px] xl:self-start">
            <Card className="p-4">
              <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Question navigator</p>
              <div className="mt-2.5 grid grid-cols-5 gap-1.5">
                {questions.map((question, index) => {
                  const answered = isAnswered(question, answers[question.id]);
                  return (
                    <button
                      key={question.id}
                      onClick={() => document.getElementById(`question-${question.id}`)?.scrollIntoView({ behavior: "smooth", block: "center" })}
                      className={cx(
                        "flex h-8 items-center justify-center rounded-lg border text-[10px] font-semibold transition",
                        answered
                          ? "border-accent/35 bg-accent/15 text-white"
                          : "border-white/10 bg-white/[0.03] text-slate-500 hover:text-white",
                      )}
                      aria-label={`Question ${index + 1}${answered ? " answered" : ""}`}
                    >
                      {index + 1}
                    </button>
                  );
                })}
              </div>
              <Progress value={(answeredCount / Math.max(1, questions.length)) * 100} className="mt-3" height="h-1.5" />
              <p className="mt-1.5 text-[9.5px] text-slate-500">{answeredCount} of {questions.length} answered</p>
            </Card>

            <Card className="p-4">
              <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Rules</p>
              <ul className="mt-2 space-y-1.5 text-[10px] leading-5 text-slate-400">
                <li>• Pass at {Math.round(assessment.pass_threshold * 100)}%.</li>
                <li>• The linked coding problem must be accepted if marked required.</li>
                <li>• Explanations unlock after submission.</li>
                <li>• Retakes are unlimited.</li>
              </ul>
            </Card>

            {assessment.coding_problem ? (
              <Card className="p-4">
                <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Coding section</p>
                <p className="mt-1 text-[11.5px] font-medium text-white">{assessment.coding_problem.title}</p>
                <p className="mt-1 text-[10px] leading-5 text-slate-500">
                  {assessment.coding_problem.solved ? "An accepted submission already counts." : "Submit an accepted solution in the Arena before or after this check."}
                </p>
                <LinkButton to={`/arena/${assessment.coding_problem.slug}`} size="sm" variant="secondary" className="mt-2 w-full">
                  Open Arena
                </LinkButton>
              </Card>
            ) : null}
          </div>
        </div>

        <Modal
          open={reviewOpen}
          onClose={() => setReviewOpen(false)}
          title="Submit assessment?"
          description="Unanswered questions score zero. Explanations appear immediately after grading."
          size="sm"
          footer={
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setReviewOpen(false)}>Keep working</Button>
              <Button
                variant="primary"
                size="sm"
                onClick={() => submit()}
                loading={submitting}
                disabled={answeredCount < minimum}
                icon={<Send className="h-3.5 w-3.5" />}
              >
                Submit for grading
              </Button>
            </div>
          }
        >
          <div className="grid grid-cols-2 gap-2">
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
              <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Answered</p>
              <p className="mt-1 text-xl font-semibold text-white">{answeredCount}<span className="text-sm text-slate-500">/{questions.length}</span></p>
            </div>
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
              <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Time left</p>
              <p className="mt-1 text-xl font-semibold text-white">{clock(secondsLeft)}</p>
            </div>
          </div>
          {answeredCount < minimum ? (
            <p className="mt-3 rounded-xl border border-amber-400/20 bg-amber-400/[0.06] px-3 py-2 text-[10.5px] leading-5 text-amber-200">
              Answer at least {minimum} questions before submitting.
            </p>
          ) : null}
          {questions.filter((question) => !isAnswered(question, answers[question.id])).length ? (
            <p className="mt-3 text-[10.5px] leading-5 text-slate-400">
              Unanswered: {questions
                .map((question, index) => (!isAnswered(question, answers[question.id]) ? index + 1 : null))
                .filter(Boolean)
                .join(", ")}
            </p>
          ) : null}
        </Modal>
      </div>
    );
  }

  /* ----------------------------------------------------------------- Result */
  const passed = Boolean(result?.passed);
  const weak: string[] = result?.weak_topics ?? [];
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          onClick={() => navigate("/assessments")}
          className="flex items-center gap-2 text-[11px] font-medium text-slate-400 transition hover:text-white"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> All assessments
        </button>
        <div className="flex items-center gap-2">
          <Button variant="secondary" size="sm" icon={<RotateCcw className="h-3.5 w-3.5" />} onClick={retake}>
            Retake
          </Button>
          <LinkButton to="/analytics" variant="ghost" size="sm">View analytics</LinkButton>
        </div>
      </div>

      <Card className={cx("relative overflow-hidden p-0", passed ? "border-emerald-400/25" : "border-amber-400/20")}>
        <div className={cx("pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full blur-[90px]", passed ? "bg-emerald-400/15" : "bg-amber-400/10")} />
        <div className="relative grid gap-0 lg:grid-cols-[1.5fr_0.8fr]">
          <div className="p-5 sm:p-7 lg:border-r lg:border-white/[0.06]">
            <Badge tone={passed ? "success" : "warn"} dot>{passed ? "Mastery achieved" : "Retake recommended"}</Badge>
            <h1 className="mt-3 text-2xl font-semibold tracking-tight text-white sm:text-3xl">
              {passed ? "This week's skills are holding." : "Not at mastery yet — and that is useful data."}
            </h1>
            <p className="mt-2 max-w-2xl text-[12.5px] leading-6 text-slate-300">{result?.feedback}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {result?.xp_awarded ? <span className="chip border-accent/25 bg-accent/10 text-[#c7bfff]">+{result.xp_awarded} XP</span> : null}
              <span className="chip">Concept {result?.concept_score}/{result?.concept_total}</span>
              {assessment.coding_problem ? (
                <span className="chip">
                  Coding {result?.coding_points}/5 {result?.coding_accepted ? "· accepted" : "· not accepted"}
                </span>
              ) : null}
              <span className="chip">{Math.round((result?.time_taken_seconds ?? 0) / 60) || "—"} min spent</span>
            </div>
            {weak.length ? (
              <div className="mt-4 rounded-2xl border border-rose-400/15 bg-rose-400/[0.05] p-3.5">
                <p className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-rose-200">
                  <Target className="h-3 w-3" /> Repair focus
                </p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {weak.map((topic) => (
                    <span key={topic} className="rounded-full border border-rose-400/20 bg-rose-400/10 px-2 py-0.5 text-[10px] text-rose-200/90">{topic}</span>
                  ))}
                </div>
              </div>
            ) : null}
            <div className="mt-5 flex flex-wrap gap-2.5">
              {!passed ? (
                <Button variant="primary" size="sm" onClick={start} loading={starting} icon={<RefreshCw className="h-3.5 w-3.5" />}>
                  Retake now
                </Button>
              ) : (
                <LinkButton to="/assessments" variant="primary" size="sm">
                  Next week's check <ArrowRight className="h-3.5 w-3.5" />
                </LinkButton>
              )}
              {assessment.coding_problem && !result?.coding_accepted ? (
                <LinkButton to={`/arena/${assessment.coding_problem.slug}`} variant="secondary" size="sm" icon={<Code2 className="h-3.5 w-3.5" />}>
                  Solve the linked problem
                </LinkButton>
              ) : null}
            </div>
          </div>
          <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
            <div>
              <p className="eyebrow">Final score</p>
              <p className="mt-1 text-[34px] font-semibold tracking-tight text-white">
                {result?.score}<span className="text-lg text-slate-500">/{result?.max_score}</span>
              </p>
              <Progress
                value={result?.accuracy ?? 0}
                className="mt-2"
                barClassName={passed ? "bg-emerald-400" : "bg-amber-400"}
              />
              <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                <span>{result?.accuracy}% accuracy</span>
                <span>Threshold {Math.round(assessment.pass_threshold * 100)}%</span>
              </div>
            </div>
            <div className="space-y-1.5 text-[10.5px] text-slate-500">
              <div className="flex items-center justify-between"><span>Attempt</span><span className="text-slate-300">#{assessment.attempt_count + 1}</span></div>
              <div className="flex items-center justify-between"><span>Correct</span><span className="text-slate-300">{result?.questions?.filter((row: any) => row.correct).length ?? 0}/{result?.questions?.length ?? questions.length}</span></div>
              <div className="flex items-center justify-between"><span>Completed</span><span className="text-slate-300">just now</span></div>
            </div>
            {result?.new_achievements?.length ? (
              <div className="rounded-xl border border-accent/20 bg-accent/[0.07] px-3 py-2">
                <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">New achievement</p>
                <p className="mt-0.5 text-[11px] font-semibold text-white">{result.new_achievements[0].title}</p>
              </div>
            ) : null}
          </div>
        </div>
      </Card>

      <Card className="p-5">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
              <Trophy className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Question review</h2>
              <p className="text-[10px] text-slate-500">Every explanation is now unlocked.</p>
            </div>
          </div>
          <Badge tone="neutral">{answeredCount}/{questions.length} answered</Badge>
        </div>
        <div className="mt-4 space-y-3">
          {questions.map((question: Question, index: number) => (
            <AssessmentQuestionCard
              key={question.id}
              question={question}
              index={index}
              value={answers[question.id]}
              onChange={() => undefined}
              result={graded.get(question.id)}
            />
          ))}
        </div>
      </Card>
    </div>
  );
}
