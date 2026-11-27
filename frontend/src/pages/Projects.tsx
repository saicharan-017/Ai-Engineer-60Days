import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowRight,
  Check,
  CircleDot,
  FolderKanban,
  Layers,
  Rocket,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { Link } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatMinutes } from "../lib/format";
import type { Project } from "../types";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  LinkButton,
  Metric,
  PageHeader,
  PageSkeleton,
  Progress,
  Tabs,
} from "../components/ui";
import { useToast } from "../context/Toast";

interface ProjectsPayload {
  items: Project[];
  total: number;
  completed: number;
  in_progress: number;
  capstone: Project | null;
}

type Filter = "all" | "active" | "completed" | "not_started";

const statusLabel: Record<string, string> = {
  not_started: "Not started",
  in_progress: "In progress",
  completed: "Completed",
};

const statusTone: Record<string, "neutral" | "warn" | "success"> = {
  not_started: "neutral",
  in_progress: "warn",
  completed: "success",
};

function ProjectCard({ project }: { project: Project }) {
  const progress = project.progress;
  const remaining = project.milestones.filter((_, index) => !progress.completed_milestones.includes(index));
  const nextMilestone = remaining[0];
  return (
    <Link to={`/projects/${project.slug}`} className="group block">
      <Card hover className={cx("flex h-full flex-col p-5", progress.status === "completed" && "border-emerald-400/20")}>
        <div className="flex items-start justify-between gap-3">
          <div className="flex min-w-0 items-start gap-3">
            <span
              className={cx(
                "flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border text-[11px] font-bold",
                progress.status === "completed"
                  ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                  : "border-accent/25 bg-accent/10 text-[#c7bfff]",
              )}
            >
              {progress.status === "completed" ? <Check className="h-4 w-4" /> : project.is_capstone ? <Rocket className="h-4 w-4" /> : <FolderKanban className="h-4 w-4" />}
            </span>
            <div className="min-w-0">
              <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">
                Week {project.week_number} · {project.level}
              </p>
              <h3 className="mt-1 truncate text-[15px] font-semibold tracking-tight text-white">{project.title}</h3>
              <p className="mt-1 line-clamp-2 text-[11px] leading-5 text-slate-400">{project.subtitle}</p>
            </div>
          </div>
          <Badge tone={statusTone[progress.status] ?? "neutral"}>{statusLabel[progress.status] ?? progress.status}</Badge>
        </div>

        <div className="mt-4">
          <div className="flex items-center justify-between text-[10px] text-slate-500">
            <span>
              {progress.completed_milestones.length}/{progress.milestone_count} milestones
            </span>
            <span className="font-mono text-slate-400">{progress.percent}%</span>
          </div>
          <Progress
            value={progress.percent}
            className="mt-1.5"
            height="h-1.5"
            barClassName={progress.status === "completed" ? "bg-emerald-400" : undefined}
          />
        </div>

        <div className="mt-3 flex flex-wrap gap-1.5">
          {project.skills.slice(0, 4).map((skill) => (
            <span key={skill} className="rounded-full border border-white/[0.08] bg-white/[0.03] px-2 py-0.5 text-[9.5px] text-slate-400">
              {skill}
            </span>
          ))}
          {project.skills.length > 4 ? <span className="text-[9.5px] text-slate-600">+{project.skills.length - 4}</span> : null}
        </div>

        <div className="mt-auto flex items-center justify-between gap-3 border-t border-white/[0.05] pt-3 text-[10px] text-slate-500">
          <span className="flex min-w-0 items-center gap-1.5">
            {nextMilestone ? (
              <>
                <CircleDot className="h-3 w-3 shrink-0 text-accent" />
                <span className="truncate">Next: {nextMilestone.title}</span>
              </>
            ) : (
              <>
                <Trophy className="h-3 w-3 shrink-0 text-emerald-400" />
                <span className="truncate">{progress.feedback ? "Submitted for review" : "All milestones complete"}</span>
              </>
            )}
          </span>
          <span className="flex shrink-0 items-center gap-1 font-semibold text-accent">
            Open <ArrowRight className="h-3 w-3 transition group-hover:translate-x-0.5" />
          </span>
        </div>
      </Card>
    </Link>
  );
}

