import { useState } from "react";

type LearningHomeProps = {
  learnerName: string;
  protagonist: "Leon" | "Emma";
  practicePartner: "Leon" | "Emma";
};

const vocabulary: Record<string, { meaning: string; phonetic: string }> = {
  Hi: { meaning: "你好；嗨", phonetic: "/haɪ/" },
  "Is": { meaning: "是；用于一般疑问句", phonetic: "/ɪz/" },
  this: { meaning: "这个；这", phonetic: "/ðɪs/" },
  seat: { meaning: "座位", phonetic: "/siːt/" },
  free: { meaning: "空着的；免费的", phonetic: "/friː/" },
};

const choices = [
  { id: "yes", text: "Yes, it is. Please sit down.", meaning: "是的，空着呢，请坐。" },
  { id: "no", text: "Sorry, someone is sitting here.", meaning: "不好意思，已经有人坐了。" },
  { id: "later", text: "I like coffee.", meaning: "我喜欢咖啡。" },
];

export default function LearningHome({ learnerName, protagonist, practicePartner }: LearningHomeProps) {
  const [selected, setSelected] = useState<string | null>(null);
  const [activeWord, setActiveWord] = useState<string | null>(null);
  const [showHint, setShowHint] = useState(false);
  const [showNext, setShowNext] = useState(false);
  const correct = selected === "yes";

  function speak(text: string) {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-US";
    utterance.rate = 0.82;
    window.speechSynthesis.speak(utterance);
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

      <section className="story-scene" aria-label="剑桥校园故事场景">
        <div className="story-scene-art" role="img" aria-label={`${protagonist}与${practicePartner}的主KV人物插画预留区域`}>
          <div className="scene-sun" />
          <div className="scene-college-shape" />
          <div className="scene-art-note">正式人物画面接入位</div>
        </div>
        <div className="scene-caption">
          <span>场景 01 · 校园咖啡馆</span>
          <span>和同学自然地聊起来</span>
        </div>
      </section>

      <section className="conversation-card" aria-label="同学对话">
        <div className="conversation-heading">
          <div className="partner-avatar" aria-hidden="true">{practicePartner === "Emma" ? "E" : "L"}</div>
          <div><strong>{practicePartner}</strong><small>你的同学 · 英语陪练伙伴</small></div>
          <button className="round-audio-button" type="button" aria-label="播放英文对话" onClick={() => speak(line)}>♫</button>
        </div>
        <div className="speech-bubble">
          <p className="speech-english">{line}</p>
          <p className="speech-chinese">嗨！这个座位有人吗？</p>
          <div className="word-tokens" aria-label="点击单词查看意思和发音">
            {words.map((word) => (
              <button type="button" className={activeWord === word ? "word-token word-token-active" : "word-token"} key={word} onClick={() => { setActiveWord(activeWord === word ? null : word); speak(word); }} aria-pressed={activeWord === word}>{word}</button>
            ))}
          </div>
          {activeWord && <div className="word-meaning"><strong>{activeWord}</strong><span>{vocabulary[activeWord].phonetic}</span><span>{vocabulary[activeWord].meaning}</span><button type="button" onClick={() => speak(activeWord)}>听发音</button></div>}
        </div>
      </section>

      <section className="practice-panel">
        <div className="practice-title">
          <div><span className="learning-eyebrow">YOUR TURN</span><h2>你会怎么回答？</h2></div>
          <button type="button" className="hint-button" onClick={() => setShowHint(!showHint)}>{showHint ? "收起提示" : "给我一点提示"}</button>
        </div>
        {showHint && <p className="hint-bubble">对方在问座位是否空着。如果座位没人，可以回答 Yes, it is. 再邀请对方坐下。</p>}
        <div className="answer-orbits">
          {choices.map((choice, index) => (
            <button type="button" key={choice.id} className={selected === choice.id ? "answer-orbit answer-orbit-selected" : "answer-orbit"} onClick={() => { setSelected(choice.id); setShowNext(false); }}>
              <span className="answer-orbit-letter">{String.fromCharCode(65 + index)}</span>
              <strong>{choice.text}</strong>
              <small>{choice.meaning}</small>
            </button>
          ))}
        </div>
        {selected && (
          <div className={correct ? "answer-feedback answer-feedback-correct" : "answer-feedback"}>
            <strong>{correct ? "回答得很好！" : "再想一想。"}</strong>
            <span>{correct ? "Yes, it is. Please sit down. 是自然、友好的回答。" : "注意听懂对方的问题，再选择符合情境的回答。"}</span>
            {correct && <button type="button" onClick={() => setShowNext(true)}>继续对话 <span aria-hidden="true">→</span></button>}
          </div>
        )}
        {showNext && <div className="next-dialogue"><strong>{practicePartner}:</strong> Thanks! What are you having today? <button type="button" onClick={() => speak("Thanks! What are you having today?")}>♫ 听一听</button></div>}
      </section>
    </div>
  );
}
