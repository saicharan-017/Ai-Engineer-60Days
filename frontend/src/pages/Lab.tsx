import { useCallback, useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import {
  BookOpen,
  Braces,
  Bug,
  Database,
  FileJson,
  Lightbulb,
  Loader2,
  Plus,
  RotateCcw,
  Save,
  Sparkles,
  Terminal,
  Trash2,
  Zap,
} from "lucide-react";
import { api, errorMessage } from "../lib/api";
import { cx, formatDateTime } from "../lib/format";
import type { RunResult, Snippet } from "../types";
import { Badge, Button, Card, CardHeader, EmptyState, Modal, PageHeader, Progress } from "../components/ui";
import { CodeEditor, CodeToolbar, OutputConsole, StdinBox } from "../components/code";
import { Markdown } from "../components/Markdown";
import { useToast } from "../context/Toast";

interface Preset {
  id: string;
  title: string;
  description: string;
  icon: typeof Terminal;
  code: string;
  stdin?: string;
}

const PRESETS: Preset[] = [
  {
    id: "basics",
    title: "Python warm-up",
    description: "Variables, f-strings, loops and a function",
    icon: Terminal,
    code: `# Day 1 warm-up — run this, then change the values.\nname = "future AI engineer"\nhours = 2\n\nfor day in range(1, 4):\n    print(f"Day {day}: {hours} focused hours building toward becoming an {name}")\n\ndef progress(done: int, total: int) -> float:\n    return round(done / total * 100, 1)\n\nprint(f"Course progress: {progress(3, 45)}%")`,
  },
  {
    id: "collections",
    title: "Collections & comprehensions",
    description: "Lists, dicts, sets and generator patterns",
    icon: Braces,
    code: `scores = {"python": 82, "sql": 74, "rag": 61, "agents": 55}\n\nstrong = {skill: score for skill, score in scores.items() if score >= 75}\nneeds_work = [skill for skill, score in scores.items() if score < 75]\n\nprint("Strong:", strong)\nprint("Repair queue:", needs_work)\nprint("Average:", round(sum(scores.values()) / len(scores), 1))\n\nunique_first_letters = sorted({skill[0] for skill in scores})\nprint("First letters:", unique_first_letters)`,
  },
  {
    id: "oop",
    title: "Classes & dataclasses",
    description: "Model a learner with typed state and methods",
    icon: BookOpen,
    code: `from dataclasses import dataclass, field\n\n@dataclass\nclass Learner:\n    name: str\n    xp: int = 0\n    skills: list[str] = field(default_factory=list)\n\n    def add_xp(self, amount: int) -> None:\n        if amount <= 0:\n            raise ValueError("XP must be positive")\n        self.xp += amount\n\n    @property\n    def level(self) -> int:\n        return 1 + self.xp // 200\n\nlearner = Learner("Ada")\nlearner.add_xp(450)\nlearner.skills.extend(["Python", "SQL"])\nprint(learner)\nprint("Level:", learner.level)`,
  },
  {
    id: "json",
    title: "JSON & error handling",
    description: "Parse untrusted data without crashing",
    icon: FileJson,
    code: `import json\n\nraw = '{"day": 12, "title": "SQL joins", "passed": true, "score": 0.86}'\n\ntry:\n    data = json.loads(raw)\n    if not isinstance(data, dict):\n        raise ValueError("Expected an object")\n    accuracy = float(data.get("score", 0)) * 100\nexcept (json.JSONDecodeError, ValueError, TypeError) as exc:\n    print(f"Invalid payload: {exc}")\nelse:\n    print(f"Day {data['day']}: {data['title']}")\n    print(f"Accuracy: {accuracy:.0f}% — {'mastery' if accuracy >= 75 else 'retake'}")\nfinally:\n    print("Parsing attempt finished")`,
  },
  {
    id: "sql",
    title: "SQLite in Python",
    description: "Create a table, insert rows, query with parameters",
    icon: Database,
    code: `import sqlite3\n\nconnection = sqlite3.connect(":memory:")\nconnection.row_factory = sqlite3.Row\ncursor = connection.cursor()\n\ncursor.execute("""\nCREATE TABLE lessons (\n    day INTEGER PRIMARY KEY,\n    title TEXT NOT NULL,\n    minutes INTEGER NOT NULL\n)\n""")\n\nrows = [(1, "Python basics", 120), (2, "Control flow", 110), (3, "Functions", 130)]\ncursor.executemany("INSERT INTO lessons (day, title, minutes) VALUES (?, ?, ?)", rows)\n\nfor row in cursor.execute("SELECT day, title, minutes FROM lessons ORDER BY minutes DESC"):\n    print(f"Day {row['day']:>2} · {row['title']:<16} · {row['minutes']} min")\n\ntotal = cursor.execute("SELECT SUM(minutes) FROM lessons").fetchone()[0]\nprint("Total minutes:", total)\nconnection.close()`,
  },
  {
    id: "debug",
    title: "Debugging drill",
    description: "A broken function — run it, read the traceback, fix it",
    icon: Bug,
    code: `def average(values):\n    # BUG: this divides by the wrong thing and crashes on empty input\n    total = 0\n    for value in values:\n        total += value\n    return total / len(values)\n\nsamples = [72, 88, 91, 64]\nprint("Average:", average(samples))\nprint("Empty:", average([]))`,
  },
  {
    id: "api",
    title: "API response shaping",
    description: "Transform nested records into a clean payload",
    icon: Zap,
    code: `records = [\n    {"id": 1, "name": "Ada", "score": 0.91, "skills": ["python", "sql"]},\n    {"id": 2, "name": "Linus", "score": 0.62, "skills": ["python"]},\n    {"id": 3, "name": "Grace", "score": 0.78, "skills": ["sql", "rag"]},\n]\n\ndef to_public(record: dict) -> dict:\n    return {\n        "id": record["id"],\n        "display": record["name"].upper(),\n        "mastery": f"{record['score']:.0%}",\n        "passed": record["score"] >= 0.75,\n        "skills": sorted(record["skills"]),\n    }\n\nfor item in map(to_public, records):\n    print(item)\n\npassed = [item for item in records if item["score"] >= 0.75]\nprint(f"{len(passed)}/{len(records)} learners passed")`,
  },
];

export function Lab() {
  const [searchParams, setSearchParams] = useSearchParams();
  const toast = useToast();
  const initial = PRESETS.find((preset) => preset.id === searchParams.get("starter")) ?? PRESETS[0];

  const [preset, setPreset] = useState<Preset>(initial);
  const [code, setCode] = useState(initial.code);
  const [stdin, setStdin] = useState(initial.stdin ?? "");
  const [result, setResult] = useState<RunResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);
  const [debugging, setDebugging] = useState(false);
  const [debugText, setDebugText] = useState<string | null>(null);

  const [snippets, setSnippets] = useState<Snippet[]>([]);
  const [snippetsLoading, setSnippetsLoading] = useState(true);
  const [saveOpen, setSaveOpen] = useState(false);
  const [snippetTitle, setSnippetTitle] = useState("");
  const [saving, setSaving] = useState(false);

  const loadSnippets = useCallback(async () => {
    try {
      const payload = await api.get<{ items: Snippet[] }>("/code/snippets");
      setSnippets(payload.items);
    } catch {
      /* the workspace still works without saved snippets */
    } finally {
      setSnippetsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSnippets();
  }, [loadSnippets]);

  const lineCount = useMemo(() => code.split("\n").length, [code]);

  const choosePreset = (next: Preset) => {
    setPreset(next);
    setCode(next.code);
    setStdin(next.stdin ?? "");
    setResult(null);
    setError(null);
    setDebugText(null);
    setSearchParams(next.id === PRESETS[0].id ? {} : { starter: next.id }, { replace: true });
  };

  const run = async () => {
    if (!code.trim() || running) return;
    setRunning(true);
    setError(null);
    setDebugText(null);
    try {
      const payload = await api.post<RunResult>("/code/run", { code, stdin });
      setResult(payload);
      if (!payload.succeeded) toast.info("Execution finished with errors", "Open the console, then try the debugger.");
    } catch (err) {
      setResult(null);
      setError(errorMessage(err));
    } finally {
      setRunning(false);
    }
  };

  const debug = async () => {
    if (!code.trim() || debugging) return;
    setDebugging(true);
    setDebugText(null);
    try {
      const payload = await api.post<{ explanation: string; analysis: Record<string, any> }>("/code/debug", {
        code,
        error: result?.stderr || result?.compile_output || "",
        stdin,
      });
      setDebugText(payload.explanation);
      if (!result) setResult((current) => current);
    } catch (err) {
      setDebugText(`The debugging clinic could not run: ${errorMessage(err)}`);
    } finally {
      setDebugging(false);
    }
  };

  const save = async () => {
    if (!code.trim()) return;
    setSaving(true);
    try {
      await api.post("/code/snippets", {
        title: snippetTitle.trim() || `${preset.title} snippet`,
        code,
      });
      toast.success("Snippet saved", "It is now available in your workspace list.");
      setSaveOpen(false);
      setSnippetTitle("");
      await loadSnippets();
    } catch (err) {
      toast.error("Could not save the snippet", errorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const removeSnippet = async (snippet: Snippet) => {
    try {
      await api.del(`/code/snippets/${snippet.id}`);
      setSnippets((current) => current.filter((row) => row.id !== snippet.id));
      toast.info("Snippet removed");
    } catch (err) {
      toast.error("Could not remove the snippet", errorMessage(err));
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Practice lab"
        title={<>Write Python, <span className="gradient-text">run it safely</span></>}
        subtitle="Every run executes in an isolated sandbox through the backend — never on this device. Use stdin, inspect tracebacks, and let the debugger turn an error into a next step."
        actions={
          <>
            <Button variant="secondary" size="sm" icon={<Save className="h-3.5 w-3.5" />} onClick={() => setSaveOpen(true)}>
              Save snippet
            </Button>
            <Button
              variant="ghost"
              size="sm"
              icon={<RotateCcw className="h-3.5 w-3.5" />}
              onClick={() => choosePreset(preset)}
            >
              Reset preset
            </Button>
          </>
        }
      />

      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_320px]">
        <div className="space-y-4">
          <Card className="p-4 sm:p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <span className="flex h-9 w-9 items-center justify-center rounded-xl border border-mint/25 bg-mint/10 text-mint">
                  <preset.icon className="h-4 w-4" />
                </span>
                <div>
                  <p className="text-[13px] font-semibold text-white">{preset.title}</p>
                  <p className="text-[10.5px] text-slate-500">{preset.description}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Badge tone="neutral">{lineCount} lines</Badge>
                <Badge tone="accent">Python 3</Badge>
              </div>
            </div>
            <div className="mt-4">
              <CodeToolbar
                onRun={run}
                onDebug={debug}
                onReset={() => {
                  setCode(preset.code);
                  setStdin(preset.stdin ?? "");
                  setResult(null);
                  setError(null);
                  setDebugText(null);
                }}
                running={running}
                extra={
                  <span className="text-[10px] text-slate-600">
                    {debugging ? (
                      <span className="flex items-center gap-1.5"><Loader2 className="h-3 w-3 animate-spin" /> Analysing error…</span>
                    ) : (
                      "Runs are isolated and never judged here"
                    )}
                  </span>
                }
              />
            </div>
            <div className="mt-3">
              <CodeEditor value={code} onChange={setCode} height="440px" />
            </div>
            <div className="mt-3">
              <StdinBox value={stdin} onChange={setStdin} />
            </div>
          </Card>

          <OutputConsole result={result} running={running} error={error} onClear={() => { setResult(null); setError(null); }} />

          {debugText ? (
            <Card className="border-amber-400/20 p-5">
              <CardHeader
                title="Debugging clinic"
                subtitle="A structured reading of the error — not a corrected file."
                icon={<Bug className="h-4 w-4" />}
                action={
                  <Button variant="ghost" size="sm" onClick={() => setDebugText(null)}>
                    Dismiss
                  </Button>
                }
              />
              <div className="mt-4">
                <Markdown content={debugText} />
              </div>
              <p className="mt-3 rounded-xl border border-white/[0.07] bg-white/[0.025] px-3 py-2 text-[10.5px] leading-5 text-slate-500">
                Fix one thing, run again, then compare the new error. If you are still stuck, ask Maya in the tutor dock with the exact traceback.
              </p>
            </Card>
          ) : null}
        </div>

        <div className="space-y-4">
          <Card className="p-4">
            <CardHeader title="Starter drills" subtitle="Pick a pattern, then make it yours." icon={<Sparkles className="h-4 w-4" />} />
            <div className="mt-3 space-y-1.5">
              {PRESETS.map((item) => {
                const Icon = item.icon;
                const active = item.id === preset.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => choosePreset(item)}
                    className={cx(
                      "flex w-full items-start gap-2.5 rounded-xl border px-3 py-2.5 text-left transition",
                      active
                        ? "border-accent/25 bg-accent/[0.08]"
                        : "border-white/[0.055] bg-white/[0.02] hover:border-white/[0.12] hover:bg-white/[0.045]",
                    )}
                  >
                    <Icon className={cx("mt-0.5 h-3.5 w-3.5 shrink-0", active ? "text-accent" : "text-slate-500")} />
                    <span className="min-w-0">
                      <span className={cx("block text-[11.5px] font-medium", active ? "text-white" : "text-slate-300")}>{item.title}</span>
                      <span className="mt-0.5 block text-[9.5px] leading-4 text-slate-500">{item.description}</span>
                    </span>
                  </button>
                );
              })}
            </div>
          </Card>

          <Card className="p-4">
            <CardHeader
              title="Saved snippets"
              subtitle={`${snippets.length} in your workspace`}
              icon={<Save className="h-4 w-4" />}
              action={
                <button
                  onClick={() => setSaveOpen(true)}
                  className="rounded-lg border border-white/10 bg-white/[0.04] p-1.5 text-slate-400 transition hover:text-white"
                  aria-label="Save current snippet"
                >
                  <Plus className="h-3.5 w-3.5" />
                </button>
              }
            />
            <div className="mt-3 space-y-1.5">
              {snippetsLoading ? (
                <div className="flex items-center gap-2 px-1 py-3 text-[11px] text-slate-500">
                  <Loader2 className="h-3.5 w-3.5 animate-spin" /> Loading…
                </div>
              ) : snippets.length ? (
                snippets.map((snippet) => (
                  <div key={snippet.id} className="group rounded-xl border border-white/[0.055] bg-white/[0.02] p-2.5">
                    <div className="flex items-start justify-between gap-2">
                      <button
                        onClick={() => {
                          setCode(snippet.code);
                          setResult(null);
                          setError(null);
                          setDebugText(null);
                          toast.info("Snippet loaded", snippet.title);
                        }}
                        className="min-w-0 flex-1 text-left"
                      >
                        <p className="truncate text-[11.5px] font-medium text-slate-200 group-hover:text-white">{snippet.title}</p>
                        <p className="mt-0.5 text-[9.5px] text-slate-500">
                          {snippet.code.split("\n").length} lines · {formatDateTime(snippet.updated_at)}
                        </p>
                      </button>
                      <button
                        onClick={() => removeSnippet(snippet)}
                        className="rounded-md p-1 text-slate-600 transition hover:bg-rose-500/10 hover:text-rose-300"
                        aria-label={`Delete ${snippet.title}`}
                      >
                        <Trash2 className="h-3 w-3" />
                      </button>
                    </div>
                  </div>
                ))
              ) : (
                <EmptyState
                  icon={<Save className="h-5 w-5" />}
                  title="No saved snippets"
                  description="Save a working pattern to reuse it during practice."
                  className="py-8"
                />
              )}
            </div>
          </Card>

          <Card className="p-4">
            <CardHeader title="Sandbox rules" subtitle="What the runner guarantees." icon={<Lightbulb className="h-4 w-4" />} />
            <ul className="mt-3 space-y-2 text-[10.5px] leading-5 text-slate-400">
              <li className="flex gap-2"><span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-mint" /> Code is executed through the backend only.</li>
              <li className="flex gap-2"><span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-mint" /> Daily run quotas and rate limits apply.</li>
              <li className="flex gap-2"><span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-mint" /> Runs are not graded — use the Arena for hidden tests.</li>
              <li className="flex gap-2"><span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-mint" /> No network access is available inside the sandbox.</li>
            </ul>
            <div className="mt-3 rounded-xl border border-white/[0.06] bg-white/[0.02] px-3 py-2">
              <div className="flex items-center justify-between text-[10px] text-slate-500">
                <span>Today's practice</span>
                <span>{result ? "1 run recorded" : "ready"}</span>
              </div>
              <Progress value={result ? 20 : 0} height="h-1" className="mt-2" />
            </div>
          </Card>
        </div>
      </div>

      <Modal
        open={saveOpen}
        onClose={() => setSaveOpen(false)}
        title="Save snippet"
        description="Stored privately in your workspace. Use it in a later lab session."
        size="sm"
        footer={
          <div className="flex justify-end gap-2">
            <Button variant="ghost" size="sm" onClick={() => setSaveOpen(false)}>
              Cancel
            </Button>
            <Button variant="primary" size="sm" onClick={save} loading={saving} disabled={!code.trim()}>
              Save snippet
            </Button>
          </div>
        }
      >
        <label className="label" htmlFor="snippet-title">Snippet name</label>
        <input
          id="snippet-title"
          value={snippetTitle}
          onChange={(event) => setSnippetTitle(event.target.value)}
          placeholder={`${preset.title} snippet`}
          maxLength={160}
          className="input"
        />
        <p className="mt-2 text-[10.5px] text-slate-500">{code.split("\n").length} lines · {code.length} characters</p>
      </Modal>
    </div>
  );
}
