import { useEffect, useState } from "react";
import { getLearningOverview } from "../learning/learningApi";
import type { LearningOverview } from "../learning/types";

export default function GrowthPage() {
  const [overview, setOverview] = useState<LearningOverview | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    void getLearningOverview()
      .then((data) => { if (active) setOverview(data); })
      .catch(() => { if (active) setError("暂时无法读取成长记录，请稍后刷新。"); });
    return () => { active = false; };
  }, []);

  return (
    <div className="welcome">
      <p className="eyebrow">YOUR PROGRESS</p>
      <h1>成长轨迹</h1>
      <p className="intro">这里记录真实的练习、进步和需要继续巩固的内容，不使用积分或等级代替学习成果。</p>
      {error && <p className="error-message" role="alert">{error}</p>}
      {!overview ? (
        <section className="foundation-card"><p>正在读取学习记录…</p></section>
      ) : (
        <>
          <section className="foundation-card">
            <h2>学习记录</h2>
            <div className="profile-readonly-field"><span>已记录的学习行为</span><strong>{overview.evidence_count}</strong></div>
            <div className="profile-readonly-field"><span>需要继续复习的单词</span><strong>{overview.word_review_count}</strong></div>
            <div className="profile-readonly-field"><span>已到复习时间</span><strong>{overview.due_review_count}</strong></div>
          </section>
          {overview.evidence_count === 0 ? (
            <section className="admin-panel">
              <h2>你的学习故事还在第一页</h2>
              <p className="intro">完成情境任务、查阅单词和练习表达后，这里会逐步形成真实的学习轨迹。</p>
            </section>
          ) : (
            <section className="admin-panel">
              <h2>持续积累，才能看见变化</h2>
              <p className="intro">目前已经保存了 {overview.evidence_count} 条学习行为。后续会加入按时间和能力维度查看的趋势。</p>
            </section>
          )}
        </>
      )}
    </div>
  );
}
