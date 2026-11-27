import {
  Award,
  BarChart3,
  BookOpen,
  Bot,
  ClipboardCheck,
  FolderKanban,
  LayoutDashboard,
  Map,
  Mic,
  ShieldCheck,
  Terminal,
  Trophy,
  UserRound,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

export interface NavItem {
  to: string;
  label: string;
  shortLabel: string;
  icon: LucideIcon;
  group: "Learn" | "Practice" | "Grow" | "Account";
  adminOnly?: boolean;
  description: string;
}

export const NAV_ITEMS: NavItem[] = [
  {
    to: "/dashboard",
    label: "Dashboard",
    shortLabel: "Home",
    icon: LayoutDashboard,
    group: "Learn",
    description: "Your mission, momentum and next best action",
  },
  {
    to: "/roadmap",
    label: "Roadmap",
    shortLabel: "Map",
    icon: Map,
    group: "Learn",
    description: "An animated overview of the 60-day journey",
  },
  {
    to: "/curriculum",
    label: "Curriculum",
    shortLabel: "Path",
    icon: BookOpen,
    group: "Learn",
    description: "All 45 study days across eight weeks",
  },
  {
    to: "/lab",
    label: "Practice Lab",
    shortLabel: "Lab",
    icon: Terminal,
    group: "Practice",
    description: "Write, run and debug Python in the browser",
  },
  {
    to: "/arena",
    label: "Coding Arena",
    shortLabel: "Arena",
    icon: Trophy,
    group: "Practice",
    description: "Graded problems with hidden tests",
  },
  {
    to: "/assessments",
    label: "Assessments",
    shortLabel: "Tests",
    icon: ClipboardCheck,
    group: "Practice",
    description: "Weekly mastery checks and retakes",
  },
  {
    to: "/projects",
    label: "Projects",
    shortLabel: "Build",
    icon: FolderKanban,
    group: "Practice",
    description: "Portfolio builds from mini tools to capstone",
  },
  {
    to: "/mentor",
    label: "AI Mentor",
    shortLabel: "Maya",
    icon: Bot,
    group: "Grow",
    description: "A Socratic tutor that waits, listens and adapts",
  },
  {
    to: "/interview",
    label: "Mock Interview",
    shortLabel: "Interview",
    icon: Mic,
    group: "Grow",
    description: "Practice answers with structured scoring",
  },
  {
    to: "/analytics",
    label: "Analytics",
    shortLabel: "Insights",
    icon: BarChart3,
    group: "Grow",
    description: "Evidence, trends and adaptive remediation",
  },
  {
    to: "/achievements",
    label: "Achievements",
    shortLabel: "Awards",
    icon: Award,
    group: "Grow",
    description: "XP, levels and earned milestones",
  },
  {
    to: "/profile",
    label: "Profile",
    shortLabel: "Profile",
    icon: UserRound,
    group: "Account",
    description: "Goals, preferences, security and session",
  },
  {
    to: "/admin",
    label: "Admin",
    shortLabel: "Admin",
    icon: ShieldCheck,
    group: "Account",
    adminOnly: true,
    description: "Content, users and platform diagnostics",
  },
];

export const GROUPS: NavItem["group"][] = ["Learn", "Practice", "Grow", "Account"];

export function pageMeta(pathname: string): { title: string; section: string } {
  if (pathname.startsWith("/lesson/")) return { title: "Lesson", section: "Curriculum" };
  if (pathname.startsWith("/arena/")) return { title: "Arena problem", section: "Coding Arena" };
  if (pathname.startsWith("/assessments/")) return { title: "Weekly check", section: "Assessments" };
  if (pathname.startsWith("/projects/")) return { title: "Project brief", section: "Projects" };
  if (pathname.startsWith("/interview/")) return { title: "Interview session", section: "Mock Interview" };
  const match = NAV_ITEMS.find((item) => pathname.startsWith(item.to));
  return match ? { title: match.label, section: "AI Engineer 60" } : { title: "AI Engineer 60", section: "" };
}
