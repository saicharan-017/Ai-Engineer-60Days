import {
  type ButtonHTMLAttributes,
  type ReactNode,
  useEffect,
  useId,
  useState,
} from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronRight, Loader2, X } from "lucide-react";
import { Link } from "react-router-dom";
import { cx } from "../lib/format";

/* ------------------------------------------------------------------ Button */

type Variant = "primary" | "secondary" | "ghost" | "danger";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: "sm" | "md" | "lg";
  loading?: boolean;
  icon?: ReactNode;
}

const base =
  "inline-flex select-none items-center justify-center gap-2 rounded-2xl font-semibold transition-all duration-200 disabled:cursor-not-allowed disabled:opacity-45 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/70";

const variants: Record<Variant, string> = {
  primary:
    "accent-gradient text-[#0a0b14] shadow-[0_12px_34px_-12px_rgba(139,124,255,0.75)] hover:brightness-110 hover:-translate-y-px",
  secondary:
    "border border-white/[0.1] bg-white/[0.05] text-white hover:border-white/[0.2] hover:bg-white/[0.09]",
  ghost: "text-slate-300 hover:bg-white/[0.06] hover:text-white",
  danger: "border border-rose-400/25 bg-rose-500/10 text-rose-200 hover:bg-rose-500/20",
};

const sizes = {
  sm: "px-3 py-1.5 text-xs",
  md: "px-4 py-2.5 text-sm",
  lg: "px-5 py-3 text-sm",
};

export function Button({
  variant = "secondary",
  size = "md",
  loading,
  icon,
  className,
  children,
  disabled,
  ...props
}: ButtonProps) {
  return (
    <button
      className={cx(base, variants[variant], sizes[size], className)}
      disabled={disabled || loading}
      {...props}
    >
      {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : icon}
      {children}
    </button>
  );
}

export function LinkButton({
  to,
  variant = "secondary",
  size = "md",
  className,
  children,
  icon,
  ...props
}: {
  to: string;
  variant?: Variant;
  size?: "sm" | "md" | "lg";
  className?: string;
  children: ReactNode;
  icon?: ReactNode;
} & Omit<React.ComponentProps<typeof Link>, "to" | "className" | "children">) {
  return (
    <Link to={to} className={cx(base, variants[variant], sizes[size], className)} {...props}>
      {icon}
      {children}
    </Link>
  );
}

/* -------------------------------------------------------------------- Card */

export function Card({
  children,
  className,
  hover = false,
  as = "div",
  ...rest
}: {
  children: ReactNode;
  className?: string;
  hover?: boolean;
  as?: "div" | "section" | "article";
} & Omit<React.HTMLAttributes<HTMLElement>, "children" | "className">) {
  const Component = as as React.ElementType;
  return (
    <Component
      className={cx(
        "rounded-3xl border border-white/[0.07] bg-white/[0.032] backdrop-blur-xl",
        "shadow-[0_24px_70px_-44px_rgba(0,0,0,0.9),inset_0_1px_0_rgba(255,255,255,0.05)]",
        hover && "transition-all duration-300 hover:border-white/[0.14] hover:bg-white/[0.055]",
        className,
      )}
      {...rest}
    >
      {children}
    </Component>
  );
}

export function CardHeader({
  title,
  subtitle,
  icon,
  action,
  className,
}: {
  title: ReactNode;
  subtitle?: ReactNode;
  icon?: ReactNode;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div className={cx("flex items-start justify-between gap-4", className)}>
      <div className="flex min-w-0 items-start gap-3">
        {icon ? (
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-white/10 bg-white/[0.05] text-accent">
            {icon}
          </div>
        ) : null}
        <div className="min-w-0">
          <h3 className="text-[15px] font-semibold tracking-tight text-white">{title}</h3>
          {subtitle ? <p className="mt-0.5 text-xs leading-5 text-slate-400">{subtitle}</p> : null}
        </div>
      </div>
      {action ? <div className="shrink-0">{action}</div> : null}
    </div>
  );
}

