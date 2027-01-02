import { test, expect, type Page } from "@playwright/test";

const sceneCases = [
  { id: "cambridge-library-01", label: "进入学院图书馆学习", title: "在学院图书馆", prompt: "Ask the librarian where the history section is.", answer: "Could you tell me where the history section is?", dialogue: "Excuse me, where can I find the history books?", image: "/assets/scenes/cambridge-library.svg" },
  { id: "cambridge-cafe-01", label: "进入学院咖啡馆学习", title: "在剑桥咖啡馆", prompt: "Reply to Emma's invitation to sit by the window.", answer: "Yes, that would be lovely.", dialogue: "Would you like to sit by the window?", image: "/assets/scenes/cambridge-cafe.svg" },
  { id: "cambridge-classroom-01", label: "进入学院教室学习", title: "在学院教室", prompt: "Tell your classmate that you are ready for today's lesson.", answer: "Yes, I'm ready.", dialogue: "Good morning. Are you ready for today's lesson?", image: "/assets/scenes/cambridge-classroom.svg" },
  { id: "cambridge-campus-01", label: "进入剑桥校园学习", title: "漫步剑桥校园", prompt: "Give directions to the college library.", answer: "Go straight ahead and turn left.", dialogue: "Excuse me, where is the college library?", image: "/assets/scenes/cambridge-campus.svg" },
];

