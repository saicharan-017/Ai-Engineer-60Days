import {
  Award,
  Code2,
  Cpu,
  Flame,
  Layers,
  Rocket,
  Search,
  Swords,
  Target,
  Terminal,
  Trophy,
  type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  rocket: Rocket,
  layers: Layers,
  cpu: Cpu,
  flame: Flame,
  code: Code2,
  swords: Swords,
  target: Target,
  terminal: Terminal,
  search: Search,
  trophy: Trophy,
  award: Award,
};

export function achievementIcon(name: string | null | undefined): LucideIcon {
  return ICONS[(name || "").toLowerCase()] ?? Award;
}

export function tierStyle(tier: string | null | undefined): { label: string; className: string; ring: string } {
  switch ((tier || "").toLowerCase()) {
    case "platinum":
      return { label: "Platinum", className: "text-cyan-200 border-cyan-300/30 bg-cyan-300/10", ring: "from-cyan-300/30" };
    case "gold":
      return { label: "Gold", className: "text-amber-200 border-amber-300/30 bg-amber-300/10", ring: "from-amber-300/30" };
    case "silver":
      return { label: "Silver", className: "text-slate-200 border-slate-300/25 bg-slate-300/10", ring: "from-slate-300/25" };
    default:
      return { label: "Bronze", className: "text-orange-200 border-orange-300/25 bg-orange-300/10", ring: "from-orange-300/25" };
  }
}
