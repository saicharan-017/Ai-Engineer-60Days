import { useCallback, useEffect, useMemo, useState } from "react";
import {
  ArrowLeft,
  ArrowUpRight,
  Check,
  CheckCircle2,
  Circle,
  Clock3,
  Code2,
  ExternalLink,
  FileText,
  FolderGit2,
  Layers,
  Link2,
  Rocket,
  Save,
  Send,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { useNavigate, useParams } from "react-router-dom";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime, formatMinutes } from "../lib/format";
import type { Project } from "../types";
import { Markdown } from "../components/Markdown";
import { Badge, Button, Card, EmptyState, LinkButton, Modal, PageSkeleton, Progress } from "../components/ui";
import { useToast } from "../context/Toast";
import { useAuth } from "../context/Auth";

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

export function ProjectDetail() {
  const { slug = "" } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const { refresh } = useAuth();

  const [project, setProject] = useState<Project | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [toggling, setToggling] = useState(false);
  const [savingDraft, setSavingDraft] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitOpen, setSubmitOpen] = useState(false);
  const [repoUrl, setRepoUrl] = useState("");
  const [demoUrl, setDemoUrl] = useState("");
  const [notes, setNotes] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      const payload = await api.get<Project>(`/projects/${slug}`);
      setProject(payload);
      setRepoUrl(payload.progress.repo_url ?? "");
      setDemoUrl(payload.progress.demo_url ?? "");
      setNotes(payload.progress.notes ?? "");
      document.title = `${payload.title} · Projects`;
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

  const completed = useMemo(() => new Set(project?.progress.completed_milestones ?? []), [project]);
  const totalMilestones = project?.milestones.length ?? 0;
  const doneCount = completed.size;
  const allDone = totalMilestones > 0 && doneCount >= totalMilestones;
  const percent = totalMilestones ? Math.round((doneCount / totalMilestones) * 100) : 0;
  const isCompleted = project?.progress.status === "completed";
  const dirty =
    !!project &&
    (repoUrl !== (project.progress.repo_url ?? "") ||
      demoUrl !== (project.progress.demo_url ?? "") ||
      notes !== (project.progress.notes ?? ""));

  const applyPayload = useCallback(
    (payload: Project, options: { xpToast?: boolean } = {}) => {
      setProject(payload);
      if (payload.xp_awarded) {
        toast.xp("Project XP awarded", `${payload.title} · +${payload.xp_awarded} XP`);
        void refresh();
      } else if (options.xpToast) {
        toast.success("Project updated", "Your milestones and links are saved.");
      }
      if (payload.new_achievements?.length) {
        toast.xp(`Achievement unlocked: ${payload.new_achievements[0].title}`, payload.new_achievements[0].tier);
      }
    },
    [refresh, toast],
  );

  const toggleMilestone = async (index: number) => {
    if (!project || toggling) return;
    const next = new Set(completed);
    if (next.has(index)) next.delete(index);
    else next.add(index);
    setToggling(true);
    // Optimistic update keeps the checklist responsive; the server response is authoritative.
    setProject({
      ...project,
      progress: { ...project.progress, completed_milestones: Array.from(next).sort((a, b) => a - b) },
    });
    try {
      const payload = await api.patch<Project>(`/projects/${slug}`, {
        completed_milestones: Array.from(next).sort((a, b) => a - b),
      });
      applyPayload(payload);
    } catch (err) {
      toast.error("Could not save that milestone", errorMessage(err));
      await load();
    } finally {
      setToggling(false);
    }
  };

  const saveDraft = async () => {
    if (!project || savingDraft) return;
    setSavingDraft(true);
    try {
      const payload = await api.patch<Project>(`/projects/${slug}`, {
        repo_url: repoUrl.trim() || null,
        demo_url: demoUrl.trim() || null,
        notes: notes.trim() || null,
      });
      applyPayload(payload, { xpToast: true });
    } catch (err) {
      toast.error("Could not save your notes", errorMessage(err));
    } finally {
      setSavingDraft(false);
    }
  };

  const submit = async () => {
    if (!project || submitting) return;
    if (!repoUrl.trim().match(/^https?:\/\//)) {
      toast.error("A repository link is required", "Use a full URL starting with http:// or https://.");
      return;
    }
    setSubmitting(true);
    try {
      const payload = await api.post<Project>(`/projects/${slug}/submit`, {
        repo_url: repoUrl.trim(),
        demo_url: demoUrl.trim() || null,
        notes: notes.trim(),
      });
      applyPayload(payload);
      setSubmitOpen(false);
      toast.success("Submitted for review", payload.message ?? "Your project is now part of your portfolio.");
    } catch (err) {
      toast.error("Could not submit the project", errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <PageSkeleton />;
  if (!project) {
    return (
      <EmptyState
        icon={<FolderGit2 className="h-6 w-6" />}
        title="Project not found"
        description={loadError ?? "This build may have been unpublished."}
        action={<LinkButton to="/projects" variant="primary">Back to projects</LinkButton>}
      />
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <button
          onClick={() => navigate("/projects")}
          className="flex items-center gap-2 text-[11px] font-medium text-slate-400 transition hover:text-white"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> All projects
        </button>
        <div className="flex flex-wrap items-center gap-2">
          <Badge tone={statusTone[project.progress.status] ?? "neutral"} dot>
            {statusLabel[project.progress.status] ?? project.progress.status}
          </Badge>
          <Badge tone="accent">{project.xp_reward} XP</Badge>
          {project.is_capstone ? <Badge tone="mint">Capstone</Badge> : null}
        </div>
      </div>

      <Card className="relative overflow-hidden p-0">
        <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent/16 blur-[90px]" />
        <div className="relative grid gap-0 lg:grid-cols-[1.55fr_0.85fr]">
          <div className="border-white/[0.06] p-5 sm:p-7 lg:border-r">
            <p className="eyebrow">Week {project.week_number} · {project.level}</p>
            <h1 className="mt-2 text-2xl font-semibold tracking-tight text-white sm:text-[30px]">{project.title}</h1>
            <p className="mt-2 max-w-2xl text-[13px] leading-6 text-slate-400">{project.description}</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {project.skills.map((skill) => (
                <span key={skill} className="rounded-full border border-white/[0.09] bg-white/[0.04] px-2.5 py-1 text-[10px] text-slate-300">
                  {skill}
                </span>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap gap-2">
              <span className="chip"><Layers className="h-3 w-3 text-accent" /> {project.milestones.length} milestones</span>
              <span className="chip"><Clock3 className="h-3 w-3 text-mint" /> ~{formatMinutes(project.milestones.length * 35)}</span>
              <span className="chip"><Target className="h-3 w-3 text-warn" /> {project.requirements.length} requirements</span>
            </div>
          </div>

          <div className="flex flex-col justify-between gap-4 bg-white/[0.018] p-5 sm:p-7">
            <div>
              <p className="eyebrow">Your build</p>
              <div className="mt-2 flex items-end justify-between">
                <span className="text-[30px] font-semibold tracking-tight text-white">{percent}%</span>
                <span className="text-[10px] text-slate-500">{doneCount}/{totalMilestones} milestones</span>
              </div>
              <Progress value={percent} className="mt-2" barClassName={isCompleted ? "bg-emerald-400" : undefined} />
              <div className="mt-4 grid grid-cols-2 gap-2 text-[10.5px]">
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Status</p>
                  <p className="mt-0.5 font-semibold text-white">{statusLabel[project.progress.status] ?? project.progress.status}</p>
                </div>
                <div className="rounded-xl border border-white/[0.06] bg-white/[0.025] px-2.5 py-2">
                  <p className="text-[9px] uppercase tracking-[0.1em] text-slate-500">Completed</p>
                  <p className="mt-0.5 font-semibold text-white">
                    {project.progress.completed_at ? formatDateTime(project.progress.completed_at) : "—"}
                  </p>
                </div>
              </div>
            </div>
            <div className="space-y-1.5">
              {project.progress.repo_url ? (
                <a
                  href={project.progress.repo_url}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center justify-between rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2 text-[10.5px] text-slate-300 transition hover:border-white/[0.16] hover:text-white"
                >
                  <span className="flex items-center gap-2"><FolderGit2 className="h-3.5 w-3.5 text-accent" /> Repository</span>
                  <ExternalLink className="h-3 w-3" />
                </a>
              ) : null}
              {project.progress.demo_url ? (
                <a
                  href={project.progress.demo_url}
                  target="_blank"
                  rel="noreferrer"
                  className="flex items-center justify-between rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2 text-[10.5px] text-slate-300 transition hover:border-white/[0.16] hover:text-white"
                >
                  <span className="flex items-center gap-2"><Link2 className="h-3.5 w-3.5 text-mint" /> Live demo</span>
                  <ExternalLink className="h-3 w-3" />
                </a>
              ) : null}
              {!project.progress.repo_url && !project.progress.demo_url ? (
                <p className="text-[10px] leading-5 text-slate-500">Add your repository and demo links below — they become part of your portfolio.</p>
              ) : null}
            </div>
          </div>
        </div>
      </Card>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.5fr)_minmax(0,0.9fr)]">
        <div className="space-y-4">
          <Card className="p-5">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                  <Rocket className="h-4 w-4" />
                </span>
                <div>
                  <h2 className="text-[14px] font-semibold text-white">Milestones</h2>
                  <p className="text-[10px] text-slate-500">Tick each one as you finish it. Progress saves instantly.</p>
                </div>
              </div>
              <Badge tone={allDone ? "success" : "neutral"}>{doneCount}/{totalMilestones}</Badge>
            </div>

            <div className="mt-4 space-y-2">
              {project.milestones.map((milestone, index) => {
                const done = completed.has(index);
                return (
                  <button
                    key={index}
                    onClick={() => toggleMilestone(index)}
                    disabled={toggling}
                    className={cx(
                      "flex w-full items-start gap-3 rounded-2xl border px-3.5 py-3 text-left transition disabled:opacity-70",
                      done
                        ? "border-emerald-400/20 bg-emerald-400/[0.055]"
                        : "border-white/[0.07] bg-white/[0.02] hover:border-white/[0.15] hover:bg-white/[0.04]",
                    )}
                  >
                    <span
                      className={cx(
                        "mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border transition",
                        done ? "border-emerald-400/50 bg-emerald-400/20 text-emerald-300" : "border-white/15 bg-white/[0.03] text-slate-600",
                      )}
                    >
                      {done ? <Check className="h-3 w-3" /> : <Circle className="h-2.5 w-2.5" />}
                    </span>
                    <span className="min-w-0 flex-1">
                      <span className={cx("block text-[12px] font-semibold", done ? "text-slate-300 line-through decoration-slate-600" : "text-white")}>
                        {milestone.title}
                      </span>
                      {milestone.description ? (
                        <span className="mt-0.5 block text-[10.5px] leading-5 text-slate-500">{milestone.description}</span>
                      ) : null}
                    </span>
                    <span className="mt-0.5 font-mono text-[9px] text-slate-600">{String(index + 1).padStart(2, "0")}</span>
                  </button>
                );
              })}
            </div>

            {allDone && !isCompleted ? (
              <div className="mt-4 flex flex-col items-start justify-between gap-3 rounded-2xl border border-emerald-400/20 bg-emerald-400/[0.06] p-3.5 sm:flex-row sm:items-center">
                <p className="flex items-center gap-2 text-[11px] leading-5 text-emerald-200">
                  <CheckCircle2 className="h-4 w-4 shrink-0" /> Every milestone is complete. Submit the repo for review whenever you are ready.
                </p>
                <Button variant="primary" size="sm" onClick={() => setSubmitOpen(true)} icon={<Send className="h-3.5 w-3.5" />}>
                  Submit
                </Button>
              </div>
            ) : null}
          </Card>

          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-mint/20 bg-mint/10 text-mint">
                <Target className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[14px] font-semibold text-white">Requirements</h2>
                <p className="text-[10px] text-slate-500">What a reviewer will look for.</p>
              </div>
            </div>
            <div className="mt-3 space-y-2">
              {project.requirements.map((requirement, index) => (
                <div key={index} className="flex items-start gap-2.5 text-[11.5px] leading-5 text-slate-300">
                  <span className="mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded-full border border-mint/25 bg-mint/10 font-mono text-[8px] text-mint">
                    {index + 1}
                  </span>
                  {requirement}
                </div>
              ))}
            </div>
          </Card>

          {project.architecture ? (
            <Card className="p-5">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
                  <Code2 className="h-4 w-4" />
                </span>
                <h2 className="text-[14px] font-semibold text-white">Suggested architecture</h2>
              </div>
              <div className="mt-3">
                <Markdown content={project.architecture} className="text-[12px] leading-6 text-slate-300" />
              </div>
            </Card>
          ) : null}

          <Card className="p-5">
            <div className="flex items-center gap-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/[0.05] text-slate-300">
                <FileText className="h-4 w-4" />
              </span>
              <div>
                <h2 className="text-[14px] font-semibold text-white">Submission details</h2>
                <p className="text-[10px] text-slate-500">Keep these current as the project evolves.</p>
              </div>
            </div>
            <div className="mt-4 space-y-3">
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Repository URL</span>
                <input
                  value={repoUrl}
                  onChange={(event) => setRepoUrl(event.target.value)}
                  placeholder="https://github.com/you/project"
                  className="input"
                />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Demo URL</span>
                <input
                  value={demoUrl}
                  onChange={(event) => setDemoUrl(event.target.value)}
                  placeholder="https://your-demo.example.com"
                  className="input"
                />
              </label>
              <label className="block">
                <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Notes for your reviewer</span>
                <textarea
                  value={notes}
                  onChange={(event) => setNotes(event.target.value)}
                  rows={4}
                  placeholder="What you built, trade-offs you made, what you would improve next…"
                  className="input resize-y leading-6"
                />
              </label>
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="text-[10px] text-slate-500">{dirty ? "Unsaved changes" : "All changes saved"}</p>
                <div className="flex gap-2">
                  <Button variant="secondary" size="sm" onClick={saveDraft} loading={savingDraft} disabled={!dirty} icon={<Save className="h-3.5 w-3.5" />}>
                    Save draft
                  </Button>
                  <Button
                    variant="primary"
                    size="sm"
                    onClick={() => setSubmitOpen(true)}
                    disabled={!allDone}
                    icon={<Send className="h-3.5 w-3.5" />}
                  >
                    Submit for review
                  </Button>
                </div>
              </div>
              {!allDone ? (
                <p className="text-[10px] leading-5 text-slate-500">
                  Complete all {totalMilestones} milestones to unlock submission. You can still save your links and notes now.
                </p>
              ) : null}
            </div>
          </Card>
        </div>

        <div className="space-y-4">
          <Card className="p-5">
            <div className="flex items-center gap-2">
              <Trophy className="h-4 w-4 text-accent" />
              <h2 className="text-[14px] font-semibold text-white">Review status</h2>
            </div>
            <div className="mt-3 space-y-2.5 text-[11px]">
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Milestones</span>
                <span className="font-semibold text-white">{doneCount}/{totalMilestones}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Project XP</span>
                <span className="font-semibold text-white">{isCompleted ? `+${project.xp_reward}` : project.xp_reward}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-500">Submitted</span>
                <span className="font-semibold text-white">{project.progress.completed_at ? formatDateTime(project.progress.completed_at) : "Not yet"}</span>
              </div>
              {project.progress.score !== null ? (
                <div className="flex items-center justify-between">
                  <span className="text-slate-500">Reviewer score</span>
                  <span className="font-semibold text-white">{project.progress.score}</span>
                </div>
              ) : null}
            </div>
            {project.progress.feedback ? (
              <div className="mt-4 rounded-2xl border border-accent/20 bg-accent/[0.06] p-3.5">
                <p className="text-[9px] font-semibold uppercase tracking-[0.14em] text-slate-400">Reviewer feedback</p>
                <p className="mt-1.5 text-[11px] leading-5 text-slate-300">{project.progress.feedback}</p>
              </div>
            ) : (
              <p className="mt-3 text-[10.5px] leading-5 text-slate-500">
                Feedback appears here after submission. The rubric rewards working code, clear documentation and honest trade-off notes.
              </p>
            )}
          </Card>

          {project.resources.length ? (
            <Card className="p-5">
              <h2 className="text-[14px] font-semibold text-white">Starter resources</h2>
              <div className="mt-3 space-y-1.5">
                {project.resources.map((resource, index) =>
                  resource.url ? (
                    <a
                      key={index}
                      href={resource.url}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center justify-between gap-2 rounded-xl border border-white/[0.06] bg-white/[0.025] px-3 py-2 text-[11px] text-slate-300 transition hover:border-white/[0.15] hover:text-white"
                    >
                      <span className="truncate">{resource.title ?? resource.url}</span>
                      <ArrowUpRight className="h-3 w-3 shrink-0" />
                    </a>
                  ) : (
                    <p key={index} className="text-[11px] text-slate-400">{resource.title}</p>
                  ),
                )}
              </div>
            </Card>
          ) : null}

          <Card className="p-5">
            <div className="flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-mint" />
              <h2 className="text-[14px] font-semibold text-white">Need a nudge?</h2>
            </div>
            <p className="mt-2 text-[11px] leading-5 text-slate-400">
              Ask Maya to break the next milestone into small steps, review a design decision, or explain an error you hit along the way.
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              <LinkButton to="/mentor" variant="secondary" size="sm" icon={<Sparkles className="h-3.5 w-3.5" />}>
                Open AI mentor
              </LinkButton>
              <LinkButton to="/lab" variant="ghost" size="sm">
                Practice lab
              </LinkButton>
            </div>
          </Card>
        </div>
      </div>

      <Modal
        open={submitOpen}
        onClose={() => setSubmitOpen(false)}
        title="Submit this project for review?"
        description="Your completed milestones, links and notes are recorded. You can keep improving and save changes afterwards."
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setSubmitOpen(false)}>Cancel</Button>
            <Button variant="primary" size="sm" onClick={submit} loading={submitting} disabled={!allDone} icon={<Send className="h-3.5 w-3.5" />}>
              Confirm submission
            </Button>
          </div>
        }
      >
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-2">
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
              <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Milestones</p>
              <p className="mt-1 text-xl font-semibold text-white">{doneCount}<span className="text-sm text-slate-500">/{totalMilestones}</span></p>
            </div>
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
              <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">XP on completion</p>
              <p className="mt-1 text-xl font-semibold text-white">{project.xp_reward}</p>
            </div>
          </div>
          <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
            <p className="text-[9px] uppercase tracking-[0.12em] text-slate-500">Repository</p>
            <p className="mt-1 break-all text-[11px] text-slate-300">{repoUrl || "Add a repository URL first"}</p>
          </div>
          {!repoUrl.trim().match(/^https?:\/\//) ? (
            <p className="rounded-xl border border-amber-400/20 bg-amber-400/[0.06] px-3 py-2 text-[10.5px] leading-5 text-amber-200">
              A full repository URL starting with http:// or https:// is required.
            </p>
          ) : null}
        </div>
      </Modal>
    </div>
  );
}