async function openAppWithCompletedDiagnostic(page: Page) {
  await page.addInitScript(() => {
    localStorage.setItem("ej_token", "scene-e2e-token");
    localStorage.setItem("english-journey-identity-prompt-dismissed", "1");
    Object.defineProperty(navigator, "mediaDevices", {
      configurable: true,
      value: { getUserMedia: async () => ({ getTracks: () => [{ stop() {} }] }) },
    });
    class TestMediaRecorder {
      static isTypeSupported() { return true; }
      state = "inactive";
      mimeType = "audio/webm";
      ondataavailable: ((event: { data: Blob }) => void) | null = null;
      onstop: (() => void) | null = null;
      onerror: (() => void) | null = null;
      start() { this.state = "recording"; }
      stop() {
        this.state = "inactive";
        this.ondataavailable?.({ data: new Blob(["mock recorded audio"], { type: this.mimeType }) });
        this.onstop?.();
      }
    }
    Object.defineProperty(window, "MediaRecorder", { configurable: true, value: TestMediaRecorder });
  });

  let verifiedAttempts = 0;
  await page.route("**/api/**", async route => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname;
    const json = (body: unknown, status = 200, headers: Record<string, string> = {}) => route.fulfill({
      status,
      headers,
      contentType: "application/json",
      body: JSON.stringify(body),
    });

    if (path === "/api/health") return json({
      app: "English Journey",
      api_fingerprint: "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio",
      required_routes: ["/api/admin/users/{user_id}/reset-password", "/api/learning/scenarios/today"],
    });
    if (path === "/api/auth/me") return json({
      id: 1, username: "Leon", role: "learner", is_active: true,
    });
    if (path === "/api/learning/diagnostic/result") return json({ completed: true, level: "A1" });
    if (path === "/api/profile/preferences" && request.method() === "GET") return json({ daily_goal_minutes: 60 });
    if (path === "/api/profile/identity" && request.method() === "GET") return json({
      gender: "male", protagonist: "leon",
    });
    if (path === "/api/learning/overview") return json({
      completed_tasks: 0, correct_tasks: 0, total_attempts: 0, evidence: [],
    });
    if (path === "/api/learning/plan") return json({
      has_diagnostic: true,
      daily_goal_minutes: 60,
      estimated_level: "A1",
      focus_skill: "speaking",
      focus_skill_zh: "口语",
      explanation_zh: "根据起点诊断和最新练习安排。",
      next_step_zh: "继续练习",
      study_minutes_today: 0,
      remaining_minutes_today: 60,
      planned_minutes_today: 60,
      review_due_count: 0,
      observed_attempts: verifiedAttempts,
      priority_skills: [{
        skill: "speaking",
        label_zh: "口语",
        estimated_accuracy: 100,
        evidence_count: verifiedAttempts,
        basis: "起点诊断 + 近期有效练习",
      }],
      daily_blocks: [{
        minutes: 60,
        focus: "真实情境交流",
        skills: ["speaking", "listening"],
      }],
      adaptive: true,
      note_zh: "计划依据真实学习证据动态调整。",
    });
    if (path === "/api/learning/review") return json({ items: [], total_lookups: 0 });
    if (path === "/api/learning/speech/transcribe" && request.method() === "POST") {
      const multipart = request.postDataBuffer()?.toString("utf8") || "";
      const scenarioId = multipart.match(/name="scenario_id"\\r\\n\\r\\n([^\\r\\n]+)/)?.[1];
      const taskId = multipart.match(/name="task_id"\\r\\n\\r\\n([^\\r\\n]+)/)?.[1];
      const scene = sceneCases.find(item => item.id === scenarioId);
      if (!scene || taskId !== scene.id + "-e2e-task") {
        return json({ detail: "Unexpected recording target" }, 422);
      }
      return json({
        transcript: scene.answer,
        speech_evidence_token: "e2e-speech-proof-token-00000001",
        engine: "test-local",
      });
    }

    if (path === "/api/learning/words/lookup" && request.method() === "POST") {
      const word = request.postDataJSON().word;
      return json({
        word, phonetic: "/wer/", meaning: "哪里；在哪里",
        part_of_speech: "副词",
        usage: "用于询问地点或位置。",
        example: "Where is the library?", example_zh: "图书馆在哪里？",
        lookup_count: 1, added_to_review: true, is_mastered: false,
      });
    }

    if (path === "/api/learning/scenarios/today") {
      const requestedId = url.searchParams.get("scenario_id") || "cambridge-library-01";
      const scene = sceneCases.find(item => item.id === requestedId);
      if (!scene) return json({ detail: "Unknown scenario" }, 404);
      return json({
        id: scene.id,
        title: scene.title,
        summary: "在剑桥校园中完成一段真实交流。",
        estimated_minutes: 16,
        skills: ["speaking", "listening", "vocabulary"],
        location_zh: scene.title,
        episode_title: scene.title,
        story_goal_zh: "理解对话，并完成一个真实交流任务。",
        scene_image: scene.image,
        dialogues: [[
          { speaker: "emma", text: scene.dialogue, translation_zh: "请根据当前场景理解 Emma 的话。" },
          { speaker: "leon", text: scene.answer, translation_zh: "这是当前场景对应的参考回答。" },
        ]],
        dialogue_task_ids: [scene.id + "-e2e-task"],
        tasks: [{
          id: scene.id + "-e2e-task",
          kind: "spoken_response",
          skill: "speaking",
          prompt: scene.prompt,
          instruction_zh: "请根据当前场景，用英文回答。",
          accepted_answers: [scene.answer],
          feedback_zh: "表达自然，回答正确。",
        }],
      }, 200, {
        "X-EJ-API-Fingerprint": "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio",
        "X-EJ-Scenario-ID": scene.id,
        "X-EJ-Requested-Scenario-ID": requestedId,
      });
    }

    if (/^\/api\/learning\/scenarios\/[^/]+\/tasks\/[^/]+\/submit$/.test(path) && request.method() === "POST") {
      const payload = request.postDataJSON();
      if (typeof payload.submission_id !== "string" || payload.submission_id.length < 16) {
        return json({ detail: "Missing idempotency key" }, 422);
      }
      const submittedScene = sceneCases.find(item => item.id === path.split("/")[4]);
      const correct = payload.answer === submittedScene?.answer;
      if (correct) verifiedAttempts += 1;
      return json({
        correct,
        evidence_id: correct ? "e2e-evidence-" + verifiedAttempts : undefined,
        feedback_zh: "表达自然，回答正确。",
      });
    }
    return json({ detail: "Unmocked " + request.method() + " " + path }, 404);
  });

  const diagnosticLoaded = page.waitForResponse(response => response.url().includes("/api/learning/diagnostic/result"));
  await page.goto("/");
  await diagnosticLoaded;
  await expect(page.getByRole("button", { name: "进入学院图书馆学习" })).toBeVisible();
}

