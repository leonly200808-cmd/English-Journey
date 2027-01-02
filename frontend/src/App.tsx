import Diagnostic from "./Diagnostic";
import AuthProvider, { useAuth } from "./auth/AuthProvider";
import AuthScreen from "./auth/AuthScreen";
import { useEffect, useRef, useState, type CSSProperties, type FormEvent } from "react";
import { createPortal } from "react-dom";

type Tab = "home" | "learn" | "growth" | "practice" | "me" | "diagnostic";
type StoryProtagonist = "leon" | "emma";
type CharacterSpeaker = "emma" | "leon" | "venus" | "clara";
type StoryGender = "male" | "female";
type Option = { id: string; text: string };
type DialogueLine = { speaker: string; speaker_name?: string; speaker_role_zh?: string; text: string; translation_zh: string };
type Task = { id: string; kind: string; skill: string; prompt: string; instruction_zh: string; options?: Option[] };
type Scenario = { id: string; title: string; summary: string; estimated_minutes: number; skills: string[]; location_zh?: string; episode_title?: string; story_goal_zh?: string; story_arc_zh?: string; scene_image?: string; dialogues: DialogueLine[][]; dialogue_task_ids: string[]; tasks: Task[] };

function isValidScenarioPayload(value: unknown): value is Scenario {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Record<string, unknown>;
  if (typeof candidate.id !== "string" || !Array.isArray(candidate.tasks) || candidate.tasks.length === 0 ||
      !Array.isArray(candidate.dialogues) || !Array.isArray(candidate.dialogue_task_ids)) return false;
  const tasks = candidate.tasks as Array<Record<string, unknown>>;
  const dialogues = candidate.dialogues as DialogueLine[][];
  const dialogueTaskIds = candidate.dialogue_task_ids as string[];
  if (dialogues.length !== tasks.length || dialogueTaskIds.length !== tasks.length) return false;
  const taskIds = tasks.map(item => typeof item?.id === "string" ? item.id : "");
  if (taskIds.some(id => !id) || new Set(taskIds).size !== taskIds.length ||
      dialogueTaskIds.some(id => typeof id !== "string" || !id) ||
      new Set(dialogueTaskIds).size !== dialogueTaskIds.length ||
      taskIds.some(id => !dialogueTaskIds.includes(id))) return false;
  return tasks.every(item => {
    const dialogueIndex = dialogueTaskIds.indexOf(String(item.id));
    const dialogue = dialogues[dialogueIndex];
    if (typeof item.prompt !== "string" || !item.prompt.trim() ||
        !Array.isArray(dialogue) || dialogue.length < 2) return false;
    const speakers = new Set(dialogue.map(line => line?.speaker).filter(Boolean));
    return speakers.size >= 2 && dialogue.every(line =>
      typeof line?.text === "string" && !!line.text.trim() &&
      typeof line?.translation_zh === "string" && !!line.translation_zh.trim()
    );
  });
}
type Submission = { correct: boolean | null; needs_review?: boolean; correct_option_id: string; feedback_zh: string };
type Overview = { completed_tasks: number; correct_tasks: number; total_attempts: number; evidence: Array<{ task_id: string; scenario_id: string; correct: boolean }> };
type StudyPlan = { has_diagnostic?: boolean; daily_goal_minutes: number; estimated_level: string; focus_skill_zh?: string; explanation_zh?: string; next_step_zh?: string; study_minutes_today?: number; remaining_minutes_today?: number; planned_minutes_today?: number; review_due_count?: number; focus_skill?: string; focus_accuracy?: number | null; priority_skills: Array<{skill:string;label_zh:string;estimated_accuracy:number;evidence_count:number;basis:string}>; daily_blocks: Array<{minutes:number;focus:string;skills:string[]}>; adaptive:boolean; note_zh:string };
type VoiceEngineStatus = { engine: string; ready: boolean; local_only: boolean; message_zh: string; characters: Record<string,{label_zh:string;voice_id:string}> };
type GrowthSummary = {
  daily_goal_minutes: number;
  today_minutes: number;
  last_7_days_minutes: number;
  previous_7_days_minutes: number;
  weekly_time_change_minutes: number;
  weekly_time_change_percent: number | null;
  study_time_trend_zh: string;
  active_days_previous_7: number;
  last_30_days_minutes: number;
  goal_progress_percent: number;
  active_days_7: number;
  session_count_7: number;
  daily: Array<{date:string;minutes:number;tasks:number;correct:number}>;
  skill_trends: Array<{skill:string;skill_zh:string;change_percentage_points:number|null;trend_zh:string;points:Array<{week:string;accuracy:number;attempts:number}>}>;
  note_zh: string;
};
const skillLabels: Record<string, string> = { speaking: "口语", listening: "听力", vocabulary: "词汇", grammar: "语法", reading: "阅读", writing: "写作", pronunciation: "发音" };
type WordCard = { word: string; phonetic: string; meaning: string; speaker?: CharacterSpeaker; part_of_speech?: string; usage?: string; example?: string; example_zh?: string; context_translation_zh?: string; lookup_count: number; added_to_review?: boolean; is_mastered?: boolean };
type ReviewWord = { word: string; phonetic: string; meaning: string; lookup_count: number; contexts: string[]; repetitions?: number; interval_days?: number; due_at?: string; review_status?: string };
type SkillProgress = { skill: string; label_zh: string; estimated_level: string; accuracy: number | null; evidence_count: number; practice_attempts: number; status_zh: string; measurement_note_zh?: string };
type WeakPoint = { label_zh: string; description_zh: string; domain: "spoken" | "written"; skill: string; evidence_count: number; status_zh: string; tips: string[] };
type WeakPointSummary = { recurring_errors: WeakPoint[]; watching: WeakPoint[]; note_zh: string };
type FocusedPractice = { skill: string; skill_zh: string; level: string; focus_reason_zh?: string; item: { id: string; kind: string; prompt: string; options?: string[]; audio_text?: string }; mastery: SkillProgress };
type PronunciationIssue = { word: string; expected: string; actual: string; expected_phone: string; heard_phone: string; confidence: number; missing: boolean; tip_zh: string };
type PronunciationAssessment = { available: boolean; reliable: boolean; score: number | null; issues: PronunciationIssue[]; feedback_zh: string; reasons?: string[] };
type FocusedResult = { correct: boolean | null; needs_review?: boolean; feedback_zh: string; correct_answer: string; mastery: SkillProgress; next_step_zh: string; transcript?: string; pronunciation?: PronunciationAssessment };

export default function App() {
  return <AuthProvider><JourneyApp /></AuthProvider>;
}

