import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  Check,
  ChevronRight,
  CircleDot,
  Code2,
  Filter,
  Flame,
  Search,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, difficultyTone } from "../lib/format";
import type { Problem } from "../types";
import { Badge, Button, Card, CardHeader, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress, Tabs } from "../components/ui";
import { useToast } from "../context/Toast";

interface ArenaPayload {
  items: Problem[];
  total: number;
  solved_count: number;
  categories: string[];
  daily_problem: Problem | null;
}

type SolvedFilter = "all" | "solved" | "unsolved";

export function Arena() {
  const [data, setData] = useState<ArenaPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [difficulty, setDifficulty] = useState("all");
  const [category, setCategory] = useState("all");
  const [solved, setSolved] = useState<SolvedFilter>("all");
  const toast = useToast();
  const navigate = useNavigate();

  const load = useCallback(async () => {
    try {
      const payload = await api.get<ArenaPayload>("/coding/problems");
      setData(payload);
    } catch (err) {
      toast.error("The Arena could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const items = data?.items ?? [];
  const difficulties = useMemo(
    () => Array.from(new Set(items.map((item) => item.difficulty.toLowerCase()))).sort(),
    [items],
  );

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    return items.filter((item) => {
      if (difficulty !== "all" && item.difficulty.toLowerCase() !== difficulty) return false;
      if (category !== "all" && item.category !== category) return false;
      if (solved === "solved" && !item.solved) return false;
      if (solved === "unsolved" && item.solved) return false;
      if (query && !`${item.title} ${item.category} ${item.skill}`.toLowerCase().includes(query)) return false;
      return true;
    });
  }, [items, difficulty, category, solved, search]);

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<Code2 className="h-6 w-6" />}
        title="The Arena could not load"
        description="Check the API and try again."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  const daily = data.daily_problem ?? items[0] ?? null;
  const solvedPct = data.total ? Math.round((data.solved_count / data.total) * 100) : 0;
  const attemptTotal = items.reduce((sum, item) => sum + (item.attempts ?? 0), 0);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Coding arena"
        title={<>Graded problems, <span className="gradient-text">hidden tests</span></>}
        subtitle="Every submission is judged against cases you cannot see. Read the failing case, form one hypothesis, and change one thing at a time."
        actions={
          <>
            <LinkButton to="/lab" variant="secondary" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>
              Practice lab
            </LinkButton>
            <Button variant="ghost" size="sm" onClick={() => load()}>
              Refresh
            </Button>
          </>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Problems" value={data.total} hint={`${data.categories.length} categories`} icon={<Code2 className="h-4 w-4" />} tone="accent" />
        <Metric label="Solved" value={`${data.solved_count}/${data.total}`} hint={`${solvedPct}% acceptance coverage`} icon={<Trophy className="h-4 w-4" />} tone="success" />
        <Metric label="Attempts" value={attemptTotal} hint="Across every problem" icon={<Target className="h-4 w-4" />} tone="warn" />
        <Metric label="Daily challenge" value={daily?.solved ? "Solved" : "Open"} hint={daily ? daily.title : "No problem yet"} icon={<Flame className="h-4 w-4" />} tone="mint" />
      </div>

      {daily ? (
        <Card className="relative overflow-hidden p-0">
          <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent/20 blur-[90px]" />
          <div className="pointer-events-none absolute -bottom-24 left-1/4 h-56 w-56 rounded-full bg-mint/10 blur-[80px]" />
          <div className="relative grid gap-0 lg:grid-cols-[1.5fr_0.8fr]">
            <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
              <div className="flex flex-wrap items-center gap-2">
                <Badge tone="accent" dot>Daily problem</Badge>
                <span className={cx("inline-flex items-center rounded-full border px-2.5 py-1 text-[11px] font-semibold capitalize", difficultyTone(daily.difficulty))}>
                  {daily.difficulty}
                </span>
                <Badge tone="neutral">{daily.category}</Badge>
                {daily.solved ? <Badge tone="success"><Check className="h-3 w-3" /> Accepted</Badge> : null}
              </div>
              <h2 className="mt-4 text-2xl font-semibold tracking-tight text-white sm:text-[28px]">{daily.title}</h2>
              <p className="mt-2 max-w-2xl whitespace-pre-wrap text-[12.5px] leading-6 text-slate-400">
                {daily.statement.length > 300 ? `${daily.statement.slice(0, 300)}…` : daily.statement}
              </p>
              <div className="mt-4 flex flex-wrap items-center gap-4 text-[11px] text-slate-500">
                <span>{daily.test_count} tests</span>
                <span>{daily.xp_reward} XP</span>
                <span>{daily.time_limit_seconds}s limit</span>
                <span>{daily.attempts ?? 0} attempts</span>
              </div>
              <div className="mt-5 flex flex-wrap gap-2.5">
                <Button
                  variant="primary"
                  icon={<Code2 className="h-4 w-4" />}
                  onClick={() => navigate(`/arena/${daily.slug}`)}
                >
                  {daily.solved ? "Review the solution" : "Open the challenge"}
                </Button>
                <LinkButton to="/assessments" variant="secondary" size="md">
                  Weekly checks
                </LinkButton>
              </div>
            </div>
            <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
              <div>
                <p className="eyebrow">Arena progress</p>
                <p className="mt-1 text-[26px] font-semibold tracking-tight text-white">
                  {data.solved_count}<span className="text-base text-slate-500">/{data.total}</span>
                </p>
                <Progress value={solvedPct} className="mt-3" />
                <p className="mt-2 text-[10.5px] text-slate-500">{solvedPct}% of published problems accepted</p>
              </div>
              <div className="space-y-2 text-[10.5px]">
                {data.categories.slice(0, 4).map((name) => {
                  const group = items.filter((item) => item.category === name);
                  const done = group.filter((item) => item.solved).length;
                  return (
                    <div key={name} className="flex items-center justify-between gap-2 text-slate-500">
                      <span className="truncate">{name}</span>
                      <span className="font-mono text-slate-400">{done}/{group.length}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </Card>
      ) : null}

      <Card className="p-4">
        <div className="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
          <Tabs
            value={solved}
            onChange={setSolved}
            tabs={[
              { value: "all", label: "All problems", count: data.total },
              { value: "unsolved", label: "Unsolved", count: data.total - data.solved_count },
              { value: "solved", label: "Solved", count: data.solved_count },
            ]}
          />
          <div className="flex flex-wrap items-center gap-2">
            <div className="relative min-w-[180px] flex-1 sm:flex-none">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search problems…"
                className="input h-9 py-0 pl-9 text-[12px]"
              />
            </div>
            <div className="relative">
              <Filter className="pointer-events-none absolute left-2.5 top-1/2 h-3 w-3 -translate-y-1/2 text-slate-500" />
              <select
                value={difficulty}
                onChange={(event) => setDifficulty(event.target.value)}
                className="input h-9 appearance-none py-0 pl-8 pr-7 text-[11.5px] capitalize"
                aria-label="Filter difficulty"
              >
                <option value="all">All levels</option>
                {difficulties.map((level) => (
                  <option key={level} value={level}>{level}</option>
                ))}
              </select>
              <ChevronRight className="pointer-events-none absolute right-2 top-1/2 h-3 w-3 -translate-y-1/2 rotate-90 text-slate-500" />
            </div>
            <div className="relative">
              <select
                value={category}
                onChange={(event) => setCategory(event.target.value)}
                className="input h-9 max-w-[190px] appearance-none py-0 pr-7 text-[11.5px]"
                aria-label="Filter category"
              >
                <option value="all">All categories</option>
                {data.categories.map((name) => (
                  <option key={name} value={name}>{name}</option>
                ))}
              </select>
              <ChevronRight className="pointer-events-none absolute right-2 top-1/2 h-3 w-3 -translate-y-1/2 rotate-90 text-slate-500" />
            </div>
          </div>
        </div>
      </Card>

      {filtered.length ? (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          {filtered.map((problem) => (
            <Link
              key={problem.slug}
              to={`/arena/${problem.slug}`}
              className="group flex h-full flex-col rounded-3xl border border-white/[0.07] bg-white/[0.032] p-4 shadow-[0_24px_70px_-44px_rgba(0,0,0,0.9)] transition-all duration-300 hover:border-white/[0.15] hover:bg-white/[0.055]"
            >
              <div className="flex items-start justify-between gap-3">
                <span className={cx("flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border", problem.solved ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300" : "border-white/10 bg-white/[0.04] text-slate-400")}>
                  {problem.solved ? <Check className="h-4 w-4" /> : <Code2 className="h-4 w-4" />}
                </span>
                <span className={cx("inline-flex items-center rounded-full border px-2 py-0.5 text-[9.5px] font-semibold capitalize", difficultyTone(problem.difficulty))}>
                  {problem.difficulty}
                </span>
              </div>
              <h3 className="mt-3 text-[14px] font-semibold tracking-tight text-white transition group-hover:text-white">{problem.title}</h3>
              <p className="mt-1 line-clamp-2 text-[11px] leading-5 text-slate-400">{problem.statement}</p>
              <div className="mt-3 flex flex-wrap items-center gap-2 text-[9.5px] text-slate-500">
                <span className="chip px-2 py-0.5 text-[9.5px]">{problem.category}</span>
                <span>{problem.test_count} tests</span>
                <span>·</span>
                <span>{problem.xp_reward} XP</span>
                {problem.attempts ? <><span>·</span><span>{problem.attempts} tries</span></> : null}
              </div>
              <div className="mt-auto flex items-center justify-between pt-4">
                <span className={cx("text-[10px] font-semibold", problem.solved ? "text-emerald-300" : "text-[#c7bfff]")}>
                  {problem.solved ? "Accepted" : problem.attempts ? "Continue" : "Start"}
                </span>
                <ArrowRight className="h-3.5 w-3.5 text-slate-500 transition group-hover:translate-x-0.5 group-hover:text-white" />
              </div>
            </Link>
          ))}
        </div>
      ) : (
        <Card>
          <EmptyState
            icon={<CircleDot className="h-6 w-6" />}
            title="No problems match those filters"
            description="Try a broader difficulty, another category, or clear the search."
            action={
              <Button
                variant="secondary"
                size="sm"
                onClick={() => {
                  setSearch("");
                  setDifficulty("all");
                  setCategory("all");
                  setSolved("all");
                }}
              >
                Clear filters
              </Button>
            }
          />
        </Card>
      )}

      <Card className="flex flex-col items-start justify-between gap-3 p-4 sm:flex-row sm:items-center">
        <div className="flex items-center gap-2 text-[10.5px] text-slate-500">
          <Target className="h-3.5 w-3.5 text-accent" />
          Hidden tests protect the answer key. After acceptance, read the model solution and compare reasoning — not just lines of code.
        </div>
        <LinkButton to="/analytics" size="sm" variant="ghost">
          View coding analytics <ArrowRight className="h-3 w-3" />
        </LinkButton>
      </Card>
    </div>
  );
}
