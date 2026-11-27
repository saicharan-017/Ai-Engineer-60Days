import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  Binary,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  Code2,
  Database,
  History,
  Mic,
  Play,
  Search,
  Server,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime, relativeTime, titleCase } from "../lib/format";
import type { InterviewTrack } from "../types";
import { Badge, Button, Card, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress, Tabs } from "../components/ui";
import { useToast } from "../context/Toast";

interface InterviewHistory {
  sessions: {
    id: number;
    title: string;
    track: string | null;
    status: string;
    score: number | null;
    max_score: number | null;
    updated_at: string;
  }[];
  results: {
    id: number;
    title: string;
    score: number;
    max_score: number;
    accuracy: number;
    passed: boolean;
    completed_at: string;
    feedback: string;
  }[];
}

const TRACK_ICONS: Record<string, typeof Code2> = {
  python: Code2,
  sql: Database,
  dsa: Binary,
  backend: Server,
  genai: Sparkles,
  rag: Search,
  ai_engineer: BrainCircuit,
};

type Tab = "tracks" | "history" | "results";

export function Interview() {
  const [tracks, setTracks] = useState<InterviewTrack[]>([]);
  const [history, setHistory] = useState<InterviewHistory | null>(null);
  const [loading, setLoading] = useState(true);
  const [starting, setStarting] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("tracks");
  const toast = useToast();
  const navigate = useNavigate();

  const load = useCallback(async () => {
    try {
      const [trackPayload, historyPayload] = await Promise.all([
        api.get<{ items: InterviewTrack[] }>("/interviews/tracks"),
        api.get<InterviewHistory>("/interviews"),
      ]);
      setTracks(trackPayload.items);
      setHistory(historyPayload);
    } catch (err) {
      toast.error("Interview practice could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const start = async (track: InterviewTrack) => {
    if (starting) return;
    setStarting(track.id);
    try {
      const payload = await api.post<{ conversation: { id: number } }>("/interviews/start", {
        kind: "interview",
        interview_track: track.id,
      });
      navigate(`/interview/${payload.conversation.id}`);
    } catch (err) {
      toast.error("Could not start the interview", errorMessage(err));
    } finally {
      setStarting(null);
    }
  };

  const sessions = history?.sessions ?? [];
  const results = history?.results ?? [];
  const activeSessions = sessions.filter((session) => session.status !== "completed");
  const average = results.length ? Math.round(results.reduce((sum, item) => sum + item.accuracy, 0) / results.length) : 0;
  const best = results.length ? Math.max(...results.map((item) => item.accuracy)) : 0;
  const passed = results.filter((item) => item.passed).length;

  const difficultySummary = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const track of tracks) {
      for (const difficulty of track.difficulties) counts[difficulty] = (counts[difficulty] ?? 0) + 1;
    }
    return Object.entries(counts).sort((a, b) => b[1] - a[1]);
  }, [tracks]);

  if (loading) return <PageSkeleton />;

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Mock interview"
        title={<>Answer out loud, <span className="gradient-text">then tighten it</span></>}
        subtitle="Structured practice with the same rubric a real interviewer uses: correctness, reasoning, trade-offs and communication. Every answer gets feedback and a stronger model answer."
        actions={
          <LinkButton to="/mentor" variant="secondary" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>
            Warm up with Maya
          </LinkButton>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Tracks" value={tracks.length} hint={`${tracks.reduce((sum, track) => sum + track.question_count, 0)} questions`} icon={<Mic className="h-4 w-4" />} tone="accent" />
        <Metric label="Completed" value={results.length} hint={`${activeSessions.length} session${activeSessions.length === 1 ? "" : "s"} in progress`} icon={<CheckCircle2 className="h-4 w-4" />} tone="success" />
        <Metric label="Average score" value={`${average}%`} hint="Across completed interviews" icon={<Target className="h-4 w-4" />} tone="mint" />
        <Metric label="Passed" value={`${passed}/${results.length || 0}`} hint={`Best ${best}%`} icon={<Trophy className="h-4 w-4" />} tone="warn" />
      </div>

      {activeSessions.length ? (
        <Card className="relative overflow-hidden p-4 sm:p-5">
          <div className="pointer-events-none absolute -right-16 -top-20 h-56 w-56 rounded-full bg-mint/12 blur-[80px]" />
          <div className="relative flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-mint/25 bg-mint/10 text-mint">
                <Play className="h-4 w-4" />
              </span>
              <div>
                <p className="text-[12.5px] font-semibold text-white">You have an interview in progress</p>
                <p className="mt-0.5 text-[10.5px] text-slate-400">
                  {activeSessions[0].title} · last touched {relativeTime(activeSessions[0].updated_at)}
                </p>
              </div>
            </div>
            <LinkButton to={`/interview/${activeSessions[0].id}`} variant="primary" size="sm" icon={<ArrowRight className="h-3.5 w-3.5" />}>
              Resume session
            </LinkButton>
          </div>
        </Card>
      ) : null}

      <Tabs<Tab>
        value={tab}
        onChange={setTab}
        tabs={[
          { value: "tracks", label: "Practice tracks", count: tracks.length },
          { value: "history", label: "Sessions", count: sessions.length },
          { value: "results", label: "Results", count: results.length },
        ]}
      />

      {tab === "tracks" ? (
        <div className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {tracks.map((track) => {
              const Icon = TRACK_ICONS[track.id] ?? BrainCircuit;
              const inProgress = sessions.find((session) => session.track === track.id && session.status !== "completed");
              return (
                <Card key={track.id} hover className="flex h-full flex-col p-5">
                  <div className="flex items-start justify-between gap-3">
                    <span className="flex h-10 w-10 items-center justify-center rounded-xl border border-accent/25 bg-accent/10 text-accent">
                      <Icon className="h-4 w-4" />
                    </span>
                    <Badge tone={inProgress ? "warn" : "neutral"}>{inProgress ? "In progress" : `${track.question_count} questions`}</Badge>
                  </div>
                  <h3 className="mt-3 text-[15px] font-semibold tracking-tight text-white">{track.title}</h3>
                  <p className="mt-1 line-clamp-2 text-[11px] leading-5 text-slate-400">{track.description}</p>
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {Array.from(new Set(track.difficulties)).map((difficulty) => (
                      <span key={difficulty} className="rounded-full border border-white/[0.08] bg-white/[0.03] px-2 py-0.5 text-[9px] text-slate-400">
                        {titleCase(difficulty)}
                      </span>
                    ))}
                    <span className="rounded-full border border-white/[0.08] bg-white/[0.03] px-2 py-0.5 text-[9px] text-slate-400">
                      {track.skill}
                    </span>
                  </div>
                  <div className="mt-auto pt-4">
                    <Button
                      variant={inProgress ? "secondary" : "primary"}
                      size="sm"
                      className="w-full"
                      onClick={() => (inProgress ? navigate(`/interview/${inProgress.id}`) : start(track))}
                      loading={starting === track.id}
                      icon={<Play className="h-3.5 w-3.5" />}
                    >
                      {inProgress ? "Resume interview" : "Start interview"}
                    </Button>
                  </div>
                </Card>
              );
            })}
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <Card className="p-5">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                  <Mic className="h-4 w-4" />
                </span>
                <h2 className="text-[14px] font-semibold text-white">How a session runs</h2>
              </div>
              <div className="mt-3 space-y-2">
                {[
                  "One question at a time, drawn from a curated bank.",
                  "Type your answer as you would say it. Reasoning counts more than a keyword.",
                  "Get a score from 0–10, what worked, what to add, and a stronger model answer.",
                  "Finish early at any point to receive the full report.",
                ].map((line, index) => (
                  <div key={index} className="flex items-start gap-2 text-[11.5px] leading-5 text-slate-300">
                    <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-white/10 bg-white/[0.04] font-mono text-[8.5px] text-slate-400">
                      {index + 1}
                    </span>
                    {line}
                  </div>
                ))}
              </div>
            </Card>

            <Card className="p-5">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
                  <Target className="h-4 w-4" />
                </span>
                <h2 className="text-[14px] font-semibold text-white">Question mix</h2>
              </div>
              <div className="mt-3 space-y-2.5">
                {difficultySummary.map(([difficulty, count]) => (
                  <div key={difficulty}>
                    <div className="flex items-center justify-between text-[10.5px]">
                      <span className="text-slate-300">{titleCase(difficulty)}</span>
                      <span className="text-slate-500">{count} questions</span>
                    </div>
                    <Progress value={(count / Math.max(1, tracks.reduce((sum, track) => sum + track.question_count, 0))) * 100} className="mt-1.5" height="h-1.5" />
                  </div>
                ))}
              </div>
              <p className="mt-3 text-[10px] leading-5 text-slate-500">
                Answers are graded on the server. When an AI provider is configured, feedback is enriched on top of the same rubric.
              </p>
            </Card>
          </div>
        </div>
      ) : null}

      {tab === "history" ? (
        <Card className="p-5">
          <div className="flex items-center gap-2">
            <History className="h-4 w-4 text-accent" />
            <h2 className="text-[14px] font-semibold text-white">Interview sessions</h2>
          </div>
          {sessions.length ? (
            <div className="mt-4 space-y-2">
              {sessions.map((session) => (
                <Link
                  key={session.id}
                  to={`/interview/${session.id}`}
                  className="flex items-center justify-between gap-3 rounded-2xl border border-white/[0.07] bg-white/[0.02] px-3.5 py-3 transition hover:border-white/[0.15] hover:bg-white/[0.04]"
                >
                  <div className="flex min-w-0 items-center gap-3">
                    <span
                      className={cx(
                        "flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border",
                        session.status === "completed"
                          ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300"
                          : "border-amber-400/25 bg-amber-400/10 text-amber-200",
                      )}
                    >
                      {session.status === "completed" ? <CheckCircle2 className="h-4 w-4" /> : <Play className="h-4 w-4" />}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-[11.5px] font-medium text-white">{session.title}</p>
                      <p className="text-[9.5px] text-slate-500">
                        {session.track ? titleCase(session.track) : "Interview"} · {relativeTime(session.updated_at)}
                        {session.score !== null ? ` · ${session.score}/${session.max_score ?? 10} points` : ""}
                      </p>
                    </div>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <Badge tone={session.status === "completed" ? "success" : "warn"}>{session.status === "completed" ? "Complete" : "Active"}</Badge>
                    <ChevronRight className="h-3.5 w-3.5 text-slate-600" />
                  </div>
                </Link>
              ))}
            </div>
          ) : (
            <EmptyState
              icon={<Mic className="h-6 w-6" />}
              title="No sessions yet"
              description="Pick a track and answer the first question. You can stop at any time."
              action={<Button variant="primary" size="sm" onClick={() => setTab("tracks")}>Choose a track</Button>}
              className="py-10"
            />
          )}
        </Card>
      ) : null}

      {tab === "results" ? (
        results.length ? (
          <div className="grid gap-4 lg:grid-cols-2">
            {results.map((result) => (
              <Card key={result.id} className={cx("p-5", result.passed ? "border-emerald-400/20" : "border-amber-400/15")}>
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">{formatDateTime(result.completed_at)}</p>
                    <h3 className="mt-1 text-[14px] font-semibold text-white">{result.title}</h3>
                  </div>
                  <Badge tone={result.passed ? "success" : "warn"} dot>{result.passed ? "Passed" : "Keep practising"}</Badge>
                </div>
                <div className="mt-3 flex items-end justify-between">
                  <span className="text-[26px] font-semibold tracking-tight text-white">
                    {result.score}<span className="text-sm text-slate-500">/{result.max_score}</span>
                  </span>
                  <span className="text-[10px] text-slate-500">{result.accuracy}% accuracy</span>
                </div>
                <Progress value={result.accuracy} className="mt-2" barClassName={result.passed ? "bg-emerald-400" : "bg-amber-400"} />
                <p className="mt-3 line-clamp-3 text-[10.5px] leading-5 text-slate-400">{result.feedback}</p>
              </Card>
            ))}
          </div>
        ) : (
          <Card>
            <EmptyState
              icon={<Trophy className="h-6 w-6" />}
              title="No completed interviews yet"
              description="Finish a session to see your score, strengths and gaps here."
              action={<Button variant="primary" size="sm" onClick={() => setTab("tracks")}>Start a mock interview</Button>}
              className="py-12"
            />
          </Card>
        )
      ) : null}
    </div>
  );
}
