import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Bot,
  BrainCircuit,
  Bug,
  ChevronRight,
  Lightbulb,
  Loader2,
  MessageSquarePlus,
  MessagesSquare,
  Send,
  Sparkles,
  Trash2,
  UserRound,
} from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx, relativeTime } from "../lib/format";
import type { Conversation, Curriculum, Message } from "../types";
import { Markdown } from "../components/Markdown";
import {
  Avatar,
  Badge,
  Button,
  Card,
  EmptyState,
  Modal,
  PageSkeleton,
} from "../components/ui";
import { useToast } from "../context/Toast";

const MODES = [
  { value: "beginner", label: "Beginner", hint: "Plain language, one step at a time" },
  { value: "technical", label: "Technical", hint: "Precise terms and mechanisms" },
  { value: "analogy", label: "Analogy", hint: "Connect it to something familiar" },
  { value: "visual", label: "Visual", hint: "Describe the shape of the idea" },
  { value: "hint", label: "Hint only", hint: "A nudge, never the answer" },
  { value: "debug", label: "Debug", hint: "Find the first wrong assumption" },
  { value: "interview", label: "Interview", hint: "Explain it like a hiring panel" },
];

const KIND_META: Record<string, { label: string; icon: typeof Bot; tone: "accent" | "mint" | "warn" }> = {
  mentor: { label: "Tutor", icon: Bot, tone: "accent" },
  debug: { label: "Debug", icon: Bug, tone: "warn" },
  interview: { label: "Interview", icon: BrainCircuit, tone: "mint" },
};

interface ConversationsPayload {
  items: Conversation[];
}

