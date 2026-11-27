import { useCallback, useEffect, useRef, useState } from "react";
import {
  ArrowLeft,
  BrainCircuit,
  CheckCircle2,
  Flag,
  Loader2,
  Mic,
  RotateCcw,
  Send,
  Sparkles,
  Target,
  Timer,
  Trophy,
  X,
} from "lucide-react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime, titleCase } from "../lib/format";
import type { Conversation } from "../types";
import { Markdown } from "../components/Markdown";
import { Avatar, Badge, Button, Card, EmptyState, LinkButton, Modal, PageSkeleton, Progress } from "../components/ui";
import { useToast } from "../context/Toast";
import { useAuth } from "../context/Auth";

interface SessionDetail {
  conversation: Conversation;
  track: { id: string; title: string; skill: string } | null;
  status: string;
  question_index: number;
  question_count: number;
  scores: number[];
  score: number | null;
  max_score: number | null;
}

interface AnswerPayload {
  feedback: string;
  completed: boolean;
  score: number;
  question_index: number;
  question_count: number;
  next_question?: string;
  next_question_number?: number;
  provider?: string;
  report?: string;
  max_score?: number;
  accuracy?: number;
  passed?: boolean;
  attempt_id?: number;
}

export function InterviewSession() {
  const { id = "" } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const { refresh } = useAuth();

  const [detail, setDetail] = useState<SessionDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const [finishOpen, setFinishOpen] = useState(false);
  const [result, setResult] = useState<AnswerPayload | null>(null);
  const scrollRef = useRef<HTMLDivElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  const load = useCallback(
    async (silent = false) => {
      if (!silent) setLoading(true);
      setLoadError(null);
      try {
        const payload = await api.get<SessionDetail>(`/interviews/${id}`);
        setDetail(payload);
        document.title = `${payload.track?.title ?? "Mock interview"} · Interview`;
      } catch (err) {
        setLoadError(errorMessage(err));
      } finally {
        if (!silent) setLoading(false);
      }
    },
    [id],
  );

  useEffect(() => {
    void load();
    return () => {
      document.title = "AI Engineer 60";
    };
  }, [load]);

  const messageCount = detail?.conversation.messages?.length ?? 0;
  useEffect(() => {
    if (!scrollRef.current) return;
    scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messageCount, sending]);

  const completed = detail?.status === "completed";
  const track = detail?.track ?? null;
  const scores = detail?.scores ?? [];
  const questionCount = detail?.question_count || 1;
  const answered = completed ? questionCount : Math.min(detail?.question_index ?? 0, questionCount);
  const currentQuestion = Math.min((detail?.question_index ?? 0) + 1, questionCount);
  const progressPct = completed ? 100 : Math.round((answered / questionCount) * 100);
  const totalScore = completed ? (result?.score ?? detail?.score ?? scores.reduce((sum, value) => sum + value, 0)) : scores.reduce((sum, value) => sum + value, 0);
  const maxScore = result?.max_score ?? detail?.max_score ?? questionCount * 10;
  const accuracy = maxScore ? Math.round((totalScore / maxScore) * 100) : 0;
  const passed = result?.passed ?? (completed && accuracy >= 75 && scores.length >= 3);

  const answer = async (finish = false) => {
    if (!detail || sending || completed) return;
    const content = draft.trim() || (finish ? "I'd like to stop here and receive my report." : "");
    if (!content) {
      toast.info("Write an answer first", "Even a rough structure is useful. Maya grades reasoning, not polish.");
      return;
    }
    setSending(true);
    try {
      const payload = await api.post<AnswerPayload>(`/interviews/${id}/answer`, { content, finish });
      setDraft("");
      if (payload.completed) {
        setResult(payload);
        setFinishOpen(false);
        void refresh();
        if (payload.passed) toast.xp("Interview passed", `${payload.score}/${payload.max_score} points · ${payload.accuracy}%`);
        else toast.info("Interview complete", `${payload.score}/${payload.max_score} points. Read the report, then retake when ready.`);
      } else {
        toast.success(`Scored ${payload.score}/10`, "Read the feedback, then answer the next question.");
      }
      await load(true);
    } catch (err) {
      toast.error(finish ? "Could not finish the interview" : "Could not submit your answer", errorMessage(err));
    } finally {
      setSending(false);
      window.setTimeout(() => textareaRef.current?.focus(), 40);
    }
  };

  if (loading) return <PageSkeleton />;
  if (!detail) {
    return (
      <EmptyState
        icon={<Mic className="h-6 w-6" />}
        title="Interview session not found"
        description={loadError ?? "This session may have been removed."}
        action={<LinkButton to="/interview" variant="primary">Back to interviews</LinkButton>}
      />
    );
  }

  const messages = detail.conversation.messages ?? [];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          onClick={() => navigate("/interview")}
          className="flex items-center gap-2 text-[11px] font-medium text-slate-400 transition hover:text-white"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> All interviews
        </button>
        <div className="flex flex-wrap items-center gap-2">
          <Badge tone={completed ? (passed ? "success" : "warn") : "accent"} dot>
            {completed ? (passed ? "Passed" : "Complete · needs practice") : "In progress"}
          </Badge>
          {track ? <Badge tone="neutral">{track.skill}</Badge> : null}
        </div>
      </div>

      {completed ? (
        <Card className={cx("relative overflow-hidden p-0", passed ? "border-emerald-400/25" : "border-amber-400/20")}>
          <div className={cx("pointer-events-none absolute -right-20 -top-24 h-72 w-72 rounded-full blur-[90px]", passed ? "bg-emerald-400/15" : "bg-amber-400/10")} />
          <div className="relative grid gap-0 lg:grid-cols-[1.5fr_0.8fr]">
            <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
              <Badge tone={passed ? "success" : "warn"} dot>{passed ? "Interview ready" : "Keep practising"}</Badge>
              <h1 className="mt-3 text-2xl font-semibold tracking-tight text-white sm:text-[28px]">
                {passed ? "Your reasoning held up under pressure." : "A useful baseline — now tighten the answer."}
              </h1>
              <p className="mt-2 max-w-2xl text-[12.5px] leading-6 text-slate-300">
                {passed
                  ? "You named the key concepts and gave enough structure to follow. Keep practising concise trade-off statements and a concrete example per answer."
                  : "The gaps are specific: name the core concepts explicitly, add one concrete example, and state a trade-off. Revisit the related lessons, then retake this interview."}
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <span className="chip"><Trophy className="h-3 w-3 text-accent" /> {totalScore}/{maxScore} points</span>
                <span className="chip"><Target className="h-3 w-3 text-warn" /> {accuracy}% accuracy</span>
                <span className="chip"><Mic className="h-3 w-3 text-mint" /> {scores.length || answered} answers graded</span>
                {passed ? <span className="chip border-accent/25 bg-accent/10 text-[#c7bfff]">+30 XP</span> : null}
              </div>
              <div className="mt-5 flex flex-wrap gap-2.5">
                <LinkButton to="/interview" variant="primary" size="sm" icon={<RotateCcw className="h-3.5 w-3.5" />}>
                  Practise another track
                </LinkButton>
                <LinkButton to="/analytics" variant="secondary" size="sm">
                  View analytics
                </LinkButton>
                <LinkButton to="/mentor" variant="ghost" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>
                  Debrief with Maya
                </LinkButton>
              </div>
            </div>
            <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
              <div>
                <p className="eyebrow">Final score</p>
                <p className="mt-1 text-[34px] font-semibold tracking-tight text-white">
                  {totalScore}<span className="text-lg text-slate-500">/{maxScore}</span>
                </p>
                <Progress value={accuracy} className="mt-2" barClassName={passed ? "bg-emerald-400" : "bg-amber-400"} />
                <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
                  <span>{accuracy}% accuracy</span>
                  <span>Threshold 75%</span>
                </div>
              </div>
              <div className="space-y-1.5">
                {scores.map((score, index) => (
                  <div key={index} className="flex items-center justify-between text-[10px] text-slate-500">
                    <span>Question {index + 1}</span>
                    <span className={cx("font-semibold", score >= 7 ? "text-emerald-300" : score >= 4 ? "text-amber-200" : "text-rose-300")}>
                      {score}/10
                    </span>
                  </div>
                ))}
                {!scores.length ? <p className="text-[10px] leading-5 text-slate-500">Detailed scores are in the transcript below.</p> : null}
                <p className="pt-1 text-[9px] text-slate-600">Finished {formatDateTime(detail.conversation.updated_at)}</p>
              </div>
            </div>
          </div>
        </Card>
      ) : null}

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_280px]">
        <Card className={cx("flex min-h-[560px] flex-col overflow-hidden p-0", completed && "border-white/[0.06]")}>
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-4 py-3">
            <div className="flex min-w-0 items-center gap-2.5">
              <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-accent/25 bg-accent/10 text-accent">
                <BrainCircuit className="h-4 w-4" />
              </span>
              <div className="min-w-0">
                <p className="truncate text-[13px] font-semibold text-white">{track?.title ?? detail.conversation.title}</p>
                <p className="text-[9.5px] text-slate-500">
                  {completed ? `${questionCount} questions · report ready` : `Question ${currentQuestion} of ${questionCount}`}
                  {track ? ` · ${track.skill}` : ""}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Badge tone="neutral">{answered}/{questionCount}</Badge>
              {!completed ? (
                <Button variant="ghost" size="sm" onClick={() => setFinishOpen(true)} icon={<Flag className="h-3.5 w-3.5" />}>
                  Finish early
                </Button>
              ) : null}
            </div>
          </div>

          <div className="border-b border-white/[0.05] px-4 py-2">
            <Progress value={progressPct} height="h-1" barClassName={completed ? "bg-emerald-400" : undefined} />
          </div>

          <div ref={scrollRef} className="scrollbar-thin min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-4">
            {messages.map((message) => {
              const isUser = message.role === "user";
              const isReport = message.meta?.intent === "interview_report";
              return (
                <div key={message.id} className={cx("flex items-start gap-2.5", isUser && "flex-row-reverse")}>
                  {isUser ? (
                    <Avatar name="You" size={30} className="text-[10px]" />
                  ) : (
                    <span className="flex h-[30px] w-[30px] shrink-0 items-center justify-center rounded-full border border-accent/30 bg-accent/15 text-accent">
                      <Sparkles className="h-3.5 w-3.5" />
                    </span>
                  )}
                  <div className={cx("max-w-[88%] min-w-0", isUser && "text-right")}>
                    <div
                      className={cx(
                        "inline-block rounded-2xl border px-3.5 py-2.5 text-left",
                        isUser
                          ? "border-accent/20 bg-accent/[0.12] text-slate-100"
                          : isReport
                            ? "border-emerald-400/20 bg-emerald-400/[0.055] text-slate-200"
                            : "border-white/[0.07] bg-white/[0.035] text-slate-200",
                      )}
                    >
                      <Markdown content={message.content} className="text-[12.5px] leading-6 [&_p]:my-1.5 [&_ul]:my-1.5" />
                    </div>
                    <p className={cx("mt-1 flex items-center gap-1.5 text-[8.5px] text-slate-600", isUser && "justify-end")}>
                      {isUser ? "You" : isReport ? "Interview report" : "Interviewer"}
                      {message.meta?.provider ? <span>· {message.meta.provider}</span> : null}
                    </p>
                  </div>
                </div>
              );
            })}
            {sending ? (
              <div className="flex items-start gap-2.5">
                <span className="flex h-[30px] w-[30px] shrink-0 items-center justify-center rounded-full border border-accent/30 bg-accent/15 text-accent">
                  <Sparkles className="h-3.5 w-3.5" />
                </span>
                <div className="flex items-center gap-2 rounded-2xl border border-white/[0.07] bg-white/[0.035] px-3.5 py-3 text-[11px] text-slate-400">
                  <Loader2 className="h-3.5 w-3.5 animate-spin text-accent" /> Scoring your answer…
                </div>
              </div>
            ) : null}
          </div>

          {!completed ? (
            <div className="border-t border-white/[0.07] p-3">
              <div className="flex items-end gap-2 rounded-2xl border border-white/[0.09] bg-[#080b14]/70 p-2">
                <textarea
                  ref={textareaRef}
                  value={draft}
                  onChange={(event) => setDraft(event.target.value)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter" && !event.shiftKey) {
                      event.preventDefault();
                      void answer(false);
                    }
                  }}
                  rows={3}
                  placeholder="Answer as you would in a real interview: claim, reasoning, example, trade-off…"
                  className="max-h-40 min-h-[64px] flex-1 resize-none bg-transparent px-2 py-1 text-[12.5px] leading-6 text-white outline-none placeholder:text-slate-600"
                />
                <Button variant="primary" size="sm" onClick={() => answer(false)} loading={sending} disabled={!draft.trim()} icon={<Send className="h-3.5 w-3.5" />}>
                  Answer
                </Button>
              </div>
              <p className="mt-1.5 flex flex-wrap items-center justify-between gap-2 px-1 text-[9px] text-slate-600">
                <span>Enter sends · Shift+Enter adds a line</span>
                <span>Grade 0–10 · feedback and a model answer follow every response</span>
              </p>
            </div>
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] p-4">
              <p className="text-[10.5px] text-slate-500">This session is complete. Retake any track to improve the score.</p>
              <div className="flex gap-2">
                <LinkButton to="/interview" variant="secondary" size="sm">Choose a track</LinkButton>
                <LinkButton to="/analytics" variant="ghost" size="sm">Analytics</LinkButton>
              </div>
            </div>
          )}
        </Card>

        <div className="space-y-3 xl:sticky xl:top-[84px] xl:self-start">
          <Card className="p-4">
            <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Score tracker</p>
            <div className="mt-2 flex items-end justify-between">
              <span className="text-[24px] font-semibold tracking-tight text-white">
                {scores.reduce((sum, value) => sum + value, 0)}<span className="text-sm text-slate-500">/{questionCount * 10}</span>
              </span>
              <span className="text-[10px] text-slate-500">{scores.length} graded</span>
            </div>
            <Progress value={(scores.reduce((sum, value) => sum + value, 0) / Math.max(1, questionCount * 10)) * 100} className="mt-2" height="h-1.5" />
            <div className="mt-3 grid grid-cols-3 gap-1.5">
              {Array.from({ length: questionCount }).map((_, index) => {
                const score = scores[index];
                const isCurrent = !completed && index === detail.question_index;
                return (
                  <div
                    key={index}
                    className={cx(
                      "flex flex-col items-center rounded-lg border px-1 py-1.5",
                      score !== undefined
                        ? score >= 7
                          ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                          : score >= 4
                            ? "border-amber-400/30 bg-amber-400/10 text-amber-200"
                            : "border-rose-400/25 bg-rose-400/10 text-rose-200"
                        : isCurrent
                          ? "border-accent/35 bg-accent/10 text-white"
                          : "border-white/[0.07] bg-white/[0.02] text-slate-600",
                    )}
                  >
                    <span className="font-mono text-[8px] opacity-70">Q{index + 1}</span>
                    <span className="text-[10.5px] font-semibold">{score !== undefined ? score : isCurrent ? "now" : "—"}</span>
                  </div>
                );
              })}
            </div>
          </Card>

          <Card className="p-4">
            <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">What earns points</p>
            <ul className="mt-2 space-y-1.5 text-[10px] leading-5 text-slate-400">
              <li className="flex gap-1.5"><CheckCircle2 className="mt-0.5 h-3 w-3 shrink-0 text-emerald-400" /> Name the core concept explicitly.</li>
              <li className="flex gap-1.5"><CheckCircle2 className="mt-0.5 h-3 w-3 shrink-0 text-emerald-400" /> Give one concrete example.</li>
              <li className="flex gap-1.5"><CheckCircle2 className="mt-0.5 h-3 w-3 shrink-0 text-emerald-400" /> State a trade-off or limitation.</li>
              <li className="flex gap-1.5"><CheckCircle2 className="mt-0.5 h-3 w-3 shrink-0 text-emerald-400" /> Keep it under ~90 seconds spoken.</li>
            </ul>
          </Card>

          <Card className="p-4">
            <div className="flex items-center gap-1.5">
              <Timer className="h-3.5 w-3.5 text-mint" />
              <p className="text-[10.5px] font-semibold text-white">Session</p>
            </div>
            <div className="mt-2 space-y-1 text-[9.5px] text-slate-500">
              <div className="flex items-center justify-between"><span>Track</span><span className="text-slate-300">{track ? titleCase(track.id) : "—"}</span></div>
              <div className="flex items-center justify-between"><span>Questions</span><span className="text-slate-300">{questionCount}</span></div>
              <div className="flex items-center justify-between"><span>Started</span><span className="text-slate-300">{formatDateTime(detail.conversation.created_at)}</span></div>
              <div className="flex items-center justify-between"><span>Threshold</span><span className="text-slate-300">75%</span></div>
            </div>
          </Card>
        </div>
      </div>

      <Modal
        open={finishOpen}
        onClose={() => setFinishOpen(false)}
        title="Finish the interview now?"
        description="You will receive a report based on the questions already answered. At least three graded answers are required to pass."
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setFinishOpen(false)} icon={<X className="h-3.5 w-3.5" />}>Keep going</Button>
            <Button variant="primary" size="sm" onClick={() => answer(true)} loading={sending} icon={<Flag className="h-3.5 w-3.5" />}>
              Finish & get report
            </Button>
          </div>
        }
      >
        <div className="grid grid-cols-3 gap-2">
          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Answered</p>
            <p className="mt-1 text-lg font-semibold text-white">{scores.length}</p>
          </div>
          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Points</p>
            <p className="mt-1 text-lg font-semibold text-white">{scores.reduce((sum, value) => sum + value, 0)}</p>
          </div>
          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Total</p>
            <p className="mt-1 text-lg font-semibold text-white">{questionCount * 10}</p>
          </div>
        </div>
        {scores.length < 3 ? (
          <p className="mt-3 rounded-xl border border-amber-400/20 bg-amber-400/[0.06] px-3 py-2 text-[10.5px] leading-5 text-amber-200">
            You have fewer than three graded answers, so this session cannot pass yet. Keep answering to build a real signal.
          </p>
        ) : (
          <p className="mt-3 text-[10.5px] leading-5 text-slate-400">
            Anything currently in the composer is included as your final answer.
          </p>
        )}
      </Modal>
    </div>
  );
}
