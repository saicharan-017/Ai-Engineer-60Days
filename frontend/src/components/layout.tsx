import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  BookOpen,
  Command,
  Flame,
  LogOut,
  Menu,
  Search,
  Settings,
  Shield,
  Sparkles,
  X,
  Zap,
} from "lucide-react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/Auth";
import { useToast } from "../context/Toast";
import { useTutor } from "../context/Tutor";
import { cx, initials } from "../lib/format";
import { GROUPS, NAV_ITEMS, pageMeta, type NavItem } from "../lib/nav";
import { Modal } from "./ui";
import { TutorDock } from "./TutorDock";

function isItemActive(item: NavItem, pathname: string): boolean {
  if (pathname === item.to) return true;
  if (item.to === "/curriculum" && pathname.startsWith("/lesson/")) return true;
  if (item.to === "/arena" && pathname.startsWith("/arena/")) return true;
  if (item.to === "/assessments" && pathname.startsWith("/assessments/")) return true;
  if (item.to === "/projects" && pathname.startsWith("/projects/")) return true;
  if (item.to === "/interview" && pathname.startsWith("/interview/")) return true;
  if (item.to === "/dashboard" && pathname === "/") return true;
  return pathname.startsWith(`${item.to}/`);
}

function Brand({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <Link to="/dashboard" onClick={onNavigate} className="flex items-center gap-3 px-1">
      <span className="relative flex h-10 w-10 items-center justify-center rounded-2xl accent-gradient shadow-[0_10px_30px_-8px_rgba(139,124,255,0.8)]">
        <svg viewBox="0 0 100 100" className="h-5 w-5" aria-hidden="true">
          <path d="M24 72 50 24l26 48H24Z" fill="#090b12" opacity="0.9" />
          <path d="M38 64 50 42l12 22H38Z" fill="#8B7CFF" opacity="0.55" />
        </svg>
      </span>
      <span className="min-w-0">
        <span className="block text-[13px] font-bold leading-4 tracking-tight text-white">
          AI ENGINEER <span className="text-mint">60</span>
        </span>
        <span className="block text-[9px] uppercase tracking-[0.2em] text-slate-500">45 study days · 8 weeks</span>
      </span>
    </Link>
  );
}

function SidebarContent({ onNavigate }: { onNavigate?: () => void }) {
  const { user, isAdmin } = useAuth();
  const location = useLocation();
  const items = NAV_ITEMS.filter((item) => !item.adminOnly || isAdmin);
  const level = user?.level;

  return (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between px-4">
        <Brand onNavigate={onNavigate} />
      </div>

      <nav className="scrollbar-thin flex-1 overflow-y-auto px-3 pb-4 pt-2">
        {GROUPS.map((group) => {
          const groupItems = items.filter((item) => item.group === group);
          if (!groupItems.length) return null;
          return (
            <div key={group} className="mb-4">
              <p className="mb-1.5 px-3 text-[9px] font-semibold uppercase tracking-[0.2em] text-slate-600">{group}</p>
              <div className="space-y-0.5">
                {groupItems.map((item) => {
                  const active = isItemActive(item, location.pathname);
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      onClick={onNavigate}
                      className={cx(
                        "group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-[12.5px] font-medium transition",
                        active ? "text-white" : "text-slate-400 hover:bg-white/[0.045] hover:text-slate-100",
                      )}
                    >
                      {active ? (
                        <motion.span
                          layoutId="sidebar-active"
                          className="absolute inset-0 rounded-xl border border-white/[0.09] bg-white/[0.07]"
                          transition={{ type: "spring", stiffness: 400, damping: 34 }}
                        />
                      ) : null}
                      {active ? (
                        <span className="absolute left-0 top-1/2 h-5 w-[2px] -translate-y-1/2 rounded-r-full bg-accent" />
                      ) : null}
                      <Icon className={cx("relative h-4 w-4 shrink-0", active ? "text-accent" : "text-slate-500 group-hover:text-slate-300")} />
                      <span className="relative flex-1">{item.label}</span>
                      {item.to === "/mentor" ? <span className="relative h-1.5 w-1.5 rounded-full bg-emerald-400" /> : null}
                    </NavLink>
                  );
                })}
              </div>
            </div>
          );
        })}
      </nav>

      <div className="border-t border-white/[0.06] p-3">
        <Link
          to="/profile"
          onClick={onNavigate}
          className="block rounded-2xl border border-white/[0.07] bg-white/[0.03] p-3 transition hover:border-white/[0.14] hover:bg-white/[0.05]"
        >
          <div className="flex items-center justify-between gap-2">
            <span className="flex items-center gap-2">
              <span className="flex h-7 w-7 items-center justify-center rounded-full border border-white/15 bg-gradient-to-br from-accent/70 to-mint/50 text-[10px] font-bold text-[#090b12]">
                {initials(user?.display_name)}
              </span>
              <span className="min-w-0">
                <span className="block truncate text-[11.5px] font-semibold text-white">{user?.display_name}</span>
                <span className="block text-[9px] text-slate-500">{level?.level_title ?? "Explorer"} · Lv {level?.level ?? 1}</span>
              </span>
            </span>
            <span className="chip px-2 py-0.5 text-[9px]">
              <Flame className="h-2.5 w-2.5 text-warn" /> {user?.streak ?? 0}
            </span>
          </div>
          <div className="mt-2.5">
            <div className="mb-1 flex items-center justify-between text-[9px] text-slate-500">
              <span>{level?.xp ?? 0} XP</span>
              <span>{level?.xp_for_next ?? 200} to next</span>
            </div>
            <div className="h-1 overflow-hidden rounded-full bg-white/[0.08]">
              <div className="accent-gradient h-full rounded-full" style={{ width: `${level?.progress ?? 0}%` }} />
            </div>
          </div>
        </Link>
      </div>
    </div>
  );
}