/* ------------------------------------------------------------------- Badge */

export function Badge({
  children,
  tone = "neutral",
  className,
  dot = false,
}: {
  children: ReactNode;
  tone?: "neutral" | "accent" | "success" | "warn" | "danger" | "mint";
  className?: string;
  dot?: boolean;
}) {
  const tones = {
    neutral: "border-white/10 bg-white/[0.05] text-slate-300",
    accent: "border-accent/25 bg-accent/10 text-[#c7bfff]",
    success: "border-emerald-400/25 bg-emerald-400/10 text-emerald-300",
    warn: "border-amber-400/25 bg-amber-400/10 text-amber-200",
    danger: "border-rose-400/25 bg-rose-400/10 text-rose-200",
    mint: "border-mint/25 bg-mint/10 text-mint",
  };
  const dots = {
    neutral: "bg-slate-400",
    accent: "bg-accent",
    success: "bg-emerald-400",
    warn: "bg-amber-400",
    danger: "bg-rose-400",
    mint: "bg-mint",
  };
  return (
    <span
      className={cx(
        "inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-1 text-[11px] font-semibold",
        tones[tone],
        className,
      )}
    >
      {dot ? <span className={cx("h-1.5 w-1.5 rounded-full", dots[tone])} /> : null}
      {children}
    </span>
  );
}

/* ---------------------------------------------------------------- Progress */

export function Progress({
  value,
  className,
  barClassName,
  height = "h-2",
}: {
  value: number;
  className?: string;
  barClassName?: string;
  height?: string;
}) {
  return (
    <div className={cx("overflow-hidden rounded-full bg-white/[0.08]", height, className)}>
      <motion.div
        initial={{ width: 0 }}
        animate={{ width: `${Math.max(0, Math.min(100, value))}%` }}
        transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1] }}
        className={cx("accent-gradient h-full rounded-full", barClassName)}
      />
    </div>
  );
}

/* ------------------------------------------------------------------ Header */

export function PageHeader({
  eyebrow,
  title,
  subtitle,
  actions,
  children,
}: {
  eyebrow?: string;
  title: ReactNode;
  subtitle?: ReactNode;
  actions?: ReactNode;
  children?: ReactNode;
}) {
  return (
    <div className="mb-6 flex flex-col gap-4 sm:mb-8 lg:flex-row lg:items-end lg:justify-between">
      <div className="min-w-0">
        {eyebrow ? <p className="eyebrow mb-2">{eyebrow}</p> : null}
        <h1 className="page-title">{title}</h1>
        {subtitle ? <div className="page-sub">{subtitle}</div> : null}
        {children}
      </div>
      {actions ? <div className="flex shrink-0 flex-wrap items-center gap-2.5">{actions}</div> : null}
    </div>
  );
}

/* ------------------------------------------------------------------- Modal */

