import { useEffect, useState } from "react";

type Option = { id: string; text: string };
type Question = { id: string; skill: string; kind?: string; prompt: string; instruction_zh: string; audio_text?: string; options?: Option[] };
type Assessment = { id: string; title: string; description: string; estimated_minutes: number; questions: Question[] };
type Result = { assessment_id: string; score: number; correct: number; total: number; estimated_level: string; note_zh: string; skill_breakdown: Record<string, {correct:number;total:number}> };

export default function Diagnostic({ token, onBack }: { token: string; onBack: (completed?: boolean) => void }) {
  const [assessment,setAssessment] = useState<Assessment|null>(null);
  const [answers,setAnswers] = useState<Record<string,string>>({});
  const [result,setResult] = useState<Result|null>(null);
  const [loading,setLoading] = useState(true);
  const [submitting,setSubmitting] = useState(false);
  const [error,setError] = useState("");
  useEffect(() => {
    let active=true;
    Promise.all([
      fetch("/api/learning/diagnostic",{headers:{Authorization:"Bearer "+token}}).then(r=>r.json()),
      fetch("/api/learning/diagnostic/result",{headers:{Authorization:"Bearer "+token}}).then(r=>r.json())
    ]).then(([a,b])=>{if(active){setAssessment(a);setResult(b?.assessment_id === a?.id ? b : null);}})
      .catch(()=>{if(active)setError("诊断内容暂时无法加载，请稍后重试。");})
      .finally(()=>{if(active)setLoading(false);});
    return ()=>{active=false;};
  },[token]);
  function playAudio(text: string){
    if (!("speechSynthesis" in window)) { setError("当前浏览器暂不支持语音播放。"); return; }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-GB";
    utterance.rate = 0.82;
    window.speechSynthesis.speak(utterance);
  }
  async function submit(){
    if(!assessment || Object.keys(answers).length!==assessment.questions.length)return;
    setSubmitting(true);setError("");
    try{
      const response=await fetch("/api/learning/diagnostic/submit",{method:"POST",headers:{"Content-Type":"application/json",Authorization:"Bearer "+token},body:JSON.stringify(answers)});
      const body=await response.json().catch(()=>({}));
      if(!response.ok)throw new Error(body.detail||"提交失败，请重试");
      setResult(body as Result);
    }catch(e){setError(e instanceof Error?e.message:"提交失败，请检查网络");}
    finally{setSubmitting(false);}
  }
  return <main className="page lesson-page">
    <div className="lesson-heading"><button className="back-button" onClick={() => onBack()} aria-label="返回首页">‹</button><div><span className="eyebrow">EMMA'S PLACEMENT CHECK</span><strong>{assessment?.title||"英语起点诊断"}</strong></div><span className="task-count">{Object.keys(answers).length} / {assessment?.questions.length||0}</span></div>
    <p className="muted-note">{assessment?.description|| (loading?"正在准备诊断题目…":"")}</p>
    {assessment?.questions.map((q,i)=><section className="task-card" key={q.id}>
      <div className="task-top"><span className="task-kind">第 {i+1} 题 · {({vocabulary:"词汇",grammar:"语法",reading:"阅读",writing:"写作",listening:"听力",speaking:"口语交流",pronunciation:"发音辨识"} as Record<string,string>)[q.skill]||q.skill}</span></div>
      <h2>{q.prompt}</h2><p className="task-chinese">{q.instruction_zh}</p>
      {q.kind === "listen_choice" && q.audio_text && <button type="button" className="audio-play-button" onClick={()=>playAudio(q.audio_text!)}>▶ 播放听力材料</button>}
      {q.kind === "short_text" ? <label className="writing-answer"><span>你的英文表达</span><textarea value={answers[q.id] || ""} onChange={event=>setAnswers(v=>({...v,[q.id]:event.target.value}))} placeholder="在这里写出你的英文句子…" rows={3} disabled={Boolean(result)} /></label> : <div className="answer-list">{(q.options ?? []).map((o,j)=><button key={o.id} className={"answer-option"+(answers[q.id]===o.id?" selected":"")} onClick={()=>!result&&setAnswers(v=>({...v,[q.id]:o.id}))} disabled={Boolean(result)}><span className="option-letter">{String.fromCharCode(65+j)}</span><span>{o.text}</span></button>)}</div>}
    </section>)}
    {result&&<section className="task-card"><span className="pill">初步评估结果</span><h2>当前估测水平：{result.estimated_level}</h2><p className="task-chinese">答对 {result.correct} / {result.total} 题 · {result.score} 分</p>
      <div className="answer-list">{Object.entries(result.skill_breakdown).map(([skill,score])=><div key={skill} className="setting-card"><div><strong>{({vocabulary:"词汇",grammar:"语法",reading:"阅读",writing:"写作",listening:"听力",speaking:"口语交流",pronunciation:"发音辨识"} as Record<string,string>)[skill]||skill}</strong><span>{score.correct} / {score.total} 题正确</span></div><strong>{Math.round(score.correct/score.total*100)}%</strong></div>)}</div>
      <p>{result.note_zh}</p><button className="primary-button task-submit" onClick={() => onBack(true)}>进入今日学习</button></section>}
    {!result&&<button className="primary-button task-submit" onClick={submit} disabled={!assessment||Object.keys(answers).length!==assessment.questions.length||submitting}>{submitting?"正在分析…":"提交并查看初步结果"}</button>}
    {error&&<p className="auth-error" role="alert">{error}</p>}
  </main>;
}
