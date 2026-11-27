import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from "react";

interface TutorContextValue {
  open: boolean;
  lessonDay: number | null;
  questionId: number | null;
  pendingPrompt: string | null;
  openTutor: (options?: { lessonDay?: number | null; questionId?: number | null; prompt?: string; contextLabel?: string }) => void;
  closeTutor: () => void;
  clearPendingPrompt: () => void;
  contextLabel: string | null;
}

const TutorContext = createContext<TutorContextValue | null>(null);

export function TutorProvider({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const [lessonDay, setLessonDay] = useState<number | null>(null);
  const [questionId, setQuestionId] = useState<number | null>(null);
  const [pendingPrompt, setPendingPrompt] = useState<string | null>(null);
  const [contextLabel, setContextLabel] = useState<string | null>(null);

  const openTutor = useCallback(
    (options?: { lessonDay?: number | null; questionId?: number | null; prompt?: string; contextLabel?: string }) => {
      if (options?.lessonDay !== undefined) setLessonDay(options.lessonDay);
      if (options?.questionId !== undefined) setQuestionId(options.questionId);
      if (options?.contextLabel !== undefined) setContextLabel(options.contextLabel);
      if (options?.prompt) setPendingPrompt(options.prompt);
      setOpen(true);
    },
    [],
  );

  const closeTutor = useCallback(() => setOpen(false), []);
  const clearPendingPrompt = useCallback(() => setPendingPrompt(null), []);

  const value = useMemo<TutorContextValue>(
    () => ({ open, lessonDay, questionId, pendingPrompt, openTutor, closeTutor, clearPendingPrompt, contextLabel }),
    [open, lessonDay, questionId, pendingPrompt, openTutor, closeTutor, clearPendingPrompt, contextLabel],
  );

  return <TutorContext.Provider value={value}>{children}</TutorContext.Provider>;
}

export function useTutor(): TutorContextValue {
  const context = useContext(TutorContext);
  if (!context) throw new Error("useTutor must be used inside TutorProvider");
  return context;
}
