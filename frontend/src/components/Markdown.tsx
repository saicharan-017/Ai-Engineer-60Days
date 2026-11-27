import { Fragment, type ReactNode } from "react";
import { Check, Copy, Play } from "lucide-react";
import { useState } from "react";
import { cx } from "../lib/format";

function Inline({ text }: { text: string }) {
  const pattern = /(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))/g;
  const parts: ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let key = 0;
  while ((match = pattern.exec(text)) !== null) {
    if (match.index > lastIndex) parts.push(text.slice(lastIndex, match.index));
    const token = match[0];
    if (token.startsWith("**")) {
      parts.push(<strong key={key++}>{token.slice(2, -2)}</strong>);
    } else if (token.startsWith("`")) {
      parts.push(<code key={key++}>{token.slice(1, -1)}</code>);
    } else {
      const label = token.slice(1, token.indexOf("]"));
      const href = token.slice(token.indexOf("(") + 1, -1);
      parts.push(
        <a
          key={key++}
          href={href}
          target={href.startsWith("http") ? "_blank" : undefined}
          rel="noreferrer"
          className="text-mint underline decoration-mint/30 underline-offset-2 hover:decoration-mint"
        >
          {label}
        </a>,
      );
    }
    lastIndex = match.index + token.length;
  }
  if (lastIndex < text.length) parts.push(text.slice(lastIndex));
  return <>{parts.map((part, index) => <Fragment key={index}>{part}</Fragment>)}</>;
}

export function CodeBlock({
  code,
  language = "python",
  output,
  onRun,
  compact = false,
  title,
}: {
  code: string;
  language?: string;
  output?: string | null;
  onRun?: (code: string) => void;
  compact?: boolean;
  title?: string;
}) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1600);
    } catch {
      /* clipboard may be unavailable */
    }
  };

  return (
    <div className="overflow-hidden rounded-2xl border border-white/[0.09] bg-[#080b14]">
      <div className="flex items-center justify-between gap-2 border-b border-white/[0.07] bg-white/[0.025] px-3 py-2">
        <div className="flex min-w-0 items-center gap-2">
          <span className="flex gap-1.5">
            <span className="h-2 w-2 rounded-full bg-rose-400/60" />
            <span className="h-2 w-2 rounded-full bg-amber-300/60" />
            <span className="h-2 w-2 rounded-full bg-emerald-400/60" />
          </span>
          <span className="truncate font-mono text-[10px] uppercase tracking-[0.14em] text-slate-500">
            {title || language}
          </span>
        </div>
        <div className="flex items-center gap-1">
          {onRun ? (
            <button
              onClick={() => onRun(code)}
              className="flex items-center gap-1 rounded-lg px-2 py-1 text-[10px] font-semibold text-mint transition hover:bg-mint/10"
            >
              <Play className="h-3 w-3" /> Run
            </button>
          ) : null}
          <button
            onClick={copy}
            className="flex items-center gap-1 rounded-lg px-2 py-1 text-[10px] font-medium text-slate-400 transition hover:bg-white/[0.06] hover:text-white"
          >
            {copied ? <Check className="h-3 w-3 text-emerald-400" /> : <Copy className="h-3 w-3" />}
            {copied ? "Copied" : "Copy"}
          </button>
        </div>
      </div>
      <pre className={cx("code-scroll overflow-x-auto p-3.5 font-mono text-[12px] leading-6 text-[#d8def2]", compact && "max-h-52")}>
        <code>{code}</code>
      </pre>
      {output ? (
        <div className="border-t border-white/[0.07] bg-black/25 px-3.5 py-2.5">
          <p className="mb-1 font-mono text-[9px] uppercase tracking-[0.16em] text-slate-600">Output</p>
          <pre className="code-scroll overflow-x-auto whitespace-pre-wrap font-mono text-[11.5px] leading-5 text-slate-400">
            {output}
          </pre>
        </div>
      ) : null}
    </div>
  );
}