function JourneyApp() {
  const { token, user, status, error: authError, logout, changePassword, retry } = useAuth();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmNewPassword, setConfirmNewPassword] = useState("");
  const [passwordError, setPasswordError] = useState("");
  const [passwordLoading, setPasswordLoading] = useState(false);
  const [passwordFormOpen, setPasswordFormOpen] = useState(false);
  const [preferenceSaving, setPreferenceSaving] = useState(false);
  const [preferenceError, setPreferenceError] = useState("");
  const [adminUsers, setAdminUsers] = useState<Array<{id:number;username:string;role:string;is_active:boolean;}>>([]);
  const [adminUsersLoading, setAdminUsersLoading] = useState(false);
  const [adminUsersError, setAdminUsersError] = useState("");
  const [adminDialogOpen, setAdminDialogOpen] = useState(false);
  const [adminSearch, setAdminSearch] = useState("");
  const [selectedAdminUserId, setSelectedAdminUserId] = useState<number | null>(null);
  const [logoutConfirmOpen, setLogoutConfirmOpen] = useState(false);
  const [storyGender, setStoryGender] = useState<StoryGender | null>(null);
  const [adminResetPassword, setAdminResetPassword] = useState("");
  const [adminActionMessage, setAdminActionMessage] = useState("");
  const [tab, setTab] = useState<Tab>("home");
  const [scenario, setScenario] = useState<Scenario | null>(null);
  const [overview, setOverview] = useState<Overview | null>(null);
  const [taskIndex, setTaskIndex] = useState(0);
  const [selected, setSelected] = useState("");
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [speechListening, setSpeechListening] = useState(false);
  const [speechProcessing, setSpeechProcessing] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const speechChunksRef = useRef<Blob[]>([]);
  const speechTimerRef = useRef<number | null>(null);
  const speechTargetRef = useRef<"lesson" | "practice">("lesson");
  const [speechError, setSpeechError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [activeSubmissionId, setActiveSubmissionId] = useState("");
  const activeSubmissionIdRef = useRef("");
  const activeSpeechEvidenceTokenRef = useRef("");
  const [lessonError, setLessonError] = useState("");
  const [lookup, setLookup] = useState<WordCard | null>(null);
  const [reviewWords, setReviewWords] = useState<ReviewWord[]>([]);
  const [reviewActionWord, setReviewActionWord] = useState<string | null>(null);
  const [revealedReviewWord, setRevealedReviewWord] = useState<string | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [showChineseHelp, setShowChineseHelp] = useState(false);
  const [dialogueTranslations, setDialogueTranslations] = useState<Record<number, boolean>>({});
  const [goalMinutes, setGoalMinutes] = useState(60);
  const [storyProtagonist, setStoryProtagonist] = useState<StoryProtagonist | null>(null);
  const [profilePreferencesLoaded, setProfilePreferencesLoaded] = useState(false);
  const [identityPromptDismissed, setIdentityPromptDismissed] = useState(() => typeof window !== "undefined" && window.localStorage.getItem("english-journey-identity-prompt-dismissed") === "1");
  const [protagonistChoice, setProtagonistChoice] = useState<StoryGender | null>(null);
  const [protagonistConfirm, setProtagonistConfirm] = useState(false);
  const [protagonistSaving, setProtagonistSaving] = useState(false);
  const [protagonistError, setProtagonistError] = useState("");
  const [adminPreviewGender, setAdminPreviewGender] = useState<StoryGender | null>(null);
  const [adminPreviewOpen, setAdminPreviewOpen] = useState(false);
  const [openingPlaceholder, setOpeningPlaceholder] = useState(false);
  const [hasDiagnostic, setHasDiagnostic] = useState(false);
  const [studyPlan, setStudyPlan] = useState<StudyPlan | null>(null);
  const [growthSummary, setGrowthSummary] = useState<GrowthSummary | null>(null);
  const [growthLoadError, setGrowthLoadError] = useState("");
  const [voiceEngineStatus, setVoiceEngineStatus] = useState<VoiceEngineStatus | null>(null);
  const [studyTimeError, setStudyTimeError] = useState("");
  const speechAudioRef = useRef<HTMLAudioElement | null>(null);
  const scenarioRequestSequenceRef = useRef(0);
  const [skillProgress, setSkillProgress] = useState<SkillProgress[]>([]);
  const [weakPoints, setWeakPoints] = useState<WeakPointSummary | null>(null);
  const [focusedSkill, setFocusedSkill] = useState("");
  const [focusedPractice, setFocusedPractice] = useState<FocusedPractice | null>(null);
  const [focusedAnswer, setFocusedAnswer] = useState("");
  const [focusedResult, setFocusedResult] = useState<FocusedResult | null>(null);
  const [focusedLoading, setFocusedLoading] = useState(false);
  const [focusedError, setFocusedError] = useState("");
  const focusedSubmissionIdRef = useRef("");
  const focusedSubmissionInFlightRef = useRef(false);
  const lessonSubmissionInFlightRef = useRef(false);
  const avatarGender: StoryGender | null = storyGender ?? (storyProtagonist === "leon" ? "male" : storyProtagonist === "emma" ? "female" : null);

  function clearLearnerState() {
    setStoryProtagonist(null);
    setProfilePreferencesLoaded(false);
    setProtagonistChoice(null);
    setProtagonistConfirm(false);
    setProtagonistError("");
    setScenario(null);
    setOverview(null);
    setTaskIndex(0);
    setSelected("");
    setSubmission(null);
    setSubmitting(false);
    activeSubmissionIdRef.current = ""; setActiveSubmissionId("");
    setLessonError("");
    setLookup(null);
    setReviewWords([]);
    setReviewActionWord(null);
    setRevealedReviewWord(null);
    setGoalMinutes(60);
    setShowHint(false);
    setShowChineseHelp(false);
    setHasDiagnostic(false);
    setStudyPlan(null);
    setGrowthSummary(null);
    setGrowthLoadError("");
    setVoiceEngineStatus(null);
    setStudyTimeError("");
    setSkillProgress([]);
    setWeakPoints(null);
    setFocusedSkill("");
    setFocusedPractice(null);
    setFocusedAnswer("");
    setFocusedResult(null);
    setFocusedLoading(false);
    setFocusedError("");
    setTab("home");
  }

  useEffect(() => {
    if (!user) {
      setLogoutConfirmOpen(false);
      clearLearnerState();
    }
  }, [user]);

  useEffect(() => {
    if (!passwordFormOpen) return;
    const form = document.querySelector<HTMLInputElement>(".my-password-card input");
    form?.scrollIntoView({ behavior: "smooth", block: "center" });
    form?.focus({ preventScroll: true });
  }, [passwordFormOpen]);

  useEffect(() => {
    if (!token || !user || tab !== "home") return;
    let active = true;
    const requestSequence = ++scenarioRequestSequenceRef.current;
    const headers = { Authorization: "Bearer " + token };

    // Load the lesson independently from progress. A temporary /overview failure
    // must never erase otherwise valid scenario content.
    fetch("/api/learning/scenarios/today", { headers }).then(async response => {
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "暂时无法加载今日情境");
      const fingerprint = response.headers.get("X-EJ-API-Fingerprint");
      if (fingerprint !== "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio") {
        throw new Error(`前后端版本不匹配：当前后端返回版本标识为「${fingerprint || "未提供版本标识"}」，前端要求「english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio」。请更新并重启 English Journey 服务。`);
      }
      if (!isValidScenarioPayload(body)) {
        throw new Error("今日情境数据不完整：任务 ID、人物对话或中英文内容没有正确绑定，已阻止显示冲突课程。");
      }
      return body as Scenario;
    }).then(today => {
      if (active && scenarioRequestSequenceRef.current === requestSequence) { setScenario(today); setLessonError(""); }
    }).catch(error => {
      if (active && scenarioRequestSequenceRef.current === requestSequence) {
        setScenario(null);
        setLessonError(error instanceof Error ? error.message : "学习内容加载失败");
      }
    });

    fetch("/api/learning/overview", { headers }).then(async response => {
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "暂时无法加载学习记录");
      return body as Overview;
    }).then(progress => { if (active) setOverview(progress); })
      .catch(() => { if (active) setOverview(null); });

    return () => {
      active = false;
      if (scenarioRequestSequenceRef.current === requestSequence) scenarioRequestSequenceRef.current += 1;
    };
  }, [token, user, tab]);

  // Count only active foreground learning/practice. Hidden tabs pause immediately;
  // a missed heartbeat is capped by the backend so closed browsers cannot inflate time.
  useEffect(() => {
    if (!token || !user || (tab !== "learn" && tab !== "practice" && tab !== "diagnostic")) return;
    if (tab === "learn" && !scenario) return;
    if (tab === "practice" && !focusedPractice) return;
    let disposed = false;
    let sessionId = "";
    let heartbeatTimer = 0;
    let lastActivityAt = Date.now();
    const headers = { "Content-Type": "application/json", Authorization: "Bearer " + token };
    const markActivity = () => { lastActivityAt = Date.now(); };
    const isAudioPlaying = () =>
      Boolean(speechAudioRef.current && !speechAudioRef.current.paused && !speechAudioRef.current.ended) ||
      ("speechSynthesis" in window && window.speechSynthesis.speaking);
    const isActivelyVisible = () =>
      document.visibilityState === "visible" &&
      (Date.now() - lastActivityAt < 180000 || isAudioPlaying());
    const heartbeat = (active: boolean) => {
      if (!sessionId || disposed) return;
      void fetch(`/api/learning/time/sessions/${sessionId}/heartbeat`, {
        method: "POST", headers, body: JSON.stringify({ active: active && isActivelyVisible() })
      }).catch(() => undefined);
    };
    const onVisibilityChange = () => {
      if (document.visibilityState === "visible") markActivity();
      heartbeat(document.visibilityState === "visible");
    };
    fetch("/api/learning/time/sessions", {
      method: "POST", headers, body: JSON.stringify({ activity: tab === "learn" ? "lesson" : tab === "diagnostic" ? "diagnostic" : "practice" })
    }).then(async response => {
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "学习计时暂时无法启动");
      if (disposed) {
        void fetch(`/api/learning/time/sessions/${body.id}/finish`, { method: "POST", headers });
        return;
      }
      sessionId = String(body.id);
      setStudyTimeError("");
      heartbeatTimer = window.setInterval(() => heartbeat(true), 15000);
      document.addEventListener("visibilitychange", onVisibilityChange);
      document.addEventListener("pointerdown", markActivity, { passive: true });
      document.addEventListener("keydown", markActivity);
      document.addEventListener("touchstart", markActivity, { passive: true });
      onVisibilityChange();
    }).catch(error => {
      if (!disposed) setStudyTimeError(error instanceof Error ? error.message : "学习时长暂时无法记录");
    });
    return () => {
      disposed = true;
      if (heartbeatTimer) window.clearInterval(heartbeatTimer);
      document.removeEventListener("visibilitychange", onVisibilityChange);
      document.removeEventListener("pointerdown", markActivity);
      document.removeEventListener("keydown", markActivity);
      document.removeEventListener("touchstart", markActivity);
      if (sessionId) {
        void fetch(`/api/learning/time/sessions/${sessionId}/finish`, { method: "POST", headers });
      }
    };
  }, [token, user, tab, scenario?.id, focusedPractice?.item.id]);

  useEffect(() => {
    if (!token || !user) return;
    let active = true;
    fetch("/api/learning/speech/engine", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "人物语音状态暂时无法读取");
        return body as VoiceEngineStatus;
      })
      .then(body => { if (active) setVoiceEngineStatus(body); })
      .catch(() => { if (active) setVoiceEngineStatus(null); });
    return () => { active = false; };
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || tab !== "growth") return;
    let active = true;
    const headers = { Authorization: "Bearer " + token };
    const offset = new Date().getTimezoneOffset();
    setGrowthLoadError("");
    // Allow the previous learning session's final heartbeat to be committed first.
    const timer = window.setTimeout(() => {
      fetch(`/api/learning/growth?timezone_offset_minutes=${offset}`, { headers })
        .then(async response => {
          const body = await response.json().catch(() => ({}));
          if (!response.ok) throw new Error(body.detail || "成长趋势暂时无法加载");
          return body as GrowthSummary;
        })
        .then(body => { if (active) setGrowthSummary(body); })
        .catch(error => { if (active) { setGrowthSummary(null); setGrowthLoadError(error instanceof Error ? error.message : "成长数据暂时无法加载"); } });
    }, 450);
    return () => { active = false; window.clearTimeout(timer); };
  }, [token, user, tab]);



  useEffect(() => {
    if (!token || !user) return;
    fetch("/api/learning/diagnostic/result", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.json())
      .then(result => setHasDiagnostic(Boolean(result)))
      .catch(() => setHasDiagnostic(false));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user) return;
    setProfilePreferencesLoaded(false);
    Promise.all([
      fetch("/api/profile/preferences", { headers: { Authorization: "Bearer " + token } }).then(response => response.ok ? response.json() : null),
      fetch("/api/profile/identity", { headers: { Authorization: "Bearer " + token } }).then(response => response.ok ? response.json() : null),
    ]).then(([preferences, identity]) => {
      if (preferences?.daily_goal_minutes) setGoalMinutes(preferences.daily_goal_minutes);
      setStoryProtagonist(identity?.protagonist === "leon" || identity?.protagonist === "emma" ? identity.protagonist : null);
      setStoryGender(identity?.gender === "male" || identity?.gender === "female" ? identity.gender : null);
    }).catch(() => { setStoryProtagonist(null); setStoryGender(null); }).finally(() => setProfilePreferencesLoaded(true));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || user.role !== "super_admin" || tab !== "me") return;
    let active = true;
    setAdminUsersLoading(true);
    setAdminUsersError("");
    fetch("/api/admin/users", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.detail || "账号列表暂时无法加载");
        return body as Array<{id:number;username:string;role:string;is_active:boolean}>;
      })
      .then(items => { if (active) setAdminUsers(items); })
      .catch(error => { if (active) setAdminUsersError(error instanceof Error ? error.message : "账号列表加载失败"); })
      .finally(() => { if (active) setAdminUsersLoading(false); });
    return () => { active = false; };
  }, [token, user, tab]);

  async function updateAdminUser(userId: number, field: "role" | "status", value: string | boolean) {
    setAdminUsersError("");
    const endpoint = field === "role"
      ? `/api/admin/users/${userId}/role?role=${encodeURIComponent(String(value))}`
      : `/api/admin/users/${userId}/status?active=${String(value)}`;
    try {
      const response = await fetch(endpoint, {
        method: "PATCH",
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "账号权限更新失败");
      setAdminUsers(items => items.map(item => item.id === userId ? body : item));
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "账号权限更新失败，请重试。");
    }
  }

  useEffect(() => {
    if (!token || !user) return;
    fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } })
      .then(response => response.ok ? response.json() : null)
      .then(value => setReviewWords(value?.items ?? []))
      .catch(() => setReviewWords([]));
  }, [token, user]);

  useEffect(() => {
    if (!token || !user || (tab !== "growth" && tab !== "practice")) return;
    fetch("/api/learning/skills", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json();
        if (!response.ok) throw new Error(body.detail || "能力进度暂时无法加载");
        return body.skills as SkillProgress[];
      })
      .then(setSkillProgress)
      .catch(() => setSkillProgress([]));
  }, [token, user, tab]);

  useEffect(() => {
    if (!token || !user || tab !== "practice") return;
    setWeakPoints(null);
    fetch("/api/learning/weak-points", { headers: { Authorization: "Bearer " + token } })
      .then(async response => {
        const body = await response.json();
        if (!response.ok) throw new Error(body.detail || "薄弱点暂时无法加载");
        return body as WeakPointSummary;
      })
      .then(setWeakPoints)
      .catch(() => setWeakPoints(null));
  }, [token, user, tab]);

  useEffect(() => {
    if (!token || !user || (tab !== "home" && tab !== "growth")) return;
    let active = true;
    const timer = window.setTimeout(() => {
      fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } })
        .then(async response => {
          const body = await response.json();
          if (!response.ok) throw new Error(body.detail || "学习计划暂时无法加载");
          return body as StudyPlan;
        })
        .then(body => { if (active) setStudyPlan(body); })
        .catch(() => { if (active) setStudyPlan(null); });
    }, tab === "growth" ? 500 : 0);
    return () => { active = false; window.clearTimeout(timer); };
  }, [token, user, hasDiagnostic, tab]);

  async function loadFocusedPractice(skill: string) {
    setFocusedSkill(skill);
    setFocusedPractice(null);
    setFocusedResult(null);
    setFocusedAnswer("");
    focusedSubmissionIdRef.current = "";
    setFocusedError("");
    setFocusedLoading(true);
    try {
      const response = await fetch(`/api/learning/practice/${skill}`, { headers: { Authorization: "Bearer " + token } });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "专项练习暂时无法加载");
      setFocusedPractice(body as FocusedPractice);
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "专项练习加载失败");
    } finally {
      setFocusedLoading(false);
    }
  }

  async function returnToStoryAfterPractice() {
    if (!scenario) { startLesson(); return; }
    setFocusedLoading(true);
    try {
      const response = await fetch(`/api/learning/scenarios/today?exclude_scenario_id=${encodeURIComponent(scenario.id)}`, {
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "新的故事情境暂时无法加载");
      const fingerprint = response.headers.get("X-EJ-API-Fingerprint");
      if (fingerprint !== "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio") {
        throw new Error(`前后端版本不匹配：当前后端返回版本标识为「${fingerprint || "未提供版本标识"}」，前端要求「english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio」。请更新并重启 English Journey。`);
      }
      if (!isValidScenarioPayload(body)) {
        throw new Error("新情境内容不完整：任务 ID、人物对话或中英文内容没有正确绑定，本次不会覆盖当前学习进度。");
      }
      setScenario(body as Scenario);
      const progressResponse = await fetch("/api/learning/overview", { headers: { Authorization: "Bearer " + token } });
      if (progressResponse.ok) setOverview(await progressResponse.json() as Overview);
      setTaskIndex(0);
      setSelected("");
      setSubmission(null);
      activeSubmissionIdRef.current = ""; setActiveSubmissionId("");
      setFocusedPractice(null);
      setFocusedResult(null);
      setFocusedAnswer("");
      setFocusedSkill("");
      setTab("learn");
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "暂时无法进入新的故事情境");
    } finally {
      setFocusedLoading(false);
    }
  }

  async function submitFocusedPractice(answerOverride?: string) {
    const answer = answerOverride ?? focusedAnswer;
    if (!focusedPractice || !answer || focusedLoading || focusedResult || focusedSubmissionInFlightRef.current) return;
    focusedSubmissionInFlightRef.current = true;
    const submissionId = focusedSubmissionIdRef.current || Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, "0")).join("");
    focusedSubmissionIdRef.current = submissionId;
    setFocusedLoading(true);
    setFocusedError("");
    try {
      const response = await fetch(`/api/learning/practice/${focusedPractice.skill}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ item_id: focusedPractice.item.id, answer, submission_id: submissionId })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "提交失败，请重试");
      setFocusedResult(body as FocusedResult);
      const [skillsResponse, planResponse, weakPointsResponse] = await Promise.all([
        fetch("/api/learning/skills", { headers: { Authorization: "Bearer " + token } }).catch(() => null),
        fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } }).catch(() => null),
        fetch("/api/learning/weak-points", { headers: { Authorization: "Bearer " + token } }).catch(() => null)
      ]);
      if (skillsResponse?.ok) setSkillProgress((await skillsResponse.json()).skills ?? []);
      if (planResponse?.ok) setStudyPlan(await planResponse.json() as StudyPlan);
      if (weakPointsResponse?.ok) setWeakPoints(await weakPointsResponse.json() as WeakPointSummary);
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "提交失败，请稍后再试");
    } finally {
      focusedSubmissionInFlightRef.current = false;
      setFocusedLoading(false);
    }
  }

  async function gradeReviewWord(word: string, rating: "again" | "remember") {
    if (reviewActionWord) return;
    setReviewActionWord(word);
    try {
      const response = await fetch(`/api/learning/review/${encodeURIComponent(word)}/grade`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ rating })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "复习结果保存失败");
      setRevealedReviewWord(null);
      const refreshed = await fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } });
      if (refreshed?.ok) {
        const review = await refreshed.json();
        setReviewWords(review.items ?? []);
      }
      const planResponse = await fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } });
      if (planResponse?.ok) setStudyPlan(await planResponse.json() as StudyPlan);
      if (tab === "growth") {
        const growthResponse = await fetch("/api/learning/growth?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } });
        if (growthResponse.ok) setGrowthSummary(await growthResponse.json() as GrowthSummary);
      }
    } catch (error) {
      setLessonError(error instanceof Error ? error.message : "复习结果保存失败，请重试。");
    } finally {
      setReviewActionWord(null);
    }
  }

  async function saveStoryProtagonist() {
    if (!protagonistChoice || protagonistSaving) return;
    setProtagonistSaving(true);
    setProtagonistError("");
    try {
      const response = await fetch("/api/profile/identity", {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ gender: protagonistChoice, confirmed: true })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(typeof body.detail === "string" ? body.detail : "身份确认失败，请重试。");
      setStoryProtagonist(body.protagonist);
      setStoryGender(body.gender);
      setProtagonistConfirm(false);
      setProtagonistChoice(null);
      setOpeningPlaceholder(true);
    } catch (error) {
      setProtagonistError(error instanceof Error ? error.message : "主角选择保存失败，请重试。");
    } finally {
      setProtagonistSaving(false);
    }
  }

  async function saveDailyGoal(value: number) {
    const previous = goalMinutes;
    setGoalMinutes(value);
    setPreferenceError("");
    setPreferenceSaving(true);
    try {
      const response = await fetch("/api/profile/preferences", {
        method: "PUT",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ daily_goal_minutes: value })
      });
      if (!response.ok) throw new Error("每日目标保存失败");
    } catch {
      setGoalMinutes(previous);
      setPreferenceError("每日目标保存失败，请检查网络后重试。");
      setPreferenceSaving(false);
      return;
    }

    // The preference is already persisted. A failed plan refresh must not roll
    // the selector back to a value that no longer matches the server.
    try {
      const planResponse = await fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } });
      if (planResponse?.ok) {
        setStudyPlan(await planResponse.json() as StudyPlan);
      } else {
        setPreferenceError("每日目标已保存，学习计划将在下次刷新时更新。");
      }
    } catch {
      setPreferenceError("每日目标已保存，学习计划将在下次刷新时更新。");
    } finally {
      setPreferenceSaving(false);
    }
  }

  async function runAdminUserAction(userId: number, action: "reset-password" | "revoke-sessions" | "delete", value?: string) {
    setAdminUsersError("");
    setAdminActionMessage("");
    const target = adminUsers.find(item => item.id === userId);
    if (!target || target.role === "super_admin" || target.username.trim().toLowerCase() === "leon") {
      setAdminUsersError("最高管理员账号不可执行此操作。");
      return;
    }
    try {
      let response: Response;
      if (action === "reset-password") {
        if (!value || value.length < 10) { setAdminUsersError("新密码至少需要 10 位。"); return; }
        response = await fetch(`/api/admin/users/${userId}/reset-password`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + token }, body: JSON.stringify({ new_password: value }) });
      } else if (action === "revoke-sessions") {
        response = await fetch(`/api/admin/users/${userId}/revoke-sessions`, { method: "POST", headers: { Authorization: "Bearer " + token } });
      } else {
        if (!window.confirm(`确认删除账号“${target.username}”及其全部学习记录吗？此操作无法撤销。`)) return;
        response = await fetch(`/api/admin/users/${userId}`, { method: "DELETE", headers: { Authorization: "Bearer " + token } });
      }
      const body = await response.json().catch(() => ({}));
      if (!response.ok) {
        if (action === "reset-password" && response.status === 404) {
          throw new Error("当前运行的后端没有加载密码重置接口。请完全退出 English Journey，再启动最新版；本次密码没有修改。");
        }
        throw new Error(body.detail || "管理员操作失败");
      }
      if (action === "delete") { setAdminUsers(items => items.filter(item => item.id !== userId)); setSelectedAdminUserId(null); }
      if (action === "reset-password") setAdminResetPassword("");
      setAdminActionMessage(action === "reset-password" ? "密码已重置，旧登录会话已全部失效。" : action === "revoke-sessions" ? "该账号的所有登录会话已撤销。" : action === "delete" ? "账号及关联学习数据已删除。" : "");
    } catch (error) {
      setAdminUsersError(error instanceof Error ? error.message : "管理员操作失败，请重试。");
    }
  }

  async function handleChangePassword(event: FormEvent) {
    event.preventDefault();
    setPasswordError("");
    if (newPassword !== confirmNewPassword) {
      setPasswordError("两次输入的新密码不一致。");
      return;
    }
    if (newPassword.length < 10) {
      setPasswordError("新密码至少需要 10 位。");
      return;
    }
    setPasswordLoading(true);
    try {
      await changePassword(currentPassword, newPassword);
      setPasswordFormOpen(false);
      clearLearnerState();
      setCurrentPassword("");
      setNewPassword("");
      setConfirmNewPassword("");
    } catch (error) {
      setPasswordError(error instanceof Error ? error.message : "密码修改失败，请稍后重试。");
    } finally {
      setPasswordLoading(false);
    }
  }

  async function handleLogout() {
    setLogoutConfirmOpen(false);
    await logout();
    clearLearnerState();
  }

  const task = scenario?.tasks[taskIndex];
  const growthMaxMinutes = Math.max(1, ...(growthSummary?.daily ?? []).slice(-7).map(item => item.minutes));
  const tasks = scenario?.tasks ?? [];
  const dialogueIndex = scenario && task ? scenario.dialogue_task_ids.indexOf(task.id) : -1;
  const currentDialogue = dialogueIndex >= 0 ? scenario?.dialogues[dialogueIndex] ?? [] : [];
  const completedCount = scenario ? new Set((overview?.evidence ?? []).filter(item => item.scenario_id === scenario.id).map(item => item.task_id)).size : 0;
  const progress = tasks.length ? Math.min(100, Math.round((completedCount / tasks.length) * 100)) : 0;
  const isCorrect = submission?.correct === true;

  async function playFocusedListeningAudio() {
    if (!focusedPractice || focusedPractice.skill !== "listening") return;
    setFocusedError("");
    try {
      const response = await fetch(
        `/api/learning/practice/listening/${encodeURIComponent(focusedPractice.item.id)}/audio`,
        { headers: { Authorization: "Bearer " + token } }
      );
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "专项听力音频暂时无法播放。");
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      if (speechAudioRef.current) {
        speechAudioRef.current.pause();
        if (speechAudioRef.current.src.startsWith("blob:")) URL.revokeObjectURL(speechAudioRef.current.src);
      }
      const audio = new Audio(url);
      speechAudioRef.current = audio;
      audio.onended = () => {
        URL.revokeObjectURL(url);
        if (speechAudioRef.current === audio) speechAudioRef.current = null;
      };
      audio.onerror = () => {
        URL.revokeObjectURL(url);
        if (speechAudioRef.current === audio) speechAudioRef.current = null;
        setFocusedError("专项听力音频播放失败，请重试。");
      };
      await audio.play();
    } catch (error) {
      setFocusedError(error instanceof Error ? error.message : "专项听力音频暂时无法播放。");
    }
  }

  async function playListeningTaskAudio() {
    if (!scenario || !task || task.skill !== "listening") return;
    setSpeechError("");
    try {
      const response = await fetch(
        `/api/learning/scenarios/${encodeURIComponent(scenario.id)}/tasks/${encodeURIComponent(task.id)}/audio`,
        { headers: { Authorization: "Bearer " + token } }
      );
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "听力音频暂时无法播放。");
      }
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      if (speechAudioRef.current) {
        speechAudioRef.current.pause();
        if (speechAudioRef.current.src.startsWith("blob:")) URL.revokeObjectURL(speechAudioRef.current.src);
      }
      const audio = new Audio(url);
      speechAudioRef.current = audio;
      audio.onended = () => {
        URL.revokeObjectURL(url);
        if (speechAudioRef.current === audio) speechAudioRef.current = null;
      };
      audio.onerror = () => {
        URL.revokeObjectURL(url);
        if (speechAudioRef.current === audio) speechAudioRef.current = null;
        setSpeechError("听力音频播放失败，请重试。");
      };
      await audio.play();
    } catch (error) {
      setSpeechError(error instanceof Error ? error.message : "听力音频暂时无法播放。");
    }
  }

  async function openWord(word: string, context: string, contextTranslationZh = "", speaker?: CharacterSpeaker) {
    const normalized = word.toLowerCase();
    setLookup({ word: normalized, phonetic: "", meaning: "正在查询中文释义…", context_translation_zh: contextTranslationZh, lookup_count: 0, speaker });
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      speakEnglish(normalized, speaker);
    }
    try {
      const response = await fetch("/api/learning/words/lookup", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ word: normalized, context })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "暂时无法查询这个单词");
      setLookup({ ...(body as WordCard), context_translation_zh: contextTranslationZh, speaker });
      const reviewResponse = await fetch("/api/learning/review", { headers: { Authorization: "Bearer " + token } });
      if (reviewResponse.ok) {
        const review = await reviewResponse.json();
        setReviewWords(review.items ?? []);
      }
      const planResponse = await fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } });
      if (planResponse?.ok) setStudyPlan(await planResponse.json() as StudyPlan);
    } catch (error) {
      setLookup({ word: normalized, phonetic: "", meaning: error instanceof Error ? error.message : "查询失败", context_translation_zh: contextTranslationZh, lookup_count: 0, speaker });
    }
  }

  function renderWordText(text: string, context: string, contextTranslationZh = "", speaker?: CharacterSpeaker) {
    return text.split(/([\p{L}]+(?:['’][\p{L}]+)?)/gu).map((part, index) =>
      /^[\p{L}]/u.test(part)
        ? <button type="button" className="word-inline" key={index} onClick={() => openWord(part, context, contextTranslationZh, speaker)}>{part}</button>
        : part
    );
  }

  // Bind Emma to an explicitly feminine English system voice instead of the browser's default voice.
  async function speakEnglish(text: string, speaker?: CharacterSpeaker) {
    const level = String(studyPlan?.estimated_level || "A1").toUpperCase();
    const learnerPace = /A1|PRE-A1/.test(level) ? 0.84 : /A2/.test(level) ? 0.90 : /B1/.test(level) ? 0.96 : /B2/.test(level) ? 0.98 : 1.0;
    // Prefer the four distinct, offline neural character voices when installed.
    if (speaker) {
      try {
        const response = await fetch("/api/learning/speech/synthesize", {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
          body: JSON.stringify({ text, character: speaker, pace: learnerPace })
        });
        if (response.ok) {
          const blob = await response.blob();
          const url = URL.createObjectURL(blob);
          if (speechAudioRef.current) {
            speechAudioRef.current.pause();
            if (speechAudioRef.current.src.startsWith("blob:")) URL.revokeObjectURL(speechAudioRef.current.src);
          }
          const audio = new Audio(url);
          speechAudioRef.current = audio;
          audio.onended = () => { URL.revokeObjectURL(url); if (speechAudioRef.current === audio) speechAudioRef.current = null; };
          audio.onerror = () => { URL.revokeObjectURL(url); if (speechAudioRef.current === audio) speechAudioRef.current = null; };
          await audio.play();
          return;
        }
      } catch {
        // Local voice package/model may not have been installed yet; use the
        // device's offline speech voice below without interrupting the lesson.
      }
    }
    if (!("speechSynthesis" in window)) {
      setLessonError("当前设备暂时没有可用的英语朗读功能。");
      return;
    }
    const synth = window.speechSynthesis;
    synth.cancel();
    if (speechAudioRef.current) {
      speechAudioRef.current.pause();
      speechAudioRef.current = null;
    }
    let voices = synth.getVoices();
    if (!voices.length) {
      await new Promise<void>(resolve => {
        const timer = window.setTimeout(resolve, 1200);
        synth.addEventListener("voiceschanged", () => {
          window.clearTimeout(timer);
          resolve();
        }, { once: true });
      });
      voices = synth.getVoices();
    }
    const britishVoices = voices.filter(voice => /^en[-_]GB$/i.test(voice.lang));
    const englishVoices = britishVoices.length ? britishVoices : voices.filter(voice => /^en([-_]|$)/i.test(voice.lang));
    const femaleNames = /samantha|ava|serena|victoria|karen|moira|fiona|tessa|allison|susan|zira|jenny|aria|libby|sonia|amy|emma|female/i;
    const maleNames = /daniel|alex|fred|tom|jorge|david|guy|male/i;
    const profiles: Record<CharacterSpeaker, { gender: "female" | "male"; rate: number; pitch: number }> = {
      leon: { gender: "male", rate: 0.96, pitch: 0.98 },
      emma: { gender: "female", rate: 0.98, pitch: 1.04 },
      venus: { gender: "female", rate: 1.04, pitch: 1.10 },
      clara: { gender: "female", rate: 0.92, pitch: 0.92 },
    };
    const profile = speaker ? profiles[speaker] : undefined;
    const selectedVoice = profile?.gender === "female"
      ? englishVoices.find(voice => femaleNames.test(voice.name)) || englishVoices[0]
      : profile?.gender === "male"
        ? englishVoices.find(voice => maleNames.test(voice.name)) || englishVoices[0]
        : englishVoices[0];
    if (!selectedVoice) {
      setLessonError("设备没有可用的英语语音。请先下载英语系统语音，或安装 English Journey 本地语音引擎。");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = selectedVoice.lang || "en-GB";
    utterance.voice = selectedVoice;
    // Reuse the learner level and pace calculated at the start of speakEnglish().
    utterance.rate = (profile?.rate ?? 0.98) * learnerPace;
    utterance.pitch = profile?.pitch ?? 1;
    utterance.onerror = () => setLessonError("朗读暂时不可用，请稍后再试。");
    synth.speak(utterance);
  }

  async function startScenario(scenarioId: string) {
    const requestSequence = ++scenarioRequestSequenceRef.current;
    // Clear the previous lesson immediately: a failed or stale response must never
    // leave the library lesson visible after the learner selected another scene.
    setLessonError("");
    setScenario(null);
    setTaskIndex(0);
    setSelected("");
    setSubmission(null);
    activeSubmissionIdRef.current = ""; setActiveSubmissionId("");
    setShowHint(false);
    setShowChineseHelp(false);
    setTab("learn");
    try {
      const response = await fetch(`/api/learning/scenarios/today?scenario_id=${encodeURIComponent(scenarioId)}`, {
        headers: { Authorization: "Bearer " + token }
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "这个学习场景暂时无法打开");
      const apiFingerprint = response.headers.get("X-EJ-API-Fingerprint");
      const returnedScenarioId = response.headers.get("X-EJ-Scenario-ID");
      const acknowledgedScenarioId = response.headers.get("X-EJ-Requested-Scenario-ID");
      if (apiFingerprint !== "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio") {
        throw new Error(`前后端版本不匹配：当前后端返回版本标识为「${apiFingerprint || "未提供版本标识"}」，前端要求「english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio」。请使用 English Journey 官方启动脚本更新服务。`);
      }
      if (acknowledgedScenarioId !== scenarioId || returnedScenarioId !== scenarioId || body.id !== scenarioId) {
        throw new Error(`场景链路校验失败：前端请求 ${scenarioId}，后端确认请求 ${acknowledgedScenarioId || "缺失"}，返回场景 ${returnedScenarioId || "缺失"}，数据内容 ${body.id || "未知"}。本次不会加载错误场景。`);
      }
      if (!isValidScenarioPayload(body)) {
        throw new Error("情境内容结构不完整：任务 ID、人物对话或中英文内容没有正确绑定，请检查前后端版本。");
      }
      if (scenarioRequestSequenceRef.current !== requestSequence) return;
      setScenario(body as Scenario);
    } catch (error) {
      if (scenarioRequestSequenceRef.current !== requestSequence) return;
      setScenario(null);
      setLessonError(error instanceof Error ? error.message : "学习场景加载失败，请重试。");
    }
  }

  function startLesson() {
    setTaskIndex(0);
    setSelected("");
    setSubmission(null);
    activeSubmissionIdRef.current = ""; setActiveSubmissionId("");
    setShowHint(false);
    setShowChineseHelp(false);
    setLessonError("");
    if (!scenario || !Array.isArray(scenario.tasks) || scenario.tasks.length === 0) {
      void startScenario("cambridge-library-01");
      return;
    }
    setTab("learn");
  }

  function startPlanBlock(block: StudyPlan["daily_blocks"][number]) {
    if (block.focus === "到期词汇回忆") {
      setTab("growth");
      return;
    }
    if (block.focus === "真实情境交流") {
      startLesson();
      return;
    }
    // For a multi-skill block, choose the weakest skill inside that block,
    // not an unrelated global focus or simply the first hard-coded skill.
    const prioritizedSkill = studyPlan?.priority_skills.find(item => block.skills.includes(item.skill))?.skill;
    const skill = prioritizedSkill || block.skills[0];
    if (!skill) return;
    void loadFocusedPractice(skill);
    setTab("practice");
  }

  async function uploadSpeechRecording(blob: Blob, target: "lesson" | "practice") {
    setSpeechListening(false);
    setSpeechProcessing(true);
    setSpeechError("");
    try {
      const form = new FormData();
      const extension = blob.type.includes("mp4") ? "m4a" : blob.type.includes("ogg") ? "ogg" : "webm";
      form.append("audio", blob, `speech.${extension}`);
      let endpoint = "/api/learning/speech/transcribe";
      if (target === "lesson") {
        if (!scenario || !task) throw new Error("当前没有正在进行的情境口语任务。");
        form.append("scenario_id", scenario.id);
        form.append("task_id", task.id);
      }
      if (target === "practice") {
        if (!focusedPractice) throw new Error("当前没有正在进行的口语练习。");
        endpoint = `/api/learning/practice/${focusedPractice.skill}/submit-recording`;
        form.append("item_id", focusedPractice.item.id);
        const submissionId = focusedSubmissionIdRef.current || Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, "0")).join("");
        focusedSubmissionIdRef.current = submissionId;
        form.append("submission_id", submissionId);
      }
      const response = await fetch(endpoint, {
        method: "POST", headers: { Authorization: "Bearer " + token }, body: form
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "语音识别失败，请重试。");
      const transcript = String(body.transcript || "").trim();
      if (!transcript) throw new Error("没有听清这段英语。请靠近麦克风再说一次。");
      if (target === "practice") {
        setFocusedAnswer(transcript);
        setFocusedResult(body as FocusedResult);
        const [skillsResponse, planResponse, weakPointsResponse] = await Promise.all([
          fetch("/api/learning/skills", { headers: { Authorization: "Bearer " + token } }),
          fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers: { Authorization: "Bearer " + token } }),
          fetch("/api/learning/weak-points", { headers: { Authorization: "Bearer " + token } })
        ]);
        if (skillsResponse?.ok) setSkillProgress((await skillsResponse.json()).skills ?? []);
        if (planResponse?.ok) setStudyPlan(await planResponse.json() as StudyPlan);
        if (weakPointsResponse?.ok) setWeakPoints(await weakPointsResponse.json() as WeakPointSummary);
      } else {
        updateSelectedAnswer(transcript);
        const proofToken = String(body.speech_evidence_token || "");
        if (!proofToken) throw new Error("录音凭证没有生成，请重新录音。");
        activeSpeechEvidenceTokenRef.current = proofToken;
        await submit(transcript, proofToken);
      }
      setSpeechProcessing(false);
    } catch (error) {
      setSpeechProcessing(false);
      setSpeechError(error instanceof Error ? error.message : "录音处理失败，请重试。");
    }
  }
  async function startSpeechInput(target: "lesson" | "practice" = "lesson") {
    if (submission || submitting || speechProcessing) return;
    setSpeechError("");
    if (speechListening) {
      mediaRecorderRef.current?.stop();
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
      setSpeechError("当前浏览器不支持录音。请使用最新版 Safari，并通过安全的 HTTPS 页面打开。");
      return;
    }
    speechTargetRef.current = target;
    if (target === "lesson") {
      activeSpeechEvidenceTokenRef.current = "";
      updateSelectedAnswer("");
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      const mimeType = ["audio/mp4;codecs=mp4a.40.2", "audio/mp4", "audio/webm;codecs=opus", "audio/webm"].find(type => MediaRecorder.isTypeSupported(type));
      const recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
      speechChunksRef.current = [];
      recorder.ondataavailable = event => { if (event.data.size) speechChunksRef.current.push(event.data); };
      recorder.onerror = () => { stream.getTracks().forEach(track => track.stop()); setSpeechListening(false); setSpeechError("录音发生错误，请重试。"); };
      recorder.onstop = () => {
        if (speechTimerRef.current !== null) window.clearTimeout(speechTimerRef.current);
        speechTimerRef.current = null;
        stream.getTracks().forEach(track => track.stop());
        const audio = new Blob(speechChunksRef.current, { type: recorder.mimeType || "audio/webm" });
        if (!audio.size) { setSpeechError("没有录到声音，请再试一次。"); return; }
        void uploadSpeechRecording(audio, speechTargetRef.current);
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setSpeechListening(true);
      speechTimerRef.current = window.setTimeout(() => { if (recorder.state === "recording") recorder.stop(); }, 30000);
    } catch (error) {
      setSpeechError(error instanceof DOMException && error.name === "NotAllowedError" ? "麦克风权限未开启，请在浏览器设置中允许使用麦克风。" : "无法启动麦克风，请检查权限后重试。");
    }
  }

  function updateSelectedAnswer(value: string) {
    if (value !== selected) {
      activeSubmissionIdRef.current = "";
      setActiveSubmissionId("");
    }
    setSelected(value);
  }

  async function submit(answerOverride?: string, speechEvidenceToken?: string) {
    const answer = answerOverride ?? selected;
    const proofToken = speechEvidenceToken || activeSpeechEvidenceTokenRef.current;
    if (!task || !answer || submission || submitting || lessonSubmissionInFlightRef.current) return;
    lessonSubmissionInFlightRef.current = true;
    const requestId = activeSubmissionIdRef.current || activeSubmissionId || Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, "0")).join("");
    if (!activeSubmissionIdRef.current) {
      activeSubmissionIdRef.current = requestId;
      setActiveSubmissionId(requestId);
    }
    setSubmitting(true); setLessonError("");
    try {
      const response = await fetch(`/api/learning/scenarios/${scenario!.id}/tasks/${task.id}/submit`, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify({ answer, submission_id: requestId, ...(proofToken ? { speech_evidence_token: proofToken } : {}) })
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(body.detail || "提交失败，请重试");
      setSubmission(body as Submission);
      activeSpeechEvidenceTokenRef.current = "";
      activeSubmissionIdRef.current = "";
      setActiveSubmissionId("");
      const headers = { Authorization: "Bearer " + token };
      const [refreshed, planResponse, skillsResponse, weakPointsResponse] = await Promise.all([
        fetch("/api/learning/overview", { headers }).catch(() => null),
        fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers }).catch(() => null),
        fetch("/api/learning/skills", { headers }).catch(() => null),
        fetch("/api/learning/weak-points", { headers }).catch(() => null),
      ]);
      if (refreshed?.ok) setOverview(await refreshed.json() as Overview);
      if (planResponse?.ok) setStudyPlan(await planResponse.json() as StudyPlan);
      if (skillsResponse?.ok) setSkillProgress((await skillsResponse.json()).skills ?? []);
      if (weakPointsResponse?.ok) setWeakPoints(await weakPointsResponse.json() as WeakPointSummary);
    } catch (error) {
      setLessonError(error instanceof Error ? error.message : "提交失败，请检查网络");
    } finally {
      lessonSubmissionInFlightRef.current = false;
      setSubmitting(false);
    }
  }

  function next() {
    if (taskIndex < tasks.length - 1) {
      setTaskIndex(value => value + 1); setSelected(""); setSubmission(null); activeSubmissionIdRef.current = ""; setActiveSubmissionId(""); setShowHint(false); setShowChineseHelp(false);
    } else {
      setTab("growth"); setTaskIndex(0); setSelected(""); setSubmission(null); activeSubmissionIdRef.current = ""; setActiveSubmissionId(""); setShowChineseHelp(false);
    }
  }

  if (status === "checking") return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p>正在检查账号与登录状态…</p></section></main>;
  if (status === "unavailable") return <main className="auth-screen"><section className="auth-card"><div className="brand-mark">EJ</div><h1>English Journey</h1><p className="auth-error" role="alert">{authError || "暂时无法连接服务。"}</p><button className="primary-button" onClick={retry}>重新检查服务状态</button><p className="muted-note">已保存的登录信息和学习记录均会保留；不会要求你重置密码。</p></section></main>;
  if (!user) return <AuthScreen />;

  return <div className="journey-app">
    <header className="topbar">
      <div className="brand-mark">EJ</div><div className="brand-copy"><strong>English Journey</strong><span>让英语成为旅程</span></div><div className="top-spacer" />
    </header>

    {tab === "home" && <main className="page home-page home-redesign">
      <section className="home-companion" aria-label="学习陪伴者">
        <div className="home-companion-art">
          {avatarGender === "male" ? (
            <img src="/assets/characters/emma/emma-companion-front.webp" alt="Emma" />
          ) : avatarGender === "female" ? (
            <img src="/assets/characters/leon/leon-companion-front.webp" alt="Leon" />
          ) : (
            <div className="home-companion-loading" aria-label="正在准备陪伴者形象" />
          )}
        </div>
        <div className="home-companion-bubble">
          <span className="home-companion-name">{avatarGender === "male" ? "Emma" : avatarGender === "female" ? "Leon" : "English Journey"}</span>
          <p>准备好了吗？<br />我们一起开始学习。</p>
        </div>
      </section>

      <section className="task-card home-next-step-card"><div className="task-top"><span className="pill">Emma · 今日建议</span><span className="task-count">{hasDiagnostic ? "动态学习" : "学习起点"}</span></div><h2>{!hasDiagnostic ? "先了解你的英语起点" : reviewWords.length > 0 ? `先回顾 ${reviewWords.length} 个到期词汇` : studyPlan?.focus_skill_zh ? `今天重点巩固：${studyPlan.focus_skill_zh}` : "继续今天的情境学习"}</h2><p className="task-chinese">{!hasDiagnostic ? "完成多维度起点诊断，Emma 才能为你安排合适的学习内容。" : reviewWords.length > 0 ? "这些词曾经查过或还不够稳定。先主动回忆，再查看释义并记录掌握情况。" : studyPlan?.explanation_zh || "进入一个真实情境，在交流中继续积累英语能力。"}</p>{lessonError && <p className="auth-error" role="alert">{lessonError}</p>}<button type="button" className="primary-button" onClick={() => !hasDiagnostic ? setTab("diagnostic") : reviewWords.length > 0 ? setTab("growth") : startLesson()}>{!hasDiagnostic ? "开始起点诊断" : reviewWords.length > 0 ? "开始今日复习" : scenario ? "继续情境学习" : "重新加载学习内容"} <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></section>

      <button type="button" className="home-library-card" aria-label="进入学院图书馆学习" onClick={() => hasDiagnostic ? startScenario("cambridge-library-01") : setTab("diagnostic")}>
        <img className="home-library-background" src="/assets/scenes/cambridge-library.svg" alt="" onError={event => { event.currentTarget.style.display = "none"; }} />
        <div className="home-library-overlay" />
        <div className="home-library-content">
          <p className="eyebrow">CAMBRIDGE COLLEGE</p>
          <h1>学院图书馆</h1>
          <p>走进校园，开始今天的英语旅程。</p>
        </div>
      </button>

      <section className="home-scenes" aria-label="更多校园学习场景">
        <div className="home-scenes-heading">
          <div>
            <p className="eyebrow">CAMPUS LIFE</p>
            <h2>探索更多校园生活</h2>
          </div>
          <span>更多学习场景</span>
        </div>
        <div className="home-scenes-grid">
          <button type="button" className="home-scene-card home-scene-cafe" onClick={() => hasDiagnostic ? startScenario("cambridge-cafe-01") : setTab("diagnostic")} aria-label="进入学院咖啡馆学习">
            <img className="home-scene-image" src="/assets/scenes/cambridge-cafe.svg" alt="剑桥学院咖啡馆室内场景" />
            <div className="home-scene-copy">
              <p>MEET & CHAT</p>
              <h3>学院咖啡馆</h3>
              <span>点单、聊天，认识新朋友</span>
              <strong className="home-scene-cta">进入学习 <span aria-hidden="true">→</span></strong>
            </div>
          </button>
          <button type="button" className="home-scene-card home-scene-classroom" onClick={() => hasDiagnostic ? startScenario("cambridge-classroom-01") : setTab("diagnostic")} aria-label="进入学院教室学习">
            <img className="home-scene-image" src="/assets/scenes/cambridge-classroom.svg" alt="剑桥学院教室场景" />
            <div className="home-scene-copy">
              <p>LEARN TOGETHER</p>
              <h3>学院教室</h3>
              <span>课堂交流，表达自己的想法</span>
              <strong className="home-scene-cta">进入学习 <span aria-hidden="true">→</span></strong>
            </div>
          </button>
          <button type="button" className="home-scene-card home-scene-campus" onClick={() => hasDiagnostic ? startScenario("cambridge-campus-01") : setTab("diagnostic")} aria-label="进入剑桥校园学习">
            <img className="home-scene-image" src="/assets/scenes/cambridge-campus.svg" alt="剑桥学院庭院与校园场景" />
            <div className="home-scene-copy">
              <p>EXPLORE CAMBRIDGE</p>
              <h3>剑桥校园</h3>
              <span>问路、漫步，体验校园日常</span>
              <strong className="home-scene-cta">进入学习 <span aria-hidden="true">→</span></strong>
            </div>
          </button>
          <article className="home-scene-card home-scene-coming" aria-label="学院社团，敬请期待">
            <div className="home-scene-coming-art" aria-hidden="true"><span>✦</span></div>
            <div className="home-scene-copy">
              <p>COMING SOON</p>
              <h3>学院社团</h3>
              <span>社团活动、兴趣交流与校园新朋友</span>
              <strong className="home-scene-coming-label">敬请期待</strong>
            </div>
          </article>
        </div>
      </section>
    </main>}

    {tab === "diagnostic" && <Diagnostic token={token} onBack={(completed) => { if (completed) {
      setHasDiagnostic(true);
      const headers = { Authorization: "Bearer " + token };
      fetch("/api/learning/plan?timezone_offset_minutes=" + new Date().getTimezoneOffset(), { headers }).then(response => response.ok ? response.json() : null).then(value => { if (value) setStudyPlan(value as StudyPlan); }).catch(() => {});
      // Returning to Home triggers the guarded, fingerprint-checked scenario loader.
    } setTab("home"); }} />}

    {tab === "learn" && <main className="page lesson-page">
      <div className="lesson-heading"><button className="back-button" onClick={() => setTab("home")} aria-label="返回首页"><span className="ui-icon ui-icon-back" aria-hidden="true" /></button><div><span className="eyebrow">情境学习 · CAMBRIDGE</span><strong>{scenario?.title ?? "今日情境"}</strong></div><span className="task-count">{task ? taskIndex + 1 : 0} / {tasks.length}</span></div>
      <div className="lesson-progress"><i style={{ width: (tasks.length ? ((taskIndex + (submission ? 1 : 0)) / tasks.length * 100) : 0) + "%" }} /></div>
      {scenario?.scene_image && <section className="lesson-scene-cover">
        <img src={scenario.scene_image} alt={scenario.location_zh || scenario.title} onError={event => { event.currentTarget.style.display = "none"; }} />
        <div className="lesson-scene-cover-copy"><span>{scenario.location_zh || "CAMBRIDGE"}</span><h2>{scenario.episode_title || scenario.title}</h2><p>{scenario.story_goal_zh || scenario.summary}</p></div>
      </section>}
      <section className="dialogue-scene"><div className="scene-topline"><span>{scenario?.location_zh || ("CAMBRIDGE · " + (scenario?.title ?? "情境对话"))}</span><span>第 {taskIndex + 1} 段互动</span></div>
        {currentDialogue.map((line, index) => line.speaker === (storyProtagonist ?? "leon") ? (
          <div className="dialogue-row learner-row" key={index}><div className="bubble-wrap"><span className="speaker">我</span><div className="speech-bubble learner-bubble"><p>{renderWordText(line.text, line.text, line.translation_zh, storyProtagonist === "emma" ? "emma" : "leon")}</p><div className="dialogue-actions"><button className="text-button" onClick={() => speakEnglish(line.text, storyProtagonist === "emma" ? "emma" : "leon")}>▶ 听一听</button><button className="text-button" aria-expanded={!!dialogueTranslations[index]} onClick={() => setDialogueTranslations(previous => ({...previous, [index]: !previous[index]}))}>{dialogueTranslations[index] ? "收起翻译" : "显示翻译"}</button></div>{dialogueTranslations[index] && <small className="dialogue-translation">{line.translation_zh}</small>}</div></div><img className="dialogue-portrait" src={storyProtagonist === "emma" ? "/assets/characters/emma/emma-companion-front.webp" : "/assets/characters/leon/leon-companion-front.webp"} alt={storyProtagonist === "emma" ? "Emma 正面半身像" : "Leon 正面半身像"} /></div>
        ) : line.speaker === "emma" ? (
          <div className="dialogue-row npc-row" key={index}><img className="dialogue-portrait" src="/assets/characters/emma/emma-companion-front.webp" alt="Emma 正面半身像" /><div className="bubble-wrap"><span className="speaker">EMMA</span><div className="speech-bubble npc-bubble"><p>{renderWordText(line.text, line.text, line.translation_zh, "emma")}</p><div className="dialogue-actions"><button className="text-button" onClick={() => speakEnglish(line.text, "emma")}>▶ 听 Emma 说</button><button className="text-button" aria-expanded={!!dialogueTranslations[index]} onClick={() => setDialogueTranslations(previous => ({...previous, [index]: !previous[index]}))}>{dialogueTranslations[index] ? "收起翻译" : "显示翻译"}</button></div>{dialogueTranslations[index] && <small className="dialogue-translation">{line.translation_zh}</small>}</div></div></div>
        ) : line.speaker === "leon" ? (
          <div className="dialogue-row npc-row" key={index}><img className="dialogue-portrait" src="/assets/characters/leon/leon-companion-front.webp" alt="Leon 正面半身像" /><div className="bubble-wrap"><span className="speaker">LEON</span><div className="speech-bubble npc-bubble"><p>{renderWordText(line.text, line.text, line.translation_zh, "leon")}</p><div className="dialogue-actions"><button className="text-button" onClick={() => speakEnglish(line.text, "leon")}>▶ 听 Leon 说</button><button className="text-button" aria-expanded={!!dialogueTranslations[index]} onClick={() => setDialogueTranslations(previous => ({...previous, [index]: !previous[index]}))}>{dialogueTranslations[index] ? "收起翻译" : "显示翻译"}</button></div>{dialogueTranslations[index] && <small className="dialogue-translation">{line.translation_zh}</small>}</div></div></div>
        ) : (
          <div className="dialogue-row npc-row" key={index}><div className="npc-avatar" aria-hidden="true">{(line.speaker_name || "访").slice(0, 1)}</div><div className="bubble-wrap"><span className="speaker">{line.speaker_name || "校园人物"}{line.speaker_role_zh ? " · " + line.speaker_role_zh : ""}</span><div className="speech-bubble npc-bubble"><p>{renderWordText(line.text, line.text, line.translation_zh, line.speaker === "venus" ? "venus" : line.speaker === "clara" ? "clara" : undefined)}</p><div className="dialogue-actions"><button className="text-button" onClick={() => speakEnglish(line.text, line.speaker === "venus" ? "venus" : line.speaker === "clara" ? "clara" : undefined)}>▶ 听一听</button><button className="text-button" aria-expanded={!!dialogueTranslations[index]} onClick={() => setDialogueTranslations(previous => ({...previous, [index]: !previous[index]}))}>{dialogueTranslations[index] ? "收起翻译" : "显示翻译"}</button></div>{dialogueTranslations[index] && <small className="dialogue-translation">{line.translation_zh}</small>}</div></div></div>
        ))}
      </section>
      <section className="task-card">
        {task ? <><div className="task-top"><span className="task-kind">{task.kind === "single_choice" ? "互动选择" : task.kind}</span><div className="task-tools"><button className="hint-button" aria-expanded={showHint} onClick={() => setShowHint(value => !value)}><span className="ui-icon ui-icon-expand" aria-hidden="true" />{showHint ? "收起提示" : "给我一点提示"}</button><button className="hint-button" onClick={() => setShowChineseHelp(value => !value)}>{showChineseHelp ? "隐藏中文辅助" : "需要中文辅助？"}</button></div></div>
          <h2>{renderWordText(task.prompt, task.prompt, task.instruction_zh)}</h2>{showChineseHelp && <p className="task-chinese chinese-help">{task.instruction_zh}</p>}{task.skill === "listening" && <><button className="text-button" onClick={() => void playListeningTaskAudio()}>▶ 听一听</button>{speechError && <p className="auth-error" role="alert">{speechError}</p>}</>}
          {showHint && <div className="hint-panel">先读懂情境，再选择你在真实交流中会说的表达。</div>}
          {task.kind === "short_text" ? <label className="writing-answer"><span>你的英文表达</span><textarea value={selected} onChange={event => updateSelectedAnswer(event.target.value)} placeholder="在这里输入你的英文句子…" rows={3} disabled={Boolean(submission) || submitting} /></label> : task.kind === "spoken_response" ? <div className="spoken-response"><p className="task-chinese">点击一次开始说英语，再点击一次结束录音。系统会自动识别并提交。</p><button type="button" className={"primary-button speech-record-button" + (speechListening ? " is-recording" : "")} onClick={() => startSpeechInput()} disabled={speechProcessing || Boolean(submission) || submitting}><span aria-hidden="true">{speechProcessing ? "…" : speechListening ? "■" : "🎙"}</span>{speechProcessing ? "正在识别并提交…" : speechListening ? "结束录音并提交" : "准备好，开始说英语"}</button>{speechListening && <p className="selection-note" role="status">正在录音…说完后再点一次按钮。</p>}{selected && <label className="writing-answer"><span>本次识别结果</span><textarea value={selected} readOnly rows={3} /></label>}{speechError && <p className="auth-error" role="alert">{speechError}</p>}<p className="muted-note">录音在本机识别，不使用付费云端语音服务。识别失败时，请重新录音；手动输入不会被当作口语证据。</p></div> : <div className="answer-list">{(task.options ?? []).map((option, index) => <button key={option.id} className={"answer-option" + (selected === option.id ? " selected" : "") + (submission && option.id === submission.correct_option_id ? " answer-correct" : "") + (submission && selected === option.id && !isCorrect ? " answer-wrong" : "")} onClick={() => !submission && updateSelectedAnswer(option.id)} disabled={Boolean(submission) || submitting}><span className="option-letter">{String.fromCharCode(65 + index)}</span><span>{option.text}</span>{submission && option.id === submission.correct_option_id && <span className="answer-mark">✓</span>}</button>)}</div>}
          {selected && !submission && <p className="selection-note" role="status">已选择一个答案。点击「确认答案」，Emma 会告诉你结果。</p>}{submission && <div className={"feedback " + (submission.needs_review ? "" : isCorrect ? "feedback-good" : "feedback-retry")} role="status"><strong>{submission.needs_review ? "这次先不评分" : isCorrect ? "回答正确，做得好！" : "这次没有选对，看看正确表达，再试着记住它。"}</strong><p>{submission.feedback_zh}</p></div>}
          <button className="primary-button task-submit" onClick={submission ? next : () => submit()} disabled={!selected || submitting}>{submitting ? "正在提交…" : submission ? (taskIndex === tasks.length - 1 ? "完成本次情境" : <><span className="ui-icon ui-icon-next" aria-hidden="true" />继续下一步</>) : <><span className="ui-icon ui-icon-confirm" aria-hidden="true" />确认答案</>}</button>
        </> : <p className="task-chinese">{lessonError || "正在加载学习内容…"}</p>}
        {lessonError && <p className="auth-error" role="alert">{lessonError}</p>}
      </section>
      {lookup && createPortal(<div className="lookup-backdrop" onClick={() => setLookup(null)}><section className="lookup-card" role="dialog" aria-modal="true" aria-label={`${lookup.word} 单词释义`} onClick={event => event.stopPropagation()}><h2>{lookup.word}</h2><div className="lookup-pronunciation"><p className="phonetic">{lookup.phonetic || "发音信息暂未收录"}</p><button type="button" className="lookup-speak-button" onClick={() => speakEnglish(lookup.word, lookup.speaker)} aria-label={`播放 ${lookup.word} 的发音`}>▶ 听发音</button></div><section className="lookup-definition"><strong>中文释义</strong><p className="lookup-meaning" aria-live="polite">{lookup.meaning}</p></section>{lookup.part_of_speech && <p className="lookup-pos">词性：{lookup.part_of_speech}</p>}{lookup.part_of_speech === "暂未收录" ? <><p className="lookup-note">这个单词暂未收录经过核对的离线释义，暂不提供猜测性释义。</p></> : <><section className="lookup-usage"><strong>怎么用</strong><p>{lookup.usage || "结合当前句子理解这个词的意思和用法。"}</p></section>{lookup.example && <section className="lookup-example"><strong>例句</strong><p>{lookup.example}</p><p className="lookup-example-zh">{lookup.example_zh}</p></section>}</>}</section></div>, document.body)}
    </main>}

    {tab === "growth" && <main className="page simple-page"><p className="eyebrow">YOUR GROWTH</p><h1>每一次练习，都是进步。</h1>
      {growthSummary && <section className="task-card growth-time-card"><div className="task-top"><span className="pill">真实学习时长</span><span className="task-count">前台有效会话</span></div><div className="growth-time-grid"><div><small>今天</small><strong>{growthSummary.today_minutes.toFixed(1)} 分钟</strong><span>目标 {growthSummary.daily_goal_minutes} 分钟</span><div className="progress-track"><i style={{width: growthSummary.goal_progress_percent + "%"}} /></div></div><div><small>最近 7 天</small><strong>{growthSummary.last_7_days_minutes.toFixed(1)} 分钟</strong><span>学习 {growthSummary.active_days_7} 天 · {growthSummary.session_count_7} 次有效会话</span><small>{growthSummary.study_time_trend_zh}</small></div><div><small>最近 30 天</small><strong>{growthSummary.last_30_days_minutes.toFixed(1)} 分钟</strong><span>只累计实际学习或专项练习</span></div></div><h3>最近 7 天</h3><div className="growth-bars" role="img" aria-label="最近七天每日有效学习时长柱状图">{growthSummary.daily.slice(-7).map(item=><div className="growth-bar-column" key={item.date}><span>{item.minutes.toFixed(0)}′</span><div className="growth-bar-track"><i style={{height: Math.max(3, item.minutes / growthMaxMinutes * 100) + "%"}} /></div><small>{item.date.slice(5)}</small></div>)}</div><p className="muted-note">{growthSummary.note_zh}</p>{studyTimeError && <p className="auth-error" role="alert">{studyTimeError}</p>}</section>}
      {!growthSummary && <p className={growthLoadError ? "auth-error" : "task-chinese"} role={growthLoadError ? "alert" : undefined}>{growthLoadError || "正在整理真实学习时长与成长趋势…"}</p>}{studyTimeError && <p className="auth-error" role="alert">{studyTimeError}</p>}
      {studyPlan && <section className="task-card"><span className="pill">你的动态学习路线</span><h2>{studyPlan.has_diagnostic ? `今天重点：${studyPlan.focus_skill_zh || "综合练习"}` : "先完成英语起点诊断"}</h2><p className="task-chinese">{studyPlan.explanation_zh || "系统正在根据学习证据安排今天的内容。"}</p>{studyPlan.has_diagnostic && <div className="answer-list">{studyPlan.daily_blocks.map((block,index)=><div className="setting-card" key={index}><div><strong>{block.focus}</strong><span>{block.skills.map(skill=>(skillLabels[skill] || skill)).join(" · ")}</span></div><div className="plan-block-action"><strong>{block.minutes} 分钟</strong><button type="button" className="text-button" onClick={() => startPlanBlock(block)}>开始这一项</button></div></div>)}</div>}{studyPlan.has_diagnostic && studyPlan.daily_blocks.length === 0 && <p className="task-chinese">{studyPlan.review_due_count ? `今日时间目标已完成，仍有 ${studyPlan.review_due_count} 个到期词可选择复习。` : "今天的学习时间目标已经完成，可以自由选择感兴趣的情境继续探索。"}</p>}{studyPlan.has_diagnostic && studyPlan.priority_skills.length > 0 && <><h3>当前观察重点</h3><div className="answer-list">{studyPlan.priority_skills.slice(0,3).map(item=><div className="setting-card" key={item.skill}><div><strong>{item.label_zh}</strong><span>{item.basis} · 有效练习 {item.evidence_count} 次</span></div><strong>{item.estimated_accuracy}%</strong></div>)}</div></>}{studyPlan.has_diagnostic && <p className="muted-note">今天已学习 {Math.floor((studyPlan.study_minutes_today ?? 0) * 10) / 10} 分钟 · 今日建议还需 {studyPlan.remaining_minutes_today ?? studyPlan.daily_goal_minutes} 分钟 · {studyPlan.next_step_zh}</p>}<p className="muted-note">{studyPlan.note_zh}</p></section>}
      {voiceEngineStatus && <section className="task-card voice-engine-card"><div className="task-top"><span className="pill">四位校园人物 · 个性化语音</span><span className="task-count">{voiceEngineStatus.ready ? "本地神经语音" : "设备语音备用"}</span></div><h2>人物声音</h2><p className="task-chinese">{voiceEngineStatus.message_zh}</p><div className="answer-list">{Object.entries(voiceEngineStatus.characters).map(([character,profile])=><div className="setting-card" key={character}><div><strong>{({leon:"Leon",emma:"Emma",venus:"Venus",clara:"Clara"} as Record<string,string>)[character] || character}</strong><span>{profile.label_zh}</span></div><small>{profile.voice_id}</small></div>)}</div>{!voiceEngineStatus.ready && <p className="muted-note">在 Mac 安装一次即可离线使用：<code>bash backend/scripts/install_local_tts.sh</code>。模型不会上传到云端。</p>}</section>}
      {growthSummary && <section className="task-card"><div className="task-top"><span className="pill">能力成长趋势</span><span className="task-count">近 4 周 · 有效证据</span></div><h2>哪些能力正在变化？</h2>{growthSummary.skill_trends.length > 0 ? <><div className="answer-list">{growthSummary.skill_trends.map(item=><article className="setting-card" key={item.skill}><div><strong>{item.skill_zh}</strong><span>{item.trend_zh} · {item.points.map(point=>point.accuracy + "%").join(" → ")}</span><small>{item.points.map(point=>point.attempts).join(" / ")} 次有效练习</small></div><strong>{item.change_percentage_points === null ? "继续观察" : (item.change_percentage_points > 0 ? "+" : "") + item.change_percentage_points + "pp"}</strong></article>)}</div><p className="muted-note">每周至少有三次可验证练习才显示该周表现；只有连续两周都有足够证据，才判断提升或回落，否则继续观察。</p></> : <p className="task-chinese">目前还没有足够的连续有效练习证据形成趋势。继续完成不同情境和专项练习，系统会逐步建立七项能力的成长曲线。</p>}</section>}
      <section className="progress-card"><div className="progress-ring" style={{ "--progress": progress + "%" } as CSSProperties}><span>{progress}%</span></div><div><strong>故事情境学习记录</strong><p>已完成 {completedCount} 个互动任务 · 正确 {overview?.correct_tasks ?? 0} 次</p><div className="progress-track"><i style={{ width: progress + "%" }} /></div></div></section>
      <section className="task-card growth-skill-overview"><div className="task-top"><span className="pill">七项能力 · 独立评估</span><span className="task-count">真实证据</span></div><h2>我的英语能力地图</h2><p className="task-chinese">每项能力分别观察，不用单一总分掩盖薄弱环节。证据不足时会如实显示待评估。</p>{skillProgress.length > 0 ? <div className="answer-list">{skillProgress.map(item => <article className="setting-card" key={item.skill}><div><strong>{item.label_zh || skillLabels[item.skill] || item.skill}</strong><span>{item.estimated_level} · {item.status_zh}</span><small>{item.evidence_count} 条学习证据{item.accuracy === null ? " · 暂无可靠准确率" : ` · 当前观察正确率 ${item.accuracy}%`}</small>{item.measurement_note_zh && <small>{item.measurement_note_zh}</small>}{item.accuracy !== null && <div className="progress-track"><i style={{ width: Math.max(0, Math.min(100, item.accuracy)) + "%" }} /></div>}</div></article>)}</div> : <p className="task-chinese">正在整理七项能力的学习证据…</p>}</section>
      {reviewWords.length > 0 && <section className="task-card"><span className="pill">间隔复习 · 到期词汇</span><h2>今天有 {reviewWords.length} 个词需要回顾</h2><p className="task-chinese">先回忆意思，再诚实选择记忆情况。答不出来不会惩罚，只会更早安排下一次复习。</p><div className="answer-list">{reviewWords.slice(0,12).map(item => <article className="setting-card" key={item.word}><div><strong>{item.word}</strong><span>{item.phonetic} · 查询 {item.lookup_count} 次</span><button type="button" className="text-button" onClick={() => setRevealedReviewWord(current => current === item.word ? null : item.word)}>{revealedReviewWord === item.word ? "收起释义" : "回忆后查看释义"}</button>{revealedReviewWord === item.word && <><small>{item.meaning}</small>{item.contexts[0] && <small className="review-context">曾在此处遇到：{item.contexts[0]}</small>}</>}</div><div className="review-actions"><button type="button" className="text-button" disabled={Boolean(reviewActionWord)} onClick={() => gradeReviewWord(item.word, "again")}>{reviewActionWord === item.word ? "保存中…" : "还不熟"}</button><button type="button" className="text-button" disabled={Boolean(reviewActionWord)} onClick={() => gradeReviewWord(item.word, "remember")}>记住了</button></div></article>)}</div></section>}
      <p className="muted-note">专项练习不是孤立刷题：完成后回到新的故事情境，系统再观察你能否自然运用。</p><button className="primary-button" onClick={startLesson} disabled={!scenario}>继续故事情境 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></main>}

    {tab === "practice" && <main className="page simple-page"><p className="eyebrow">PRACTICE STUDIO</p><h1>把学到的，练成自己的。</h1>
      {weakPoints && <section className="task-card"><div className="task-top"><span className="pill">基于可靠学习证据</span><span className="task-count">持续更新</span></div><h2>反复出现的薄弱点</h2>{weakPoints.recurring_errors.length > 0 ? <div className="answer-list">{weakPoints.recurring_errors.map((item,index)=><article className="setting-card" key={item.label_zh + index}><div><strong>{item.domain === "spoken" ? "口语 · " : "写作 · "}{item.label_zh}</strong><span>{item.description_zh}</span><small>已观察 {item.evidence_count} 次 · {item.status_zh}</small>{item.tips.map((tip,tipIndex)=><small key={tipIndex}>{tip}</small>)}</div><button type="button" className="text-button" onClick={() => loadFocusedPractice(item.skill)}>针对性练习 →</button></article>)}</div> : <p className="task-chinese">目前还没有足够重复的可靠错误证据。系统不会因为一次答错或语音识别不确定，就把它列为长期薄弱点。</p>}{weakPoints.watching.length > 0 && <div className="muted-note"><strong>继续观察</strong>{weakPoints.watching.map((item,index)=><p key={item.label_zh + index}>{item.domain === "spoken" ? "口语" : "写作"} · {item.label_zh}（目前 1 次可靠记录）</p>)}<p>等出现独立重复证据后，再安排重点强化。</p></div>}<p className="muted-note">{weakPoints.note_zh}</p></section>}
      <section className="task-card skill-practice-section"><div className="task-top"><span className="pill">七项能力 · 独立成长</span><span className="task-count">专项强化</span></div><h2>今天想加强哪一项？</h2><p className="task-chinese">系统会根据每项能力自己的练习证据调整难度。证据不足时先从基础开始。</p>
        <div className="skill-grid">{["vocabulary","grammar","listening","speaking","reading","writing","pronunciation"].map(skill => { const item = skillProgress.find(entry => entry.skill === skill); return <button key={skill} className={"skill-tile" + (focusedSkill === skill ? " selected" : "")} onClick={() => loadFocusedPractice(skill)}><strong>{skillLabels[skill]}</strong><span>{item?.estimated_level ?? "待评估"}</span><small>{item?.status_zh ?? "等待练习证据"}</small></button>; })}</div>
        {focusedLoading && <p className="task-chinese">Emma 正在准备这项专项练习…</p>}
        {focusedError && <p className="auth-error" role="alert">{focusedError}</p>}
        {focusedPractice && <div className="focused-practice"><div className="task-top"><span className="task-kind">{focusedPractice.skill_zh}专项</span><span className="task-count">{focusedPractice.level}</span></div><h3>{focusedPractice.item.prompt}</h3>{focusedPractice.focus_reason_zh && <p className="muted-note">{focusedPractice.focus_reason_zh}</p>}{focusedPractice.mastery.measurement_note_zh && <p className="muted-note">{focusedPractice.mastery.measurement_note_zh}</p>}
          {focusedPractice.skill === "listening" && <button className="text-button" onClick={() => void playFocusedListeningAudio()}>▶ 听一听</button>}{focusedPractice.skill !== "listening" && focusedPractice.item.audio_text && <button className="text-button" onClick={() => speakEnglish(focusedPractice.item.audio_text!)}>▶ 听一听</button>}
          {focusedPractice.item.kind === "write_text" ? <textarea className="focused-textarea" value={focusedAnswer} onChange={event => { if (event.target.value !== focusedAnswer) focusedSubmissionIdRef.current = ""; setFocusedAnswer(event.target.value); }} placeholder="用英文写下你的表达…" disabled={Boolean(focusedResult)} /> : ["speak_response", "repeat"].includes(focusedPractice.item.kind) ? <div className="focused-speaking"><button type="button" className={"primary-button speech-record-button" + (speechListening ? " is-recording" : "")} onClick={() => startSpeechInput("practice")} disabled={speechProcessing || Boolean(focusedResult) || focusedLoading}><span aria-hidden="true">{speechProcessing ? "…" : speechListening ? "■" : "🎙"}</span>{speechProcessing ? "正在识别并分析发音…" : speechListening ? "结束录音并提交" : "准备好，开始说英语"}</button>{speechListening && <p className="selection-note" role="status">正在录音…说完后再点一次按钮。</p>}{speechError && !focusedAnswer && <label className="writing-answer"><span>识别失败，可手动输入查看文字反馈（不计入口语或发音评估）</span><textarea value={focusedAnswer} onChange={event => { if (event.target.value !== focusedAnswer) focusedSubmissionIdRef.current = ""; setFocusedAnswer(event.target.value); }} placeholder="输入你刚才说的英文…" rows={3} /></label>}{speechError && <p className="auth-error" role="alert">{speechError}</p>}<p className="muted-note">录音会在本机转写；有明确对照句时才分析音素。开放表达不会被硬判发音分数。</p></div> : <div className="answer-list">{(focusedPractice.item.options ?? []).map(option => <button key={option} aria-pressed={focusedAnswer === option} className={"answer-option" + (focusedAnswer === option ? " selected" : "")} onClick={() => { if (!focusedResult && focusedAnswer !== option) focusedSubmissionIdRef.current = ""; if (!focusedResult) setFocusedAnswer(option); }} disabled={Boolean(focusedResult)}>{option}</button>)}</div>}{focusedAnswer && !focusedResult && <p className="selection-note" role="status">已记录你的选择。提交后，Emma 会给出结果和解释。</p>}
          {focusedResult?.transcript && <p className="speech-transcript">我听到你说：<strong>{focusedResult.transcript}</strong></p>}{focusedResult && <div className={"feedback " + (focusedResult.needs_review ? "" : focusedResult.correct ? "feedback-good" : "feedback-retry")} role="status"><strong>{focusedResult.needs_review ? "这次先不评分" : focusedResult.correct ? "这一步完成得不错！" : "这次没有选对，别着急。"}</strong><p>{focusedResult.feedback_zh}</p>{!focusedResult.correct && !focusedResult.needs_review && focusedResult.correct_answer && <p className="answer-reveal"><strong>参考表达：</strong>{focusedResult.correct_answer}</p>}<p>{focusedResult.next_step_zh}</p></div>}{focusedResult?.pronunciation && <div className="pronunciation-report"><div className="pronunciation-report-heading"><strong>Emma 的发音检查</strong><span>{focusedResult.pronunciation.reliable ? "分析完成" : focusedResult.pronunciation.available ? "需要重新录音" : "暂不可用"}</span></div><p>{focusedResult.pronunciation.feedback_zh}</p>{focusedResult.pronunciation.reliable && focusedResult.pronunciation.issues.map((issue, index) => <div className="pronunciation-issue" key={`${issue.word}-${index}`}><div><strong>{issue.word}</strong><span>目标 /{issue.expected_phone || issue.expected}/ · 听到 /{issue.heard_phone || issue.actual || "未清晰识别"}/</span></div><p>{issue.tip_zh}</p><button className="text-button" type="button" onClick={() => speakEnglish(issue.word)}>▶ 听正确发音</button></div>)}</div>}
          <button className="primary-button task-submit" onClick={focusedResult ? (focusedResult.correct || focusedResult.needs_review ? returnToStoryAfterPractice : () => { focusedSubmissionIdRef.current = ""; setFocusedResult(null); setFocusedAnswer(""); }) : () => submitFocusedPractice()} disabled={focusedLoading || (!focusedResult && !focusedAnswer)}>{focusedLoading ? "正在提交…" : focusedResult ? (focusedResult.correct || focusedResult.needs_review ? <><span className="ui-icon ui-icon-next" aria-hidden="true" />继续下一步</> : "再试一次") : <><span className="ui-icon ui-icon-confirm" aria-hidden="true" />提交专项练习</>}</button>
          {focusedResult?.correct && focusedResult.pronunciation?.reliable && focusedResult.pronunciation.issues.length > 0 && <button type="button" className="text-button" onClick={() => { focusedSubmissionIdRef.current = ""; setFocusedResult(null); setFocusedAnswer(""); }}>再练一次发音</button>}
        </div>}
      </section>
    </main>}

    {tab === "me" && <main className="page simple-page my-page">
      <div className="my-page-heading"><div><p className="eyebrow">MY ENGLISH JOURNEY</p><h1>我的旅程</h1><p>管理个人资料、学习习惯与账号设置。</p></div><span className="my-page-seal">EJ</span></div>
      <section className="my-profile-hero my-profile-hero-combined">
        <div className="my-profile-identity">
          <div className="my-profile-avatar">{avatarGender && <img src={avatarGender === "male" ? "/assets/leon-nav-avatar-front.jpg" : "/assets/emma-nav-avatar-front.jpg"} alt={avatarGender === "male" ? "Leon" : "Emma"} />}</div>
          <div className="my-profile-copy"><span className="my-profile-kicker">YOUR CAMPUS ID</span><h2>{user.username}</h2><p>{user.role === "super_admin" ? "超级管理员" : user.role === "admin" ? "管理员" : "学习者"} · {storyProtagonist ? (storyProtagonist === "leon" ? "Leon 故事线" : "Emma 故事线") : "尚未确认故事身份"}</p></div>
          {storyProtagonist ? <span className="my-profile-status">身份已确认</span> : <button type="button" className="my-profile-status my-identity-setup-button" onClick={() => { setIdentityPromptDismissed(false); setProtagonistChoice(null); setProtagonistConfirm(false); setProtagonistError(""); }}>确认故事身份</button>}
        </div>
        <div className="my-profile-security">
          <div className="my-profile-security-heading"><strong>账号与安全</strong><span>● 已登录</span></div>
          <div className="my-profile-security-actions">
            <button className="security-action-button" type="button" aria-expanded={passwordFormOpen} onClick={() => { setPasswordFormOpen(value => !value); setPasswordError(""); }}>{passwordFormOpen ? "收起修改密码" : "修改密码"}</button>
            <button className="security-action-button logout-button" type="button" onClick={() => setLogoutConfirmOpen(true)}>退出登录</button>
          </div>
          {passwordFormOpen && <section className="password-card my-password-card"><h2>修改登录密码</h2><p>请先输入当前密码，再设置至少 10 位的新密码。修改成功后需要重新登录。</p><form onSubmit={handleChangePassword}><label>当前密码<input type="password" value={currentPassword} onChange={event => setCurrentPassword(event.target.value)} autoComplete="current-password" required /></label><label>新密码<input type="password" value={newPassword} onChange={event => setNewPassword(event.target.value)} autoComplete="new-password" minLength={10} required /></label><label>再次输入新密码<input type="password" value={confirmNewPassword} onChange={event => setConfirmNewPassword(event.target.value)} autoComplete="new-password" minLength={10} required /></label>{passwordError && <p className="auth-error" role="alert">{passwordError}</p>}<button className="primary-button" disabled={passwordLoading}>{passwordLoading ? "正在修改…" : "确认修改密码"}</button></form></section>}
        </div>
      </section>
      <section className="my-section" id="my-learning-settings">
        <div className="my-section-heading"><div><span className="my-section-number">01</span><div><h2>学习偏好</h2><p>设置适合自己的每日学习节奏</p></div></div></div>
        <div className="my-preference-card"><div className="my-preference-copy"><span className="my-preference-symbol">◷</span><div><strong>每日学习目标</strong><p>让每天的练习保持稳定、可持续</p></div></div><select value={goalMinutes} disabled={preferenceSaving} onChange={event => saveDailyGoal(Number(event.target.value))}><option value={30}>30 分钟</option><option value={45}>45 分钟</option><option value={60}>60 分钟</option><option value={90}>90 分钟</option></select></div>
        <p className="my-helper-note" role="status">{preferenceSaving ? "正在保存每日目标…" : `当前目标：每天 ${goalMinutes} 分钟。你可以随时调整，不影响已有学习记录。`}</p>{preferenceError && <p className="auth-error" role="alert">{preferenceError}</p>}
      </section>
      {user.role === "super_admin" && <section className="my-section my-admin-section">
        <div className="my-section-heading"><div><span className="my-section-number">02</span><div><h2>管理中心</h2><p>仅超级管理员可见的开发与账号管理工具</p></div></div><span className="my-admin-tag">ADMIN</span></div>
        <div className="my-menu-card">
          <button className="my-menu-row my-menu-button" type="button" onClick={() => { setAdminPreviewGender(null); setAdminPreviewOpen(true); }}><span className="my-menu-icon">◇</span><div><strong>开屏动画测试</strong><small>预览 Leon / Emma 两种故事入口</small></div><span className="my-chevron">›</span></button>
          <button className="my-menu-row my-menu-button" type="button" onClick={() => { setAdminSearch(""); setSelectedAdminUserId(null); setAdminDialogOpen(true); }}><span className="my-menu-icon">⚙</span><div><strong>账号与权限管理</strong><small>搜索用户、调整角色、状态与账号安全</small></div><span className="my-chevron">›</span></button>
        </div>
      </section>}
      <p className="my-page-footnote">English Journey · 在剑桥故事中，持续积累每一点进步。</p>
    </main>}

    {user && profilePreferencesLoaded && !storyProtagonist && !identityPromptDismissed && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="protagonist-title"><section className="protagonist-card"><p className="eyebrow">YOUR STORY</p>{!protagonistConfirm ? <><h2 id="protagonist-title">选择你的真实性别</h2><p className="protagonist-description">这项身份会永久保存在账号中，并决定故事主角与校园伙伴；Mac 和 iPhone 会保持一致。</p><div className="protagonist-options"><button type="button" className={"protagonist-option" + (protagonistChoice === "male" ? " selected" : "")} onClick={() => { setProtagonistChoice("male"); setProtagonistError(""); }}><img src="/assets/leon-avatar.jpg" alt="Leon" /><strong>男性</strong><span>Leon 是故事主角，Emma 是伙伴</span></button><button type="button" className={"protagonist-option" + (protagonistChoice === "female" ? " selected" : "")} onClick={() => { setProtagonistChoice("female"); setProtagonistError(""); }}><img src="/assets/emma-avatar.jpg" alt="Emma" /><strong>女性</strong><span>Emma 是故事主角，Leon 是伙伴</span></button></div><button className="primary-button protagonist-action" disabled={!protagonistChoice} onClick={() => setProtagonistConfirm(true)}>确认选择 <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></> : <><h2 id="protagonist-title">确定选择{protagonistChoice === "male" ? "男性" : "女性"}身份吗？</h2><p className="protagonist-description">确认后，真实性别与对应故事主角将永久锁定，之后不能通过个人设置或管理员权限修改。</p><div className="protagonist-confirm-actions"><button className="text-button" onClick={() => setProtagonistConfirm(false)} disabled={protagonistSaving}>返回修改</button><button className="primary-button" onClick={saveStoryProtagonist} disabled={protagonistSaving}>{protagonistSaving ? "正在保存…" : "确定，开始旅程"}</button></div></>}{protagonistError && <p className="auth-error" role="alert">{protagonistError}</p>}<button type="button" className="text-button" onClick={() => { window.localStorage.setItem("english-journey-identity-prompt-dismissed", "1"); setIdentityPromptDismissed(true); }}>稍后再选，先进入软件</button></section></div>}
    {adminPreviewOpen && user?.role === "super_admin" && <div className="protagonist-backdrop" role="dialog" aria-modal="true" aria-labelledby="admin-preview-title"><section className="protagonist-card"><p className="eyebrow">ADMIN TEST</p><h2 id="admin-preview-title">开屏动画测试</h2><p className="protagonist-description">选择临时测试版本。此选择仅保存在当前页面内，不会写入永久身份，也不会影响学习记录或管理员权限。</p><div className="protagonist-options"><button type="button" className={"protagonist-option" + (adminPreviewGender === "male" ? " selected" : "")} onClick={() => setAdminPreviewGender("male")}><img src="/assets/leon-avatar.jpg" alt="Leon" /><strong>Leon 版本</strong><span>男性主角流程</span></button><button type="button" className={"protagonist-option" + (adminPreviewGender === "female" ? " selected" : "")} onClick={() => setAdminPreviewGender("female")}><img src="/assets/emma-avatar.jpg" alt="Emma" /><strong>Emma 版本</strong><span>女性主角流程</span></button></div><p className="muted-note">当前使用剑桥河畔静态占位画面。测试只预览画面，不写入永久身份，也不会影响学习记录。</p><div className="protagonist-confirm-actions"><button className="text-button" type="button" onClick={() => setAdminPreviewOpen(false)}>关闭</button><button className="primary-button" type="button" disabled={!adminPreviewGender} onClick={() => { setAdminPreviewOpen(false); setOpeningPlaceholder(true); }}>预览占位画面</button></div></section></div>}
    {openingPlaceholder && <div className="opening-placeholder-backdrop" role="dialog" aria-modal="true" aria-labelledby="opening-placeholder-title"><img className="opening-placeholder-image" src="/assets/opening/opening-placeholder-cambridge-riverside.webp" alt="剑桥河畔与学院建筑远景" /><div className="opening-placeholder-shade" /><section className="opening-placeholder-content"><p className="eyebrow">YOUR ENGLISH JOURNEY</p><h1 id="opening-placeholder-title">欢迎来到剑桥</h1><p>当前为静态画面预览；正式开屏动画素材尚未接入。</p><button className="primary-button" type="button" onClick={() => { setOpeningPlaceholder(false); setTab("home"); }}>进入 English Journey <span className="ui-icon ui-icon-next" aria-hidden="true" /></button></section></div>}
    {adminDialogOpen && user?.role === "super_admin" && <div className="admin-dialog-backdrop" role="dialog" aria-modal="true" aria-labelledby="admin-dialog-title"><section className="admin-dialog"><button className="lookup-close" type="button" aria-label="关闭" onClick={() => setAdminDialogOpen(false)}>×</button><p className="eyebrow">ACCOUNT MANAGEMENT</p><h2 id="admin-dialog-title">账号与权限管理</h2><p className="admin-dialog-note">搜索或选择一个账号，再执行管理操作。Leon 最高管理员账号不可修改。</p><input className="admin-search" value={adminSearch} onChange={event => setAdminSearch(event.target.value)} placeholder="搜索用户名…" aria-label="搜索用户名" /><select className="admin-user-select" value={selectedAdminUserId ?? ""} onChange={event => setSelectedAdminUserId(event.target.value ? Number(event.target.value) : null)}><option value="">请选择账号</option>{adminUsers.filter(item => item.username.toLowerCase().includes(adminSearch.trim().toLowerCase())).map(item => <option key={item.id} value={item.id}>{item.username} · {item.role === "super_admin" ? "最高管理员" : item.role === "admin" ? "管理员" : "普通用户"} · {item.is_active ? "正常" : "已停用"}</option>)}</select>{adminUsersLoading && <p className="muted-note">正在加载账号列表…</p>}{adminUsersError && <p className="auth-error" role="alert">{adminUsersError}</p>}{selectedAdminUserId !== null && (() => { const item = adminUsers.find(entry => entry.id === selectedAdminUserId); if (!item) return null; return <div className="admin-selected-user"><strong>{item.username}</strong><span>账号 #{item.id} · {item.is_active ? "正常使用" : "已停用"}</span>{item.role === "super_admin" ? <span className="admin-role-owner">最高管理员 · 不可修改</span> : <><label>账号权限<select value={item.role} onChange={event => updateAdminUser(item.id,"role",event.target.value)}><option value="learner">普通用户</option><option value="admin">管理员</option></select></label><button className="admin-status-button" type="button" onClick={() => updateAdminUser(item.id,"status",!item.is_active)}>{item.is_active ? "停用账号" : "恢复账号"}</button><label>重置密码<input type="password" minLength={10} value={adminResetPassword} onChange={event => setAdminResetPassword(event.target.value)} placeholder="输入至少 10 位新密码" /></label><button className="admin-status-button" type="button" onClick={() => runAdminUserAction(item.id,"reset-password",adminResetPassword)}>确认重置密码</button><button className="admin-status-button" type="button" onClick={() => runAdminUserAction(item.id,"revoke-sessions")}>撤销登录会话</button><button className="admin-delete-button" type="button" onClick={() => runAdminUserAction(item.id,"delete")}>删除账号及学习记录</button></>}</div>; })()}{adminActionMessage && <p className="auth-notice" role="status">{adminActionMessage}</p>}<div className="admin-dialog-actions"><button className="text-button" type="button" onClick={() => setAdminDialogOpen(false)}>关闭</button></div></section></div>}
    {logoutConfirmOpen && <div className="admin-dialog-backdrop" role="dialog" aria-modal="true" aria-labelledby="logout-confirm-title"><section className="logout-confirm-card"><h2 id="logout-confirm-title">是否退出</h2><div className="logout-confirm-actions"><button type="button" onClick={handleLogout}>确认退出</button><button type="button" onClick={() => setLogoutConfirmOpen(false)}>取消退出</button></div></section></div>}
    <nav className="bottom-nav" aria-label="主导航"><button className={"nav-image-button nav-learn" + (tab === "home" || tab === "learn" || tab === "diagnostic" ? " active" : "")} onClick={() => setTab("home")} aria-label="首页"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-practice" + (tab === "practice" ? " active" : "")} onClick={() => setTab("practice")} aria-label="练习"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-growth" + (tab === "growth" ? " active" : "")} onClick={() => setTab("growth")} aria-label="成长"><span className="nav-image" aria-hidden="true" /></button><button className={"nav-image-button nav-me" + (tab === "me" ? " active" : "")} onClick={() => setTab("me")} aria-label="我的"><span className="nav-image" aria-hidden="true">{avatarGender && <img src={avatarGender === "male" ? "/assets/leon-nav-avatar-front.jpg" : "/assets/emma-nav-avatar-front.jpg"} alt="" />}</span></button></nav>
  </div>;
}
