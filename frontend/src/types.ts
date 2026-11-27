export type AnyRecord = Record<string, any>;

export interface LevelInfo {
  level: number;
  level_title: string;
  xp: number;
  xp_into_level: number;
  xp_for_next: number;
  next_level_xp: number;
  progress: number;
}

export interface Preferences {
  theme?: string;
  reminders?: boolean;
  [key: string]: unknown;
}

export interface UserProfile {
  id: number;
  email: string;
  role: "student" | "admin" | string;
  display_name: string;
  target_role: string;
  daily_minutes: number;
  weekly_goal_hours: number;
  timezone: string;
  start_date: string | null;
  onboarding_completed: boolean;
  preferences: Preferences;
  xp: number;
  streak: number;
  longest_streak: number;
  level: LevelInfo;
  created_at: string;
  last_login_at: string | null;
}

export interface AuthSummary {
  lessons_completed: number;
  completion_pct: number;
  questions_answered: number;
  question_accuracy: number;
  assessments_taken: number;
}

export interface AuthPayload {
  user: UserProfile;
  summary: AuthSummary;
}

export interface LessonSummary {
  id: number;
  day: number;
  week: number;
  title: string;
  summary: string;
  goal: string;
  objectives: string[];
  skills: string[];
  estimated_minutes: number;
  study_date: string;
  is_published: boolean;
  status: "completed" | "in_progress" | "available" | "locked";
  progress_pct: number;
  time_spent_seconds: number;
  last_section: string | null;
  completed_at: string | null;
  question_count: number;
  section_count: number;
  is_current?: boolean;
}

export interface LessonSection {
  id: number;
  kind: string;
  title: string;
  body: string;
  code: string | null;
  output: string | null;
  language: string;
  order_index: number;
  est_minutes: number;
}

export interface Question {
  id: number;
  kind: string;
  prompt: string;
  options: string[];
  concept: string;
  skill: string;
  difficulty: string;
  anchor_order: number;
  points: number;
}

export interface LessonDetail extends LessonSummary {
  sections: LessonSection[];
  questions: Question[];
  progress: {
    status: string;
    progress_pct: number;
    time_spent_seconds: number;
    last_section: string | null;
    started_at: string | null;
    completed_at: string | null;
  };
  question_activity: { question_id: number; answered: boolean; correct: boolean; attempts: number }[];
  daily_check: {
    id: number;
    score: number;
    max_score: number;
    accuracy: number;
    passed: boolean;
    completed_at: string;
    feedback: string;
    weak_topics: string[];
  } | null;
  navigation: { previous: number | null; next: number | null; next_unlocked: boolean };
}

export interface Week {
  week: number;
  title: string;
  summary: string;
  objectives: string[];
  lesson_count: number;
  completed_count: number;
  progress_pct: number;
  date_range: { start: string | null; end: string | null };
  assessment: { id: number; slug: string; title: string; duration_minutes: number; question_count: number } | null;
  lessons: LessonSummary[];
}

export interface Curriculum {
  course: {
    id: number;
    slug: string;
    title: string;
    description: string;
    start_date: string;
    end_date: string;
    total_days: number;
    planned_hours: number;
    days_completed: number;
    current_day: number;
  };
  weeks: Week[];
  total_lessons: number;
  total_completed: number;
}

export interface ActivityDay {
  date: string;
  weekday: string;
  minutes: number;
  hours: number;
  xp: number;
  is_rest: boolean;
}

export interface SkillRow {
  skill: string;
  mastery: number;
  attempts: number;
  correct: number;
  status: "strong" | "developing" | "needs_work";
  sample_size: number;
}

export interface DashboardData {
  user: { id: number; email: string; display_name: string; target_role: string; joined_at: string };
  level: LevelInfo;
  course: {
    start_date: string;
    end_date: string;
    total_days: number;
    days_completed: number;
    completion_pct: number;
    current_day: number;
    current_week: number;
    today: string;
    is_rest_day: boolean;
  };
  metrics: {
    completion_pct: number;
    learning_hours: number;
    lessons_completed: number;
    problems_solved: number;
    assessment_average: number;
    streak: number;
    longest_streak: number;
    xp: number;
    weekly_hours: number;
    weekly_goal_hours: number;
    weekly_goal_pct: number;
    coding_solved_today: number;
  };
  continue_learning: LessonSummary | null;
  today_mission: {
    day: number;
    week: number;
    lesson: LessonSummary | null;
    practice_done: boolean;
    daily_check_passed: boolean;
    daily_check_attempted: boolean;
    objectives: string[];
    estimated_minutes: number;
  };
  skills: SkillRow[];
  weak_areas: { concept: string; mistakes: number; day: number | null; lesson_title: string | null; recommendation: string }[];
  recent_activity: {
    id: number;
    kind: string;
    title: string;
    detail: string;
    xp: number;
    minutes: number;
    accuracy: number | null;
    occurred_at: string;
    date: string;
  }[];
  activity: ActivityDay[];
  assessment_history: { id: number; title: string; kind: string; accuracy: number; passed: boolean; date: string | null }[];
  achievements: { slug: string; title: string; icon: string; tier: string; earned_at: string }[];
  streak_calendar: ActivityDay[];
  week_plan?: {
    week: number;
    title: string;
    summary: string;
    objectives: string[];
    lessons: LessonSummary[];
  };
  weekly_assessment?: Assessment | null;
  daily_problem?: Problem | null;
  featured_project?: Project | null;
  latest_result?: { title: string; kind: string; accuracy: number; passed: boolean; feedback: string } | null;
  coach_note?: string;
}