function renderTextBlock(block: string, key: number): ReactNode {
  const lines = block.split("\n");

  if (lines.every((line) => line.trim().startsWith("- ") || line.trim().startsWith("* ") || !line.trim())) {
    const items = lines.filter((line) => line.trim());
    return (
      <ul key={key}>
        {items.map((line, index) => (
          <li key={index}>
            <Inline text={line.replace(/^\s*[-*]\s+/, "")} />
          </li>
        ))}
      </ul>
    );
  }

  if (lines.every((line) => /^\s*\d+\.\s+/.test(line) || !line.trim())) {
    return (
      <ol key={key} className="my-3 space-y-2 pl-1">
        {lines
          .filter((line) => line.trim())
          .map((line, index) => (
            <li key={index} className="flex gap-3">
              <span className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md border border-white/10 bg-white/[0.05] font-mono text-[10px] text-accent">
                {index + 1}
              </span>
              <span>
                <Inline text={line.replace(/^\s*\d+\.\s+/, "")} />
              </span>
            </li>
          ))}
      </ol>
    );
  }

  return (
    <p key={key}>
      {lines.map((line, index) => (
        <Fragment key={index}>
          <Inline text={line} />
          {index < lines.length - 1 ? <br /> : null}
        </Fragment>
      ))}
    </p>
  );
}

export function Markdown({
  content,
  onRunCode,
  className,
}: {
  content: string;
  onRunCode?: (code: string) => void;
  className?: string;
}) {
  if (!content) return null;
  const pattern = /```([a-zA-Z0-9]*)\n([\s\S]*?)```/g;
  const blocks: ReactNode[] = [];
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let key = 0;

  while ((match = pattern.exec(content)) !== null) {
    const before = content.slice(lastIndex, match.index);
    if (before.trim()) {
      const sections = before.split(/\n{2,}/).filter((section) => section.trim());
      for (const section of sections) {
        const trimmed = section.trim();
        if (trimmed.startsWith("### ")) {
          blocks.push(
            <h3 key={key++} className="mb-1 mt-4 text-sm font-semibold text-white">
              <Inline text={trimmed.slice(4)} />
            </h3>,
          );
        } else if (trimmed.startsWith("## ")) {
          blocks.push(
            <h3 key={key++} className="mb-1 mt-4 text-base font-semibold text-white">
              <Inline text={trimmed.slice(3)} />
            </h3>,
          );
        } else if (trimmed.startsWith("# ")) {
          blocks.push(
            <h3 key={key++} className="mb-1 mt-4 text-lg font-semibold text-white">
              <Inline text={trimmed.slice(2)} />
            </h3>,
          );
        } else if (trimmed.startsWith("> ")) {
          blocks.push(
            <blockquote key={key++} className="my-3 rounded-r-xl border-l-2 border-accent/50 bg-white/[0.03] py-2 pl-4 pr-3 text-slate-300">
              <Inline text={trimmed.replace(/^>\s?/gm, "")} />
            </blockquote>,
          );
        } else {
          blocks.push(renderTextBlock(trimmed, key++));
        }
      }
    }
    blocks.push(
      <div key={key++} className="my-4">
        <CodeBlock code={match[2].replace(/\n$/, "")} language={match[1] || "python"} onRun={onRunCode} />
      </div>,
    );
    lastIndex = pattern.lastIndex;
  }

  const tail = content.slice(lastIndex);
  if (tail.trim()) {
    const sections = tail.split(/\n{2,}/).filter((section) => section.trim());
    for (const section of sections) {
      const trimmed = section.trim();
      if (trimmed.startsWith("### ")) {
        blocks.push(
          <h3 key={key++} className="mb-1 mt-4 text-sm font-semibold text-white">
            <Inline text={trimmed.slice(4)} />
          </h3>,
        );
      } else if (trimmed.startsWith("## ")) {
        blocks.push(
          <h3 key={key++} className="mb-1 mt-4 text-base font-semibold text-white">
            <Inline text={trimmed.slice(3)} />
          </h3>,
        );
      } else if (trimmed.startsWith("# ")) {
        blocks.push(
          <h3 key={key++} className="mb-1 mt-4 text-lg font-semibold text-white">
            <Inline text={trimmed.slice(2)} />
          </h3>,
        );
      } else if (trimmed.startsWith("> ")) {
        blocks.push(
          <blockquote key={key++} className="my-3 rounded-r-xl border-l-2 border-accent/50 bg-white/[0.03] py-2 pl-4 pr-3 text-slate-300">
            <Inline text={trimmed.replace(/^>\s?/gm, "")} />
          </blockquote>,
        );
      } else {
        blocks.push(renderTextBlock(trimmed, key++));
      }
    }
  }

  return <div className={cx("prose-ae", className)}>{blocks}</div>;
}