export function Mentor() {
  const toast = useToast();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [curriculum, setCurriculum] = useState<Curriculum | null>(null);
  const [listLoading, setListLoading] = useState(true);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [conversation, setConversation] = useState<Conversation | null>(null);
  const [chatLoading, setChatLoading] = useState(false);
  const [draft, setDraft] = useState("");
  const [mode, setMode] = useState("beginner");
  const [sending, setSending] = useState(false);
  const [newOpen, setNewOpen] = useState(false);
  const [newKind, setNewKind] = useState<"mentor" | "debug">("mentor");
  const [newDay, setNewDay] = useState<string>("");
  const [newTitle, setNewTitle] = useState("");
  const [creating, setCreating] = useState(false);
  const [deleteOpen, setDeleteOpen] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const scrollRef = useRef<HTMLDivElement | null>(null);
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  const fetchList = useCallback(async () => {
    const payload = await api.get<ConversationsPayload>("/mentor/conversations?limit=60");
    setConversations(payload.items);
    return payload.items;
  }, []);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const [payload, course] = await Promise.all([
          api.get<ConversationsPayload>("/mentor/conversations?limit=60"),
          api.get<Curriculum>("/curriculum").catch(() => null),
        ]);
        if (!alive) return;
        setConversations(payload.items);
        setCurriculum(course);
        if (payload.items.length) setActiveId(payload.items[0].id);
      } catch (err) {
        toast.error("Mentor sessions could not load", errorMessage(err));
      } finally {
        if (alive) setListLoading(false);
      }
    })();
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!activeId) {
      setConversation(null);
      return;
    }
    let alive = true;
    setChatLoading(true);
    (async () => {
      try {
        const payload = await api.get<Conversation>(`/mentor/conversations/${activeId}`);
        if (!alive) return;
        setConversation(payload);
        const storedMode = (payload.context?.mode as string) || "beginner";
        setMode(MODES.some((item) => item.value === storedMode) ? storedMode : "beginner");
      } catch (err) {
        if (!alive) return;
        toast.error("Could not open that session", errorMessage(err));
        setConversation(null);
      } finally {
        if (alive) setChatLoading(false);
      }
    })();
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeId]);

  const messageCount = conversation?.messages?.length ?? 0;
  useEffect(() => {
    if (!scrollRef.current) return;
    scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [messageCount, sending, activeId]);

  const dayOptions = useMemo(() => {
    const lessons = curriculum?.weeks.flatMap((week) => week.lessons) ?? [];
    return lessons.sort((a, b) => a.day - b.day);
  }, [curriculum]);

  const createConversation = async () => {
    setCreating(true);
    try {
      const payload = await api.post<Conversation>("/mentor/conversations", {
        kind: newKind,
        lesson_day: newDay ? Number(newDay) : null,
        title: newTitle.trim() || null,
      });
      setNewOpen(false);
      setNewTitle("");
      setNewDay("");
      setNewKind("mentor");
      setConversations((current) => [payload, ...current.filter((item) => item.id !== payload.id)]);
      setActiveId(payload.id);
      setConversation(payload);
      setMode("beginner");
      toast.success("Session started", "Maya will ask one question at a time.");
      void fetchList().catch(() => undefined);
    } catch (err) {
      toast.error("Could not start a session", errorMessage(err));
    } finally {
      setCreating(false);
    }
  };

  const send = async () => {
    const content = draft.trim();
    if (!content || !conversation || sending) return;
    setSending(true);
    setDraft("");
    const optimistic: Message = {
      id: -Date.now(),
      role: "user",
      content,
      meta: { mode },
      created_at: new Date().toISOString(),
    };
    setConversation((current) => (current ? { ...current, messages: [...(current.messages ?? []), optimistic] } : current));
    try {
      const payload = await api.post<{
        conversation_id: number;
        message: Message;
        provider: string;
        ai_notice?: string | null;
      }>(`/mentor/conversations/${conversation.id}/messages`, { content, mode });
      setConversation((current) =>
        current
          ? {
              ...current,
              messages: [...(current.messages ?? []).filter((message) => message.id !== optimistic.id), optimistic, payload.message],
              updated_at: new Date().toISOString(),
            }
          : current,
      );
      setConversations((current) =>
        current
          .map((item) =>
            item.id === conversation.id
              ? { ...item, message_count: (item.message_count ?? 0) + 2, updated_at: new Date().toISOString() }
              : item,
          )
          .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()),
      );
      if (payload.ai_notice) toast.info("Answer from the curriculum coach", payload.ai_notice);
    } catch (err) {
      setConversation((current) =>
        current ? { ...current, messages: (current.messages ?? []).filter((message) => message.id !== optimistic.id) } : current,
      );
      setDraft(content);
      toast.error("Maya could not answer", errorMessage(err));
    } finally {
      setSending(false);
      window.setTimeout(() => textareaRef.current?.focus(), 40);
    }
  };

  const removeConversation = async () => {
    if (!conversation || deleting) return;
    setDeleting(true);
    try {
      await api.del(`/mentor/conversations/${conversation.id}`);
      const remaining = conversations.filter((item) => item.id !== conversation.id);
      setConversations(remaining);
      setConversation(null);
      setActiveId(remaining[0]?.id ?? null);
      setDeleteOpen(false);
      toast.info("Session deleted", "The rest of your progress is untouched.");
    } catch (err) {
      toast.error("Could not delete the session", errorMessage(err));
    } finally {
      setDeleting(false);
    }
  };

  if (listLoading) return <PageSkeleton />;

  const messages = conversation?.messages ?? [];
  const activeKind = KIND_META[conversation?.kind ?? "mentor"] ?? KIND_META.mentor;

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="eyebrow mb-2">AI mentor</p>
          <h1 className="page-title">
            Maya asks, <span className="gradient-text">then listens</span>
          </h1>
          <p className="page-sub">
            One question at a time. Answer in your own words, ask for a hint or analogy, and Maya adapts to what you actually understand.
          </p>
        </div>
        <div className="flex shrink-0 flex-wrap gap-2">
          <Button variant="secondary" size="sm" onClick={() => setNewOpen(true)} icon={<MessageSquarePlus className="h-3.5 w-3.5" />}>
            New session
          </Button>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-[300px_minmax(0,1fr)]">
        <div className="space-y-3">
          <Card className="p-3">
            <div className="flex items-center justify-between px-1 pb-2">
              <p className="text-[9.5px] font-semibold uppercase tracking-[0.16em] text-slate-500">Sessions</p>
              <Badge tone="neutral">{conversations.length}</Badge>
            </div>
            <div className="scrollbar-thin max-h-[38vh] space-y-1 overflow-y-auto lg:max-h-[calc(100vh-330px)]">
              {conversations.length ? (
                conversations.map((item) => {
                  const meta = KIND_META[item.kind] ?? KIND_META.mentor;
                  const Icon = meta.icon;
                  const active = item.id === activeId;
                  return (
                    <button
                      key={item.id}
                      onClick={() => setActiveId(item.id)}
                      className={cx(
                        "relative flex w-full items-start gap-2.5 rounded-xl px-2.5 py-2.5 text-left transition",
                        active ? "border border-white/[0.09] bg-white/[0.07]" : "border border-transparent hover:bg-white/[0.04]",
                      )}
                    >
                      <span
                        className={cx(
                          "mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border",
                          meta.tone === "mint"
                            ? "border-mint/25 bg-mint/10 text-mint"
                            : meta.tone === "warn"
                              ? "border-amber-400/25 bg-amber-400/10 text-amber-200"
                              : "border-accent/25 bg-accent/10 text-accent",
                        )}
                      >
                        <Icon className="h-3.5 w-3.5" />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block truncate text-[11.5px] font-medium text-white">{item.title}</span>
                        <span className="mt-0.5 flex items-center gap-1.5 text-[9px] text-slate-500">
                          <span>{meta.label}</span>
                          {item.lesson_day ? <span>· Day {item.lesson_day}</span> : null}
                          <span>· {relativeTime(item.updated_at)}</span>
                        </span>
                      </span>
                      {active ? <ChevronRight className="mt-1 h-3 w-3 shrink-0 text-slate-500" /> : null}
                    </button>
                  );
                })
              ) : (
                <EmptyState
                  icon={<MessagesSquare className="h-5 w-5" />}
                  title="No sessions yet"
                  description="Start with the lesson you are on."
                  className="py-8"
                />
              )}
            </div>
          </Card>

          <Card className="p-4">
            <div className="flex items-center gap-2">
              <Lightbulb className="h-3.5 w-3.5 text-warn" />
              <p className="text-[11px] font-semibold text-white">How to get a real answer</p>
            </div>
            <ul className="mt-2 space-y-1.5 text-[10px] leading-5 text-slate-400">
              <li>• Say what you think first, even if you are unsure.</li>
              <li>• Ask “why” when a step feels memorised.</li>
              <li>• Paste the exact error, not a summary.</li>
              <li>• Switch mode when an explanation is not landing.</li>
            </ul>
          </Card>
        </div>

        <Card className="flex min-h-[560px] flex-col overflow-hidden p-0">
          {conversation ? (
            <>
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-4 py-3">
                <div className="flex min-w-0 items-center gap-2.5">
                  <span
                    className={cx(
                      "flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border",
                      activeKind.tone === "mint"
                        ? "border-mint/25 bg-mint/10 text-mint"
                        : activeKind.tone === "warn"
                          ? "border-amber-400/25 bg-amber-400/10 text-amber-200"
                          : "border-accent/25 bg-accent/10 text-accent",
                    )}
                  >
                    <activeKind.icon className="h-4 w-4" />
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-[13px] font-semibold text-white">{conversation.title}</p>
                    <p className="truncate text-[9.5px] text-slate-500">
                      {activeKind.label}
                      {conversation.lesson ? ` · Day ${conversation.lesson.day}: ${conversation.lesson.title}` : " · General tutoring"}
                      {` · ${messages.length} messages`}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {conversation.lesson ? <Badge tone="accent">Day {conversation.lesson.day}</Badge> : null}
                  <Button variant="ghost" size="sm" onClick={() => setDeleteOpen(true)} icon={<Trash2 className="h-3.5 w-3.5" />}>
                    Delete
                  </Button>
                </div>
              </div>

              {conversation.lesson ? (
                <div className="border-b border-white/[0.05] bg-white/[0.018] px-4 py-2">
                  <p className="text-[10px] leading-5 text-slate-500">
                    <span className="font-semibold text-slate-300">Goal:</span> {conversation.lesson.goal}
                  </p>
                </div>
              ) : null}

              <div ref={scrollRef} className="scrollbar-thin min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-4">
                {chatLoading ? (
                  <div className="flex items-center justify-center gap-2 py-10 text-[11px] text-slate-500">
                    <Loader2 className="h-4 w-4 animate-spin text-accent" /> Opening the session…
                  </div>
                ) : (
                  messages.map((message) => {
                    const isUser = message.role === "user";
                    return (
                      <div key={message.id} className={cx("flex items-start gap-2.5", isUser && "flex-row-reverse")}>
                        {isUser ? (
                          <Avatar name="You" size={30} className="text-[10px]" />
                        ) : (
                          <span className="flex h-[30px] w-[30px] shrink-0 items-center justify-center rounded-full border border-accent/30 bg-accent/15 text-accent">
                            <Sparkles className="h-3.5 w-3.5" />
                          </span>
                        )}
                        <div className={cx("max-w-[85%] min-w-0", isUser && "text-right")}>
                          <div
                            className={cx(
                              "inline-block rounded-2xl border px-3.5 py-2.5 text-left",
                              isUser
                                ? "border-accent/20 bg-accent/[0.12] text-slate-100"
                                : "border-white/[0.07] bg-white/[0.035] text-slate-200",
                            )}
                          >
                            <Markdown content={message.content} className="text-[12.5px] leading-6 [&_p]:my-1.5 [&_ul]:my-1.5" />
                          </div>
                          <p className={cx("mt-1 flex items-center gap-1.5 text-[8.5px] text-slate-600", isUser && "justify-end")}>
                            {isUser ? "You" : "Maya"}
                            {message.meta?.mode ? <span>· {message.meta.mode}</span> : null}
                            {message.meta?.provider && !isUser ? <span>· {message.meta.provider}</span> : null}
                          </p>
                        </div>
                      </div>
                    );
                  })
                )}
                {sending ? (
                  <div className="flex items-start gap-2.5">
                    <span className="flex h-[30px] w-[30px] shrink-0 items-center justify-center rounded-full border border-accent/30 bg-accent/15 text-accent">
                      <Sparkles className="h-3.5 w-3.5" />
                    </span>
                    <div className="flex items-center gap-2 rounded-2xl border border-white/[0.07] bg-white/[0.035] px-3.5 py-3 text-[11px] text-slate-400">
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-accent" /> Maya is checking your last answer…
                    </div>
                  </div>
                ) : null}
              </div>

              <div className="border-t border-white/[0.07] p-3">
                <div className="no-scrollbar mb-2 flex gap-1.5 overflow-x-auto">
                  {MODES.map((item) => (
                    <button
                      key={item.value}
                      onClick={() => setMode(item.value)}
                      title={item.hint}
                      className={cx(
                        "shrink-0 rounded-full border px-2.5 py-1 text-[9.5px] font-medium transition",
                        mode === item.value
                          ? "border-accent/40 bg-accent/15 text-white"
                          : "border-white/[0.08] bg-white/[0.025] text-slate-400 hover:text-white",
                      )}
                    >
                      {item.label}
                    </button>
                  ))}
                </div>
                <div className="flex items-end gap-2 rounded-2xl border border-white/[0.09] bg-[#080b14]/70 p-2">
                  <textarea
                    ref={textareaRef}
                    value={draft}
                    onChange={(event) => setDraft(event.target.value)}
                    onKeyDown={(event) => {
                      if (event.key === "Enter" && !event.shiftKey) {
                        event.preventDefault();
                        void send();
                      }
                    }}
                    rows={2}
                    placeholder="Explain your reasoning, ask for a hint, or paste the exact error…"
                    className="max-h-32 min-h-[44px] flex-1 resize-none bg-transparent px-2 py-1 text-[12.5px] leading-6 text-white outline-none placeholder:text-slate-600"
                  />
                  <Button variant="primary" size="sm" onClick={send} loading={sending} disabled={!draft.trim()} icon={<Send className="h-3.5 w-3.5" />}>
                    Send
                  </Button>
                </div>
                <p className="mt-1.5 flex flex-wrap items-center justify-between gap-2 px-1 text-[9px] text-slate-600">
                  <span>Enter sends · Shift+Enter adds a line</span>
                  <span>{MODES.find((item) => item.value === mode)?.hint}</span>
                </p>
              </div>
            </>
          ) : (
            <div className="flex flex-1 flex-col items-center justify-center gap-4 px-6 py-16 text-center">
              <span className="flex h-14 w-14 items-center justify-center rounded-2xl border border-accent/25 bg-accent/10 text-accent">
                <Sparkles className="h-6 w-6" />
              </span>
              <div>
                <h2 className="text-base font-semibold text-white">Start a tutoring session</h2>
                <p className="mt-1.5 max-w-sm text-xs leading-6 text-slate-400">
                  Pick the lesson you are on. Maya opens with a question, waits for your answer, then re-teaches only the part that is missing.
                </p>
              </div>
              <Button variant="primary" size="sm" onClick={() => setNewOpen(true)} icon={<MessageSquarePlus className="h-3.5 w-3.5" />}>
                New session
              </Button>
            </div>
          )}
        </Card>
      </div>

      <Modal
        open={newOpen}
        onClose={() => setNewOpen(false)}
        title="Start a new session"
        description="Tutoring works best when Maya knows which lesson you are on."
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setNewOpen(false)}>Cancel</Button>
            <Button variant="primary" size="sm" onClick={createConversation} loading={creating} icon={<Sparkles className="h-3.5 w-3.5" />}>
              Start session
            </Button>
          </div>
        }
      >
        <div className="space-y-4">
          <div>
            <p className="mb-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Session type</p>
            <div className="grid gap-2 sm:grid-cols-2">
              {[
                { value: "mentor" as const, label: "Socratic tutoring", detail: "Concepts, checks, re-teaching", icon: Bot },
                { value: "debug" as const, label: "Debugging partner", detail: "Broken code and exact errors", icon: Bug },
              ].map((option) => {
                const Icon = option.icon;
                const active = newKind === option.value;
                return (
                  <button
                    key={option.value}
                    onClick={() => setNewKind(option.value)}
                    className={cx(
                      "flex items-start gap-2.5 rounded-2xl border p-3 text-left transition",
                      active ? "border-accent/35 bg-accent/[0.09]" : "border-white/[0.07] bg-white/[0.025] hover:border-white/[0.15]",
                    )}
                  >
                    <span className={cx("flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border", active ? "border-accent/30 bg-accent/15 text-accent" : "border-white/10 bg-white/[0.04] text-slate-400")}>
                      <Icon className="h-4 w-4" />
                    </span>
                    <span>
                      <span className="block text-[11.5px] font-semibold text-white">{option.label}</span>
                      <span className="mt-0.5 block text-[10px] leading-4 text-slate-500">{option.detail}</span>
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
          <label className="block">
            <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Lesson (optional)</span>
            <select value={newDay} onChange={(event) => setNewDay(event.target.value)} className="input">
              <option value="">General session</option>
              {dayOptions.map((lesson) => (
                <option key={lesson.day} value={lesson.day}>
                  Day {lesson.day} · {lesson.title}
                </option>
              ))}
            </select>
          </label>
          <label className="block">
            <span className="mb-1 block text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-500">Title (optional)</span>
            <input
              value={newTitle}
              onChange={(event) => setNewTitle(event.target.value)}
              placeholder="e.g. Recursion base cases"
              className="input"
            />
          </label>
          <p className="rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2 text-[10px] leading-5 text-slate-500">
            Maya remembers your last few messages, weak topics and current lesson. Keys stay on the server; the browser never sees them.
          </p>
        </div>
      </Modal>

      <Modal
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        title="Delete this session?"
        description="The conversation history is removed permanently. Lesson progress, XP and achievements stay intact."
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setDeleteOpen(false)}>Keep it</Button>
            <Button variant="danger" size="sm" onClick={removeConversation} loading={deleting} icon={<Trash2 className="h-3.5 w-3.5" />}>
              Delete session
            </Button>
          </div>
        }
      >
        <div className="flex items-center gap-2.5 rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
          <UserRound className="h-4 w-4 text-slate-500" />
          <div className="min-w-0">
            <p className="truncate text-[11.5px] font-semibold text-white">{conversation?.title}</p>
            <p className="text-[10px] text-slate-500">{messages.length} messages · {conversation ? relativeTime(conversation.updated_at) : ""}</p>
          </div>
        </div>
      </Modal>
    </div>
  );
}
