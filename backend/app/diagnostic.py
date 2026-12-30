"""Initial placement assessment: transparent, deterministic, and answer-key private."""
from __future__ import annotations

from typing import Any

QUESTIONS: list[dict[str, Any]] = [
    {"id":"vocab-01","skill":"vocabulary","prompt":"What does “usually” mean?","instruction_zh":"选择 usually 的正确意思。","options":[{"id":"a","text":"通常"},{"id":"b","text":"昨天"},{"id":"c","text":"从不"}],"answer":"a"},
    {"id":"grammar-01","skill":"grammar","prompt":"She _____ to work every day.","instruction_zh":"选择正确的动词形式。","options":[{"id":"a","text":"go"},{"id":"b","text":"goes"},{"id":"c","text":"going"}],"answer":"b"},
    {"id":"meaning-01","skill":"reading","prompt":"“I'm looking for the station.” What does the speaker want?","instruction_zh":"读懂这句话：说话的人想做什么？","options":[{"id":"a","text":"寻找车站"},{"id":"b","text":"购买车票"},{"id":"c","text":"询问时间"}],"answer":"a"},
    {"id":"grammar-02","skill":"grammar","prompt":"There _____ two cups on the table.","instruction_zh":"根据 two cups 选择正确形式。","options":[{"id":"a","text":"is"},{"id":"b","text":"are"},{"id":"c","text":"am"}],"answer":"b"},
    {"id":"vocab-02","skill":"vocabulary","prompt":"Which word means “安静的”?","instruction_zh":"选择 quiet 的近义词。","options":[{"id":"a","text":"noisy"},{"id":"b","text":"quiet"},{"id":"c","text":"hungry"}],"answer":"b"},
    {"id":"reading-02","skill":"reading","prompt":"“The café closes at six, so we need to leave before then.” When should they leave?","instruction_zh":"根据句意判断：他们应该什么时候离开？","options":[{"id":"a","text":"六点之前"},{"id":"b","text":"六点之后"},{"id":"c","text":"明天早上"}],"answer":"a"},
    {"id":"grammar-03","skill":"grammar","prompt":"Yesterday, I _____ to the market.","instruction_zh":"注意 Yesterday，选择正确的过去式。","options":[{"id":"a","text":"go"},{"id":"b","text":"went"},{"id":"c","text":"goes"}],"answer":"b"},
    {"id":"meaning-02","skill":"reading","prompt":"A: “Would you mind opening the window?” B: “Not at all.” What does B mean?","instruction_zh":"理解礼貌请求及回答。","options":[{"id":"a","text":"B 不介意，愿意帮忙"},{"id":"b","text":"B 非常介意"},{"id":"c","text":"B 没听懂"}],"answer":"a"},
    {"id":"writing-01","skill":"writing","kind":"short_text","prompt":"Write this in English: 我想要一杯热咖啡。","instruction_zh":"请用英文写出这句话。可以使用 I'd like... 这个礼貌句型。","accepted_answers":["I'd like a hot coffee, please.","I would like a hot coffee, please."],"answer":"I'd like a hot coffee, please."},
    {"id":"listening-01","skill":"listening","kind":"listen_choice","audio_text":"The next bus to the city centre leaves from platform four at quarter past nine.","prompt":"Listen and choose the correct information.","instruction_zh":"先点播放听英文，再选择正确的信息。","options":[{"id":"a","text":"The bus leaves at 9:15 from platform four."},{"id":"b","text":"The bus leaves at 9:45 from platform three."},{"id":"c","text":"The bus leaves at 8:15 from platform four."}],"answer":"a"},
    {"id":"listening-02","skill":"listening","kind":"listen_choice","audio_text":"I was going to study in the library, but it was so busy that I decided to work at home instead.","prompt":"Why did the speaker work at home?","instruction_zh":"听完后判断说话者改变计划的原因。","options":[{"id":"a","text":"The library was too crowded."},{"id":"b","text":"The speaker forgot the books."},{"id":"c","text":"The library was closed."}],"answer":"a"},
    {"id":"speaking-01","skill":"speaking","prompt":"A classmate asks, Would you like to join us for lunch? Choose the most natural reply if you want to go.","instruction_zh":"选择真实交流中最自然、合适的回答。","options":[{"id":"a","text":"Yes, I'd love to. What time?"},{"id":"b","text":"I lunch yesterday."},{"id":"c","text":"You are lunch."}],"answer":"a"},
    {"id":"speaking-02","skill":"speaking","prompt":"You did not hear the station name. What should you say?","instruction_zh":"选择礼貌、自然的口语表达。","options":[{"id":"a","text":"Could you say the name again, please?"},{"id":"b","text":"Your name is noise."},{"id":"c","text":"I no hear yesterday."}],"answer":"a"},
    {"id":"pronunciation-01","skill":"pronunciation","kind":"pronunciation_choice","prompt":"Which word has a different vowel sound from the other two?","instruction_zh":"这是发音辨识题，不是录音评分。选择元音读音不同的单词。","options":[{"id":"a","text":"ship"},{"id":"b","text":"sheep"},{"id":"c","text":"sit"}],"answer":"b"},
    {"id":"pronunciation-02","skill":"pronunciation","kind":"pronunciation_choice","prompt":"Which word is normally stressed on the second syllable?","instruction_zh":"判断单词的主要重音位置。","options":[{"id":"a","text":"TAble"},{"id":"b","text":"HAPpy"},{"id":"c","text":"aBOUT"}],"answer":"c"}
]

def public_assessment() -> dict[str, Any]:
    return {"id":"initial-placement-02-seven-skills","title":"英语起点诊断","description":"覆盖词汇、语法、听力、口语交流表达选择、阅读、写作和发音辨识的起点筛查。口语题评估表达选择，不等同于自由口语录音评分；发音题只评估辨音与重音意识，不等同于真实发音评分。结果会结合后续练习持续修正。","estimated_minutes":15,"questions":[{key:value for key,value in question.items() if key not in {"answer", "accepted_answers"}} for question in QUESTIONS]}

def evaluate(answers: dict[str, str]) -> dict[str, Any]:
    if set(answers) != {question["id"] for question in QUESTIONS}:
        raise ValueError("请完成全部诊断题目后再提交")
    def is_correct(question: dict[str, Any]) -> bool:
        answer = answers[question["id"]]
        if question.get("kind") == "short_text":
            normalized = " ".join(answer.casefold().strip().split())
            accepted = {" ".join(value.casefold().strip().split()) for value in question.get("accepted_answers", [question["answer"]])}
            if not normalized or len(normalized) > 300:
                raise ValueError("请填写英文句子（不超过300个字符）")
            return normalized in accepted
        if answer not in {option["id"] for option in question["options"]}:
            raise ValueError("存在无效选项，请重新检查")
        return answer == question["answer"]

    correctness = {question["id"]: is_correct(question) for question in QUESTIONS}
    correct = sum(correctness.values())
    score = round(correct / len(QUESTIONS) * 100)
    level = "A1" if score < 38 else "A2" if score < 63 else "B1" if score < 88 else "B2"
    by_skill = {}
    for skill in {question["skill"] for question in QUESTIONS}:
        group = [question for question in QUESTIONS if question["skill"] == skill]
        by_skill[skill] = {"correct":sum(correctness[item["id"]] for item in group),"total":len(group)}
    return {"assessment_id":"initial-placement-02-seven-skills","score":score,"correct":correct,"total":len(QUESTIONS),"estimated_level":level,"skill_breakdown":by_skill,"note_zh":"这是初步估测，不是最终定级。系统会根据后续情境练习、表达表现和复习情况动态调整。"}

