export const NAVIGATION_ITEMS = [
  { id: "首页", label: "首页" },
  { id: "学习", label: "学习" },
  { id: "成长", label: "成长" },
  { id: "我的", label: "我的" },
] as const;

export type NavigationTab = (typeof NAVIGATION_ITEMS)[number]["id"];
