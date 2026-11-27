import { useEffect, useMemo, useState } from "react";
import Editor, { type OnMount } from "@monaco-editor/react";
import {
  AlertTriangle,
  Check,
  ChevronDown,
  CircleSlash,
  Clock3,
  Copy,
  Loader2,
  MemoryStick,
  Terminal,
  X,
} from "lucide-react";
import { cx } from "../lib/format";
import type { RunResult, Submission } from "../types";
import { Badge, Button } from "./ui";

/* --------------------------------------------------------------- Monaco view */

export function CodeEditor({
  value,
  onChange,
  height = "420px",
  readOnly = false,
  language = "python",
  className,
}: {
  value: string;
  onChange?: (value: string) => void;
  height?: string;
  readOnly?: boolean;
  language?: string;
  className?: string;
}) {
  const onMount: OnMount = (editor, monaco) => {
    monaco.editor.defineTheme("ae60", {
      base: "vs-dark",
      inherit: true,
      rules: [
        { token: "comment", foreground: "5b6480", fontStyle: "italic" },
        { token: "keyword", foreground: "9C8FFF" },
        { token: "string", foreground: "7FE0CF" },
        { token: "number", foreground: "FFCB70" },
        { token: "type", foreground: "8FB8FF" },
        { token: "function", foreground: "A7B6FF" },
        { token: "variable", foreground: "D8DEF2" },
      ],
      colors: {
        "editor.background": "#080B14",
        "editor.lineHighlightBackground": "#0E1320",
        "editorLineNumber.foreground": "#363D52",
        "editorLineNumber.activeForeground": "#8B7CFF",
        "editorCursor.foreground": "#8B7CFF",
        "editor.selectionBackground": "#8B7CFF33",
        "editor.inactiveSelectionBackground": "#8B7CFF1A",
        "editorIndentGuide.background1": "#FFFFFF10",
        "editorIndentGuide.activeBackground1": "#FFFFFF22",
        "editorWidget.background": "#0D1220",
        "editorWidget.border": "#FFFFFF1A",
        "editorSuggestWidget.background": "#0D1220",
        "editorSuggestWidget.selectedBackground": "#8B7CFF26",
        "editorHoverWidget.background": "#0D1220",
        "editorGutter.background": "#080B14",
        "scrollbarSlider.background": "#8B7CFF26",
        "scrollbarSlider.hoverBackground": "#8B7CFF40",
      },
    });
    monaco.editor.setTheme("ae60");
    editor.layout();
  };

  return (
    <div className={cx("overflow-hidden rounded-2xl border border-white/[0.09] bg-[#080B14]", className)}>
      <Editor
        height={height}
        language={language}
        value={value}
        onChange={(next) => onChange?.(next ?? "")}
        onMount={onMount}
        loading={
          <div className="flex h-full items-center justify-center gap-2 bg-[#080B14] text-xs text-slate-500">
            <Loader2 className="h-4 w-4 animate-spin text-accent" /> Loading editor…
          </div>
        }
        options={{
          readOnly,
          minimap: { enabled: false },
          fontSize: 13,
          lineHeight: 22,
          fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, monospace",
          fontLigatures: true,
          padding: { top: 14, bottom: 14 },
          scrollBeyondLastLine: false,
          automaticLayout: true,
          smoothScrolling: true,
          cursorBlinking: "smooth",
          cursorSmoothCaretAnimation: "on",
          renderLineHighlight: "all",
          roundedSelection: true,
          tabSize: 4,
          insertSpaces: true,
          wordWrap: "on",
          contextmenu: true,
          overviewRulerBorder: false,
          hideCursorInOverviewRuler: true,
          scrollbar: { verticalScrollbarSize: 8, horizontalScrollbarSize: 8 },
        }}
      />
    </div>
  );
}

/* -------------------------------------------------------------- Output panel */

