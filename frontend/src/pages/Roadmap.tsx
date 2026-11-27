import { useEffect, useMemo, useRef, useState } from "react";
import { motion, useReducedMotion, useScroll, useTransform } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  CalendarDays,
  Check,
  ClipboardCheck,
  Flag,
  Layers,
  Play,
  Rocket,
  Terminal,
  Timer,
  Trophy,
} from "lucide-react";
import { api } from "../lib/api";
import { cx } from "../lib/format";
import type { Curriculum } from "../types";
import { Badge, Card, LinkButton, PageHeader, Progress } from "../components/ui";

type WeekInfo = {
  week: number;
  title: string;
  summary: string;
  phase: string;
  focus: string[];
};

const WEEKS: WeekInfo[] = [
  {
    week: 1,
    title: "Python foundations",
    summary: "Install Python, write your first program and learn to store, compare and branch on real data.",
    phase: "Foundations",
    focus: ["Variables", "Conditions", "First errors"],
  },
  {
    week: 2,
    title: "Control flow and collections",
    summary: "Loop over data and use lists, dictionaries, sets and strings to solve small, real problems.",
    phase: "Foundations",
    focus: ["Loops", "Collections", "Mini project"],
  },
  {
    week: 3,
    title: "Functions, files and resilience",
    summary: "Turn logic into reusable functions, persist data safely and recover from bad input.",
    phase: "Systems",
    focus: ["Functions", "JSON files", "Expense Tracker"],
  },
  {
    week: 4,
    title: "OOP, Git and SQL",
    summary: "Model systems with objects, collaborate with Git and ask real questions of relational data.",
    phase: "Systems",
    focus: ["Classes", "Git", "SELECT"],
  },
  {
    week: 5,
    title: "SQL joins and DSA",
    summary: "Connect tables with joins and build the algorithmic thinking that interviews actually test.",
    phase: "Engineering",
    focus: ["Joins", "Complexity", "Two pointers"],
  },
  {
    week: 6,
    title: "Backend engineering",
    summary: "Design and ship secure, tested APIs with FastAPI, Pydantic, SQLAlchemy and JWT auth.",
    phase: "Engineering",
    focus: ["REST", "Pydantic", "JWT"],
  },
  {
    week: 7,
    title: "AI and LLM foundations",
    summary: "Understand transformers and tokens, then build a reliable LLM client with prompts and memory.",
    phase: "AI engineer",
    focus: ["Tokens", "Prompting", "Embeddings"],
  },
  {
    week: 8,
    title: "RAG, agents and capstone",
    summary: "Bring it together: retrieval, grounded answers, bounded agents and a portfolio-ready platform.",
    phase: "AI engineer",
    focus: ["RAG", "Agents", "Capstone"],
  },
];

const PHASES = [
  { label: "Weeks 1–2", title: "Speak Python", detail: "Syntax, data and control flow", icon: BookOpen },
  { label: "Weeks 3–4", title: "Build systems", detail: "Functions, objects, Git and SQL", icon: Layers },
  { label: "Weeks 5–6", title: "Ship services", detail: "Algorithms, APIs and auth", icon: Terminal },
  { label: "Weeks 7–8", title: "Become AI-ready", detail: "LLMs, RAG and the capstone", icon: Rocket },
];

const DAY_STEPS = [
  {
    title: "Learn",
    detail: "One complete lesson, taught from zero with examples, code and line-by-line notes.",
    icon: BookOpen,
  },
  {
    title: "Practice",
    detail: "Run code in the lab and solve a short challenge tied to the day's idea.",
    icon: Terminal,
  },
  {
    title: "Check",
    detail: "Answer five questions. Maya re-teaches anything you miss before you move on.",
    icon: ClipboardCheck,
  },
  {
    title: "Prove",
    detail: "Complete the day to unlock the next one and collect XP for consistent effort.",
    icon: Trophy,
  },
];

const ROUTE_NODES = [
  { x: 38, y: 92 },
  { x: 124, y: 48 },
  { x: 210, y: 92 },
  { x: 296, y: 48 },
  { x: 382, y: 92 },
  { x: 468, y: 48 },
  { x: 554, y: 92 },
  { x: 640, y: 48 },
];

const ROUTE_D = ROUTE_NODES.map((node, index) => `${index === 0 ? "M" : "L"} ${node.x} ${node.y}`).join(" ");

const STUDY_DATES = (() => {
  const dates: Date[] = [];
  const cursor = new Date(Date.UTC(2026, 11, 10));
  while (dates.length < 45) {
    if (cursor.getUTCDay() !== 0) dates.push(new Date(cursor.getTime()));
    cursor.setUTCDate(cursor.getUTCDate() + 1);
  }
  return dates;
})();

