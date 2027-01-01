import { test, expect, type Page } from "@playwright/test";

const sceneCases = [
  { id: "cambridge-library-01", label: "进入学院图书馆学习", title: "在学院图书馆" },
  { id: "cambridge-cafe-01", label: "进入学院咖啡馆学习", title: "在剑桥咖啡馆" },
  { id: "cambridge-classroom-01", label: "进入学院教室学习", title: "在学院教室" },
  { id: "cambridge-campus-01", label: "进入剑桥校园学习", title: "漫步剑桥校园" },
];

async function openAppWithCompletedDiagnostic(page: Page) {
  await page.addInitScript(() => {
    localStorage.setItem("ej_token", "scene-e2e-token");
    localStorage.setItem("english-journey-identity-prompt-dismissed", "1");
  });

  await page.route("**/api/**", async route => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname;
    const json = (body: unknown, status = 200) => route.fulfill({
      status,
      contentType: "application/json",
      body: JSON.stringify(body),
    });

    if (path === "/api/health") return json({
      app: "English Journey",
      api_fingerprint: "english-journey-api-0.4.1-admin-reset-v2",
      required_routes: ["/api/admin/users/{user_id}/reset-password"],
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
    if (path === "/api/learning/review") return json({ items: [], total_lookups: 0 });
    if (path === "/api/learning/words/lookup" && request.method() === "POST") {
      const word = request.postDataJSON().word;
      return json({
        word, phonetic: "/wʊd/", meaning: "会；愿意",
        part_of_speech: "情态动词",
        usage: "常用于礼貌地提出请求或表达意愿。",
        example: "Would you like some tea?", example_zh: "你想喝点茶吗？",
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
        scene_image: "/assets/scenes/cambridge-library.svg",
        dialogues: [[
          { speaker: "emma", text: "Would you like to practise together?", translation_zh: "你想一起练习吗？" },
          { speaker: "leon", text: "Yes, that would be lovely.", translation_zh: "好啊，那太好了。" },
        ]],
        tasks: [{
          id: scene.id + "-e2e-task",
          kind: "single_choice",
          skill: "speaking",
          prompt: "Choose a natural reply.",
          instruction_zh: "选择自然的回答。",
          options: [
            { id: "a", text: "Yes, that would be lovely." },
            { id: "b", text: "Yesterday library." },
          ],
          answer: "a",
          feedback_zh: "表达自然，回答正确。",
        }],
      });
    }

    if (/^\/api\/learning\/scenarios\/[^/]+\/tasks\/[^/]+\/submit$/.test(path) && request.method() === "POST") {
      return json({
        correct: request.postDataJSON().answer === "a",
        correct_option_id: "a",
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

test("all four home learning scenes open the selected lesson and accept an answer", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);

  for (const scene of sceneCases) {
    await page.getByRole("button", { name: scene.label }).click();
    await expect(page.locator(".lesson-heading strong")).toHaveText(scene.title);
    await expect(page.locator(".task-card h2")).toContainText("Choose a natural reply.");
    await page.getByRole("button", { name: "Yes, that would be lovely." }).click();
    await page.getByRole("button", { name: "确认答案" }).click();
    await expect(page.getByText("表达自然，回答正确。")).toBeVisible();
    await page.getByRole("button", { name: /继续下一步|完成本次情境/ }).toBeVisible();
    await page.getByRole("button", { name: "返回首页" }).click();
    await expect(page.getByRole("button", { name: scene.label })).toBeVisible();
  }

  await expect(page.getByRole("article", { name: "学院社团，敬请期待" })).toBeVisible();
});


test("tapping an English word shows its Chinese meaning inside the viewport", async ({ page }) => {
  await openAppWithCompletedDiagnostic(page);
  await page.getByRole("button", { name: "进入学院图书馆学习" }).click();
  const lookupResponse = page.waitForResponse(response => response.url().includes("/api/learning/words/lookup") && response.request().method() === "POST");
  await page.locator(".dialogue-scene .word-inline").first().click();
  await lookupResponse;
  const card = page.getByRole("dialog", { name: "would 单词释义" });
  await expect(card).toBeVisible();
  await expect(card.getByText("会；愿意")).toBeVisible();
  await expect(card.getByText("中文释义")).toBeVisible();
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
  await page.locator(".dialogue-scene .word-inline").first().click();
  await lookupResponse;
  const card = page.getByRole("dialog");
  await expect(card).toBeVisible();
  await expect(card.getByText("会；愿意")).toBeVisible();
  const bounds = await card.boundingBox();
  expect(bounds).not.toBeNull();
  expect(bounds!.x).toBeGreaterThanOrEqual(0);
  expect(bounds!.y).toBeGreaterThanOrEqual(0);
  expect(bounds!.x + bounds!.width).toBeLessThanOrEqual(390);
  expect(bounds!.y + bounds!.height).toBeLessThanOrEqual(844);
});