export function OutputConsole({
  result,
  running,
  error,
  emptyHint = "Run the code to see stdout, stderr and execution timing here.",
  onClear,
}: {
  result: RunResult | null;
  running?: boolean;
  error?: string | null;
  emptyHint?: string;
  onClear?: () => void;
}) {
  const [copied, setCopied] = useState(false);
  const status = result?.status ?? "";
  const failed = Boolean(result && !result.succeeded);

  const copy = async () => {
    if (!result) return;
    const text = [result.stdout, result.stderr, result.compile_output].filter(Boolean).join("\n");
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1500);
    } catch {
      /* clipboard may be unavailable */
    }
  };

  return (
    <div className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#060810]">
      <div className="flex items-center justify-between gap-2 border-b border-white/[0.07] bg-white/[0.025] px-3.5 py-2">
        <div className="flex items-center gap-2">
          <Terminal className="h-3.5 w-3.5 text-slate-500" />
          <span className="text-[10px] font-semibold uppercase tracking-[0.16em] text-slate-500">Console</span>
          {result ? <StatusPill result={result} /> : null}
        </div>
        <div className="flex items-center gap-2">
          {result?.time_seconds !== undefined ? (
            <span className="flex items-center gap-1 text-[10px] text-slate-500">
              <Clock3 className="h-3 w-3" /> {result.time_seconds.toFixed(3)}s
            </span>
          ) : null}
          {result?.memory_kb ? (
            <span className="flex items-center gap-1 text-[10px] text-slate-500">
              <MemoryStick className="h-3 w-3" /> {(result.memory_kb / 1024).toFixed(1)} MB
            </span>
          ) : null}
          {result ? (
            <button onClick={copy} className="rounded-lg p-1 text-slate-500 transition hover:bg-white/[0.06] hover:text-white" title="Copy output">
              {copied ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
            </button>
          ) : null}
          {onClear && (result || error) ? (
            <button onClick={onClear} className="rounded-lg p-1 text-slate-500 transition hover:bg-white/[0.06] hover:text-white" title="Clear output">
              <X className="h-3 w-3" />
            </button>
          ) : null}
        </div>
      </div>

      <div className="scrollbar-thin max-h-[280px] min-h-[104px] overflow-y-auto px-3.5 py-3 font-mono text-[11.5px] leading-5">
        {running ? (
          <div className="flex items-center gap-2 text-slate-500">
            <Loader2 className="h-3.5 w-3.5 animate-spin text-accent" /> Executing in the sandbox…
          </div>
        ) : error ? (
          <div className="flex items-start gap-2 text-rose-300">
            <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
            <span className="whitespace-pre-wrap">{error}</span>
          </div>
        ) : !result ? (
          <p className="text-slate-600">{emptyHint}</p>
        ) : (
          <div className="space-y-2">
            {result.compile_output ? (
              <div>
                <p className="mb-0.5 text-[9px] uppercase tracking-[0.14em] text-amber-400/70">Compilation</p>
                <pre className="whitespace-pre-wrap text-amber-200/90">{result.compile_output}</pre>
              </div>
            ) : null}
            {result.stdout ? (
              <div>
                <p className="mb-0.5 text-[9px] uppercase tracking-[0.14em] text-slate-600">stdout</p>
                <pre className="whitespace-pre-wrap text-slate-200">{result.stdout}</pre>
              </div>
            ) : null}
            {result.stderr ? (
              <div>
                <p className="mb-0.5 text-[9px] uppercase tracking-[0.14em] text-rose-400/70">stderr</p>
                <pre className="whitespace-pre-wrap text-rose-200/90">{result.stderr}</pre>
              </div>
            ) : null}
            {!result.stdout && !result.stderr && !result.compile_output ? (
              <p className={cx("whitespace-pre-wrap", failed ? "text-rose-300" : "text-slate-500")}>
                {failed ? result.description : "(no output)"}
              </p>
            ) : null}
            {result.note ? <p className="text-[10px] text-slate-600">{result.note}</p> : null}
            <p className="text-[9px] text-slate-700">via {result.provider} · exit {result.exit_code ?? 0}</p>
          </div>
        )}
      </div>
    </div>
  );
}

