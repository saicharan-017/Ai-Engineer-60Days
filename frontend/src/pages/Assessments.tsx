import { useCallback, useEffect, useState } from "react";
import {
  ArrowRight,
  Check,
  ClipboardCheck,
  Clock3,
  Code2,
  History,
  RefreshCw,
  RotateCcw,
  Target,
  Trophy,
} from "lucide-react";
import { Link } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime } from "../lib/format";
import type { Assessment } from "../types";
import { Badge, Button, Card, CardHeader, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress } from "../components/ui";
import { useToast } from "../context/Toast";

interface AssessmentListPayload {
  items: (Assessment & { week_title?: string })[];
  total: number;
  passed: number;
  best_average: number;
  history: {
    id: number;
    kind: string;
    title: string;
    score: number;
    max_score: number;
    accuracy: number;
    passed: boolean;
    weak_topics: string[];
    feedback: string;
    completed_at: string;
  }[];
}

export function Assessments() {
  const [data, setData] = useState<AssessmentListPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = useCallback(async () => {
    try {
      const payload = await api.get<AssessmentListPayload>("/assessments");
      setData(payload);
    } catch (err) {
      toast.error("Assessments could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<ClipboardCheck className="h-6 w-6" />}
        title="Assessments could not load"
        description="Check the API and try again."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Mastery checks"
        title={<>Weekly proof, <span className="gradient-text">not guesswork</span></>}
        subtitle="Each week ends with concept questions and a linked coding challenge. Reach 75% to pass. Retakes are unlimited — only the first pass awards XP."
        actions={
          <Button variant="ghost" size="sm" onClick={() => load()} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Weekly checks" value={data.total} hint="One per course week" icon={<ClipboardCheck className="h-4 w-4" />} tone="accent" />
        <Metric label="Passed" value={`${data.passed}/${data.total}`} hint={`${data.total ? Math.round((data.passed / data.total) * 100) : 0}% mastery coverage`} icon={<Trophy className="h-4 w-4" />} tone="success" />
        <Metric label="Best average" value={`${data.best_average}%`} hint="Across all weekly checks" icon={<Target className="h-4 w-4" />} tone="mint" />
        <Metric label="Attempts" value={data.history.filter((row) => row.kind === "weekly").length} hint="Every retake is recorded" icon={<History className="h-4 w-4" />} tone="warn" />
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        {data.items.map((assessment) => {
          const threshold = Math.round(assessment.pass_threshold * 100);
          const linked = assessment.coding_problem;
          return (
            <Card key={assessment.slug} className={cx("flex flex-col p-5", assessment.passed ? "border-emerald-400/20" : "")} hover>
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-start gap-3">
                  <span
                    className={cx(
                      "flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border text-[12px] font-bold",
                      assessment.passed
                        ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                        : "border-accent/25 bg-accent/10 text-[#c7bfff]",
                    )}
                  >
                    {assessment.passed ? <Check className="h-4 w-4" /> : `W${assessment.week_number}`}
                  </span>
                  <div>
                    <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">
                      Week {assessment.week_number} · {assessment.week_title ?? "Mastery check"}
                    </p>
                    <h3 className="mt-1 text-[15px] font-semibold tracking-tight text-white">{assessment.title}</h3>
                    <p className="mt-1 line-clamp-2 text-[11px] leading-5 text-slate-400">{assessment.description}</p>
                  </div>
                </div>
                <Badge tone={assessment.passed ? "success" : assessment.attempt_count ? "warn" : "neutral"}>
                  {assessment.passed ? "Passed" : assessment.attempt_count ? "Retake" : "Not started"}
                </Badge>
              </div>

              <div className="mt-4 grid grid-cols-3 gap-2">
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Questions</p>
                  <p className="mt-0.5 text-[13px] font-semibold text-white">{assessment.question_count}</p>
                </div>
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Best</p>
                  <p className="mt-0.5 text-[13px] font-semibold text-white">{assessment.best_accuracy}%</p>
                </div>
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Pass at</p>
                  <p className="mt-0.5 text-[13px] font-semibold text-white">{threshold}%</p>
                </div>
              </div>

              <div className="mt-4">
                <div className="mb-1 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{assessment.attempt_count} attempt{assessment.attempt_count === 1 ? "" : "s"} recorded</span>
                  <span>{assessment.duration_minutes} min</span>
                </div>
                <Progress
                  value={assessment.best_accuracy}
                  height="h-1.5"
                  barClassName={assessment.passed ? "bg-emerald-400" : undefined}
                />
              </div>

              {linked ? (
                <div className="mt-3 flex items-center gap-2 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
                  <Code2 className="h-3.5 w-3.5 shrink-0 text-mint" />
                  <div className="min-w-0 flex-1">
                    <p className="truncate text-[10.5px] font-medium text-slate-300">Coding challenge: {linked.title}</p>
                    <p className="text-[9px] text-slate-500">
                      {linked.solved ? "Accepted — this section is satisfied" : "Required for mastery · 5 points"}
                    </p>
                  </div>
                  <Link to={`/arena/${linked.slug}`} className="shrink-0 text-[9.5px] font-semibold text-[#c7bfff] hover:text-white">
                    {linked.solved ? "Review" : "Solve"}
                  </Link>
                </div>
              ) : null}

              <div className="mt-4 flex items-center gap-2">
                <LinkButton
                  to={`/assessments/${assessment.slug}`}
                  variant={assessment.passed ? "secondary" : "primary"}
                  size="sm"
                  className="flex-1"
                >
                  {assessment.passed ? "Review & retake" : assessment.attempt_count ? "Retake check" : "Start check"}
                  <ArrowRight className="h-3.5 w-3.5" />
                </LinkButton>
                {assessment.passed ? (
                  <Button variant="ghost" size="sm" icon={<RotateCcw className="h-3.5 w-3.5" />} onClick={() => window.location.assign(`/assessments/${assessment.slug}`)}>
                    Retake
                  </Button>
                ) : null}
              </div>
            </Card>
          );
        })}
      </div>

      <Card className="p-5">
        <CardHeader
          title="Attempt history"
          subtitle="Every score, retake and repair focus — newest first."
          icon={<History className="h-4 w-4" />}
          action={<Badge tone="neutral">{data.history.length} attempts</Badge>}
        />
        <div className="mt-4 space-y-2">
          {data.history.length ? (
            data.history.map((row) => (
              <div key={row.id} className="rounded-2xl border border-white/[0.06] bg-white/[0.02] p-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge tone={row.passed ? "success" : "warn"} dot>{row.passed ? "Passed" : "Not yet"}</Badge>
                    <span className="text-[11.5px] font-medium text-slate-200">{row.title}</span>
                    <span className="text-[9px] uppercase tracking-[0.12em] text-slate-600">{row.kind}</span>
                  </div>
                  <div className="flex items-center gap-3 text-[10px] text-slate-500">
                    <span>{row.accuracy}%</span>
                    <span>{formatDateTime(row.completed_at)}</span>
                  </div>
                </div>
                <p className="mt-1.5 line-clamp-2 text-[10.5px] leading-5 text-slate-500">{row.feedback}</p>
                {row.weak_topics?.length ? (
                  <div className="mt-1.5 flex flex-wrap gap-1">
                    {row.weak_topics.slice(0, 4).map((topic) => (
                      <span key={topic} className="rounded-full border border-rose-400/15 bg-rose-400/[0.05] px-2 py-0.5 text-[9px] text-rose-200/80">
                        {topic}
                      </span>
                    ))}
                  </div>
                ) : null}
              </div>
            ))
          ) : (
            <EmptyState
              icon={<ClipboardCheck className="h-5 w-5" />}
              title="No assessments attempted"
              description="Finish a week of lessons, then take its mastery check to generate evidence."
              className="py-8"
            />
          )}
        </div>
      </Card>

      <Card className="flex flex-col items-start justify-between gap-3 p-4 sm:flex-row sm:items-center">
        <div className="flex items-center gap-2 text-[10.5px] text-slate-500">
          <Clock3 className="h-3.5 w-3.5 text-accent" />
          The timer starts when you begin. Answers are graded on the server after submission.
        </div>
        <LinkButton to="/analytics" size="sm" variant="ghost">
          See assessment trends <ArrowRight className="h-3 w-3" />
        </LinkButton>
      </Card>
    </div>
  );
}
