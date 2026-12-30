import { useEffect, useState } from "react";
import { getLearningOverview } from "../learning/learningApi";
import type { LearningOverview } from "../learning/types";

type HomePageProps = { learnerName: string };

export default function HomePage({ learnerName }: HomePageProps) {
  const [overview, setOverview] = useState<LearningOverview | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    void getLearningOverview()
      .then((data) => { if (active) setOverview(data); })
      .catch(() => { if (active) setError("暂时无法读取学习概览，请稍后刷新。"); });
    return () => { active = false; };
  }, []);

  return (
    <div className="welcome">
      <p className="eyebrow">YOUR ENGLISH JOURNEY</p>
      <h1>欢迎回来，{learnerName}。</h1>
      <p className="intro">每天向真实交流迈进一步。学习内容会根据你的能力和练习表现逐步调整。</p>
      {error && <p className="error-message" role="alert">{error}</p>}
      {!overview ? (
        <section className="foundation-card"><p>正在读取你的学习计划…</p></section>
      ) : (
        <>
          <section className="foundation-card">
            <p className="eyebrow">TODAY'S LEARNING GOAL</p>
            <h2>{overview.daily_target_minutes} 分钟</h2>
            <p>每日建议学习时间。可以按自己的节奏完成，不需要一次学完。</p>
          </section>
          <section className="admin-panel">
            <p className="eyebrow">YOUR NEXT STEP</p>
            {overview.assessment_status === "not_started" ? (
              <>
                <h2>先了解你的英语能力</h2>
                <p className="intro">初始能力诊断正在搭建。完成后，系统会根据多种任务表现安排适合你的情境学习计划。</p>
              </>
            ) : overview.assessment_status === "in_progress" ? (
              <>
                <h2>继续完成能力诊断</h2>
                <p className="intro">你的诊断记录已经保存，后续会从上次进度继续。</p>
              </>
            ) : (
              <>
                <h2>{overview.has_plan ? "继续今天的情境学习" : "学习计划正在准备"}</h2>
                <p className="intro">系统会结合练习记录持续调整内容和难度。</p>
              </>
            )}
          </section>
        </>
      )}
    </div>
  );
}