export function Projects() {
  const [data, setData] = useState<ProjectsPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<Filter>("all");
  const toast = useToast();

  const load = useCallback(async () => {
    try {
      const payload = await api.get<ProjectsPayload>("/projects");
      setData(payload);
    } catch (err) {
      toast.error("Projects could not load", errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const items = data?.items ?? [];
  const filtered = useMemo(() => {
    if (filter === "active") return items.filter((item) => item.progress.status === "in_progress");
    if (filter === "completed") return items.filter((item) => item.progress.status === "completed");
    if (filter === "not_started") return items.filter((item) => item.progress.status === "not_started");
    return items;
  }, [items, filter]);

  if (loading) return <PageSkeleton />;
  if (!data) {
    return (
      <EmptyState
        icon={<FolderKanban className="h-6 w-6" />}
        title="Projects could not load"
        description="Check that the API is running, then try again."
        action={<Button variant="primary" onClick={() => load()}>Retry</Button>}
      />
    );
  }

  const capstone = data.capstone;
  const totalXp = items.reduce((sum, item) => sum + item.xp_reward, 0);
  const earnedXp = items.reduce((sum, item) => sum + (item.progress.status === "completed" ? item.xp_reward : 0), 0);
  const totalMilestones = items.reduce((sum, item) => sum + item.progress.milestone_count, 0);
  const doneMilestones = items.reduce((sum, item) => sum + item.progress.completed_milestones.length, 0);
  const estimatedHours = Math.round((totalMilestones * 35) / 60);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Portfolio builds"
        title={<>Ship evidence, <span className="gradient-text">not just notes</span></>}
        subtitle="Each project turns the week's ideas into something you can demo. Tick milestones as you go, keep the repo URL current, then submit for review."
        actions={
          <LinkButton to="/mentor" variant="secondary" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>
            Ask Maya to scope it
          </LinkButton>
        }
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Metric label="Projects" value={data.total} hint={`${doneMilestones}/${totalMilestones} milestones`} icon={<FolderKanban className="h-4 w-4" />} tone="accent" />
        <Metric label="Completed" value={`${data.completed}/${data.total}`} hint={`${data.in_progress} in progress`} icon={<Trophy className="h-4 w-4" />} tone="success" />
        <Metric label="Project XP" value={`${earnedXp}/${totalXp}`} hint="Awarded once per project" icon={<Target className="h-4 w-4" />} tone="mint" />
        <Metric label="Build time" value={`~${estimatedHours}h`} hint="Across all milestones" icon={<Layers className="h-4 w-4" />} tone="warn" />
      </div>

      {capstone ? (
        <Card className="relative overflow-hidden p-0">
          <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent/20 blur-[90px]" />
          <div className="pointer-events-none absolute -bottom-24 left-1/3 h-56 w-56 rounded-full bg-mint/10 blur-[80px]" />
          <div className="relative grid gap-0 lg:grid-cols-[1.55fr_0.85fr]">
            <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
              <div className="flex flex-wrap items-center gap-2">
                <Badge tone="accent" dot>Capstone</Badge>
                <span className="chip">Week {capstone.week_number}</span>
                <span className="chip border-mint/20 bg-mint/[0.07] text-mint">{capstone.xp_reward} XP</span>
              </div>
              <h2 className="mt-3 text-2xl font-semibold tracking-tight text-white sm:text-[27px]">{capstone.title}</h2>
              <p className="mt-2 max-w-2xl text-[12.5px] leading-6 text-slate-400">{capstone.subtitle}</p>
              <div className="mt-4 flex flex-wrap gap-2">
                {capstone.skills.map((skill) => (
                  <span key={skill} className="rounded-full border border-white/[0.09] bg-white/[0.04] px-2.5 py-1 text-[10px] text-slate-300">
                    {skill}
                  </span>
                ))}
              </div>
              <div className="mt-5 flex flex-wrap items-center gap-2.5">
                <LinkButton to={`/projects/${capstone.slug}`} variant="primary" size="sm" icon={<Rocket className="h-3.5 w-3.5" />}>
                  {capstone.progress.status === "not_started" ? "Open the capstone brief" : "Continue the capstone"}
                </LinkButton>
                <span className="text-[10px] text-slate-500">
                  {capstone.progress.completed_milestones.length}/{capstone.progress.milestone_count} milestones · {formatMinutes(capstone.progress.milestone_count * 35)} remaining
                </span>
              </div>
            </div>
            <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
              <div>
                <p className="eyebrow">Capstone progress</p>
                <div className="mt-2 flex items-end justify-between">
                  <span className="text-[30px] font-semibold tracking-tight text-white">{capstone.progress.percent}%</span>
                  <Badge tone={statusTone[capstone.progress.status] ?? "neutral"}>{statusLabel[capstone.progress.status] ?? capstone.progress.status}</Badge>
                </div>
                <Progress value={capstone.progress.percent} className="mt-2" />
                <p className="mt-2 text-[10px] leading-5 text-slate-500">
                  {capstone.progress.feedback ?? "Finish every milestone, then submit the repository for mentor review."}
                </p>
              </div>
              <div className="space-y-1.5">
                {capstone.milestones.slice(0, 4).map((milestone, index) => {
                  const done = capstone.progress.completed_milestones.includes(index);
                  return (
                    <div key={index} className="flex items-center gap-2 text-[10.5px]">
                      <span
                        className={cx(
                          "flex h-4 w-4 shrink-0 items-center justify-center rounded-full border",
                          done ? "border-emerald-400/40 bg-emerald-400/15 text-emerald-300" : "border-white/10 bg-white/[0.03] text-slate-600",
                        )}
                      >
                        {done ? <Check className="h-2.5 w-2.5" /> : <span className="font-mono text-[8px]">{index + 1}</span>}
                      </span>
                      <span className={cx("truncate", done ? "text-slate-400 line-through decoration-slate-600" : "text-slate-300")}>{milestone.title}</span>
                    </div>
                  );
                })}
                {capstone.milestones.length > 4 ? (
                  <p className="pl-6 text-[9.5px] text-slate-600">+{capstone.milestones.length - 4} more milestones</p>
                ) : null}
              </div>
            </div>
          </div>
        </Card>
      ) : null}

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <Tabs<Filter>
          value={filter}
          onChange={setFilter}
          tabs={[
            { value: "all", label: "All projects", count: items.length },
            { value: "active", label: "In progress", count: data.in_progress },
            { value: "completed", label: "Completed", count: data.completed },
            { value: "not_started", label: "Not started", count: items.length - data.completed - data.in_progress },
          ]}
        />
        <p className="text-[10.5px] text-slate-500">Milestones save instantly to your account.</p>
      </div>

      {filtered.length ? (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {filtered.map((project) => (
            <ProjectCard key={project.slug} project={project} />
          ))}
        </div>
      ) : (
        <Card>
          <EmptyState
            icon={<FolderKanban className="h-6 w-6" />}
            title="Nothing in this filter"
            description="Switch filters, or open a project to make the first milestone count."
            action={<Button variant="secondary" size="sm" onClick={() => setFilter("all")}>Show all projects</Button>}
          />
        </Card>
      )}
    </div>
  );
}
