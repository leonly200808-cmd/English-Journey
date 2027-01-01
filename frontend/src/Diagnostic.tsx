import { useEffect, useRef, useState } from "react";

const API_FINGERPRINT = "english-journey-api-0.4.9-adaptive-growth-kokoro-v1-recording-proof-v7-seven-skill-diagnostic-coverage";

type Option = { id: string; text: string };
type Question = { id: string; skill: string; kind?: string; prompt: string; instruction_zh: string; options?: Option[] };
type Assessment = { title: string; description: string; estimated_minutes: number; questions: Question[] };
type Result = { score: number; correct: number; total: number; question_count?: number; unscored_total?: number; estimated_level: string; note_zh: string; assessed_skills?: string[]; pending_skills?: string[]; skill_breakdown: Record<string, {correct:number;total:number;unscored?:number}> };

function isResultPayload(value: unknown): value is Result {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Record<string, unknown>;
  return typeof candidate.score === "number" && Number.isFinite(candidate.score) &&
    candidate.score >= 0 && candidate.score <= 100 &&
    typeof candidate.correct === "number" && typeof candidate.total === "number" &&
    typeof candidate.estimated_level === "string" && typeof candidate.note_zh === "string" &&
    !!candidate.skill_breakdown && typeof candidate.skill_breakdown === "object";
}

function isAssessmentPayload(value: unknown): value is Assessment {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Record<string, unknown>;
  if (!Array.isArray(candidate.questions) || candidate.questions.length === 0) return false;
  const ids = new Set<string>();
  return candidate.questions.every((raw: unknown) => {
    if (!raw || typeof raw !== "object") return false;
    const question = raw as Record<string, unknown>;
    if (typeof question.id !== "string" || !question.id.trim() || ids.has(question.id) ||
        typeof question.prompt !== "string" || !question.prompt.trim() ||
        typeof question.instruction_zh !== "string" || !question.instruction_zh.trim() ||
        typeof question.skill !== "string") return false;
    ids.add(question.id);
    if (question.kind === "short_text") return true;
    return Array.isArray(question.options) && question.options.length >= 2 &&
      question.options.every((option: unknown) => option && typeof option === "object" &&
        typeof (option as Record<string, unknown>).id === "string" &&
        typeof (option as Record<string, unknown>).text === "string");
  });
}