function StatusPill({ result }: { result: RunResult }) {
  const ok = result.succeeded;
  return (
    <span
      className={cx(
        "inline-flex items-center gap-1 rounded-full border px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-[0.1em]",
        ok ? "border-emerald-400/25 bg-emerald-400/10 text-emerald-300" : "border-rose-400/25 bg-rose-400/10 text-rose-200",
      )}
    >
      {ok ? <Check className="h-2.5 w-2.5" /> : <CircleSlash className="h-2.5 w-2.5" />}
      {result.status || (ok ? "ok" : "error")}
    </span>
  );
}

/* ------------------------------------------------------------- Test results */

export function TestResults({ submission }: { submission: Submission }) {
  const [open, setOpen] = useState<number | null>(
    submission.test_results?.findIndex((row) => !row.passed) ?? null,
  );
  const total = submission.total || submission.test_results?.length || 0;
  const passed = submission.passed || 0;

  return (
    <div className="overflow-hidden rounded-2xl border border-white/[0.08] bg-[#060810]">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/[0.07] bg-white/[0.025] px-3.5 py-2.5">
        <div className="flex items-center gap-2">
          <Badge tone={submission.status === "accepted" ? "success" : "danger"} dot>
            {submission.status.replace(/_/g, " ")}
          </Badge>
          <span className="text-[11px] text-slate-400">
            {passed}/{total} tests
          </span>
        </div>
        <div className="flex items-center gap-3 text-[10px] text-slate-500">
          {submission.runtime_ms ? (
            <span className="flex items-center gap-1"><Clock3 className="h-3 w-3" /> {submission.runtime_ms} ms</span>
          ) : null}
          {submission.memory_kb ? (
            <span className="flex items-center gap-1"><MemoryStick className="h-3 w-3" /> {(submission.memory_kb / 1024).toFixed(1)} MB</span>
          ) : null}
        </div>
      </div>

      <div className="divide-y divide-white/[0.05]">
        {(submission.test_results ?? []).map((row, index) => {
          const expanded = open === index;
          return (
            <div key={`${row.index}-${index}`}>
              <button
                onClick={() => setOpen(expanded ? null : index)}
                className="flex w-full items-center gap-2.5 px-3.5 py-2.5 text-left transition hover:bg-white/[0.025]"
              >
                <span
                  className={cx(
                    "flex h-5 w-5 shrink-0 items-center justify-center rounded-full border",
                    row.passed
                      ? "border-emerald-400/30 bg-emerald-400/15 text-emerald-300"
                      : "border-rose-400/30 bg-rose-400/15 text-rose-300",
                  )}
                >
                  {row.passed ? <Check className="h-3 w-3" /> : <X className="h-3 w-3" />}
                </span>
                <span className="flex-1 text-[11.5px] text-slate-300">
                  Test {row.index + 1}
                  {row.hidden ? <span className="ml-2 text-[9px] uppercase tracking-[0.12em] text-slate-600">hidden</span> : null}
                </span>
                <span className="text-[10px] text-slate-500">
                  {row.passed ? "passed" : "failed"}
                  {row.runtime_ms ? ` · ${row.runtime_ms} ms` : ""}
                </span>
                <ChevronDown className={cx("h-3 w-3 text-slate-600 transition", expanded && "rotate-180")} />
              </button>
              {expanded ? (
                <div className="space-y-2 bg-black/25 px-3.5 py-3 font-mono text-[10.5px] leading-5">
                  {row.input != null ? (
                    <div>
                      <p className="text-[9px] uppercase tracking-[0.14em] text-slate-600">input</p>
                      <pre className="whitespace-pre-wrap text-slate-300">{String(row.input)}</pre>
                    </div>
                  ) : null}
                  {row.expected != null ? (
                    <div>
                      <p className="text-[9px] uppercase tracking-[0.14em] text-slate-600">expected</p>
                      <pre className="whitespace-pre-wrap text-emerald-300/80">{String(row.expected)}</pre>
                    </div>
                  ) : null}
                  {row.actual != null ? (
                    <div>
                      <p className="text-[9px] uppercase tracking-[0.14em] text-slate-600">your output</p>
                      <pre className="whitespace-pre-wrap text-slate-300">{String(row.actual)}</pre>
                    </div>
                  ) : null}
                  {row.error ? (
                    <div>
                      <p className="text-[9px] uppercase tracking-[0.14em] text-rose-400/70">error</p>
                      <pre className="whitespace-pre-wrap text-rose-200/90">{row.error}</pre>
                    </div>
                  ) : null}
                </div>
              ) : null}
            </div>
          );
        })}
      </div>

      {submission.feedback ? (
        <p className={cx("border-t border-white/[0.06] px-3.5 py-2.5 text-[11px] leading-5", submission.status === "accepted" ? "text-emerald-200/90" : "text-slate-400")}>
          {submission.feedback}
        </p>
      ) : null}
    </div>
  );
}

