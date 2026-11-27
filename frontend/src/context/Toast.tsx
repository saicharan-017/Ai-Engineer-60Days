import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, CheckCircle2, Info, Sparkles, X } from "lucide-react";
import { cx } from "../lib/format";

type ToastTone = "success" | "error" | "info" | "xp";

interface Toast {
  id: number;
  title: string;
  message?: string;
  tone: ToastTone;
}

interface ToastContextValue {
  toast: (title: string, options?: { message?: string; tone?: ToastTone }) => void;
  success: (title: string, message?: string) => void;
  error: (title: string, message?: string) => void;
  info: (title: string, message?: string) => void;
  xp: (title: string, message?: string) => void;
}

const ToastContext = createContext<ToastContextValue | null>(null);
let counter = 0;

const toneConfig: Record<ToastTone, { icon: typeof CheckCircle2; ring: string; iconColor: string }> = {
  success: { icon: CheckCircle2, ring: "border-emerald-400/30", iconColor: "text-emerald-300" },
  error: { icon: AlertTriangle, ring: "border-rose-400/30", iconColor: "text-rose-300" },
  info: { icon: Info, ring: "border-white/15", iconColor: "text-sky-300" },
  xp: { icon: Sparkles, ring: "border-accent/40", iconColor: "text-accent" },
};

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const remove = useCallback((id: number) => {
    setToasts((current) => current.filter((item) => item.id !== id));
  }, []);

  const toast = useCallback(
    (title: string, options?: { message?: string; tone?: ToastTone }) => {
      const id = ++counter;
      setToasts((current) => [...current.slice(-3), { id, title, message: options?.message, tone: options?.tone ?? "info" }]);
      window.setTimeout(() => remove(id), options?.tone === "error" ? 6500 : 4600);
    },
    [remove],
  );

  const value = useMemo<ToastContextValue>(
    () => ({
      toast,
      success: (title, message) => toast(title, { message, tone: "success" }),
      error: (title, message) => toast(title, { message, tone: "error" }),
      info: (title, message) => toast(title, { message, tone: "info" }),
      xp: (title, message) => toast(title, { message, tone: "xp" }),
    }),
    [toast],
  );

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="pointer-events-none fixed right-4 top-[76px] z-[100] flex w-[calc(100vw-2rem)] max-w-sm flex-col gap-2.5 sm:right-6 sm:top-[84px]">
        <AnimatePresence initial={false}>
          {toasts.map((item) => {
            const config = toneConfig[item.tone];
            const Icon = config.icon;
            return (
              <motion.div
                key={item.id}
                layout
                initial={{ opacity: 0, y: -14, scale: 0.97 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, x: 30, scale: 0.96 }}
                transition={{ type: "spring", stiffness: 420, damping: 32 }}
                className={cx(
                  "pointer-events-auto flex items-start gap-3 rounded-2xl border bg-[#0d1220]/95 p-3.5 shadow-[0_24px_70px_-20px_rgba(0,0,0,0.9)] backdrop-blur-xl",
                  config.ring,
                )}
              >
                <Icon className={cx("mt-0.5 h-[18px] w-[18px] shrink-0", config.iconColor)} />
                <div className="min-w-0 flex-1">
                  <p className="text-[13px] font-semibold leading-5 text-white">{item.title}</p>
                  {item.message ? <p className="mt-0.5 text-xs leading-5 text-slate-400">{item.message}</p> : null}
                </div>
                <button
                  onClick={() => remove(item.id)}
                  className="rounded-lg p-0.5 text-slate-500 transition hover:text-white"
                  aria-label="Dismiss"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  );
}

export function useToast(): ToastContextValue {
  const context = useContext(ToastContext);
  if (!context) throw new Error("useToast must be used inside ToastProvider");
  return context;
}
