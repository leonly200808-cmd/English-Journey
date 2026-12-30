import { apiRequest } from "../../services/apiClient";
import type { LearningOverview, WordReviewItem } from "./types";

export function getLearningOverview(): Promise<LearningOverview> {
  return apiRequest<LearningOverview>("/api/learning/overview");
}

export function recordWordLookup(input: {
  word: string;
  phonetic?: string;
  meaning_zh?: string;
  context?: string;
}): Promise<WordReviewItem> {
  return apiRequest<WordReviewItem>("/api/learning/words/lookup", {
    method: "POST",
    body: input,
  });
}

export function getWordReviews(dueOnly = false): Promise<WordReviewItem[]> {
  const query = dueOnly ? "?due_only=true" : "";
  return apiRequest<WordReviewItem[]>(`/api/learning/reviews${query}`);
}
