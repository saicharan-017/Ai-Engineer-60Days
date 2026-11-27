import { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowUp,
  Bot,
  Bug,
  Lightbulb,
  Loader2,
  Minimize2,
  Plus,
  RotateCcw,
  Sparkles,
  Wand2,
  X,
} from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx } from "../lib/format";
import { useTutor } from "../context/Tutor";
import { useToast } from "../context/Toast";
import { useAuth } from "../context/Auth";
import { Markdown } from "./Markdown";
import type { Conversation, Message } from "../types";

const MODES = [
  { id: "beginner", label: "Simplify", icon: Sparkles },
  { id: "hint", label: "Hint", icon: Lightbulb },
  { id: "analogy", label: "Analogy", icon: Wand2 },
  { id: "debug", label: "Debug", icon: Bug },
] as const;

type Mode = (typeof MODES)[number]["id"] | "technical" | "visual" | "interview";

export function TutorDock() {
  const { open, closeTutor, openTutor, lessonDay, questionId, pendingPrompt, clearPendingPrompt, contextLabel } = useTutor();
  const { user } = useAuth();
  const toast = useToast();
  const [conversation, setConversation] = useState<Conversation | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [mode, setMode] = useState<Mode>("beginner");
  const [loading, setLoading] = useState(false);
  const [initializing, setInitializing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const consumedPrompt = useRef<string | null>(null);
  const scrollRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const activeDay = useRef<number | null>(null);

  const scrollToBottom = useCallback(() => {
    window.setTimeout(() => {
      scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }, 40);
  }, []);

  const startConversation = useCallback(
    async (day: number | null) => {
      setInitializing(true);
      setError(null);
      try {
        const created = await api.post<Conversation>("/mentor/conversations", {
          kind: "mentor",
          lesson_day: day,
          title: day ? `Tutor · Day ${day}` : "Tutor session",
        });
        setConversation(created);
        setMessages(created.messages ?? []);
        activeDay.current = day;
        if (day) sessionStorage.setItem(`ae60-tutor-${day}`, String(created.id));
        sessionStorage.setItem("ae60-tutor-current", String(created.id));
      } catch (err) {
        setError(errorMessage(err));
      } finally {
        setInitializing(false);
      }
    },
    [],
  );

  const loadConversation = useCallback(async (id: number) => {
    setInitializing(true);
    setError(null);
    try {
      const loaded = await api.get<Conversation>(`/mentor/conversations/${id}`);
      setConversation(loaded);
      setMessages(loaded.messages ?? []);
      activeDay.current = loaded.lesson_day ?? null;
    } catch {
      sessionStorage.removeItem("ae60-tutor-current");
      setConversation(null);
      setMessages([]);
    } finally {
      setInitializing(false);
    }
  }, []);

  useEffect(() => {
    if (!open) return;
    if (loading) return;
    if (conversation) {
      if (lessonDay !== null && activeDay.current !== null && lessonDay !== activeDay.current) {
        void startConversation(lessonDay);
      }
      return;
    }
    const stored = lessonDay !== null ? sessionStorage.getItem(`ae60-tutor-${lessonDay}`) : sessionStorage.getItem("ae60-tutor-current");
    if (stored) {
      void loadConversation(Number(stored));
    } else {
      void startConversation(lessonDay);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, lessonDay, conversation, loadConversation, startConversation]);

  const send = useCallback(
    async (textOverride?: string, modeOverride?: Mode) => {
      const content = (textOverride ?? input).trim();
      if (!content || loading) return;
      if (!conversation) {
        await startConversation(lessonDay);
        return;
      }
      const sendMode = modeOverride ?? mode;
      const optimistic: Message = {
        id: Date.now(),
        role: "user",
        content,
        meta: { mode: sendMode },
        created_at: new Date().toISOString(),
      };
      setMessages((current) => [...current, optimistic]);
      setInput("");
      setLoading(true);
      setError(null);
      scrollToBottom();
      try {
        const response = await api.post<any>(`/mentor/conversations/${conversation.id}/messages`, {
          content,
          mode: sendMode,
        });
        setMessages((current) => [...current, response.message]);
        if (response.ai_notice) {
          toast.info("Tutor fallback active", response.ai_notice);
        }
      } catch (err) {
        setError(errorMessage(err));
        setMessages((current) => current.filter((message) => message.id !== optimistic.id));
        setInput(content);
      } finally {
        setLoading(false);
        scrollToBottom();
      }
    },
    [conversation, input, lessonDay, loading, mode, scrollToBottom, startConversation, toast],
  );

  useEffect(() => {
    if (!open || !conversation || !pendingPrompt) return;
    if (consumedPrompt.current === pendingPrompt) return;
    consumedPrompt.current = pendingPrompt;
    clearPendingPrompt();
    void send(pendingPrompt, "beginner");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open, conversation, pendingPrompt]);

  useEffect(() => {
    if (open) {
      scrollToBottom();
      window.setTimeout(() => inputRef.current?.focus(), 250);
    }
  }, [open, scrollToBottom]);

  const reset = () => {
    const day = lessonDay ?? activeDay.current;
    if (day) sessionStorage.removeItem(`ae60-tutor-${day}`);
    sessionStorage.removeItem("ae60-tutor-current");
    setConversation(null);
    setMessages([]);
    setError(null);
    void startConversation(day);
  };

  return (
    <>
      <AnimatePresence>
        {!open ? (
          <motion.button
            initial={{ opacity: 0, scale: 0.85, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.85, y: 10 }}
            onClick={() => {
              const dayMatch = window.location.pathname.match(/^\/lesson\/(\d+)/);
              const day = dayMatch ? Number(dayMatch[1]) : null;
              openTutor({ lessonDay: day });
            }}
            className="group fixed bottom-5 right-5 z-40 flex items-center gap-2.5 rounded-full border border-white/15 bg-[#0d1220]/95 py-2.5 pl-2.5 pr-4 shadow-[0_18px_60px_-14px_rgba(139,124,255,0.6)] backdrop-blur-xl transition hover:border-accent/40 hover:bg-[#121828] sm:bottom-7 sm:right-7"
            aria-label="Ask Maya, your AI tutor"
          >
            <span className="relative flex h-10 w-10 items-center justify-center rounded-full accent-gradient text-[#0a0b14]">
              <Bot className="h-5 w-5" />
              <span className="absolute -right-0.5 -top-0.5 h-2.5 w-2.5 rounded-full border-2 border-[#0d1220] bg-emerald-400" />
            </span>
            <span className="text-left">
              <span className="block text-[11px] font-semibold leading-4 text-white">Ask Maya</span>
              <span className="block text-[10px] leading-4 text-slate-400">Socratic AI tutor</span>
            </span>
          </motion.button>
        ) : null}
      </AnimatePresence>

      <AnimatePresence>
        {open ? (
          <div className="fixed inset-0 z-[80] flex justify-end">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={closeTutor}
              className="absolute inset-0 bg-[#03050b]/55 backdrop-blur-sm"
            />
            <motion.aside
              initial={{ x: 460, opacity: 0.6 }}
              animate={{ x: 0, opacity: 1 }}
              exit={{ x: 460, opacity: 0 }}
              transition={{ type: "spring", stiffness: 340, damping: 34 }}
              className="glass-strong relative flex h-full w-full max-w-[440px] flex-col border-l border-white/10"
              role="dialog"
              aria-label="AI tutor"
            >
              <div className="flex items-center justify-between gap-3 border-b border-white/[0.07] px-3 py-3">
                <div className="flex min-w-0 items-center gap-2.5">
                  <div className="relative flex h-9 w-9 items-center justify-center rounded-xl accent-gradient text-[#0a0b14]">
                    <Bot className="h-[18px] w-[18px]" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-[13px] font-semibold text-white">Maya · AI Tutor</p>
                    <p className="truncate text-[10px] text-slate-400">
                      {lessonDay ? `Lesson context · Day ${lessonDay}` : contextLabel || (user ? `Adaptive for ${user.display_name}` : "Adaptive Socratic tutor")}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <button
                    onClick={reset}
                    title="Start a new conversation"
                    className="rounded-lg p-2 text-slate-400 transition hover:bg-white/[0.06] hover:text-white"
                  >
                    <Plus className="h-4 w-4" />
                  </button>
                  <button
                    onClick={closeTutor}
                    title="Minimize"
                    className="rounded-lg p-2 text-slate-400 transition hover:bg-white/[0.06] hover:text-white"
                  >
                    <Minimize2 className="h-4 w-4" />
                  </button>
                  <button
                    onClick={closeTutor}
                    className="rounded-lg p-2 text-slate-400 transition hover:bg-white/[0.06] hover:text-white sm:hidden"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
              </div>

              <div ref={scrollRef} className="scrollbar-thin flex-1 space-y-4 overflow-y-auto px-4 py-4">
                {initializing && messages.length === 0 ? (
                  <div className="flex h-full flex-col items-center justify-center gap-3 text-slate-500">
                    <Loader2 className="h-6 w-6 animate-spin text-accent" />
                    <p className="text-xs">Maya is opening your lesson context…</p>
                  </div>
                ) : null}

                {messages.map((message) => (
                  <div key={message.id} className={cx("flex gap-2.5", message.role === "user" && "flex-row-reverse")}>
                    {message.role !== "user" ? (
                      <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-white/10 bg-accent/10 text-accent">
                        <Bot className="h-3.5 w-3.5" />
                      </div>
                    ) : null}
                    <div
                      className={cx(
                        "max-w-[86%] rounded-2xl px-3.5 py-2.5 text-[13px] leading-6",
                        message.role === "user"
                          ? "rounded-tr-md bg-accent/20 text-white"
                          : "rounded-tl-md border border-white/[0.07] bg-white/[0.035] text-slate-300",
                      )}
                    >
                      {message.role === "assistant" ? (
                        <Markdown content={message.content} className="text-[13px] leading-6 [&_p]:my-2 [&_ul]:my-2" />
                      ) : (
                        <p className="whitespace-pre-wrap">{message.content}</p>
                      )}
                      {message.role === "assistant" && message.meta?.provider === "curriculum-coach" ? (
                        <p className="mt-2 text-[9px] uppercase tracking-[0.12em] text-slate-600">Curriculum coach</p>
                      ) : null}
                    </div>
                  </div>
                ))}

                {loading ? (
                  <div className="flex gap-2.5">
                    <div className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-white/10 bg-accent/10 text-accent">
                      <Bot className="h-3.5 w-3.5" />
                    </div>
                    <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-md border border-white/[0.07] bg-white/[0.035] px-4 py-3">
                      {[0, 1, 2].map((index) => (
                        <motion.span
                          key={index}
                          animate={{ opacity: [0.25, 1, 0.25] }}
                          transition={{ duration: 1.1, repeat: Infinity, delay: index * 0.16 }}
                          className="h-1.5 w-1.5 rounded-full bg-accent"
                        />
                      ))}
                    </div>
                  </div>
                ) : null}

                {error ? (
                  <div className="rounded-2xl border border-rose-400/20 bg-rose-500/10 px-3.5 py-2.5 text-xs leading-5 text-rose-200">
                    {error}
                  </div>
                ) : null}

                {messages.length === 0 && !initializing && !error ? (
                  <div className="rounded-2xl border border-white/[0.08] bg-white/[0.03] p-4">
                    <p className="text-xs font-semibold text-white">How Maya teaches</p>
                    <p className="mt-1 text-[11px] leading-5 text-slate-400">
                      She asks one question, waits for your answer, evaluates it, re-teaches the weak part, then asks
                      again. Ask for a hint or a simpler explanation whenever you need one.
                    </p>
                  </div>
                ) : null}
              </div>

              <div className="border-t border-white/[0.07] px-3 pb-3 pt-2.5">
                <div className="no-scrollbar mb-2 flex gap-1.5 overflow-x-auto">
                  {MODES.map((item) => {
                    const Icon = item.icon;
                    return (
                      <button
                        key={item.id}
                        onClick={() => {
                          setMode(item.id);
                          const prompts: Record<string, string> = {
                            beginner: "Explain the current idea again as if I am completely new to it.",
                            hint: "Give me one small hint, but do not give me the answer.",
                            analogy: "Give me a concrete analogy for this idea.",
                            debug: "Help me debug. I will paste the exact error next.",
                          };
                          void send(prompts[item.id], item.id);
                        }}
                        disabled={loading || !conversation}
                        className={cx(
                          "flex shrink-0 items-center gap-1 rounded-full border px-2.5 py-1 text-[10px] font-medium transition disabled:opacity-40",
                          mode === item.id
                            ? "border-accent/30 bg-accent/10 text-[#c7bfff]"
                            : "border-white/10 bg-white/[0.04] text-slate-400 hover:text-white",
                        )}
                      >
                        <Icon className="h-3 w-3" /> {item.label}
                      </button>
                    );
                  })}
                  {questionId ? (
                    <button
                      onClick={() => void send("Give me a hint for the check I am answering.", "hint")}
                      className="flex shrink-0 items-center gap-1 rounded-full border border-white/10 bg-white/[0.04] px-2.5 py-1 text-[10px] font-medium text-slate-400 hover:text-white"
                    >
                      <RotateCcw className="h-3 w-3" /> Check hint
                    </button>
                  ) : null}
                </div>
                <div className="flex items-end gap-2 rounded-2xl border border-white/[0.1] bg-[#080b14]/80 p-2 focus-within:border-accent/40">
                  <textarea
                    ref={inputRef}
                    value={input}
                    onChange={(event) => setInput(event.target.value)}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" && !event.shiftKey) {
                        event.preventDefault();
                        void send();
                      }
                    }}
                    rows={1}
                    placeholder="Ask a question, or paste an error…"
                    className="max-h-32 min-h-[38px] flex-1 resize-none bg-transparent px-2 py-2 text-[13px] leading-5 text-white outline-none placeholder:text-slate-600"
                  />
                  <button
                    onClick={() => void send()}
                    disabled={!input.trim() || loading}
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl accent-gradient text-[#0a0b14] transition disabled:opacity-35"
                    aria-label="Send message"
                  >
                    {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <ArrowUp className="h-4 w-4" />}
                  </button>
                </div>
                <p className="mt-1.5 px-1 text-center text-[9px] text-slate-600">
                  Maya teaches with questions. Verify important code and facts.
                </p>
              </div>
            </motion.aside>
          </div>
        ) : null}
      </AnimatePresence>
    </>
  );
}