const shortDate = new Intl.DateTimeFormat("en-GB", { day: "2-digit", month: "short", timeZone: "UTC" });

function weekDateRange(week: number) {
  const start = (week - 1) * 6;
  const end = Math.min(start + 6, STUDY_DATES.length) - 1;
  return `${shortDate.format(STUDY_DATES[start])} – ${shortDate.format(STUDY_DATES[end])}`;
}

export function Roadmap() {
  const reduceMotion = useReducedMotion();
  const [curriculum, setCurriculum] = useState<Curriculum | null>(null);
  const timelineRef = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: timelineRef,
    offset: ["start 90%", "end 72%"],
  });
  const railHeight = useTransform(scrollYProgress, [0, 1], ["0%", "100%"]);

  useEffect(() => {
    let active = true;
    api
      .get<Curriculum>("/curriculum")
      .then((payload) => {
        if (active) setCurriculum(payload);
      })
      .catch(() => {
        // The roadmap still works as a static guide when progress data is unavailable.
      });
    return () => {
      active = false;
    };
  }, []);

  const currentWeek = useMemo(() => {
    if (!curriculum) return 1;
    return Math.ceil(curriculum.course.current_day / 6);
  }, [curriculum]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Start here"
        title={
          <>
            Your 60-day route from <span className="gradient-text">curious to capable</span>
          </>
        }
        subtitle="A calm, visual map of the whole journey. Follow it once and you will always know what to learn next, why it matters and how to prove you learned it."
        actions={
          <>
            <LinkButton to="/curriculum" size="sm" icon={<BookOpen className="h-3.5 w-3.5" />}>
              Browse days
            </LinkButton>
            <LinkButton to="/dashboard" variant="primary" size="sm" icon={<Play className="h-3.5 w-3.5" />}>
              Start today
            </LinkButton>
          </>
        }
      />

      <Card className="overflow-hidden p-0">
        <div className="grid gap-0 lg:grid-cols-[0.95fr_1.05fr]">
          <div className="p-5 sm:p-7">
            <Badge tone="accent" dot>
              The whole journey
            </Badge>
            <h2 className="mt-4 text-2xl font-semibold leading-tight tracking-tight text-white sm:text-[28px]">
              Eight weeks. One clear line from <span className="gradient-text">Day 1 to Day 45</span>.
            </h2>
            <p className="mt-3 max-w-xl text-[12.5px] leading-6 text-slate-400">
              You do not need to plan the order. Each week builds on the last, each day ends with evidence
              of learning, and Sundays are deliberately quiet.
            </p>
            <div className="mt-6 grid grid-cols-2 gap-2 sm:grid-cols-4">
              {[
                { value: "60", label: "Calendar days", icon: CalendarDays },
                { value: "45", label: "Study days", icon: Flag },
                { value: "8", label: "Weeks", icon: Layers },
                { value: "2h", label: "Per day", icon: Timer },
              ].map((stat) => {
                const Icon = stat.icon;
                return (
                  <div key={stat.label} className="rounded-2xl border border-white/[0.07] bg-white/[0.025] p-3">
                    <Icon className="h-3.5 w-3.5 text-accent" />
                    <p className="mt-2 text-lg font-semibold text-white">{stat.value}</p>
                    <p className="text-[9.5px] uppercase tracking-[0.1em] text-slate-500">{stat.label}</p>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="border-t border-white/[0.06] bg-[#090d18]/55 p-4 sm:p-6 lg:border-l lg:border-t-0">
            <div className="mb-3 flex items-center justify-between gap-3">
              <p className="eyebrow">Animated route</p>
              <Badge tone="mint" dot>
                {curriculum ? `Day ${curriculum.course.current_day} of 45` : "Day 1 of 45"}
              </Badge>
            </div>
            <div className="overflow-hidden rounded-2xl border border-white/[0.06] bg-[#080b14]/80">
              <svg viewBox="0 0 678 140" role="img" aria-label="Animated eight-week route from Python foundations to the capstone" className="h-32 w-full">
                <defs>
                  <linearGradient id="roadmap-route" x1="0" x2="1" y1="0" y2="0">
                    <stop offset="0%" stopColor="#8b7cff" />
                    <stop offset="55%" stopColor="#6da8ff" />
                    <stop offset="100%" stopColor="#53d6c5" />
                  </linearGradient>
                  <filter id="roadmap-glow" x="-50%" y="-50%" width="200%" height="200%">
                    <feGaussianBlur stdDeviation="4" result="blur" />
                    <feMerge>
                      <feMergeNode in="blur" />
                      <feMergeNode in="SourceGraphic" />
                    </feMerge>
                  </filter>
                </defs>

                <path d={ROUTE_D} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="2" strokeDasharray="4 8" />
                <motion.path
                  d={ROUTE_D}
                  fill="none"
                  stroke="url(#roadmap-route)"
                  strokeWidth="2.5"
                  strokeLinecap="round"
                  initial={reduceMotion ? false : { pathLength: 0, opacity: 0 }}
                  animate={{ pathLength: 1, opacity: 1 }}
                  transition={reduceMotion ? { duration: 0 } : { duration: 2.2, ease: [0.22, 1, 0.36, 1] }}
                />

                {ROUTE_NODES.map((node, index) => {
                  const week = index + 1;
                  const active = week === currentWeek;
                  return (
                    <motion.g
                      key={week}
                      initial={reduceMotion ? false : { opacity: 0 }}
                      animate={{ opacity: 1 }}
                      transition={reduceMotion ? { duration: 0 } : { delay: 0.3 + index * 0.11 }}
                    >
                      <circle
                        cx={node.x}
                        cy={node.y}
                        r={active ? 10 : 7}
                        fill={active ? "rgba(139,124,255,0.22)" : "#0b1020"}
                        stroke={active ? "#8b7cff" : "rgba(255,255,255,0.18)"}
                        strokeWidth={active ? 2 : 1.5}
                      />
                      <text x={node.x} y={node.y + 3} textAnchor="middle" fontSize="9" fontWeight="700" fill={active ? "#fff" : "#94a3b8"}>
                        {week}
                      </text>
                      <text x={node.x} y={node.y + 25} textAnchor="middle" fontSize="9" fill="#64748b">
                        W{week}
                      </text>
                    </motion.g>
                  );
                })}

                {!reduceMotion ? (
                  <motion.circle
                    r="5"
                    fill="#ffffff"
                    filter="url(#roadmap-glow)"
                    initial={{ cx: ROUTE_NODES[0].x, cy: ROUTE_NODES[0].y }}
                    animate={{ cx: ROUTE_NODES.map((node) => node.x), cy: ROUTE_NODES.map((node) => node.y) }}
                    transition={{ duration: 8, repeat: Infinity, ease: "easeInOut", repeatDelay: 0.5 }}
                  />
                ) : null}
              </svg>
            </div>
            <div className="mt-2 flex items-center justify-between text-[10px] text-slate-500">
              <span>Day 1 · First Python line</span>
              <span>Day 45 · Capstone release</span>
            </div>
          </div>
        </div>
      </Card>

      <Card className="p-5 sm:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p className="eyebrow">The daily loop</p>
            <h2 className="mt-1 text-[17px] font-semibold text-white">One day, four small wins</h2>
          </div>
          <Badge tone="neutral" dot>
            About 2 focused hours
          </Badge>
        </div>

        <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {DAY_STEPS.map((step, index) => {
            const Icon = step.icon;
            return (
              <motion.div
                key={step.title}
                initial={reduceMotion ? false : { opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={reduceMotion ? { duration: 0 } : { duration: 0.45, delay: index * 0.08 }}
                whileHover={reduceMotion ? undefined : { y: -4 }}
                className="rounded-2xl border border-white/[0.07] bg-white/[0.025] p-4 transition-colors hover:border-white/[0.14]"
              >
                <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-accent/20 bg-accent/10 text-accent">
                  <Icon className="h-4 w-4" />
                </span>
                <p className="mt-3 text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Step {index + 1}</p>
                <p className="mt-1 text-[13px] font-semibold capitalize text-white">{step.title}</p>
                <p className="mt-1.5 text-[11px] leading-5 text-slate-400">{step.detail}</p>
              </motion.div>
            );
          })}
        </div>
      </Card>

      <div>
        <motion.div
          initial={reduceMotion ? false : { opacity: 0, y: 12 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.6 }}
          transition={reduceMotion ? { duration: 0 } : { duration: 0.4 }}
          className="mb-4 flex flex-wrap items-end justify-between gap-3"
        >
          <div>
            <p className="eyebrow">The eight-week map</p>
            <h2 className="mt-1 text-[17px] font-semibold text-white">Every week has a job to do</h2>
          </div>
          <p className="text-[10.5px] text-slate-500">Dec 10 2026 → Jan 30 2027 · Sundays rest</p>
        </motion.div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {PHASES.map((phase, index) => {
            const Icon = phase.icon;
            return (
              <motion.div
                key={phase.label}
                initial={reduceMotion ? false : { opacity: 0, y: 12 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.3 }}
                transition={reduceMotion ? { duration: 0 } : { duration: 0.4, delay: index * 0.06 }}
                className="rounded-2xl border border-white/[0.06] bg-white/[0.02] p-3.5"
              >
                <div className="flex items-center gap-2">
                  <Icon className="h-3.5 w-3.5 text-mint" />
                  <span className="text-[9.5px] font-semibold uppercase tracking-[0.14em] text-slate-500">{phase.label}</span>
                </div>
                <p className="mt-2 text-[12.5px] font-semibold text-white">{phase.title}</p>
                <p className="mt-0.5 text-[10.5px] leading-4 text-slate-500">{phase.detail}</p>
              </motion.div>
            );
          })}
        </div>
      </div>

      <div ref={timelineRef} className="relative space-y-4 sm:pl-12">
        <div className="pointer-events-none absolute bottom-8 left-[19px] top-6 hidden w-px overflow-hidden bg-white/[0.07] sm:block">
          <motion.div
            className="h-full w-full accent-gradient"
            style={{ height: reduceMotion ? "100%" : railHeight }}
          />
        </div>

        {WEEKS.map((week, index) => {
          const live = curriculum?.weeks.find((item) => item.week === week.week);
          const progress = live?.progress_pct ?? 0;
          const complete = progress >= 100;
          const active = week.week === currentWeek;
          const dayCount = week.week === 8 ? 3 : 6;

          return (
            <motion.div
              key={week.week}
              initial={reduceMotion ? false : { opacity: 0, y: 24 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.15 }}
              transition={reduceMotion ? { duration: 0 } : { duration: 0.5, delay: index * 0.06 }}
              className="relative"
            >
              <span
                className={cx(
                  "absolute left-0 top-6 hidden h-10 w-10 items-center justify-center rounded-2xl border text-[12px] font-bold sm:flex",
                  complete
                    ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                    : active
                      ? "border-accent/40 bg-accent/15 text-[#cfc7ff] shadow-glow"
                      : "border-white/10 bg-[#0c101c] text-slate-500",
                )}
              >
                {complete ? <Check className="h-4 w-4" /> : week.week}
              </span>

              <Card className={cx("overflow-hidden p-5", active && "border-accent/25")}>
                <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-500">Week {week.week}</span>
                      {active ? <Badge tone="accent" dot>You are here</Badge> : null}
                      {complete ? <Badge tone="success">Complete</Badge> : null}
                      <Badge tone="neutral">{week.phase}</Badge>
                      <span className="text-[10px] text-slate-600">{weekDateRange(week.week)}</span>
                    </div>
                    <h3 className="mt-2 text-[16px] font-semibold text-white">{week.title}</h3>
                    <p className="mt-1 max-w-2xl text-[12px] leading-6 text-slate-400">{week.summary}</p>
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {week.focus.map((item) => (
                        <span key={item} className="rounded-full border border-white/[0.08] bg-white/[0.035] px-2 py-0.5 text-[10px] text-slate-400">
                          {item}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="w-full shrink-0 lg:w-52">
                    <div className="flex items-center justify-between text-[10px] text-slate-500">
                      <span>{dayCount} study days</span>
                      <span>{Math.round(progress)}%</span>
                    </div>
                    <Progress value={progress} className="mt-2" />
                    <LinkButton
                      to={active ? `/lesson/${curriculum?.course.current_day ?? 1}` : "/curriculum"}
                      variant="secondary"
                      size="sm"
                      className="mt-3 w-full"
                      icon={<ArrowRight className="h-3.5 w-3.5" />}
                    >
                      {active ? "Continue here" : "View days"}
                    </LinkButton>
                  </div>
                </div>
              </Card>
            </motion.div>
          );
        })}
      </div>

      <Card className="relative overflow-hidden p-5 sm:p-6">
        <div className="pointer-events-none absolute -right-20 -top-24 h-56 w-56 rounded-full bg-accent/15 blur-3xl" />
        <div className="relative flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="eyebrow">Ready when you are</p>
            <h3 className="mt-1 text-xl font-semibold text-white">Start with Day 1. The rest unlocks as you go.</h3>
            <p className="mt-2 max-w-xl text-xs leading-6 text-slate-400">
              No guessing, no scattered tabs. Every day tells you what to learn, what to build and how to prove it.
            </p>
          </div>
          <LinkButton to="/dashboard" variant="primary" size="md" icon={<Play className="h-4 w-4" />}>
            Open dashboard
          </LinkButton>
        </div>
      </Card>
    </div>
  );
}
