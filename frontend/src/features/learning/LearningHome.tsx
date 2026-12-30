import { useState } from "react";

type LearningHomeProps = {
  learnerName: string;
  practicePartner: "Leon" | "Emma";
};

const vocabulary: Record<string, { meaning: string; phonetic: string }> = {
  Hi: { meaning: "你好；嗨", phonetic: "/haɪ/" },
  Is: { meaning: "是；用于一般疑问句", phonetic: "/ɪz/" },
  this: { meaning: "这个；这", phonetic: "/ðɪs/" },
  seat: { meaning: "座位", phonetic: "/siːt/" },
  free: { meaning: "空着的；免费的", phonetic: "/friː/" },
};

const choices = [
  { id: "yes", text: "Yes, it is. Please sit down.", meaning: "是的，空着呢，请坐。" },
  { id: "no", text: "Sorry, someone is sitting here.", meaning: "不好意思，已经有人坐了。" },
  { id: "later", text: "I like coffee.", meaning: "我喜欢咖啡。" },
];

type Evaluation = "correct" | "incorrect" | null;

export default function LearningHome({ learnerName, practicePartner }: LearningHomeProps) {
  const [selected, setSelected] = useState<string | null>(null);
  const [evaluation, setEvaluation] = useState<Evaluation>(null);
  const [activeWord, setActiveWord] = useState<string | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [showNext, setShowNext] = useState(false);

  function speak(text: string) {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    utterance.rate = 0.82;
    window.speechSynthesis.speak(utterance);
  }

  function selectAnswer(choiceId: string) {
    setSelected(choiceId);
    setEvaluation(null);
    setShowNext(false);
  }

  function evaluateAnswer() {
    if (!selected) return;
    setEvaluation(selected === "yes" ? "correct" : "incorrect");
  }

  const line = "Hi! Is this seat free?";
  const words = ["Hi", "Is", "this", "seat", "free"];

  return (
    <div className="learning-home">
      <header className="learning-greeting">
        <div>
          <span className="learning-eyebrow">A DAY AT CAMBRIDGE</span>
          <h1>今天，和{practicePartner}一起练习。</h1>
          <p>{learnerName}，从一段真实的校园对话开始。</p>
        </div>
        <span className="journey-day">校园日常</span>
      </header>

      <section className="campus-stage" aria-label="剑桥校园故事场景">
        <div className="campus-backdrop" aria-hidden="true" />
        <div className="campus-stage-topline">
          <span>场景 01 · 校园咖啡馆</span>
          <span>和同学自然地聊起来</span>
        </div>
        <div className="campus-character-row" aria-label="Leon 和 Emma 正在校园里交谈">
          <div className={practicePartner === "Leon" ? "campus-character campus-character-speaking" : "campus-character"}>
            <img src="/assets/leon-avatar.jpg" alt="Leon" />
            <span>Leon</span>
          </div>
          <div className={practicePartner === "Emma" ? "campus-character campus-character-speaking" : "campus-character"}>
            <img src="/assets/emma-avatar.jpg" alt="Emma" />
            <span>Emma</span>
          </div>
        </div>
        <section className="conversation-card" aria-label="同学对话">
          <div className="conversation-heading">
            <img className="speaker-avatar" src={practicePartner === "Emma" ? "/assets/emma-avatar.jpg" : "/assets/leon-avatar.jpg"} alt={practicePartner} />
            <div><strong>{practicePartner}</strong><small>你的同学</small></div>
            <button className="round-audio-button" type="button" aria-label="播放英文对话" onClick={() => speak(line)}>♫</button>
          </div>
          <div className="speech-bubble">
          <p className="speech-english">{line}</p>
          <p className="speech-chinese">嗨！这个座位有人吗？</p>
          <div className="word-tokens" aria-label="点击单词查看意思和发音">
            {words.map((word) => (
              <button
                type="button"
                className={activeWord === word ? "word-token word-token-active" : "word-token"}
                key={word}
                onClick={() => { setActiveWord(activeWord === word ? null : word); speak(word); }}
                aria-pressed={activeWord === word}
              >
                {word}
              </button>
            ))}
          </div>
          {activeWord && (
            <div className="word-meaning">
              <strong>{activeWord}</strong>
              <span>{vocabulary[activeWord].phonetic}</span>
              <span>{vocabulary[activeWord].meaning}</span>
              <button type="button" onClick={() => speak(activeWord)}>听发音</button>
            </div>
          )}
        </div>
      </section>
      </section>

      <section className="practice-panel">
        <div className="practice-title">
          <div><span className="learning-eyebrow">YOUR TURN</span><h2>你会怎么回答？</h2></div>
          <button type="button" className="hint-button" onClick={() => setShowHint(!showHint)}>{showHint ? "收起提示" : "给我一点提示"}</button>
        </div>
        {showHint && <p className="hint-bubble">先看对方问句里的关键词，判断他是在询问什么；再选择一个符合当前场景、听起来自然的英文回答。</p>}
        <div className="answer-orbits">
          {choices.map((choice, index) => {
            const isSelected = selected === choice.id;
            const isRevealedCorrect = evaluation === "incorrect" && choice.id === "yes";
            const stateClass = evaluation && isSelected
              ? evaluation === "correct" ? "answer-orbit-evaluated-correct" : "answer-orbit-evaluated-incorrect"
              : "";
            return (
              <button
                type="button"
                key={choice.id}
                className={[
                  "answer-orbit",
                  isSelected ? "answer-orbit-selected" : "",
                  stateClass,
                  isRevealedCorrect ? "answer-orbit-revealed-correct" : "",
                ].filter(Boolean).join(" ")}
                onClick={() => selectAnswer(choice.id)}
                aria-pressed={isSelected}
              >
                <span className="answer-orbit-letter">{String.fromCharCode(65 + index)}</span>
                <strong>{choice.text}</strong>
                {evaluation && isSelected && <span className="answer-state-label">{evaluation === "correct" ? "你的选择 · 正确" : "你的选择 · 不正确"}</span>}
                {isRevealedCorrect && <span className="answer-state-label">符合情境的回答</span>}
              </button>
            );
          })}
        </div>

        {selected && !evaluation && (
          <button type="button" className="answer-evaluate-button" onClick={evaluateAnswer}>确认答案</button>
        )}

        {evaluation && (
          <div className={evaluation === "correct" ? "answer-feedback answer-feedback-correct" : "answer-feedback"}>
            <strong>{evaluation === "correct" ? "回答得很好！" : "再想一想。"}</strong>
            <span>
              {evaluation === "correct"
                ? "Yes, it is. Please sit down. 是自然、友好的回答。"
                : "这个回答与对方的问题不太匹配。正确答案已经标出，你可以重新选择。"}
            </span>
            {evaluation === "correct" && <button type="button" onClick={() => setShowNext(true)}>继续对话 <span aria-hidden="true">→</span></button>}
          </div>
        )}
        {showNext && <div className="next-dialogue"><strong>{practicePartner}:</strong> Thanks! What are you having today? <button type="button" onClick={() => speak("Thanks! What are you having today?")}>♫ 听一听</button></div>}
      </section>
    </div>
  );
}