test("rejects a backend response for a different scene instead of showing the wrong lesson", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);
  await page.route(url => {
    const parsed = new URL(url);
    return parsed.pathname === "/api/learning/scenarios/today"
      && parsed.searchParams.get("scenario_id") === "cambridge-cafe-01";
  }, route => route.fulfill({
    status: 200,
    contentType: "application/json",
    headers: {
      "X-EJ-API-Fingerprint": "english-journey-api-0.4.14-adaptive-growth-kokoro-v1-recording-proof-v12-private-listening-audio",
      "X-EJ-Requested-Scenario-ID": "cambridge-cafe-01",
      "X-EJ-Scenario-ID": "cambridge-library-01",
    },
    body: JSON.stringify({ id: "cambridge-library-01", title: "在学院图书馆" }),
  }));
  await page.getByRole("button", { name: "进入学院咖啡馆学习" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "场景链路校验失败" })).toBeVisible();
  await expect(page.locator(".lesson-heading strong")).not.toHaveText("在学院图书馆");
});

test("all four home learning scenes open the selected lesson and accept an answer", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);

  for (const scene of sceneCases) {
    await page.getByRole("button", { name: scene.label }).click();
    await expect(page.locator(".lesson-heading strong")).toHaveText(scene.title);
    await expect(page.locator(".task-card h2")).toHaveText(scene.prompt);
    await page.getByRole("button", { name: "准备好，开始说英语" }).click();
    await page.getByRole("button", { name: "结束录音并提交" }).click();
    await expect(page.getByText("表达自然，回答正确。")).toBeVisible();
    await expect(page.getByRole("button", { name: /继续下一步|完成本次情境/ })).toBeVisible();
    await page.getByRole("button", { name: "返回首页" }).click();
    await expect(page.getByRole("button", { name: scene.label })).toBeVisible();
  }

  await expect(page.getByRole("article", { name: "学院社团，敬请期待" })).toBeVisible();
});


test("tapping an English word shows its Chinese meaning inside the viewport", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);
  await page.getByRole("button", { name: "进入学院图书馆学习" }).click();
  const lookupResponse = page.waitForResponse(response => response.url().includes("/api/learning/words/lookup") && response.request().method() === "POST");
  await page.getByRole("button", { name: "where", exact: true }).first().click();
  await lookupResponse;
  const card = page.getByRole("dialog", { name: "where 单词释义" });
  await expect(card).toBeVisible();
  await expect(card.getByText("哪里；在哪里")).toBeVisible();
  await expect(card.getByText("中文释义", { exact: true })).toBeVisible();
  const bounds = await card.boundingBox();
  const viewport = page.viewportSize();
  expect(bounds).not.toBeNull();
  expect(viewport).not.toBeNull();
  expect(bounds!.y).toBeGreaterThanOrEqual(0);
  expect(bounds!.y + bounds!.height).toBeLessThanOrEqual(viewport!.height);
});


test("word definition remains fully visible on a phone-sized viewport", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await openAppWithCompletedDiagnostic(page);
  await page.getByRole("button", { name: "进入学院图书馆学习" }).click();
  const lookupResponse = page.waitForResponse(response => response.url().includes("/api/learning/words/lookup") && response.request().method() === "POST");
  await page.getByRole("button", { name: "where", exact: true }).first().click();
  await lookupResponse;
  const card = page.getByRole("dialog");
  await expect(card).toBeVisible();
  await expect(card.getByText("哪里；在哪里", { exact: true })).toBeVisible();
  const bounds = await card.boundingBox();
  expect(bounds).not.toBeNull();
  expect(bounds!.x).toBeGreaterThanOrEqual(0);
  expect(bounds!.y).toBeGreaterThanOrEqual(0);
  expect(bounds!.x + bounds!.width).toBeLessThanOrEqual(390);
  expect(bounds!.y + bounds!.height).toBeLessThanOrEqual(844);
});


test("submitting a verified lesson answer refreshes the adaptive plan", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);
  await page.getByRole("button", { name: "进入学院图书馆学习" }).click();
  const refreshedPlan = page.waitForResponse(response =>
    response.url().includes("/api/learning/plan") && response.request().method() === "GET"
  );
  await page.getByRole("button", { name: "准备好，开始说英语" }).click();
  await page.getByRole("button", { name: "结束录音并提交" }).click();
  await expect(page.getByText("表达自然，回答正确。")).toBeVisible();
  await refreshedPlan;
  await page.getByRole("button", { name: "成长" }).click();
  await expect(page.getByText("有效练习 1 次")).toBeVisible();
  await expect(page.getByText("根据起点诊断和最新练习安排。")).toBeVisible();
});