/* --------------------------------------------------------------- Small bits */

export function CodeToolbar({
  onRun,
  onDebug,
  onSave,
  onReset,
  running,
  saving,
  extra,
  runLabel = "Run code",
  disabled,
}: {
  onRun: () => void;
  onDebug?: () => void;
  onSave?: () => void;
  onReset?: () => void;
  running?: boolean;
  saving?: boolean;
  extra?: React.ReactNode;
  runLabel?: string;
  disabled?: boolean;
}) {
  return (
    <div className="flex flex-wrap items-center gap-2">
      <Button variant="primary" size="sm" onClick={onRun} loading={running} disabled={disabled} icon={!running ? <Terminal className="h-3.5 w-3.5" /> : undefined}>
        {runLabel}
      </Button>
      {onDebug ? (
        <Button variant="secondary" size="sm" onClick={onDebug} disabled={disabled || running}>
          Debug
        </Button>
      ) : null}
      {onSave ? (
        <Button variant="ghost" size="sm" onClick={onSave} loading={saving} disabled={disabled}>
          Save snippet
        </Button>
      ) : null}
      {onReset ? (
        <Button variant="ghost" size="sm" onClick={onReset} disabled={disabled || running}>
          Reset
        </Button>
      ) : null}
      <div className="ml-auto flex items-center gap-2">{extra}</div>
    </div>
  );
}

/* --------------------------------------------------------- Stdin textarea */

export function StdinBox({ value, onChange }: { value: string; onChange: (value: string) => void }) {
  const [open, setOpen] = useState(false);
  const lines = useMemo(() => value.split("\n").filter(Boolean).length, [value]);
  return (
    <div className="rounded-2xl border border-white/[0.08] bg-white/[0.02]">
      <button onClick={() => setOpen((current) => !current)} className="flex w-full items-center justify-between gap-3 px-3.5 py-2.5 text-left">
        <span className="flex items-center gap-2 text-[11px] font-medium text-slate-300">
          Standard input
          {lines ? <span className="chip px-1.5 py-0 text-[9px]">{lines} line{lines === 1 ? "" : "s"}</span> : null}
        </span>
        <ChevronDown className={cx("h-3.5 w-3.5 text-slate-500 transition", open && "rotate-180")} />
      </button>
      {open ? (
        <div className="border-t border-white/[0.06] p-2.5">
          <textarea
            value={value}
            onChange={(event) => onChange(event.target.value)}
            rows={4}
            placeholder="Values passed to input() — one per line"
            className="input resize-y font-mono text-[12px] leading-6"
          />
        </div>
      ) : null}
    </div>
  );
}
