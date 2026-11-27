export function cx(...parts: (string | false | null | undefined)[]): string {
  return parts.filter(Boolean).join(" ");
}

export function formatDate(value: string | null | undefined, options: Intl.DateTimeFormatOptions = {}): string {
  if (!value) return "—";
  const date = new Date(value.length <= 10 ? `${value}T12:00:00` : value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    year: options.year ? "numeric" : undefined,
    ...options,
  }).format(date);
}

export function formatDateTime(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en-US", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(date);
}

export function relativeTime(value: string | null | undefined): string {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  const diff = Date.now() - date.getTime();
  const minutes = Math.round(diff / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.round(hours / 24);
  if (days < 7) return `${days}d ago`;
  return formatDate(value);
}

export function formatMinutes(minutes: number | null | undefined): string {
  const value = Math.max(0, Math.round(minutes || 0));
  if (value < 60) return `${value}m`;
  const hours = Math.floor(value / 60);
  const mins = value % 60;
  return mins ? `${hours}h ${mins}m` : `${hours}h`;
}

export function formatSeconds(seconds: number | null | undefined): string {
  return formatMinutes((seconds || 0) / 60);
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

export function titleCase(value: string): string {
  return value
    .replace(/[_-]/g, " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export function initials(name: string | null | undefined): string {
  const parts = (name || "Learner").trim().split(/\s+/).slice(0, 2);
  return parts.map((part) => part[0]?.toUpperCase() ?? "").join("") || "L";
}

export function pluralize(count: number, singular: string, plural = `${singular}s`): string {
  return count === 1 ? singular : plural;
}

export function greeting(): string {
  const hour = new Date().getHours();
  if (hour < 5) return "Still building";
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

export function difficultyTone(difficulty: string): string {
  switch ((difficulty || "").toLowerCase()) {
    case "beginner":
    case "easy":
      return "text-emerald-300 border-emerald-400/25 bg-emerald-400/10";
    case "intermediate":
    case "medium":
      return "text-amber-200 border-amber-400/25 bg-amber-400/10";
    case "advanced":
    case "hard":
      return "text-rose-200 border-rose-400/25 bg-rose-400/10";
    default:
      return "text-slate-300 border-white/10 bg-white/5";
  }
}

export function statusTone(status: string): string {
  switch (status) {
    case "completed":
    case "accepted":
    case "strong":
      return "text-emerald-300 border-emerald-400/25 bg-emerald-400/10";
    case "in_progress":
    case "developing":
    case "available":
      return "text-amber-200 border-amber-400/25 bg-amber-400/10";
    case "locked":
    case "needs_work":
      return "text-slate-400 border-white/10 bg-white/5";
    default:
      return "text-slate-300 border-white/10 bg-white/5";
  }
}

export function percent(value: number, total: number): number {
  return total > 0 ? Math.round((value / total) * 100) : 0;
}

export function downloadText(filename: string, content: string) {
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}
