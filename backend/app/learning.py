"""Deterministic scenario content and task evaluation.

This module contains product-owned learning content and transparent answer rules.
AI is deliberately not involved in correctness decisions.
"""
from __future__ import annotations

from typing import Any

SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "cambridge-cafe-01",
        "title": "在剑桥咖啡馆",
        "summary": "和同学一起点单、选择座位并进行礼貌交流。",
        "estimated_minutes": 18,
        "skills": ["listening", "speaking", "vocabulary", "grammar"],
        "dialogues": [
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Would you like to sit by the window?",
                                      "translation_zh": "你想坐在窗边吗？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Yes, that would be lovely.",
                                      "translation_zh": "好啊，那太好了。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "What would you like to drink?",
                                      "translation_zh": "你想喝点什么？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "I'd like a hot coffee, please.",
                                      "translation_zh": "我想要一杯热咖啡，谢谢。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Would you like a glass of water as well?",
                                      "translation_zh": "你还想要一杯水吗？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Yes, please. Thank you.",
                                      "translation_zh": "好的，谢谢。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Would you like anything else?",
                                      "translation_zh": "你还需要别的吗？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "No, that's all, thank you.",
                                      "translation_zh": "不用了，就这些，谢谢。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "There are two people waiting outside.",
                                      "translation_zh": "外面有两个人在等候。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Let's finish our coffee first.",
                                      "translation_zh": "我们先把咖啡喝完吧。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "How would you like to pay?",
                                      "translation_zh": "你想用什么方式付款？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Can I pay by card, please?",
                                      "translation_zh": "我可以刷卡付款吗？"
                            }
                  ]
        ],
        "tasks": [
            {
                "id": "cafe-01-choice",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "Would you like to sit by the window?",
                "instruction_zh": "Emma 问你是否想坐在窗边。选择自然、礼貌的回答。",
                "options": [
                    {"id": "a", "text": "Yes, that would be lovely."},
                    {"id": "b", "text": "I am window."},
                    {"id": "c", "text": "Yesterday I sit."}
                ],
                "answer": "a",
                "feedback_zh": "“Yes, that would be lovely.” 可以自然、礼貌地接受邀请。"
            },
            {
                "id": "cafe-02-order",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "Choose a natural way to order a hot coffee.",
                "instruction_zh": "选择正确的英文点单表达。",
                "options": [
                    {"id": "a", "text": "I'd like a hot coffee, please."},
                    {"id": "b", "text": "I like hot please coffee."},
                    {"id": "c", "text": "A coffee hot I would."}
                ],
                "answer": "a",
                "feedback_zh": "点单时可以使用 “I'd like …, please.”，礼貌又自然。"
            },
            {
                "id": "cafe-03-fill",
                "kind": "single_choice",
                "skill": "vocabulary",
                "prompt": "Could I have a _____ of water?",
                "instruction_zh": "选择合适的量词，完成点单。",
                "options": [
                    {"id": "a", "text": "glass"},
                    {"id": "b", "text": "window"},
                    {"id": "c", "text": "table"}
                ],
                "answer": "a",
                "feedback_zh": "“a glass of water” 意思是“一杯水”。"
            },
            {
                "id": "cafe-04-extra",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "Emma asks: “Would you like anything else?”",
                "instruction_zh": "你已经点好咖啡，不需要其他东西。选择自然的回答。",
                "options": [
                    {"id": "a", "text": "No, that's all, thank you."},
                    {"id": "b", "text": "No, I am all."},
                    {"id": "c", "text": "Yesterday, please."}
                ],
                "answer": "a",
                "feedback_zh": "“No, that's all, thank you.” 意思是“不用了，就这些，谢谢”。"
            },
            {
                "id": "cafe-05-grammar",
                "kind": "single_choice",
                "skill": "grammar",
                "prompt": "There _____ two people waiting outside.",
                "instruction_zh": "two people 是复数，选择正确的 be 动词。",
                "options": [
                    {"id": "a", "text": "is"},
                    {"id": "b", "text": "are"},
                    {"id": "c", "text": "am"}
                ],
                "answer": "b",
                "feedback_zh": "There are 用于引出复数的人或物；There is 用于单数。"
            },
            {
                "id": "cafe-06-payment",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "You want to pay by card. What can you say?",
                "instruction_zh": "你想用银行卡付款，选择礼貌、自然的问法。",
                "options": [
                    {"id": "a", "text": "Can I pay by card, please?"},
                    {"id": "b", "text": "I card money."},
                    {"id": "c", "text": "Where is my coffee yesterday?"}
                ],
                "answer": "a",
                "feedback_zh": "“Can I pay by card, please?” 是询问能否刷卡的自然表达。"
            }
        ]
    },
    {
        "id": "cambridge-library-01",
        "title": "在学院图书馆",
        "summary": "和同学寻找书籍、询问借阅规则，并安静地讨论学习安排。",
        "estimated_minutes": 16,
        "skills": ["reading", "speaking", "vocabulary", "grammar"],
        "dialogues": [
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Excuse me, where can I find the history books?",
                                      "translation_zh": "请问，历史类书籍在哪里？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Could you tell me where the history section is?",
                                      "translation_zh": "你能告诉我历史书区在哪里吗？"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Books can be borrowed for two weeks.",
                                      "translation_zh": "书籍可以借阅两周。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "That's great. I have enough time to read this one.",
                                      "translation_zh": "太好了，我有足够的时间读完这本书。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "We need to keep our voices quiet in here.",
                                      "translation_zh": "我们在这里要保持安静。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Of course. I'll speak softly.",
                                      "translation_zh": "当然，我会轻声说话。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "I usually study here after class.",
                                      "translation_zh": "我通常下课后在这里学习。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "I'd like to borrow this book, please.",
                                      "translation_zh": "我想借这本书，谢谢。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "What would you like to do with this book?",
                                      "translation_zh": "你想怎么处理这本书？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "I would like to borrow it, please.",
                                      "translation_zh": "我想借阅它，谢谢。"
                            }
                  ]
        ],
        "tasks": [
            {"id":"library-01-find","kind":"spoken_response","skill":"speaking","prompt":"Ask the librarian where the history section is.","instruction_zh":"你找不到历史书区。请直接开口向图书管理员询问，不要从选项中挑答案。可以先试着说完整句子。","accepted_answers":["Could you tell me where the history section is?","Where can I find the history books?","Excuse me, where is the history section?","Where is the history section?"],"answer":"Could you tell me where the history section is?","feedback_zh":"你完成了向图书管理员问路的口语表达。可以使用 Could you tell me where…? 礼貌地询问地点。"},
            {"id":"library-02-rule","kind":"single_choice","skill":"reading","prompt":"Books can be borrowed for two weeks. What does this mean?","instruction_zh":"理解图书馆规则：书可以借多久？","options":[{"id":"a","text":"Two days"},{"id":"b","text":"Two weeks"},{"id":"c","text":"Two months"}],"answer":"b","feedback_zh":"“for two weeks” 表示借阅期限为两周。"},
            {"id":"library-03-quiet","kind":"single_choice","skill":"vocabulary","prompt":"Please keep your voice _____ in the library.","instruction_zh":"图书馆需要保持安静，选择合适的词。","options":[{"id":"a","text":"quiet"},{"id":"b","text":"hungry"},{"id":"c","text":"expensive"}],"answer":"a","feedback_zh":"quiet 是“安静的”，常用于提醒大家保持安静。"},
            {"id":"library-04-plan","kind":"single_choice","skill":"grammar","prompt":"Emma usually _____ in the library after class.","instruction_zh":"usually 表示通常发生的习惯，选择正确形式。","options":[{"id":"a","text":"study"},{"id":"b","text":"studies"},{"id":"c","text":"studying"}],"answer":"b","feedback_zh":"主语 Emma 是第三人称单数，一般现在时动词通常加 -s。"},
            {"id":"library-05-writing","kind":"short_text","skill":"writing","prompt":"Write a polite sentence to tell the librarian what you would like to do.","instruction_zh":"你想告诉图书管理员：我想借这本书。试着用英文写出来。可以使用 I'd like to... 这个礼貌句型。","accepted_answers":["I'd like to borrow this book, please.","I would like to borrow this book, please."],"answer":"I'd like to borrow this book, please.","feedback_zh":"“I'd like to borrow this book, please.” 意思是“我想借这本书”，是礼貌、自然的表达。"},
        ]
    },
    {
        "id": "cambridge-station-01",
        "title": "在火车站出行",
        "summary": "和 Emma 一起确认站台、发车时间，并处理简单的出行问题。",
        "estimated_minutes": 18,
        "skills": ["listening", "speaking", "reading", "vocabulary", "grammar"],
        "dialogues": [
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Our train is leaving soon. Do you know the platform?",
                                      "translation_zh": "我们的火车快要出发了。你知道在哪个站台吗？"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "Which platform does the train leave from?",
                                      "translation_zh": "火车从哪个站台出发？"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "Please listen to the station announcement.",
                                      "translation_zh": "请听一下车站广播。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "The train leaves at quarter past nine.",
                                      "translation_zh": "火车九点一刻发车。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "This is a return ticket, so you can travel there and back.",
                                      "translation_zh": "这是往返票，你可以去程和返程都乘坐。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "That's exactly what I need.",
                                      "translation_zh": "这正是我需要的。"
                            }
                  ],
                  [
                            {
                                      "speaker": "emma",
                                      "text": "The train is delayed by twenty minutes.",
                                      "translation_zh": "火车晚点二十分钟。"
                            },
                            {
                                      "speaker": "leon",
                                      "text": "So we'll leave twenty minutes later?",
                                      "translation_zh": "所以我们会晚二十分钟出发吗？"
                            }
                  ]
        ],
        "tasks": [
            {"id":"station-01-platform","kind":"single_choice","skill":"speaking","prompt":"You need the platform number. What should you ask?","instruction_zh":"你想知道火车在哪个站台出发，选择自然的问法。","options":[{"id":"a","text":"Which platform does the train leave from?"},{"id":"b","text":"Where train yesterday?"},{"id":"c","text":"I platform number."}],"answer":"a","feedback_zh":"“Which platform …?” 可以用来询问站台。"},
            {"id":"station-02-time","kind":"single_choice","skill":"listening","prompt":"The announcement says: “The train leaves at quarter past nine.” What time is it?","instruction_zh":"先点击“听一听”听清句子，再选择发车时间。","audio_text":"The train leaves at quarter past nine.","options":[{"id":"a","text":"9:15"},{"id":"b","text":"9:45"},{"id":"c","text":"9:05"}],"answer":"a","feedback_zh":"quarter past nine 是九点一刻，也就是 9:15。"},
            {"id":"station-03-ticket","kind":"single_choice","skill":"vocabulary","prompt":"A return ticket lets you travel there and _____.","instruction_zh":"return ticket 是往返票，选择与 there 相对应的词。","options":[{"id":"a","text":"back"},{"id":"b","text":"quiet"},{"id":"c","text":"early"}],"answer":"a","feedback_zh":"there and back 表示往返。"},
            {"id":"station-04-delay","kind":"single_choice","skill":"reading","prompt":"“The train is delayed by 20 minutes.” What should passengers expect?","instruction_zh":"理解车站通知：列车会怎样？","options":[{"id":"a","text":"It will arrive or leave 20 minutes later."},{"id":"b","text":"It is cancelled."},{"id":"c","text":"It is 20 minutes early."}],"answer":"a","feedback_zh":"delayed by 20 minutes 表示延误 20 分钟。"}
        ]
    },

    {
        "id": "cambridge-classroom-01",
        "title": "在学院教室",
        "summary": "和同学参与课堂活动，提问、确认任务并表达自己的想法。",
        "estimated_minutes": 16,
        "skills": ["listening", "speaking", "vocabulary", "grammar", "writing"],
        "dialogues": [
            [{"speaker":"emma","text":"Good morning. Are you ready for today's lesson?","translation_zh":"早上好，你准备好今天的课程了吗？"},{"speaker":"leon","text":"Yes, I'm ready. What are we learning today?","translation_zh":"准备好了。我们今天学什么？"}],
            [{"speaker":"emma","text":"Please open your books to page twelve.","translation_zh":"请把书翻到第十二页。"},{"speaker":"leon","text":"Sorry, could you say that again?","translation_zh":"不好意思，你能再说一遍吗？"}],
            [{"speaker":"emma","text":"Work with a partner and discuss the question.","translation_zh":"和一位同伴一起讨论这个问题。"},{"speaker":"leon","text":"Shall we work together?","translation_zh":"我们一起完成吧？"}],
            [{"speaker":"emma","text":"What do you think about this idea?","translation_zh":"你怎么看这个想法？"},{"speaker":"leon","text":"I think it's interesting because it is useful.","translation_zh":"我觉得很有趣，因为它很实用。"}],
            [{"speaker":"emma","text":"Would you like to share your answer with the class?","translation_zh":"你愿意和全班分享你的答案吗？"},{"speaker":"leon","text":"Yes. I can explain my idea.","translation_zh":"愿意。我可以解释我的想法。"}]
        ],
        "tasks": [
            {"id":"classroom-01-ready","kind":"single_choice","skill":"speaking","prompt":"Your classmate asks: “Are you ready for today's lesson?”","instruction_zh":"同学问你是否准备好上课，选择自然的回答。","options":[{"id":"a","text":"Yes, I'm ready."},{"id":"b","text":"Yes, I readying."},{"id":"c","text":"I yesterday lesson."}],"answer":"a","feedback_zh":"“Yes, I'm ready.” 意思是“是的，我准备好了”。"},
            {"id":"classroom-02-repeat","kind":"single_choice","skill":"listening","prompt":"You didn't hear the teacher clearly. What should you say?","instruction_zh":"没听清老师的话，选择礼貌地请对方重复的表达。","options":[{"id":"a","text":"Could you say that again?"},{"id":"b","text":"You speak wrong."},{"id":"c","text":"I don't classroom."}],"answer":"a","feedback_zh":"“Could you say that again?” 是礼貌请求重复的常用表达。"},
            {"id":"classroom-03-partner","kind":"single_choice","skill":"vocabulary","prompt":"Work with a _____.","instruction_zh":"课堂上两人合作，选择合适的单词。","options":[{"id":"a","text":"partner"},{"id":"b","text":"window"},{"id":"c","text":"ticket"}],"answer":"a","feedback_zh":"partner 是“搭档、伙伴”。"},
            {"id":"classroom-04-think","kind":"single_choice","skill":"grammar","prompt":"I _____ this idea is useful.","instruction_zh":"表达自己的看法，选择正确的动词。","options":[{"id":"a","text":"thinking"},{"id":"b","text":"think"},{"id":"c","text":"thinks"}],"answer":"b","feedback_zh":"主语 I 搭配动词原形 think。"},
            {"id":"classroom-05-writing","kind":"short_text","skill":"writing","prompt":"Write one sentence to say you are ready for class.","instruction_zh":"请用英文写一句“我准备好上课了”。","accepted_answers":["I'm ready for class.","I am ready for class."],"answer":"I'm ready for class.","feedback_zh":"“I'm ready for class.” 表示“我准备好上课了”。"}
        ]
    },
    {
        "id": "cambridge-campus-01",
        "title": "漫步剑桥校园",
        "summary": "在校园里问路、辨认建筑，并邀请同学一起探索校园。",
        "estimated_minutes": 16,
        "skills": ["speaking", "listening", "reading", "vocabulary", "grammar"],
        "dialogues": [
            [{"speaker":"emma","text":"Excuse me, where is the college library?","translation_zh":"打扰一下，学院图书馆在哪里？"},{"speaker":"leon","text":"Go straight ahead and turn left.","translation_zh":"一直往前走，然后左转。"}],
            [{"speaker":"emma","text":"Is it next to the old hall?","translation_zh":"它在旧礼堂旁边吗？"},{"speaker":"leon","text":"Yes, it's opposite the garden.","translation_zh":"是的，它在花园对面。"}],
            [{"speaker":"emma","text":"The campus is beautiful today.","translation_zh":"今天校园真漂亮。"},{"speaker":"leon","text":"I agree. The buildings are very old.","translation_zh":"我同意。这些建筑很古老。"}],
            [{"speaker":"emma","text":"Would you like to explore the riverside after class?","translation_zh":"下课后你想去河边逛逛吗？"},{"speaker":"leon","text":"That sounds lovely. Let's go together.","translation_zh":"听起来不错，我们一起去吧。"}],
            [{"speaker":"emma","text":"We should meet in front of the main gate.","translation_zh":"我们应该在正门前见面。"},{"speaker":"leon","text":"Great. I'll see you there at three.","translation_zh":"好，三点在那里见。"}]
        ],
        "tasks": [
            {"id":"campus-01-directions","kind":"single_choice","skill":"speaking","prompt":"Someone asks where the library is. Choose a helpful direction.","instruction_zh":"有人问图书馆在哪里，选择正确的指路表达。","options":[{"id":"a","text":"Go straight ahead and turn left."},{"id":"b","text":"I am library."},{"id":"c","text":"The library is hungry."}],"answer":"a","feedback_zh":"“Go straight ahead and turn left.” 表示“一直往前走，然后左转”。"},
            {"id":"campus-02-opposite","kind":"single_choice","skill":"vocabulary","prompt":"The library is _____ the garden.","instruction_zh":"图书馆在花园对面，选择合适的方位词。","options":[{"id":"a","text":"opposite"},{"id":"b","text":"betweenly"},{"id":"c","text":"yesterday"}],"answer":"a","feedback_zh":"opposite 表示“在……对面”。"},
            {"id":"campus-03-building","kind":"single_choice","skill":"reading","prompt":"“The buildings are very old.” What does this tell you?","instruction_zh":"理解句子：校园里的建筑有什么特点？","options":[{"id":"a","text":"They are not new."},{"id":"b","text":"They are very small."},{"id":"c","text":"They are closed."}],"answer":"a","feedback_zh":"old 在这里表示“古老的”，not new 就是“不新”。"},
            {"id":"campus-04-invite","kind":"single_choice","skill":"grammar","prompt":"Would you like _____ the riverside?","instruction_zh":"would like 后面表达“想做某事”，选择正确形式。","options":[{"id":"a","text":"to explore"},{"id":"b","text":"exploring"},{"id":"c","text":"explore"}],"answer":"a","feedback_zh":"would like 后面常接 to + 动词原形。"},
            {"id":"campus-05-meeting","kind":"short_text","skill":"writing","prompt":"Write a sentence to say where you will meet your friend.","instruction_zh":"请写一句“我们在正门前见面”。可以使用 Let's meet...","accepted_answers":["Let's meet in front of the main gate.","We can meet in front of the main gate."],"answer":"Let's meet in front of the main gate.","feedback_zh":"“Let's meet in front of the main gate.” 表示“我们在正门前见面”。"}
        ]
    },
]