export function Modal({
  open,
  onClose,
  title,
  description,
  children,
  footer,
  size = "md",
}: {
  open: boolean;
  onClose: () => void;
  title: ReactNode;
  description?: ReactNode;
  children?: ReactNode;
  footer?: ReactNode;
  size?: "sm" | "md" | "lg" | "xl";
}) {
  const titleId = useId();

  useEffect(() => {
    if (!open) return;
    const handler = (event: KeyboardEvent) => {
      if (event.key === "Escape") onClose();
    };
    document.addEventListener("keydown", handler);
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", handler);
      document.body.style.overflow = previous;
    };
  }, [open, onClose]);

  const widths = { sm: "max-w-md", md: "max-w-xl", lg: "max-w-3xl", xl: "max-w-5xl" };

  return (
    <AnimatePresence>
      {open ? (
        <div className="fixed inset-0 z-[90] flex items-end justify-center p-3 sm:items-center sm:p-6">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 bg-[#03050b]/75 backdrop-blur-md"
          />
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-labelledby={titleId}
            initial={{ opacity: 0, y: 28, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.98 }}
            transition={{ type: "spring", stiffness: 380, damping: 34 }}
            className={cx(
              "glass-strong relative flex max-h-[92vh] w-full flex-col overflow-hidden rounded-[28px]",
              widths[size],
            )}
          >
            <div className="flex items-start justify-between gap-4 border-b border-white/[0.07] px-5 py-4 sm:px-6">
              <div>
                <h2 id={titleId} className="text-base font-semibold text-white">
                  {title}
                </h2>
                {description ? <p className="mt-1 text-xs leading-5 text-slate-400">{description}</p> : null}
              </div>
              <button
                onClick={onClose}
                className="rounded-xl border border-white/10 bg-white/[0.04] p-2 text-slate-400 transition hover:bg-white/[0.09] hover:text-white"
                aria-label="Close dialog"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="scrollbar-thin min-h-0 flex-1 overflow-y-auto px-5 py-5 sm:px-6">{children}</div>
            {footer ? <div className="border-t border-white/[0.07] px-5 py-4 sm:px-6">{footer}</div> : null}
          </motion.div>
        </div>
      ) : null}
    </AnimatePresence>
  );
}

/* ----------------------------------------------------------------- Skeleton */

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cx(
        "relative overflow-hidden rounded-2xl bg-white/[0.05]",
        "after:absolute after:inset-0 after:-translate-x-full after:animate-shimmer after:bg-gradient-to-r after:from-transparent after:via-white/[0.07] after:to-transparent",
        className,
      )}
    />
  );
}

export function PageSkeleton() {
  return (
    <div className="space-y-6">
      <div className="space-y-3">
        <Skeleton className="h-3 w-24" />
        <Skeleton className="h-8 w-72 max-w-full" />
        <Skeleton className="h-4 w-96 max-w-full" />
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, index) => (
          <Skeleton key={index} className="h-28" />
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Skeleton className="h-80 lg:col-span-2" />
        <Skeleton className="h-80" />
      </div>
    </div>
  );
}

/* -------------------------------------------------------------- EmptyState */

export function EmptyState({
  icon,
  title,
  description,
  action,
  className,
}: {
  icon?: ReactNode;
  title: string;
  description?: string;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <div className={cx("flex flex-col items-center justify-center px-6 py-14 text-center", className)}>
      {icon ? (
        <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl border border-white/10 bg-white/[0.05] text-slate-400">
          {icon}
        </div>
      ) : null}
      <h3 className="text-sm font-semibold text-white">{title}</h3>
      {description ? <p className="mt-1.5 max-w-sm text-xs leading-6 text-slate-400">{description}</p> : null}
      {action ? <div className="mt-5">{action}</div> : null}
    </div>
  );
}

/* -------------------------------------------------------------------- Tabs */