function UserMenu() {
  const { user, logout, isAdmin } = useAuth();
  const [open, setOpen] = useState(false);
  const toast = useToast();
  const navigate = useNavigate();
  const ref = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const handler = (event: MouseEvent) => {
      if (ref.current && !ref.current.contains(event.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((value) => !value)}
        className="flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] p-1 pr-2.5 transition hover:border-white/20 hover:bg-white/[0.07]"
        aria-haspopup="menu"
        aria-expanded={open}
      >
        <span className="flex h-7 w-7 items-center justify-center rounded-full bg-gradient-to-br from-accent/80 to-mint/60 text-[10px] font-bold text-[#090b12]">
          {initials(user?.display_name)}
        </span>
        <span className="hidden max-w-[110px] truncate text-[11px] font-medium text-slate-200 sm:block">{user?.display_name}</span>
      </button>
      <AnimatePresence>
        {open ? (
          <motion.div
            initial={{ opacity: 0, y: -6, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -6, scale: 0.97 }}
            transition={{ duration: 0.16 }}
            className="glass-strong absolute right-0 top-11 z-50 w-60 overflow-hidden rounded-2xl p-1.5"
            role="menu"
          >
            <div className="px-3 py-2.5">
              <p className="truncate text-xs font-semibold text-white">{user?.display_name}</p>
              <p className="truncate text-[10px] text-slate-500">{user?.email}</p>
              <p className="mt-1 text-[10px] text-slate-500">{user?.target_role} · {user?.timezone}</p>
            </div>
            <div className="divider my-1" />
            <button
              onClick={() => {
                setOpen(false);
                navigate("/profile");
              }}
              className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs text-slate-300 transition hover:bg-white/[0.06] hover:text-white"
            >
              <Settings className="h-3.5 w-3.5" /> Profile & settings
            </button>
            <button
              onClick={() => {
                setOpen(false);
                navigate("/achievements");
              }}
              className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs text-slate-300 transition hover:bg-white/[0.06] hover:text-white"
            >
              <Sparkles className="h-3.5 w-3.5" /> Achievements
            </button>
            {isAdmin ? (
              <button
                onClick={() => {
                  setOpen(false);
                  navigate("/admin");
                }}
                className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs text-slate-300 transition hover:bg-white/[0.06] hover:text-white"
              >
                <Shield className="h-3.5 w-3.5" /> Admin console
              </button>
            ) : null}
            <div className="divider my-1" />
            <button
              onClick={async () => {
                setOpen(false);
                await logout();
                toast.info("Signed out", "Your progress is saved.");
                navigate("/login");
              }}
              className="flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-xs text-rose-300 transition hover:bg-rose-500/10"
            >
              <LogOut className="h-3.5 w-3.5" /> Sign out
            </button>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  );
}

function Topbar({ onMenu }: { onMenu: () => void }) {
  const location = useLocation();
  const meta = pageMeta(location.pathname);
  const { user } = useAuth();
  const { openTutor } = useTutor();
  const [paletteOpen, setPaletteOpen] = useState(false);

  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen(true);
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  return (
    <>
      <header className="sticky top-0 z-30 border-b border-white/[0.06] bg-[#070910]/72 backdrop-blur-2xl">
        <div className="flex h-16 items-center gap-3 px-4 sm:px-6 lg:px-8">
          <button
            onClick={onMenu}
            className="rounded-xl border border-white/10 bg-white/[0.04] p-2 text-slate-300 transition hover:text-white lg:hidden"
            aria-label="Open navigation"
          >
            <Menu className="h-4 w-4" />
          </button>

          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-1.5 text-[10px] text-slate-500">
              <span>{meta.section}</span>
              <span className="text-slate-700">/</span>
              <span className="truncate text-slate-400">{meta.title}</span>
            </div>
            <p className="truncate text-[13px] font-semibold text-white sm:hidden">{meta.title}</p>
          </div>

          <button
            onClick={() => setPaletteOpen(true)}
            className="hidden items-center gap-2 rounded-xl border border-white/10 bg-white/[0.035] px-3 py-2 text-[11px] text-slate-500 transition hover:border-white/20 hover:text-slate-300 md:flex"
          >
            <Search className="h-3.5 w-3.5" />
            <span>Search or jump</span>
            <span className="ml-2 rounded-md border border-white/10 bg-white/[0.05] px-1.5 py-0.5 font-mono text-[9px] text-slate-400">⌘K</span>
          </button>

          <div className="hidden items-center gap-2 rounded-xl border border-white/10 bg-white/[0.035] px-2.5 py-1.5 sm:flex">
            <Flame className="h-3.5 w-3.5 text-warn" />
            <span className="text-[11px] font-semibold text-white">{user?.streak ?? 0}</span>
            <span className="text-[10px] text-slate-500">streak</span>
          </div>
          <div className="hidden items-center gap-2 rounded-xl border border-white/10 bg-white/[0.035] px-2.5 py-1.5 sm:flex">
            <Zap className="h-3.5 w-3.5 text-accent" />
            <span className="text-[11px] font-semibold text-white">{user?.xp ?? 0}</span>
            <span className="text-[10px] text-slate-500">XP</span>
          </div>

          <button
            onClick={() => openTutor()}
            className="hidden items-center gap-1.5 rounded-xl border border-accent/25 bg-accent/10 px-3 py-2 text-[11px] font-semibold text-[#c7bfff] transition hover:bg-accent/20 sm:flex"
          >
            <Sparkles className="h-3.5 w-3.5" /> Ask Maya
          </button>

          <UserMenu />
        </div>
      </header>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </>
  );
}

function CommandPalette({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { isAdmin } = useAuth();
  const { openTutor } = useTutor();
  const [query, setQuery] = useState("");
  const navigate = useNavigate();
  const inputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (open) {
      setQuery("");
      window.setTimeout(() => inputRef.current?.focus(), 80);
    }
  }, [open]);

  const items = useMemo(() => NAV_ITEMS.filter((item) => !item.adminOnly || isAdmin), [isAdmin]);
  const filtered = items.filter(
    (item) =>
      item.label.toLowerCase().includes(query.toLowerCase()) ||
      item.description.toLowerCase().includes(query.toLowerCase()),
  );
  const dayMatch = query.match(/day\s*(\d{1,2})/i) || query.match(/^(\d{1,2})$/);
  const day = dayMatch ? Math.min(45, Math.max(1, Number(dayMatch[1]))) : null;

  const go = (path: string) => {
    onClose();
    navigate(path);
  };

  return (
    <Modal open={open} onClose={onClose} title="Jump anywhere" description="Navigate the course or open a specific study day." size="md">
      <div className="flex items-center gap-2 rounded-2xl border border-white/[0.1] bg-[#080b14]/80 px-3">
        <Search className="h-4 w-4 text-slate-500" />
        <input
          ref={inputRef}
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") {
              if (day) go(`/lesson/${day}`);
              else if (filtered[0]) go(filtered[0].to);
            }
          }}
          placeholder="Search pages, or type “day 12”…"
          className="h-12 flex-1 bg-transparent text-sm text-white outline-none placeholder:text-slate-600"
        />
        <span className="rounded-md border border-white/10 px-1.5 py-0.5 font-mono text-[9px] text-slate-500">ESC</span>
      </div>

      {day ? (
        <button
          onClick={() => go(`/lesson/${day}`)}
          className="mt-3 flex w-full items-center gap-3 rounded-2xl border border-accent/20 bg-accent/[0.07] px-3.5 py-3 text-left transition hover:bg-accent/[0.12]"
        >
          <BookOpen className="h-4 w-4 text-accent" />
          <span className="flex-1">
            <span className="block text-xs font-semibold text-white">Jump to Day {day}</span>
            <span className="block text-[10px] text-slate-400">Open the lesson, checks and practice</span>
          </span>
          <ArrowRight className="h-4 w-4 text-accent" />
        </button>
      ) : null}

      <div className="mt-4 space-y-1">
        {filtered.map((item) => {
          const Icon = item.icon;
          return (
            <button
              key={item.to}
              onClick={() => go(item.to)}
              className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition hover:bg-white/[0.06]"
            >
              <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/[0.04] text-slate-400">
                <Icon className="h-3.5 w-3.5" />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block text-xs font-medium text-white">{item.label}</span>
                <span className="block truncate text-[10px] text-slate-500">{item.description}</span>
              </span>
              <Command className="h-3 w-3 text-slate-600" />
            </button>
          );
        })}
        <button
          onClick={() => {
            onClose();
            openTutor();
          }}
          className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition hover:bg-white/[0.06]"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/20 bg-accent/10 text-accent">
            <Sparkles className="h-3.5 w-3.5" />
          </span>
          <span className="flex-1">
            <span className="block text-xs font-medium text-white">Ask Maya</span>
            <span className="block text-[10px] text-slate-500">Open the Socratic tutor dock</span>
          </span>
        </button>
      </div>
    </Modal>
  );
}