def swap_character_names(text: str) -> str:
    """Swap the two protagonist names without cascading replacements."""
    return text.replace("Emma", "__PEER_NAME__").replace("Leon", "Emma").replace("__PEER_NAME__", "Leon").replace("艾玛", "__PEER_ZH__").replace("利昂", "艾玛").replace("__PEER_ZH__", "利昂")


def public_scenario(scenario: dict[str, Any], protagonist: str = "leon") -> dict[str, Any]:
    """Hide answer keys and adapt dialogue roles to the saved protagonist."""
    female_route = protagonist == "emma"
    dialogues = []
    for turn in scenario.get("dialogues", []):
        public_turn = []
        for line in turn:
            item = dict(line)
            if female_route and item.get("speaker") in {"emma", "leon"}:
                item["speaker"] = "leon" if item["speaker"] == "emma" else "emma"
            public_turn.append(item)
        dialogues.append(public_turn)
    tasks = []
    for task in scenario["tasks"]:
        public_task = {key: value for key, value in task.items() if key not in {"answer", "feedback_zh", "accepted_answers"}}
        if female_route:
            for field in ("prompt", "instruction_zh"):
                if isinstance(public_task.get(field), str):
                    public_task[field] = swap_character_names(public_task[field])
        tasks.append(public_task)
    return {
        **{key: value for key, value in scenario.items() if key != "tasks"},
        "dialogues": dialogues,
        "tasks": tasks,
    }

