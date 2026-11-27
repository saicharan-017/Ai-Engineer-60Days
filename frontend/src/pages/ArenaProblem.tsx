import { useCallback, useEffect, useState } from "react";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Bug,
  Check,
  CheckCircle2,
  ChevronDown,
  Clock3,
  Code2,
  Cpu,
  Lightbulb,
  Loader2,
  Lock,
  Play,
  RotateCcw,
  Send,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, difficultyTone, formatDateTime } from "../lib/format";
import type { Problem, RunResult, Submission } from "../types";
import { Badge, Button, Card, CardHeader, EmptyState, LinkButton, PageSkeleton, Progress, Tabs } from "../components/ui";
import { CodeEditor, CodeToolbar, OutputConsole, TestResults } from "../components/code";
import { CodeBlock, Markdown } from "../components/Markdown";
import { useToast } from "../context/Toast";
import { useTutor } from "../context/Tutor";

type RightTab = "editor" | "history";

export function ArenaProblem() {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const { openTutor } = useTutor();

  const [problem, setProblem] = useState<Problem | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [code, setCode] = useState("");
  const [result, setResult] = useState<RunResult | null>(null);
  const [runError, setRunError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [debugging, setDebugging] = useState(false);
  const [debugText, setDebugText] = useState<string | null>(null);
  const [hintsShown, setHintsShown] = useState(0);
  const [tab, setTab] = useState<RightTab>("editor");
  const [stdin, setStdin] = useState("");
  const [showStdin, setShowStdin] = useState(false);
  const [showSolution, setShowSolution] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const payload = await api.get<Problem>(`/coding/problems/${slug}`);
      setProblem(payload);
      setCode(payload.starter_code || "");
      document.title = `${payload.title} · Coding Arena`;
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

  const run = async () => {
    if (!code.trim() || running) return;
    setRunning(true);
    setRunError(null);
    setDebugText(null);
    try {
      const payload = await api.post<RunResult>(`/coding/problems/${slug}/run`, { code, stdin });
      setResult(payload);
    } catch (err) {
      setResult(null);
      setRunError(errorMessage(err));
    } finally {
      setRunning(false);
    }
  };

  const submit = async () => {
    if (!code.trim() || submitting) return;
    setSubmitting(true);
    setDebugText(null);
    try {
      const payload = await api.post<Submission>(`/coding/problems/${slug}/submit`, { code, source: "arena" });
      setSubmission(payload);
      setTab("editor");
      if (payload.accepted) {
        toast.xp("Accepted", payload.xp_awarded ? `+${payload.xp_awarded} XP · every hidden test passed` : "All hidden tests passed.");
        await load();
      } else {
        toast.info(`${payload.passed}/${payload.total} tests passed`, "Read the failing case, then change one thing.");
      }
    } catch (err) {
      toast.error("Submission failed", errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const debug = async () => {
    if (!code.trim() || debugging) return;
    setDebugging(true);
    setDebugText(null);
    try {
      const payload = await api.post<{ explanation: string }>("/code/debug", {
        code,
        error: submission?.error || result?.stderr || result?.compile_output || "",
        stdin,
        problem_slug: slug,
      });
      setDebugText(payload.explanation);
    } catch (err) {
      setDebugText(`The debugging clinic could not run: ${errorMessage(err)}`);
    } finally {
      setDebugging(false);
    }
  };

  if (loading) return <PageSkeleton />;
  if (!problem) {
    return (
      <EmptyState
        icon={<Code2 className="h-6 w-6" />}
        title="Problem not found"
        description={loadError ?? "This problem may have been unpublished."}
        action={<LinkButton to="/arena" variant="primary">Back to the Arena</LinkButton>}
      />
    );
  }

  const solved = Boolean(problem.solved);
  const acceptedRuntime = problem.submissions?.find((row) => row.status === "accepted")?.runtime_ms;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button
            onClick={() => navigate("/arena")}
            className="rounded-xl border border-white/10 bg-white/[0.04] p-2 text-slate-300 transition hover:text-white"
            aria-label="Back to Arena"
          >
            <ArrowLeft className="h-4 w-4" />
          </button>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="neutral">{problem.category}</Badge>
              <span className={cx("inline-flex items-center rounded-full border px-2 py-0.5 text-[9.5px] font-semibold capitalize", difficultyTone(problem.difficulty))}>
                {problem.difficulty}
              </span>
              {solved ? <Badge tone="success"><Check className="h-3 w-3" /> Accepted</Badge> : null}
              {problem.is_daily ? <Badge tone="accent">Daily</Badge> : null}
            </div>
            <h1 className="mt-1.5 text-xl font-semibold tracking-tight text-white sm:text-2xl">{problem.title}</h1>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="chip"><Target className="h-3 w-3 text-mint" /> {problem.xp_reward} XP</span>
          <span className="chip"><Clock3 className="h-3 w-3" /> {problem.time_limit_seconds}s</span>
          <span className="chip"><Cpu className="h-3 w-3" /> {(problem.memory_limit_kb / 1024).toFixed(0)} MB</span>
          <Button
            variant="secondary"
            size="sm"
            icon={<Sparkles className="h-3.5 w-3.5 text-accent" />}
            onClick={() =>
              openTutor({
                prompt: `I am working on "${problem.title}". The problem asks: ${problem.statement.slice(0, 500)}. Give me one hint about the approach without writing the solution.`,
                contextLabel: problem.title,
              })
            }
          >
            Ask Maya
          </Button>
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-[minmax(0,0.92fr)_minmax(0,1.08fr)]">
        {/* Problem brief */}
        <div className="space-y-4">
          <Card className="p-5 sm:p-6">
            <div className="flex items-center justify-between gap-2">
              <p className="eyebrow">Problem statement</p>
              <span className="text-[10px] text-slate-500">{problem.test_count} hidden + sample tests</span>
            </div>
            <div className="mt-3 whitespace-pre-wrap text-[12.5px] leading-6 text-slate-300">{problem.statement}</div>

            {problem.input_format ? (
              <div className="mt-4 rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3.5">
                <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Input</p>
                <p className="mt-1 whitespace-pre-wrap text-[11.5px] leading-5 text-slate-300">{problem.input_format}</p>
              </div>
            ) : null}
            {problem.output_format ? (
              <div className="mt-2 rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3.5">
                <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Output</p>
                <p className="mt-1 whitespace-pre-wrap text-[11.5px] leading-5 text-slate-300">{problem.output_format}</p>
              </div>
            ) : null}
            {problem.constraints ? (
              <div className="mt-2 rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3.5">
                <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Constraints</p>
                <p className="mt-1 whitespace-pre-wrap font-mono text-[10.5px] leading-5 text-slate-400">{problem.constraints}</p>
              </div>
            ) : null}

            {problem.examples?.length ? (
              <div className="mt-5">
                <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Worked examples</p>
                <div className="mt-2 space-y-2.5">
                  {problem.examples.map((example, index) => (
                    <div key={index} className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#060810]">
                      <div className="flex items-center justify-between border-b border-white/[0.06] px-3 py-1.5">
                        <span className="text-[9px] uppercase tracking-[0.14em] text-slate-500">Example {index + 1}</span>
                      </div>
                      <div className="grid gap-0 sm:grid-cols-2">
                        <div className="border-white/[0.06] p-3 sm:border-r">
                          <p className="text-[8.5px] uppercase tracking-[0.14em] text-slate-600">input</p>
                          <pre className="mt-1 whitespace-pre-wrap font-mono text-[10.5px] leading-5 text-slate-300">{example.input ?? "—"}</pre>
                        </div>
                        <div className="p-3">
                          <p className="text-[8.5px] uppercase tracking-[0.14em] text-slate-600">output</p>
                          <pre className="mt-1 whitespace-pre-wrap font-mono text-[10.5px] leading-5 text-emerald-300/90">{example.output ?? "—"}</pre>
                        </div>
                      </div>
                      {example.explanation ? (
                        <p className="border-t border-white/[0.06] px-3 py-2 text-[10.5px] leading-5 text-slate-400">{example.explanation}</p>
                      ) : null}
                    </div>
                  ))}
                </div>
              </div>
            ) : null}

            {problem.hints?.length ? (
              <div className="mt-5 rounded-2xl border border-amber-400/15 bg-amber-400/[0.04] p-3.5">
                <div className="flex items-center justify-between gap-2">
                  <p className="flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-amber-200/90">
                    <Lightbulb className="h-3.5 w-3.5" /> Hints ({problem.hints.length})
                  </p>
                  {hintsShown < problem.hints.length ? (
                    <button
                      onClick={() => setHintsShown((count) => count + 1)}
                      className="text-[10px] font-semibold text-amber-200 hover:text-white"
                    >
                      Reveal next
                    </button>
                  ) : null}
                </div>
                <div className="mt-2 space-y-1.5">
                  {problem.hints.slice(0, hintsShown).map((hint, index) => (
                    <p key={index} className="text-[11px] leading-5 text-amber-100/80">
                      <span className="mr-1.5 font-mono text-[9px] text-amber-400/70">{index + 1}.</span>{hint}
                    </p>
                  ))}
                  {!hintsShown ? (
                    <p className="text-[10.5px] text-amber-200/50">Try the problem first. Reveal a hint only when your first hypothesis fails.</p>
                  ) : null}
                </div>
              </div>
            ) : null}
          </Card>

          {solved && problem.solution_code ? (
            <Card className="border-emerald-400/20 p-5">
              <CardHeader
                title="Model solution"
                subtitle="Unlocked after acceptance. Compare reasoning, not style."
                icon={<Trophy className="h-4 w-4" />}
                action={
                  <Button variant="ghost" size="sm" onClick={() => setShowSolution((value) => !value)}>
                    {showSolution ? "Hide" : "Show"}
                  </Button>
                }
              />
              {showSolution ? (
                <div className="mt-3 space-y-3">
                  <CodeBlock code={problem.solution_code} language="python" title="Solution" />
                  {problem.solution_explanation ? (
                    <Markdown content={problem.solution_explanation} />
                  ) : null}
                </div>
              ) : (
                <p className="mt-3 text-[11px] leading-5 text-slate-400">
                  You solved this problem{acceptedRuntime ? ` in ${acceptedRuntime} ms` : ""}. The reference solution is available when you want to compare approaches.
                </p>
              )}
            </Card>
          ) : null}
        </div>

        {/* Workspace */}
        <div className="space-y-4 xl:sticky xl:top-[84px] xl:self-start">
          <Card className="p-4">
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                  <Code2 className="h-3.5 w-3.5" />
                </span>
                <div>
                  <p className="text-[12px] font-semibold text-white">Your solution</p>
                  <p className="text-[9.5px] text-slate-500">
                    {problem.mode === "function" ? `Implement ${problem.function_name}()` : "Read input, print output"}
                  </p>
                </div>
              </div>
              <Tabs
                value={tab}
                onChange={setTab}
                tabs={[
                  { value: "editor", label: "Editor" },
                  { value: "history", label: "History", count: problem.submissions?.length ?? 0 },
                ]}
              />
            </div>

            {tab === "editor" ? (
              <>
                <div className="mt-3">
                  <CodeEditor value={code} onChange={setCode} height="360px" />
                </div>
                <div className="mt-3">
                  <CodeToolbar
                    onRun={run}
                    onDebug={debug}
                    onReset={() => {
                      setCode(problem.starter_code || "");
                      setResult(null);
                      setRunError(null);
                      setDebugText(null);
                    }}
                    running={running}
                    disabled={submitting}
                    runLabel="Run samples"
                    extra={
                      <Button
                        variant="primary"
                        size="sm"
                        onClick={submit}
                        loading={submitting}
                        disabled={running || !code.trim()}
                        icon={!submitting ? <Send className="h-3.5 w-3.5" /> : undefined}
                      >
                        Submit for judging
                      </Button>
                    }
                  />
                </div>
                <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                  <button onClick={() => setShowStdin((value) => !value)} className="text-[10px] text-slate-500 hover:text-white">
                    {showStdin ? "Hide" : "Add"} custom stdin
                  </button>
                  <span className="text-[9.5px] text-slate-600">Judge runs every hidden case</span>
                </div>
                {showStdin ? (
                  <textarea
                    value={stdin}
                    onChange={(event) => setStdin(event.target.value)}
                    rows={3}
                    placeholder="Values passed to input() — sample runs only"
                    className="input mt-2 resize-y font-mono text-[11.5px] leading-5"
                  />
                ) : null}
              </>
            ) : (
              <div className="mt-3 space-y-2">
                {problem.submissions?.length ? (
                  problem.submissions.map((row) => (
                    <div key={row.id} className="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-3">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex items-center gap-2">
                          <Badge tone={row.status === "accepted" ? "success" : "danger"} dot>
                            {row.status.replace(/_/g, " ")}
                          </Badge>
                          <span className="text-[10px] text-slate-400">{row.passed}/{row.total} tests</span>
                        </div>
                        <span className="text-[9.5px] text-slate-500">{formatDateTime(row.created_at)}</span>
                      </div>
                      <div className="mt-2 flex items-center justify-between">
                        <span className="text-[9.5px] text-slate-500">
                          {row.runtime_ms ? `${row.runtime_ms} ms` : "no timing"} · {row.source}
                        </span>
                        <button
                          onClick={() => {
                            if (row.code) {
                              setCode(row.code);
                              setTab("editor");
                            }
                          }}
                          className="text-[9.5px] font-semibold text-[#c7bfff] hover:text-white"
                        >
                          Load code
                        </button>
                      </div>
                    </div>
                  ))
                ) : (
                  <EmptyState
                    icon={<Send className="h-5 w-5" />}
                    title="No submissions yet"
                    description="Run the samples first, then submit to test every hidden case."
                    className="py-8"
                  />
                )}
              </div>
            )}
          </Card>

          {tab === "editor" ? (
            <>
              <OutputConsole result={result} running={running} error={runError} onClear={() => { setResult(null); setRunError(null); }} />
              {submission ? (
                <div className="space-y-3">
                  <TestResults submission={submission} />
                  {submission.accepted && submission.xp_awarded ? (
                    <div className="flex items-center gap-2 rounded-2xl border border-emerald-400/25 bg-emerald-400/[0.07] px-3.5 py-2.5 text-[11px] text-emerald-200">
                      <CheckCircle2 className="h-4 w-4" /> +{submission.xp_awarded} XP awarded for the first acceptance.
                    </div>
                  ) : null}
                  {!submission.accepted ? (
                    <div className="flex items-start gap-2 rounded-2xl border border-amber-400/15 bg-amber-400/[0.04] px-3.5 py-3 text-[11px] leading-5 text-amber-100/80">
                      <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                      {submission.feedback ?? "Read the failing case. State one hypothesis before editing."}
                    </div>
                  ) : null}
                </div>
              ) : null}
              {debugText ? (
                <Card className="border-amber-400/20 p-4">
                  <CardHeader
                    title="Debug reading"
                    icon={<Bug className="h-4 w-4" />}
                    action={<Button variant="ghost" size="sm" onClick={() => setDebugText(null)}>Dismiss</Button>}
                  />
                  <div className="mt-3">
                    <Markdown content={debugText} />
                  </div>
                </Card>
              ) : null}
            </>
          ) : null}
        </div>
      </div>

      <Card className="flex flex-col items-start justify-between gap-3 p-4 sm:flex-row sm:items-center">
        <div className="flex items-center gap-2 text-[10.5px] text-slate-500">
          <Lock className="h-3.5 w-3.5 text-slate-500" />
          Hidden inputs and expected outputs stay on the server. Only pass/fail and timing are returned.
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="ghost"
            size="sm"
            icon={<RotateCcw className="h-3 w-3" />}
            onClick={() => {
              setCode(problem.starter_code || "");
              setSubmission(null);
              setResult(null);
            }}
          >
            Start over
          </Button>
          <LinkButton to="/arena" variant="secondary" size="sm">
            All problems <ArrowRight className="h-3 w-3" />
          </LinkButton>
        </div>
      </Card>
    </div>
  );
}