export interface Problem {
  id: number;
  slug: string;
  title: string;
  category: string;
  difficulty: string;
  statement: string;
  input_format: string;
  output_format: string;
  constraints: string;
  examples: { input?: string; output?: string; explanation?: string }[];
  starter_code: string;
  hints: string[];
  mode: string;
  function_name: string;
  time_limit_seconds: number;
  memory_limit_kb: number;
  skill: string;
  week_number: number | null;
  xp_reward: number;
  is_daily: boolean;
  is_practice: boolean;
  is_published: boolean;
  test_count: number;
  order_index: number;
  solved?: boolean;
  attempts?: number;
  accepted_submission_id?: number | null;
  submissions?: Submission[];
  solution_code?: string;
  solution_explanation?: string;
  test_cases?: AnyRecord[];
  sample_test_count?: number;
}

export interface Submission {
  id: number;
  problem_id: number;
  problem_slug: string | null;
  problem_title: string | null;
  status: string;
  passed: number;
  total: number;
  runtime_ms: number | null;
  memory_kb: number | null;
  error: string | null;
  source: string;
  language: string;
  created_at: string;
  test_results: {
    index: number;
    passed: boolean;
    hidden: boolean;
    runtime_ms: number | null;
    memory_kb: number | null;
    error: string | null;
    input: string | null;
    expected: string | null;
    actual: string | null;
  }[];
  code?: string;
  xp_awarded?: number;
  accepted?: boolean;
  feedback?: string;
  debug?: any;
  solution?: { code: string; explanation: string } | null;
}

export interface Assessment {
  id: number;
  slug: string;
  kind: string;
  week_number: number;
  title: string;
  description: string;
  duration_minutes: number;
  pass_threshold: number;
  question_count: number;
  coding_required: boolean;
  coding_points: number;
  attempt_count: number;
  best_accuracy: number;
  passed: boolean;
  last_attempt: string | null;
  coding_problem: Problem | null;
  attempts: { id: number; score: number; max_score: number; accuracy: number; passed: boolean; completed_at: string }[];
  questions?: Question[];
  week_title?: string;
  instructions?: string[];
  started_at?: string;
  deadline?: string;
}

export interface Project {
  id: number;
  slug: string;
  title: string;
  subtitle: string;
  description: string;
  level: string;
  week_number: number;
  skills: string[];
  requirements: string[];
  architecture: string;
  milestones: { title: string; description?: string; [key: string]: any }[];
  resources: { title?: string; url?: string; [key: string]: any }[];
  xp_reward: number;
  is_capstone: boolean;
  progress: {
    status: string;
    completed_milestones: number[];
    milestone_count: number;
    percent: number;
    repo_url: string | null;
    demo_url: string | null;
    notes: string | null;
    score: number | null;
    feedback: string | null;
    completed_at: string | null;
  };
  xp_awarded?: number;
  new_achievements?: { slug: string; title: string; tier: string }[];
  message?: string;
}

export interface Conversation {
  id: number;
  kind: string;
  title: string;
  lesson_id: number | null;
  lesson_day: number | null;
  context: AnyRecord;
  message_count: number;
  created_at: string;
  updated_at: string;
  messages?: Message[];
  lesson?: { day: number; title: string; goal: string; skills: string[] };
}

export interface Message {
  id: number;
  role: "user" | "assistant" | string;
  content: string;
  meta: AnyRecord;
  created_at: string;
}

export interface InterviewTrack {
  id: string;
  title: string;
  skill: string;
  description: string;
  question_count: number;
  difficulties: string[];
}

export interface Achievement {
  id: number;
  slug: string;
  title: string;
  description: string;
  icon: string;
  tier: string;
  xp_reward: number;
  earned: boolean;
  earned_at: string | null;
  progress: number;
  current: number;
  target: number;
}

export interface AnalyticsData {
  overview: {
    completion_pct: number;
    lessons_completed: number;
    total_lessons: number;
    current_day: number;
    learning_hours: number;
    activity_hours: number;
    question_accuracy: number;
    questions_answered: number;
    assessment_average: number;
    assessments_taken: number;
    problems_solved: number;
    submission_attempts: number;
    submission_success_rate: number;
    wrong_attempts: number;
    average_runtime_ms: number;
    projects_completed: number;
    total_projects: number;
    streak: number;
    longest_streak: number;
    weekly_hours: number;
    weekly_goal_hours: number;
    xp: number;
    level: LevelInfo;
  };
  weekly_series: { label: string; start: string; end: string; hours: number; goal: number }[];
  daily_activity: ActivityDay[];
  heatmap: { date: string; weekday: number; minutes: number; level: number; is_rest: boolean }[];
  modules: { week: number; title: string; completed: number; total: number; percent: number; minutes: number }[];
  skills: SkillRow[];
  category_performance: { category: string; attempts: number; solved: number; success_rate: number }[];
  assessment_trend: { title: string; kind: string; accuracy: number; passed: boolean; date: string }[];
  assessment_history: AnyRecord[];
  pace: { day: number; title: string; week: number; completed_at: string; minutes: number }[];
  weak_areas: { concept: string; mistakes: number; day: number | null; lesson_title: string | null; recommendation: string }[];
  recommendations: { kind: string; title: string; detail: string; href: string; priority: string }[];
  insights: { tone: string; text: string }[];
  generated_at: string;
}

export interface RunResult {
  stdout: string;
  stderr: string;
  compile_output: string | null;
  status: string;
  description: string;
  time_seconds: number;
  memory_kb: number | null;
  exit_code?: number | null;
  provider: string;
  error_type?: string | null;
  debug?: AnyRecord | null;
  succeeded: boolean;
  note?: string;
}

export interface Snippet {
  id: number;
  title: string;
  code: string;
  lesson_id: number | null;
  problem_id: number | null;
  created_at: string;
  updated_at: string;
}
