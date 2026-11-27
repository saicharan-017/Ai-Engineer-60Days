import { useId } from "react";
import { cx, formatMinutes } from "../lib/format";
import type { ActivityDay, SkillRow } from "../types";

/* --------------------------------------------------------------- Area chart */

export function AreaChart({
  data,
  height = 190,
  valueKey = "minutes",
  label = "minutes",
  className,
}: {
  data: ActivityDay[];
  height?: number;
  valueKey?: "minutes" | "xp";
  label?: string;
  className?: string;
}) {
  const gradientId = useId();
  const width = 720;
  const padding = { top: 16, right: 10, bottom: 26, left: 10 };
  const innerW = width - padding.left - padding.right;
  const innerH = height - padding.top - padding.bottom;
  const values = data.map((day) => Number(day[valueKey] ?? 0));
  const max = Math.max(1, ...values);
  const stepX = data.length > 1 ? innerW / (data.length - 1) : innerW;
  const points = values.map((value, index) => {
    const x = padding.left + index * stepX;
    const y = padding.top + innerH - (value / max) * innerH;
    return [x, y] as const;
  });
  const path = points.map(([x, y], index) => `${index === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const area = `${path} L${(padding.left + innerW).toFixed(1)},${padding.top + innerH} L${padding.left},${padding.top + innerH} Z`;
  const labelEvery = data.length > 18 ? 5 : data.length > 10 ? 3 : 2;

  return (
    <div className={cx("w-full", className)}>
      <svg viewBox={`0 0 ${width} ${height}`} className="w-full" role="img" aria-label={`${label} over time`}>
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#8B7CFF" stopOpacity="0.42" />
            <stop offset="60%" stopColor="#53D6C5" stopOpacity="0.1" />
            <stop offset="100%" stopColor="#53D6C5" stopOpacity="0" />
          </linearGradient>
        </defs>
        {[0.25, 0.5, 0.75, 1].map((fraction) => (
          <line
            key={fraction}
            x1={padding.left}
            x2={padding.left + innerW}
            y1={padding.top + innerH * (1 - fraction)}
            y2={padding.top + innerH * (1 - fraction)}
            stroke="rgba(255,255,255,0.06)"
            strokeDasharray="3 6"
          />
        ))}
        <path d={area} fill={`url(#${gradientId})`} />
        <path d={path} fill="none" stroke="#9C8FFF" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
        {points.map(([x, y], index) =>
          index === points.length - 1 ? (
            <g key={index}>
              <circle cx={x} cy={y} r="7" fill="rgba(139,124,255,0.18)" />
              <circle cx={x} cy={y} r="3.5" fill="#C9C2FF" stroke="#080A10" strokeWidth="1.5" />
            </g>
          ) : null,
        )}
        {data.map((day, index) =>
          index % labelEvery === 0 ? (
            <text
              key={day.date}
              x={padding.left + index * stepX}
              y={height - 7}
              textAnchor={index === 0 ? "start" : index === data.length - 1 ? "end" : "middle"}
              className="fill-slate-500"
              style={{ fontSize: 10 }}
            >
              {day.weekday}
            </text>
          ) : null,
        )}
        <text x={padding.left} y={11} className="fill-slate-500" style={{ fontSize: 10 }}>
          peak {formatMinutes(max)}
        </text>
      </svg>
    </div>
  );
}

/* ---------------------------------------------------------------- Bar chart */

export function BarChart({
  data,
  height = 210,
  showGoal = true,
}: {
  data: { label: string; hours: number; goal?: number }[];
  height?: number;
  showGoal?: boolean;
}) {
  const width = 720;
  const padding = { top: 18, right: 8, bottom: 30, left: 30 };
  const innerW = width - padding.left - padding.right;
  const innerH = height - padding.top - padding.bottom;
  const max = Math.max(1, ...data.map((item) => item.hours), ...data.map((item) => item.goal ?? 0));
  const slot = innerW / Math.max(1, data.length);
  const barWidth = Math.min(34, slot * 0.5);

  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="w-full" role="img" aria-label="Weekly study hours">
      <defs>
        <linearGradient id="bar-fill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#A395FF" />
          <stop offset="100%" stopColor="#53D6C5" stopOpacity="0.55" />
        </linearGradient>
      </defs>
      {[0, 0.25, 0.5, 0.75, 1].map((fraction) => (
        <g key={fraction}>
          <line
            x1={padding.left}
            x2={padding.left + innerW}
            y1={padding.top + innerH * (1 - fraction)}
            y2={padding.top + innerH * (1 - fraction)}
            stroke="rgba(255,255,255,0.06)"
          />
          <text
            x={padding.left - 7}
            y={padding.top + innerH * (1 - fraction) + 3}
            textAnchor="end"
            className="fill-slate-500"
            style={{ fontSize: 9 }}
          >
            {Math.round(max * fraction)}
          </text>
        </g>
      ))}
      {data.map((item, index) => {
        const x = padding.left + slot * index + (slot - barWidth) / 2;
        const barHeight = Math.max(item.hours > 0 ? 3 : 0, (item.hours / max) * innerH);
        const goalY = showGoal && item.goal ? padding.top + innerH - (item.goal / max) * innerH : null;
        return (
          <g key={`${item.label}-${index}`}>
            <rect
              x={x}
              y={padding.top + innerH - barHeight}
              width={barWidth}
              height={barHeight}
              rx="6"
              fill="url(#bar-fill)"
              opacity={item.hours > 0 ? 1 : 0.25}
            />
            {goalY !== null ? (
              <line
                x1={x - 4}
                x2={x + barWidth + 4}
                y1={goalY}
                y2={goalY}
                stroke="#FFCB70"
                strokeOpacity="0.55"
                strokeDasharray="2 3"
              />
            ) : null}
            <text
              x={x + barWidth / 2}
              y={height - 9}
              textAnchor="middle"
              className="fill-slate-500"
              style={{ fontSize: 9 }}
            >
              {item.label}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

/* ------------------------------------------------------------------ Heatmap */

export function Heatmap({ data }: { data: { date: string; weekday: number; minutes: number; level: number; is_rest: boolean }[] }) {
  const levels = [
    "bg-white/[0.045]",
    "bg-accent/20",
    "bg-accent/40",
    "bg-accent/65",
    "bg-mint/80",
  ];
  const weeks: (typeof data)[] = [];
  for (let index = 0; index < data.length; index += 7) {
    weeks.push(data.slice(index, index + 7));
  }
  return (
    <div className="no-scrollbar overflow-x-auto">
      <div className="flex min-w-[520px] gap-1.5">
        <div className="mr-1 flex flex-col justify-between py-0.5 text-[9px] text-slate-600">
          <span>Mon</span>
          <span>Wed</span>
          <span>Fri</span>
          <span>Sun</span>
        </div>
        <div className="flex flex-1 gap-1.5">
          {weeks.map((week, weekIndex) => (
            <div key={weekIndex} className="flex flex-1 flex-col gap-1.5">
              {week.map((day) => (
                <div
                  key={day.date}
                  title={`${day.date}: ${formatMinutes(day.minutes)}${day.is_rest ? " (rest day)" : ""}`}
                  className={cx(
                    "aspect-square w-full rounded-[4px] border transition hover:scale-110",
                    levels[Math.min(4, day.level)],
                    day.is_rest ? "border-dashed border-white/[0.06]" : "border-transparent",
                  )}
                />
              ))}
            </div>
          ))}
        </div>
      </div>
      <div className="mt-3 flex items-center justify-end gap-1.5 text-[10px] text-slate-500">
        <span>Less</span>
        {levels.map((level, index) => (
          <span key={index} className={cx("h-2.5 w-2.5 rounded-[3px]", level)} />
        ))}
        <span>More</span>
      </div>
    </div>
  );
}

/* --------------------------------------------------------------- Radial ring */

export function RadialGauge({
  value,
  size = 132,
  stroke = 9,
  label,
  sublabel,
}: {
  value: number;
  size?: number;
  stroke?: number;
  label?: string;
  sublabel?: string;
}) {
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const dash = (Math.max(0, Math.min(100, value)) / 100) * circumference;
  const gradientId = useId();
  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#8B7CFF" />
            <stop offset="100%" stopColor="#53D6C5" />
          </linearGradient>
        </defs>
        <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={`url(#${gradientId})`}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={`${dash} ${circumference}`}
          className="transition-all duration-1000 ease-out"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="text-xl font-semibold text-white">{label ?? `${Math.round(value)}%`}</span>
        {sublabel ? <span className="mt-0.5 text-[10px] uppercase tracking-[0.14em] text-slate-500">{sublabel}</span> : null}
      </div>
    </div>
  );
}

/* --------------------------------------------------------------- Radar chart */

export function RadarChart({ skills, size = 280 }: { skills: SkillRow[]; size?: number }) {
  const items = skills.slice(0, 9);
  const center = size / 2;
  const radius = size * 0.34;
  const angleStep = (Math.PI * 2) / Math.max(1, items.length);
  const point = (index: number, ratio: number) => {
    const angle = -Math.PI / 2 + index * angleStep;
    return [center + Math.cos(angle) * radius * ratio, center + Math.sin(angle) * radius * ratio] as const;
  };
  const polygon = (ratio: number) =>
    items.map((_, index) => point(index, ratio).join(",")).join(" ");
  const dataPolygon = items
    .map((skill, index) => point(index, Math.max(0.06, Math.min(1, skill.mastery / 100))).join(","))
    .join(" ");

  return (
    <svg viewBox={`0 0 ${size} ${size}`} className="w-full max-w-[320px]" role="img" aria-label="Skill mastery radar">
      <defs>
        <linearGradient id="radar-fill" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#8B7CFF" stopOpacity="0.45" />
          <stop offset="100%" stopColor="#53D6C5" stopOpacity="0.2" />
        </linearGradient>
      </defs>
      {[0.25, 0.5, 0.75, 1].map((ratio) => (
        <polygon key={ratio} points={polygon(ratio)} fill="none" stroke="rgba(255,255,255,0.07)" strokeWidth="1" />
      ))}
      {items.map((_, index) => {
        const [x, y] = point(index, 1);
        return <line key={index} x1={center} y1={center} x2={x} y2={y} stroke="rgba(255,255,255,0.055)" />;
      })}
      <polygon points={dataPolygon} fill="url(#radar-fill)" stroke="#9C8FFF" strokeWidth="2" strokeLinejoin="round" />
      {items.map((skill, index) => {
        const [x, y] = point(index, 1.18);
        return (
          <text
            key={skill.skill}
            x={x}
            y={y}
            textAnchor={x > center + 6 ? "start" : x < center - 6 ? "end" : "middle"}
            dominantBaseline="middle"
            className="fill-slate-500"
            style={{ fontSize: 8.5 }}
          >
            {skill.skill}
          </text>
        );
      })}
    </svg>
  );
}

/* ---------------------------------------------------------------- SkillBar */

export function SkillBar({ skill }: { skill: SkillRow }) {
  const tone = skill.mastery >= 75 ? "bg-emerald-400" : skill.mastery >= 40 ? "bg-amber-400" : "bg-rose-400";
  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between gap-3 text-[12px]">
        <span className="truncate text-slate-300">{skill.skill}</span>
        <span className="font-mono text-[11px] text-slate-500">{skill.mastery}%</span>
      </div>
      <div className="h-1.5 overflow-hidden rounded-full bg-white/[0.07]">
        <div className={cx("h-full rounded-full transition-all duration-700", tone)} style={{ width: `${skill.mastery}%` }} />
      </div>
    </div>
  );
}

/* ----------------------------------------------------------------- Sparkline */

export function Sparkline({ values, className }: { values: number[]; className?: string }) {
  const max = Math.max(1, ...values);
  const width = 120;
  const height = 34;
  const step = values.length > 1 ? width / (values.length - 1) : width;
  const path = values
    .map((value, index) => `${index === 0 ? "M" : "L"}${(index * step).toFixed(1)},${(height - (value / max) * (height - 4) - 2).toFixed(1)}`)
    .join(" ");
  return (
    <svg viewBox={`0 0 ${width} ${height}`} className={cx("h-8 w-24", className)} aria-hidden="true">
      <path d={path} fill="none" stroke="#53D6C5" strokeWidth="2" strokeLinecap="round" />
    </svg>
  );
}
