import { test, expect, type Page } from "@playwright/test";

async function enterAsOwner(page: Page, role = "super_admin", identityConfirmed = true) {
  await page.addInitScript((dismissIdentity: boolean) => { localStorage.setItem("ej_token", "e2e-token"); if (dismissIdentity) localStorage.setItem("english-journey-identity-prompt-dismissed", "1"); }, !identityConfirmed);
  await page.route("**/api/**", async route => {
    const req = route.request();
    const url = new URL(req.url());
    const path = url.pathname;
    const json = (body: unknown, status = 200) => route.fulfill({
      status, contentType: "application/json", body: JSON.stringify(body),
    });
    const users = (page as Page & { mockUsers?: any[] }).mockUsers ?? [
      { id: 1, username: "Leon", role: "super_admin", is_active: true, profile_gender: "male", story_identity_confirmed: true },
      { id: 2, username: "Emma", role: "learner", is_active: true, profile_gender: null, story_identity_confirmed: false },
    ];
    (page as Page & { mockUsers?: any[] }).mockUsers = users;
    if (path === "/api/health") return json({ app: "English Journey", api_fingerprint: "english-journey-api-0.4.1-admin-reset-v2", required_routes: ["/api/admin/users/{user_id}/reset-password"] });
    if (path === "/api/auth/me") return json({ id: 1, username: "Leon", role, is_active: true });
    if (path === "/api/auth/logout" || path === "/api/auth/change-password") return json({ ok: true });
    if (path === "/api/learning/scenarios/today") return json({ id: "s", title: "Test", summary: "", estimated_minutes: 1, skills: [], dialogues: [], tasks: [] });
    if (path === "/api/learning/overview") return json({ completed_tasks: 0, correct_tasks: 0, total_attempts: 0, evidence: [] });
    if (path === "/api/learning/diagnostic/result") return json(null);
    if (path === "/api/learning/review") return json({ items: [], total_lookups: 0 });
    if (path === "/api/profile/preferences" && req.method() === "GET") return json({ daily_goal_minutes: 60 });
    if (path === "/api/profile/preferences" && req.method() === "PUT") return json({ daily_goal_minutes: req.postDataJSON().daily_goal_minutes });
    if (path === "/api/profile/identity" && req.method() === "GET") return json(identityConfirmed ? { gender: "male", protagonist: "leon" } : null);
    if (path === "/api/profile/identity" && req.method() === "PUT") return json({ gender: "male", protagonist: "leon", companion: "emma" });
    if (path === "/api/admin/users") return role === "super_admin" ? json(users) : json({ detail: "权限不足" }, 403);
    const match = path.match(/^\/api\/admin\/users\/(\d+)(?:\/(role|status|gender|reset-password|revoke-sessions))?$/);
    if (match) {
      const target = users.find((item: any) => item.id === Number(match[1]));
      if (!target) return json({ detail: "账号不存在" }, 404);
      const action = match[2] || "remove";
      if (req.method() === "PATCH" && action === "role") { target.role = url.searchParams.get("role"); return json(target); }
      if (req.method() === "PATCH" && action === "status") { target.is_active = url.searchParams.get("active") === "true"; return json(target); }
      if (req.method() === "PATCH" && action === "gender") { target.profile_gender = req.postDataJSON().gender; return json(target); }
      if (req.method() === "POST") return json({ ok: true });
      if (req.method() === "DELETE") { (page as Page & { mockUsers?: any[] }).mockUsers = users.filter((item: any) => item.id !== target.id); return json({ ok: true }); }
    }
    if (path === "/api/learning/plan") return json({ daily_goal_minutes: 90, estimated_level: "A1", priority_skills: [], daily_blocks: [], adaptive: true, note_zh: "" });
    return json({ detail: "unmocked " + req.method() + " " + path }, 404);
  });
  await page.goto("/");
  await expect(page.getByRole("button", { name: "我的" })).toBeVisible();
  await page.getByRole("button", { name: "我的" }).click();
}