export function AppShell() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();

  useEffect(() => {
    setMobileOpen(false);
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
  }, [location.pathname]);

  return (
    <div className="min-h-screen">
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-[268px] border-r border-white/[0.06] bg-[#080b13]/65 backdrop-blur-2xl lg:block">
        <SidebarContent />
      </aside>

      <AnimatePresence>
        {mobileOpen ? (
          <div className="fixed inset-0 z-[70] lg:hidden">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setMobileOpen(false)}
              className="absolute inset-0 bg-[#03050b]/75 backdrop-blur-sm"
            />
            <motion.aside
              initial={{ x: -300 }}
              animate={{ x: 0 }}
              exit={{ x: -300 }}
              transition={{ type: "spring", stiffness: 360, damping: 34 }}
              className="glass-strong relative h-full w-[288px] border-r border-white/10"
            >
              <button
                onClick={() => setMobileOpen(false)}
                className="absolute right-3 top-4 z-10 rounded-lg p-2 text-slate-400 hover:bg-white/[0.06] hover:text-white"
                aria-label="Close navigation"
              >
                <X className="h-4 w-4" />
              </button>
              <SidebarContent onNavigate={() => setMobileOpen(false)} />
            </motion.aside>
          </div>
        ) : null}
      </AnimatePresence>

      <div className="lg:pl-[268px]">
        <Topbar onMenu={() => setMobileOpen(true)} />
        <main className="mx-auto w-full max-w-[1420px] px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -6 }}
              transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </main>
        <footer className="mx-auto max-w-[1420px] px-4 pb-24 pt-4 text-[10px] text-slate-600 sm:px-6 lg:px-8">
          <div className="flex flex-col items-center justify-between gap-2 border-t border-white/[0.05] pt-4 sm:flex-row">
            <span>AI Engineer 60 · Dec 10 2026 → Jan 30 2027 · Sundays rest</span>
            <span>Built for deliberate practice. Progress saved automatically.</span>
          </div>
        </footer>
      </div>

      <TutorDock />
    </div>
  );
}
