import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight, Check, CheckCircle2, HelpCircle, Lightbulb, RotateCcw, Sparkles, X } from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx, difficultyTone } from "../lib/format";
import type { Question } from "../types";
import { Badge, Button, Card } from "./ui";
import { useToast } from "../context/Toast";
import { useTutor } from "../context/Tutor";

export interface AnswerValue {
  index?: number;
  text?: string;
  order?: number[];
}

export function isAnswered(question: Question, value: AnswerValue | undefined | null): boolean {
  if (!value) return false;
  if (question.kind === "order") return Array.isArray(value.order) && value.order.length === question.options.length;
  if (question.options.length) return typeof value.index === "number";
  return Boolean((value.text ?? "").trim());
}

export function QuestionInput({
  question,
  value,
  onChange,
  disabled,
  revealIndex,
  compact,
}: {
  question: Question;
  value: AnswerValue | undefined;
  onChange: (value: AnswerValue) => void;
  disabled?: boolean;
  revealIndex?: number | null;
  compact?: boolean;
}) {
  const isChoice = question.options.length > 0 || ["mcq", "true_false", "predict_output", "find_error", "fill_blank"].includes(question.kind);
  const isOrder = question.kind === "order";

  if (isChoice) {
    return (
      <div className={cx("grid gap-2", question.options.length > 2 && !compact && "sm:grid-cols-2")}>
        {question.options.map((option, index) => {
          const selected = value?.index === index;
          const correct = revealIndex === index;
          const wrong = revealIndex != null && selected && revealIndex !== index;
          return (
            <button
              key={index}
              type="button"
              disabled={disabled}
              onClick={() => onChange({ index })}
              className={cx(
                "flex items-start gap-2.5 rounded-xl border px-3 py-2.5 text-left text-[12px] leading-5 transition disabled:cursor-default",
                correct
                  ? "border-emerald-400/40 bg-emerald-400/10 text-emerald-100"
                  : wrong
                    ? "border-rose-400/35 bg-rose-400/10 text-rose-100"
                    : selected
                      ? "border-accent/40 bg-accent/10 text-white"
                      : "border-white/[0.08] bg-white/[0.025] text-slate-300 hover:border-white/20 hover:bg-white/[0.05]",
              )}
            >
              <span
                className={cx(
                  "mt-0.5 flex h-4.5 w-4.5 h-[18px] w-[18px] shrink-0 items-center justify-center rounded-full border text-[9px] font-bold",
                  correct
                    ? "border-emerald-400/50 bg-emerald-400/20 text-emerald-200"
                    : wrong
                      ? "border-rose-400/50 bg-rose-400/20 text-rose-200"
                      : selected
                        ? "border-accent/50 bg-accent/30 text-white"
                        : "border-white/15 text-slate-500",
                )}
              >
                {correct ? <Check className="h-2.5 w-2.5" /> : wrong ? <X className="h-2.5 w-2.5" /> : String.fromCharCode(65 + index)}
              </span>
              <span className="min-w-0 whitespace-pre-wrap">{option}</span>
            </button>
          );
        })}
      </div>
    );
  }

  if (isOrder) {
    const order = value?.order ?? [];
    return (
      <div>
        <div className="flex flex-wrap gap-1.5">
          {question.options.map((option, index) => {
            const position = order.indexOf(index);
            return (
              <button
                key={index}
                type="button"
                disabled={disabled}
                onClick={() =>
                  onChange({
                    order: position >= 0 ? order.filter((item) => item !== index) : [...order, index],
                  })
                }
                className={cx(
                  "rounded-lg border px-2.5 py-1.5 text-[11px] transition",
                  position >= 0
                    ? "border-accent/40 bg-accent/15 text-white"
                    : "border-white/10 bg-white/[0.03] text-slate-400 hover:text-white",
                )}
              >
                {position >= 0 ? `${position + 1}. ` : ""}{option}
              </button>
            );
          })}
        </div>
        <button
          type="button"
          onClick={() => onChange({ order: [] })}
          className="mt-2 text-[10px] text-slate-500 hover:text-white"
        >
          Reset order
        </button>
      </div>
    );
  }

  return (
    <div>
      <textarea
        value={value?.text ?? ""}
        onChange={(event) => onChange({ text: event.target.value })}
        disabled={disabled}
        rows={question.kind === "code" ? 7 : 3}
        placeholder={question.kind === "code" ? "Write your Python code…" : "Answer in your own words…"}
        className={cx(
          "input resize-y text-[12.5px] leading-6",
          question.kind === "code" && "font-mono text-[12px]",
        )}
      />
      <p className="mt-1.5 text-[9.5px] text-slate-500">
        {question.kind === "code"
          ? "The grader checks required patterns, not execution. Test the code in the lab too."
          : "Explain the reasoning — a keyword answer without reasoning is not the goal."}
      </p>
    </div>
  );
}