test("My page controls and nested account dialog", async ({ page }) => {
  await enterAsOwner(page);
  await expect(page.getByRole("heading", { name: "我的旅程" })).toBeVisible();
  await page.locator(".my-preference-card select").selectOption("90");
  await expect(page.getByText("当前目标：每天 90 分钟。")).toBeVisible();

  await page.getByRole("button", { name: /开屏动画测试/ }).click();
  await page.getByRole("button", { name: "Leon 版本" }).click();
  await page.getByRole("button", { name: "Emma 版本" }).click();
  await page.getByRole("button", { name: "关闭" }).click();
  await page.getByRole("button", { name: /开屏动画测试/ }).click();
  await page.getByRole("button", { name: "Leon 版本" }).click();
  await page.getByRole("button", { name: "预览占位画面" }).click();
  await page.getByRole("button", { name: "进入 English Journey" }).click();
  await page.getByRole("button", { name: "我的" }).click();

  await page.getByRole("button", { name: /账号与权限管理/ }).click();
  await page.getByRole("textbox", { name: "搜索用户名" }).fill("Leon");
  await page.locator(".admin-user-select").selectOption("1");
  await expect(page.getByText("最高管理员 · 不可修改")).toBeVisible();
  await page.getByRole("textbox", { name: "搜索用户名" }).fill("Emma");
  await page.locator(".admin-user-select").selectOption("2");
  const selected = page.locator(".admin-selected-user");
  await selected.locator("select").nth(0).selectOption("admin");
  await selected.getByRole("button", { name: "停用账号" }).click();
  await selected.getByRole("button", { name: "恢复账号" }).click();
  // Gender is permanently locked after first identity confirmation; admin UI must not expose a gender selector.
  await expect(selected.locator("select")).toHaveCount(1);
  await expect(selected.getByText(/性别/)).toHaveCount(0);
  await selected.getByPlaceholder("输入至少 10 位新密码").fill("short");
  await selected.getByRole("button", { name: "确认重置密码" }).click();
  await expect(page.getByText("新密码至少需要 10 位。")).toBeVisible();
  await selected.getByPlaceholder("输入至少 10 位新密码").fill("EmmaNewPass123!");
  await selected.getByRole("button", { name: "确认重置密码" }).click();
  await expect(page.getByText("密码已重置，旧登录会话已全部失效。")).toBeVisible();
  await selected.getByRole("button", { name: "撤销登录会话" }).click();
  await expect(page.getByText("该账号的所有登录会话已撤销。")).toBeVisible();

  page.once("dialog", dialog => dialog.dismiss());
  await selected.locator(".admin-delete-button").click();
  await expect(selected).toBeVisible();
  page.once("dialog", dialog => dialog.accept());
  await selected.locator(".admin-delete-button").click();
  await expect(page.locator(".admin-selected-user")).toHaveCount(0);
  await page.locator(".admin-dialog button[aria-label='关闭']").click();
  await page.getByRole("button", { name: "退出登录" }).click();
  await page.getByRole("button", { name: "取消退出" }).click();
  await expect(page.getByRole("heading", { name: "我的旅程" })).toBeVisible();
  await page.getByRole("button", { name: "退出登录" }).click();
  await page.getByRole("button", { name: "确认退出" }).click();
  await expect(page.getByRole("button", { name: "我的" })).toHaveCount(0);
});

test("Password form validates confirmation and submits", async ({ page }) => {
  await enterAsOwner(page);
  await page.getByRole("button", { name: "修改密码" }).click();
  await page.getByRole("button", { name: "收起修改密码" }).click();
  await expect(page.locator(".my-password-card")).toHaveCount(0);
  await page.getByRole("button", { name: "修改密码" }).click();
  const fields = page.locator(".my-password-card input");
  await fields.nth(0).fill("CurrentPass123!");
  await fields.nth(1).fill("NewPassword123!");
  await fields.nth(2).fill("DifferentPassword123!");
  await page.getByRole("button", { name: "确认修改密码" }).click();
  await expect(page.getByText("两次输入的新密码不一致。")).toBeVisible();
  await fields.nth(2).fill("NewPassword123!");
  await page.getByRole("button", { name: "确认修改密码" }).click();
  await expect(page.getByRole("button", { name: "我的" })).toHaveCount(0);
});


test("未确认身份的用户可以从我的页面重新进入并完成永久确认", async ({ page }) => {
  await enterAsOwner(page, "learner", false);
  await page.getByRole("button", { name: "我的" }).click();
  await expect(page.getByRole("button", { name: "确认故事身份" })).toBeVisible();
  await page.getByRole("button", { name: "确认故事身份" }).click();
  await page.getByRole("button", { name: "男性" }).click();
  await page.getByRole("button", { name: "确认选择" }).click();
  await expect(page.getByRole("heading", { name: "确定选择男性身份吗？" })).toBeVisible();
  await page.getByRole("button", { name: "返回修改" }).click();
  await page.getByRole("button", { name: "稍后再选，先进入软件" }).click();
  await expect(page.getByRole("button", { name: "确认故事身份" })).toBeVisible();
  await page.getByRole("button", { name: "确认故事身份" }).click();
  await page.getByRole("button", { name: "男性" }).click();
  await page.getByRole("button", { name: "确认选择" }).click();
  await page.getByRole("button", { name: "确定，开始旅程" }).click();
  await page.getByRole("button", { name: "进入 English Journey" }).click();
  await page.getByRole("button", { name: "我的" }).click();
  await expect(page.getByText("身份已确认")).toBeVisible();
  await expect(page.getByRole("button", { name: "确认故事身份" })).toHaveCount(0);
});
