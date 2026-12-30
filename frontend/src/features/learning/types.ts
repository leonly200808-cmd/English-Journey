export type LearningSkill =
  | "vocabulary"
  | "grammar"
  | "listening"
  | "speaking"
  | "reading"
  | "writing"
  | "pronunciation";

export type LearningPlan = {
  id: number;
  title: string;
  status: "draft" | "active" | "paused" | "completed";
  daily_target_minutes: number;
  start_date: string | null;
};

export type LearningOverview = {
  has_plan: boolean;
  active_plan: LearningPlan | null;
  assessment_status: "not_started" | "draft" | "in_progress" | "completed" | "abandoned";
  evidence_count: number;
  word_review_count: number;
  due_review_count: number;
  daily_target_minutes: number;
};

export type WordReviewItem = {
  id: number;
  word: string;
  phonetic: string | null;
  meaning_zh: string | null;
  latest_context: string | null;
  lookup_count: number;
  status: "new" | "reviewing" | "mastered";
  next_review_at: string | null;
};