export function Tabs<T extends string>({
  tabs,
  value,
  onChange,
  className,
}: {
  tabs: { value: T; label: ReactNode; count?: number }[];
  value: T;
  onChange: (value: T) => void;
  className?: string;
}) {
  return (
    <div className={cx("no-scrollbar flex gap-1 overflow-x-auto rounded-2xl border border-white/[0.07] bg-white/[0.03] p-1", className)}>
      {tabs.map((tab) => {
        const active = tab.value === value;
        return (
          <button
            key={tab.value}
            onClick={() => onChange(tab.value)}
            className={cx(
              "relative flex shrink-0 items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition",
              active ? "text-white" : "text-slate-400 hover:text-slate-200",
            )}
          >
            {active ? (
              <motion.span
                layoutId="tab-pill"
                className="absolute inset-0 rounded-xl border border-white/10 bg-white/[0.08]"
                transition={{ type: "spring", stiffness: 420, damping: 34 }}
              />
            ) : null}
            <span className="relative">{tab.label}</span>
            {tab.count !== undefined ? (
              <span className="relative rounded-full bg-white/[0.08] px-1.5 py-0.5 text-[10px] text-slate-300">{tab.count}</span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}

/* ------------------------------------------------------------------ Switch */

export function Switch({
  checked,
  onChange,
  label,
  disabled,
}: {
  checked: boolean;
  onChange: (checked: boolean) => void;
  label?: string;
  disabled?: boolean;
}) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label}
      disabled={disabled}
      onClick={() => onChange(!checked)}
      className={cx(
        "relative h-6 w-11 shrink-0 rounded-full border transition-colors disabled:opacity-40",
        checked ? "border-accent/40 bg-accent/70" : "border-white/10 bg-white/[0.08]",
      )}
    >
      <motion.span
        initial={false}
        animate={{ x: checked ? 21 : 2, y: "-50%" }}
        transition={{ type: "spring", stiffness: 500, damping: 32 }}
        className="absolute left-0 top-1/2 h-4 w-4 rounded-full bg-white shadow"
      />
    </button>
  );
}

/* ---------------------------------------------------------------- Accordion */

export function Accordion({
  open,
  onToggle,
  header,
  children,
}: {
  open: boolean;
  onToggle: () => void;
  header: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="overflow-hidden rounded-3xl border border-white/[0.07] bg-white/[0.028]">
      <button onClick={onToggle} className="flex w-full items-center justify-between gap-4 p-4 text-left sm:p-5">
        <div className="min-w-0 flex-1">{header}</div>
        <ChevronRight
          className={cx("h-4 w-4 shrink-0 text-slate-400 transition-transform duration-300", open && "rotate-90")}
        />
      </button>
      <AnimatePresence initial={false}>
        {open ? (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
          >
            <div className="border-t border-white/[0.06] p-4 sm:p-5">{children}</div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  );
}

/* ----------------------------------------------------------------- Tooltip */

export function Hint({ text, children }: { text: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <span
      className="relative inline-flex"
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
    >
      {children}
      <AnimatePresence>
        {open ? (
          <motion.span
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 4 }}
            className="pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 w-52 -translate-x-1/2 rounded-xl border border-white/10 bg-[#0b0f1a] px-3 py-2 text-[11px] font-normal leading-5 text-slate-300 shadow-xl"
          >
            {text}
          </motion.span>
        ) : null}
      </AnimatePresence>
    </span>
  );
}

/* ------------------------------------------------------------------ Metric */

export function Metric({
  label,
  value,
  hint,
  icon,
  tone = "accent",
}: {
  label: string;
  value: ReactNode;
  hint?: ReactNode;
  icon?: ReactNode;
  tone?: "accent" | "mint" | "warn" | "success";
}) {
  const tones = {
    accent: "text-accent bg-accent/10 border-accent/20",
    mint: "text-mint bg-mint/10 border-mint/20",
    warn: "text-warn bg-warn/10 border-warn/20",
    success: "text-emerald-300 bg-emerald-400/10 border-emerald-400/20",
  };
  return (
    <Card className="p-4 sm:p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-[11px] font-medium uppercase tracking-[0.12em] text-slate-500">{label}</p>
          <p className="mt-2 text-2xl font-semibold tracking-tight text-white">{value}</p>
          {hint ? <p className="mt-1 text-[11px] text-slate-400">{hint}</p> : null}
        </div>
        {icon ? (
          <div className={cx("flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border", tones[tone])}>{icon}</div>
        ) : null}
      </div>
    </Card>
  );
}

/* ------------------------------------------------------------------ Avatar */

export function Avatar({ name, size = 36, className }: { name: string; size?: number; className?: string }) {
  const letters = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");
  return (
    <div
      style={{ width: size, height: size }}
      className={cx(
        "flex shrink-0 items-center justify-center rounded-full border border-white/15 bg-gradient-to-br from-accent/70 to-mint/50 text-xs font-bold text-[#090b12]",
        className,
      )}
    >
      {letters || "L"}
    </div>
  );
}