def evaluate(scenario_id: str, task_id: str, answer: str) -> dict[str, Any]:
    scenario = next((item for item in SCENARIOS if item["id"] == scenario_id), None)
    if scenario is None:
        raise KeyError("情境不存在")
    task = next((item for item in scenario["tasks"] if item["id"] == task_id), None)
    if task is None:
        raise KeyError("任务不存在")
    if task["kind"] in {"short_text", "spoken_response"}:
        normalized = " ".join(answer.casefold().strip().split())
        accepted = {" ".join(value.casefold().strip().split()) for value in task.get("accepted_answers", [task["answer"]])}
        if not normalized or len(normalized) > 300:
            raise ValueError("请输入不超过300个字符的英文表达")
        correct = normalized in accepted
        if task["kind"] == "spoken_response":
            return {
                "correct": correct,
                "correct_option_id": "spoken-response" if correct else "",
                "feedback_zh": task["feedback_zh"] if correct else "这次识别到的表达与本题示例不完全一致。你可以再说一次，也可以先查看提示。系统目前按可识别的常见表达进行核对，暂不评价完整语义或发音准确度。",
            }
        return {
            "correct": correct,
            "correct_option_id": "written-response" if correct else "",
            "feedback_zh": task["feedback_zh"] if correct else "先检查句型和关键词，再试一次。参考句型：I'd like to…",
        }
    option_ids = {option["id"] for option in task["options"]}
    if answer not in option_ids:
        raise ValueError("请选择有效答案")
    return {
        "correct": answer == task["answer"],
        "correct_option_id": task["answer"],
        "feedback_zh": task["feedback_zh"],
    }


def find_scenario(scenario_id: str) -> dict[str, Any] | None:
    return next((item for item in SCENARIOS if item["id"] == scenario_id), None)