export default function Diagnostic({ token, onBack }: { token: string; onBack: (completed?: boolean) => void }) {
  const [assessment,setAssessment] = useState<Assessment|null>(null);
  const [answers,setAnswers] = useState<Record<string,string>>({});
  const [result,setResult] = useState<Result|null>(null);
  const [loading,setLoading] = useState(true);
  const [submitting,setSubmitting] = useState(false);
  const [error,setError] = useState("");
  const submitInFlight = useRef(false);
  useEffect(() => {
    let active=true;
    const headers = { Authorization: "Bearer " + token };
    Promise.all([
      fetch("/api/learning/diagnostic", { headers }),
      fetch("/api/learning/diagnostic/result", { headers })
    ]).then(async ([assessmentResponse, resultResponse]) => {
      if (!assessmentResponse.ok) {
        const body = await assessmentResponse.json().catch(() => ({}));
        throw new Error(body.detail || "诊断题目暂时无法加载");
      }
      if (!resultResponse.ok) {
        const body = await resultResponse.json().catch(() => ({}));
        throw new Error(body.detail || "诊断记录暂时无法读取");
      }
      const fingerprint = assessmentResponse.headers.get("X-EJ-API-Fingerprint");
      const resultFingerprint = resultResponse.headers.get("X-EJ-API-Fingerprint");
      if (fingerprint !== API_FINGERPRINT || resultFingerprint !== API_FINGERPRINT) {
        throw new Error("诊断接口前后端版本不一致，请更新并重启 English Journey。");
      }
      const [assessmentBody, resultBody] = await Promise.all([
        assessmentResponse.json(), resultResponse.json()
      ]);
      if (!isAssessmentPayload(assessmentBody)) {
        throw new Error("诊断题目数据不完整，已阻止显示不匹配的题目。");
      }
      if (resultBody && !isResultPayload(resultBody)) {
        throw new Error("诊断结果数据格式不正确，已阻止显示不匹配的评估结果。");
      }
      if (active) {
        setAssessment(assessmentBody);
        if (resultBody) setResult(resultBody);
      }
    }).catch(error => {
      if (active) setError(error instanceof Error ? error.message : "诊断内容暂时无法加载，请稍后重试。");
    }).finally(() => { if (active) setLoading(false); });
    return ()=>{active=false;};
  },[token]);
  async function submit(){
    if(!assessment || Object.keys(answers).length!==assessment.questions.length || submitInFlight.current)return;
    submitInFlight.current = true;
    setSubmitting(true);setError("");
    try{
      const response=await fetch("/api/learning/diagnostic/submit",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+token},body:JSON.stringify(answers)});
      const body=await response.json().catch(()=>({}));
      if(!response.ok)throw new Error(body.detail||"提交失败，请重试");
      if (!isResultPayload(body)) throw new Error("后端返回的诊断结果不完整，暂时无法保存评估页面。");
      const fingerprint = response.headers.get("X-EJ-API-Fingerprint");
      if (fingerprint !== API_FINGERPRINT) throw new Error("诊断提交接口版本不匹配，请更新并重启 English Journey。");
      setResult(body);
    }catch(e){setError(e instanceof Error?e.message:"提交失败，请检查网络");}
    finally{submitInFlight.current = false;setSubmitting(false);}
  }
  return <main className="page lesson-page">
    <div className="lesson-heading"><button className="back-button" onClick={() => onBack()} aria-label="返回首页">‹</button><div><span className="eyebrow">EMMA'S PLACEMENT CHECK</span><strong>{assessment?.title||"英语起点诊断"}</strong></div><span className="task-count">{Object.keys(answers).length} / {assessment?.questions.length||0}</span></div>
    <p className="muted-note">{assessment?.description|| (loading?"正在准备诊断题目…":"")}</p>
    {assessment?.questions.map((q,i)=><section className="task-card" key={q.id}>
      <div className="task-top"><span className="task-kind">第 {i+1} 题 · {({vocabulary:"词汇",grammar:"语法",listening:"听力",speaking:"口语",reading:"阅读",writing:"写作",pronunciation:"发音"} as Record<string,string>)[q.skill]||q.skill}</span></div>
      <h2>{q.prompt}</h2><p className="task-chinese">{q.instruction_zh}</p>
      {q.kind === "short_text" ? <label className="writing-answer"><span>你的英文表达</span><textarea value={answers[q.id] || ""} onChange={event=>setAnswers(v=>({...v,[q.id]:event.target.value}))} placeholder="在这里写出你的英文句子…" rows={3} disabled={Boolean(result)} /></label> : <div className="answer-list">{(q.options ?? []).map((o,j)=><button key={o.id} className={"answer-option"+(answers[q.id]===o.id?" selected":"")} onClick={()=>!result&&setAnswers(v=>({...v,[q.id]:o.id}))} disabled={Boolean(result)}><span className="option-letter">{String.fromCharCode(65+j)}</span><span>{o.text}</span></button>)}</div>}
    </section>)}
    {result&&<section className="task-card"><span className="pill">初步评估结果</span><h2>当前估测水平：{result.estimated_level}</h2><p className="task-chinese">答对 {result.correct} / {result.total} 道可评分题 · {result.score} 分{result.unscored_total ? ` · ${result.unscored_total} 题暂不评分` : ""}</p>
      <div className="answer-list">{Object.entries(result.skill_breakdown).map(([skill,score])=><div key={skill} className="setting-card"><div><strong>{({vocabulary:"词汇",grammar:"语法",listening:"听力",speaking:"口语",reading:"阅读",writing:"写作",pronunciation:"发音"} as Record<string,string>)[skill]||skill}</strong><span>{score.total > 0 ? `${score.correct} / ${score.total} 题正确` : "本轮未独立测评，后续通过对应练习收集可靠证据"}</span></div><strong>{score.total > 0 ? `${Math.round(score.correct/score.total*100)}%` : "待评估"}</strong></div>)}</div>
      <p>{result.note_zh}</p><button className="primary-button task-submit" onClick={() => onBack(true)}>进入今日学习</button></section>}
    {!result&&<button className="primary-button task-submit" onClick={submit} disabled={!assessment||Object.keys(answers).length!==assessment.questions.length||submitting}>{submitting?"正在分析…":"提交并查看初步结果"}</button>}
    {error&&<p className="auth-error" role="alert">{error}</p>}
  </main>;
}