export function LessonQuestionCard({
  question,
  day,
  index,
  activity,
  onAnswered,
}: {
  question: Question;
  day: number;
  index: number;
  activity?: { answered: boolean; correct: boolean; attempts: number };
  onAnswered?: (result: any) => void;
}) {
  const [value, setValue] = useState<AnswerValue>({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(activity?.answered ? { preexisting: true, correct: activity.correct } : null);
  const [expanded, setExpanded] = useState(!activity?.answered || false);
  const toast = useToast();
  const { openTutor } = useTutor();

  const submit = async () => {
    if (!isAnswered(question, value) || submitting) return;
    setSubmitting(true);
    try {
      const response = await api.post<any>(`/lessons/${day}/answers`, {
        question_id: question.id,
        answer: value,
        context: "lesson",
      });
      setResult(response);
      setExpanded(true);
      onAnswered?.(response);
      if (response.correct) toast.xp("Correct check", response.xp_awarded ? `+${response.xp_awarded} XP` : "Understanding recorded.");
      else toast.info("Not yet", "Read the explanation, then try the next check.");
    } catch (err) {
      toast.error("Could not record the answer", errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const revealed = result && !result.preexisting;
  const correct = Boolean(result?.correct);

  return (
    <Card className={cx("overflow-hidden", result && !result.preexisting && (correct ? "border-emerald-400/20" : "border-rose-400/15"))}>
      <div className="flex items-center justify-between gap-3 border-b border-white/[0.06] px-4 py-2.5">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-lg border border-accent/25 bg-accent/10 text-[10px] font-bold text-[#c7bfff]">
            {index + 1}
          </span>
          <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-slate-400">Understanding check</span>
          <Badge tone="neutral" className="hidden sm:inline-flex">{question.concept}</Badge>
        </div>
        <span className={cx("rounded-full border px-2 py-0.5 text-[9px] font-medium capitalize", difficultyTone(question.difficulty))}>
          {question.difficulty}
        </span>
      </div>

      <div className="p-4">
        <div className="whitespace-pre-wrap text-[13px] leading-6 text-slate-200">{question.prompt}</div>

        {result?.preexisting && !expanded ? (
          <div className="mt-3 flex items-center justify-between gap-3 rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2.5">
            <span className={cx("flex items-center gap-1.5 text-[11px]", correct ? "text-emerald-300" : "text-amber-200")}>
              {correct ? <CheckCircle2 className="h-3.5 w-3.5" /> : <HelpCircle className="h-3.5 w-3.5" />}
              {correct ? "Answered correctly earlier" : "Attempted earlier — not yet correct"}
            </span>
            <button onClick={() => setExpanded(true)} className="text-[10px] font-semibold text-[#c7bfff] hover:text-white">
              Answer again
            </button>
          </div>
        ) : (
          <>
            <div className="mt-3.5">
              <QuestionInput
                question={question}
                value={value}
                onChange={setValue}
                disabled={submitting || Boolean(revealed)}
                revealIndex={revealed ? result.correct_index ?? null : null}
              />
            </div>

            <div className="mt-3 flex flex-wrap items-center gap-2">
              {!revealed ? (
                <Button size="sm" variant="primary" onClick={submit} loading={submitting} disabled={!isAnswered(question, value)}>
                  Check answer
                </Button>
              ) : (
                <Button
                  size="sm"
                  variant="secondary"
                  icon={<RotateCcw className="h-3 w-3" />}
                  onClick={() => {
                    setResult(null);
                    setValue({});
                  }}
                >
                  Try again
                </Button>
              )}
              <Button
                size="sm"
                variant="ghost"
                icon={<Lightbulb className="h-3 w-3" />}
                onClick={() =>
                  openTutor({
                    lessonDay: day,
                    questionId: question.id,
                    prompt: `I am working on this check: "${question.prompt}". Give me a hint about ${question.concept} without telling me the answer.`,
                    contextLabel: question.concept,
                  })
                }
              >
                Ask Maya for a hint
              </Button>
            </div>

            <AnimatePresence>
              {revealed ? (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  className="overflow-hidden"
                >
                  <div
                    className={cx(
                      "mt-3 rounded-xl border px-3.5 py-3",
                      correct ? "border-emerald-400/20 bg-emerald-400/[0.06]" : "border-rose-400/20 bg-rose-400/[0.06]",
                    )}
                  >
                    <p className={cx("flex items-center gap-1.5 text-[11px] font-semibold", correct ? "text-emerald-300" : "text-rose-200")}>
                      {correct ? <CheckCircle2 className="h-3.5 w-3.5" /> : <X className="h-3.5 w-3.5" />}
                      {correct ? "Correct" : "Not yet"}
                      {result.xp_awarded ? <span className="ml-1 text-[10px] font-normal text-slate-400">+{result.xp_awarded} XP</span> : null}
                    </p>
                    <p className="mt-1.5 text-[11.5px] leading-6 text-slate-300">{result.feedback}</p>
                    {!correct && result.misconception ? (
                      <p className="mt-1.5 text-[10.5px] leading-5 text-amber-200/80">Watch out: {result.misconception}</p>
                    ) : null}
                  </div>
                </motion.div>
              ) : null}
            </AnimatePresence>

            {result?.preexisting && expanded ? (
              <div className="mt-2 flex items-center justify-between">
                <span className={cx("text-[10.5px]", correct ? "text-emerald-300" : "text-amber-200")}>
                  Previous result: {correct ? "correct" : "incorrect"} · {activity?.attempts ?? 1} attempt{activity?.attempts === 1 ? "" : "s"}
                </span>
                <button onClick={() => setExpanded(false)} className="text-[10px] text-slate-500 hover:text-white">Collapse</button>
              </div>
            ) : null}
          </>
        )}
      </div>
    </Card>
  );
}

export function AssessmentQuestionCard({
  question,
  index,
  value,
  onChange,
  result,
}: {
  question: Question;
  index: number;
  value?: AnswerValue;
  onChange: (value: AnswerValue) => void;
  result?: any;
}) {
  return (
    <div className={cx("rounded-2xl border p-4", result ? (result.correct ? "border-emerald-400/20 bg-emerald-400/[0.03]" : "border-rose-400/15 bg-rose-400/[0.02]") : "border-white/[0.07] bg-white/[0.02]")}>
      <div className="mb-2 flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-lg border border-white/10 bg-white/[0.05] text-[10px] font-bold text-slate-300">
            {index + 1}
          </span>
          <span className="text-[9.5px] uppercase tracking-[0.14em] text-slate-500">{question.concept}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className={cx("rounded-full border px-2 py-0.5 text-[9px] capitalize", difficultyTone(question.difficulty))}>{question.difficulty}</span>
          <span className="text-[9px] text-slate-600">{question.points} pt</span>
        </div>
      </div>
      <div className="whitespace-pre-wrap text-[13px] leading-6 text-slate-200">{question.prompt}</div>
      <div className="mt-3">
        <QuestionInput
          question={question}
          value={value}
          onChange={onChange}
          disabled={Boolean(result)}
          revealIndex={result ? result.correct_index ?? null : null}
        />
      </div>
      {result ? (
        <div className="mt-3 rounded-xl border border-white/[0.07] bg-black/20 p-3">
          <p className={cx("flex items-center gap-1.5 text-[11px] font-semibold", result.correct ? "text-emerald-300" : "text-rose-200")}>
            {result.correct ? <CheckCircle2 className="h-3.5 w-3.5" /> : <X className="h-3.5 w-3.5" />}
            {result.answered === false ? "Not answered" : result.correct ? `Correct · +${result.points ?? 1} point` : "Incorrect"}
          </p>
          <p className="mt-1.5 text-[11.5px] leading-5 text-slate-300">{result.explanation}</p>
          {result.accepted_answer ? (
            <p className="mt-1.5 text-[10.5px] leading-5 text-mint">Accepted answer: {Array.isArray(result.accepted_answer) ? result.accepted_answer.join(" / ") : result.accepted_answer}</p>
          ) : null}
          {!result.correct && result.correct_index != null && question.options[result.correct_index] ? (
            <p className="mt-1 text-[10.5px] text-emerald-300/80">Correct option: {question.options[result.correct_index]}</p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
