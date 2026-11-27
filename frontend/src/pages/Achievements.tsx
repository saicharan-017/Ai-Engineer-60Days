import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Award,
  CheckCircle2,
  Flame,
  Lock,
  RefreshCw,
  Sparkles,
  Star,
  Target,
  TrendingUp,
  Trophy,
  Zap,
} from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx, relativeTime } from "../lib/format";
import type { Achievement, LevelInfo } from "../types";
import { achievementIcon, tierStyle } from "../lib/icons";
import { Badge, Button, Card, EmptyState, LinkButton, Metric, PageHeader, PageSkeleton, Progress, Tabs } from "../components/ui";
import { useToast } from "../context/Toast";

interface AchievementsPayload {
  items: Achievement[];
  earned_count: number;
  total: number;
  xp: number;
  level: LevelInfo;
  recent: { title: string; detail: string; xp: number; occurred_at: string }[];
}

type Filter = "all" | "earned" | "locked";

export function Achievements() {
  const [data, setData] = useState<AchievementsPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<Filter>("all");
  const toast = useToast();

  const load = useCallback(async () => {
    try {
      const payload = await api.get<AchievementsPayload>("/achievements");
      setData(payload);
    } catch (err) {
      toast.error("Achievements could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const items = data?.items ?? [];
  const locked = useMemo(() => items.filter((item) => !item.earned), [items]);
  const filtered = useMemo(() => {
    if (filter === "earned") return items.filter((item) => item.earned);
    if (filter === "locked") return locked;
    return items;
  }, [items, locked, filter]);

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<Award className="h-6 w-6" />}
        title="Achievements could not load"
        description="Check the API and try again."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  const earnedPct = data.total ? Math.round((data.earned_count / data.total) * 100) : 0;
  const nextUp = locked.slice().sort((a, b) => b.progress - a.progress)[0];
  const tierCounts = items.reduce<Record<string, number>>((acc, item) => {
    if (!item.earned) return acc;
    const key = tierStyle(item.tier).label;
    acc[key] = (acc[key] ?? 0) + 1;
    return acc;
  }, {});

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Achievements"
        title={<>Milestones with <span className="gradient-text">real evidence</span></>}
        subtitle="Every award is tied to something you actually finished: lessons, checks, submissions, projects or consistency. No participation trophies."
        actions={
          <Button variant="secondary" size="sm" onClick={() => load()} icon={<RefreshCw className="h-3.5 w-3.5" />}>
            Refresh
          </Button>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Earned" value={`${data.earned_count}/${data.total}`} hint={`${earnedPct}% of the collection`} icon={<Trophy className="h-4 w-4" />} tone="success" />
        <Metric label="Total XP" value={data.xp.toLocaleString()} hint={`Level ${data.level.level} · ${data.level.level_title}`} icon={<Zap className="h-4 w-4" />} tone="accent" />
        <Metric label="Next up" value={nextUp ? `${nextUp.progress}%` : "Complete"} hint={nextUp ? nextUp.title : "Everything unlocked"} icon={<Target className="h-4 w-4" />} tone="warn" />
        <Metric label="Recent unlocks" value={data.recent.length} hint="Latest achievement activity" icon={<Sparkles className="h-4 w-4" />} tone="mint" />
      </div>

      <div className="grid gap-4 lg:grid-cols-[minmax(0,1.25fr)_minmax(0,1fr)]">
        <Card className="relative overflow-hidden p-5 sm:p-6">
          <div className="pointer-events-none absolute -right-20 -top-24 h-64 w-64 rounded-full bg-accent/15 blur-[90px]" />
          <div className="relative flex flex-wrap items-start justify-between gap-4">
            <div className="flex items-start gap-3">
              <span className="flex h-12 w-12 items-center justify-center rounded-2xl accent-gradient shadow-[0_12px_34px_-14px_rgba(139,124,255,0.9)]">
                <Star className="h-6 w-6 text-[#0a0b14]" />
              </span>
              <div>
                <p className="eyebrow">Current standing</p>
                <h2 className="mt-1 text-xl font-semibold tracking-tight text-white">
                  {data.level.level_title} <span className="text-slate-500">· Level {data.level.level}</span>
                </h2>
                <p className="mt-1 text-[11px] text-slate-400">
                  {data.level.xp_into_level} / {data.level.xp_for_next} XP into this level
                </p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-[26px] font-semibold tracking-tight text-white">{earnedPct}%</p>
              <p className="text-[9.5px] text-slate-500">{data.earned_count} of {data.total} awards</p>
            </div>
          </div>
          <Progress value={data.level.progress} className="mt-4" />
          <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[10px] text-slate-500">
            <span>{data.level.next_level_xp} XP needed for level {data.level.level + 1}</span>
            <span>{data.xp.toLocaleString()} XP total</span>
          </div>
          <div className="mt-4 flex flex-wrap gap-1.5">
            {Object.entries(tierCounts).map(([tier, count]) => (
              <span key={tier} className={cx("rounded-full border px-2.5 py-1 text-[10px] font-semibold", tierStyle(tier).className)}>
                {count} {tier}
              </span>
            ))}
            {!Object.keys(tierCounts).length ? <span className="text-[10px] text-slate-500">Your first award is one lesson away.</span> : null}
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-center gap-2">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
              <TrendingUp className="h-4 w-4" />
            </span>
            <div>
              <h2 className="text-[14px] font-semibold text-white">Closest to unlock</h2>
              <p className="text-[10px] text-slate-500">Based on current progress</p>
            </div>
          </div>
          {locked.length ? (
            <div className="mt-3 space-y-2.5">
              {locked
                .slice()
                .sort((a, b) => b.progress - a.progress)
                .slice(0, 4)
                .map((item) => {
                  const Icon = achievementIcon(item.icon);
                  return (
                    <div key={item.slug} className="rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="flex min-w-0 items-center gap-2">
                          <Icon className="h-3.5 w-3.5 shrink-0 text-slate-400" />
                          <span className="truncate text-[10.5px] font-medium text-slate-200">{item.title}</span>
                        </span>
                        <span className="shrink-0 font-mono text-[9px] text-slate-500">{item.progress}%</span>
                      </div>
                      <Progress value={item.progress} className="mt-1.5" height="h-1" />
                      <p className="mt-1 text-[9px] text-slate-600">
                        {item.current} / {item.target} · {item.xp_reward} XP
                      </p>
                    </div>
                  );
                })}
            </div>
          ) : (
            <div className="mt-4 rounded-2xl border border-emerald-400/15 bg-emerald-400/[0.05] p-4">
              <p className="flex items-center gap-2 text-[11px] text-emerald-200">
                <CheckCircle2 className="h-4 w-4" /> Every achievement is unlocked. Remarkable.
              </p>
            </div>
          )}
        </Card>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <Tabs<Filter>
          value={filter}
          onChange={setFilter}
          tabs={[
            { value: "all", label: "All awards", count: items.length },
            { value: "earned", label: "Earned", count: data.earned_count },
            { value: "locked", label: "Locked", count: locked.length },
          ]}
        />
        <p className="text-[10.5px] text-slate-500">Progress updates automatically as you study.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {filtered.map((item) => {
          const Icon = achievementIcon(item.icon);
          const tier = tierStyle(item.tier);
          return (
            <Card
              key={item.slug}
              className={cx(
                "relative overflow-hidden p-5 transition",
                item.earned ? "border-white/[0.1]" : "opacity-90 hover:opacity-100",
              )}
            >
              {item.earned ? (
                <div className={cx("pointer-events-none absolute -right-16 -top-16 h-40 w-40 rounded-full bg-gradient-to-br to-transparent blur-[50px]", tier.ring)} />
              ) : null}
              <div className="relative flex items-start justify-between gap-3">
                <span
                  className={cx(
                    "flex h-11 w-11 items-center justify-center rounded-2xl border",
                    item.earned ? tier.className : "border-white/[0.08] bg-white/[0.035] text-slate-600",
                  )}
                >
                  <Icon className="h-5 w-5" />
                </span>
                <div className="flex flex-col items-end gap-1">
                  <span className={cx("rounded-full border px-2 py-0.5 text-[9px] font-semibold", tier.className)}>{tier.label}</span>
                  {item.earned ? (
                    <span className="flex items-center gap-1 text-[9px] text-emerald-400"><CheckCircle2 className="h-2.5 w-2.5" /> Earned</span>
                  ) : (
                    <span className="flex items-center gap-1 text-[9px] text-slate-600"><Lock className="h-2.5 w-2.5" /> Locked</span>
                  )}
                </div>
              </div>
              <h3 className="relative mt-3 text-[13.5px] font-semibold text-white">{item.title}</h3>
              <p className="relative mt-1 min-h-[32px] text-[10.5px] leading-5 text-slate-400">{item.description}</p>
              <div className="relative mt-3">
                <div className="flex items-center justify-between text-[9px] text-slate-500">
                  <span>{item.earned ? "Complete" : `${item.current} / ${item.target}`}</span>
                  <span className="flex items-center gap-1"><Zap className="h-2.5 w-2.5 text-accent" /> +{item.xp_reward} XP</span>
                </div>
                <Progress value={item.earned ? 100 : item.progress} className="mt-1.5" height="h-1.5" barClassName={item.earned ? "bg-emerald-400" : undefined} />
              </div>
              {item.earned_at ? (
                <p className="relative mt-2 text-[9px] text-slate-600">Unlocked {relativeTime(item.earned_at)}</p>
              ) : null}
            </Card>
          );
        })}
      </div>

      {!filtered.length ? (
        <Card>
          <EmptyState
            icon={<Award className="h-6 w-6" />}
            title={filter === "earned" ? "No awards in this view" : "Nothing locked — nice"}
            description={filter === "earned" ? "Complete your next lesson to unlock the first award." : "Switch to all awards to review the collection."}
            action={<Button variant="secondary" size="sm" onClick={() => setFilter("all")}>Show all awards</Button>}
          />
        </Card>
      ) : null}

      {data.recent.length ? (
        <Card className="p-5">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Flame className="h-4 w-4 text-warn" />
              <h2 className="text-[14px] font-semibold text-white">Recent achievement activity</h2>
            </div>
            <Badge tone="neutral">{data.recent.length} events</Badge>
          </div>
          <div className="mt-3 grid gap-2 md:grid-cols-2">
            {data.recent.map((item, index) => (
              <div key={`${item.title}-${index}`} className="flex items-start justify-between gap-3 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2.5">
                <div className="min-w-0">
                  <p className="truncate text-[10.5px] font-medium text-slate-200">{item.title}</p>
                  <p className="mt-0.5 line-clamp-1 text-[9px] text-slate-500">{item.detail}</p>
                </div>
                <div className="shrink-0 text-right">
                  {item.xp ? <p className="text-[10px] font-semibold text-accent">+{item.xp} XP</p> : null}
                  <p className="text-[8.5px] text-slate-600">{relativeTime(item.occurred_at)}</p>
                </div>
              </div>
            ))}
          </div>
        </Card>
      ) : null}

      <Card className="flex flex-col items-start justify-between gap-3 p-5 sm:flex-row sm:items-center">
        <p className="text-[11px] leading-5 text-slate-400">
          The next award is usually one focused session away. Consistency compounds faster than intensity.
        </p>
        <div className="flex shrink-0 gap-2">
          <LinkButton to="/dashboard" variant="secondary" size="sm">Back to dashboard</LinkButton>
          <LinkButton to="/curriculum" variant="primary" size="sm" icon={<Award className="h-3.5 w-3.5" />}>Continue learning</LinkButton>
        </div>
      </Card>
    </div>
  );
}
