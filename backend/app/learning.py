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
            {"id":"library-01-find","kind":"single_choice","skill":"speaking","prompt":"You cannot find the history section. What should you ask?","instruction_zh":"你找不到历史书区，怎样礼貌地向图书管理员询问？","options":[{"id":"a","text":"Could you tell me where the history section is?"},{"id":"b","text":"I history where."},{"id":"c","text":"Give history now."}],"answer":"a","feedback_zh":"“Could you tell me where … is?” 是礼貌询问地点的自然表达。"},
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
        "id": "cambridge-society-fair-01",
        "title": "学院社团招新日",
        "summary": "和同学了解摄影社团、询问活动安排并完成报名。",
        "estimated_minutes": 18,
        "skills": ["listening", "speaking", "vocabulary", "grammar", "reading", "writing"],
        "dialogues": [
            [
                {"speaker": "emma", "text": "Have you decided which society to join?", "translation_zh": "你决定加入哪个社团了吗？"},
                {"speaker": "leon", "text": "I'm thinking about the photography society.", "translation_zh": "我正在考虑摄影社团。"}
            ],
            [
                {"speaker": "emma", "text": "It meets on Wednesday evenings in the art studio.", "translation_zh": "他们每周三晚上在艺术工作室活动。"},
                {"speaker": "leon", "text": "That works for me. Do I need to bring a camera?", "translation_zh": "我时间合适。我需要自己带相机吗？"}
            ],
            [
                {"speaker": "emma", "text": "You can borrow one during your first few meetings.", "translation_zh": "前几次活动你可以借用相机。"},
                {"speaker": "leon", "text": "Great. Where can I sign up?", "translation_zh": "太好了。我在哪里报名？"}
            ],
            [
                {"speaker": "emma", "text": "There's a membership form at the welcome desk.", "translation_zh": "接待台那里有一张会员申请表。"},
                {"speaker": "leon", "text": "I'll fill it in after the tour.", "translation_zh": "参观结束后我就填写。"}
            ],
            [
                {"speaker": "emma", "text": "The first meeting starts at half past six.", "translation_zh": "第一次活动六点半开始。"},
                {"speaker": "leon", "text": "I'll arrive a little early.", "translation_zh": "我会提前一会儿到。"}
            ],
            [
                {"speaker": "venus", "text": "Hi! I'm in the photography society. Beginners are always welcome.", "translation_zh": "嗨！我就是摄影社的成员。我们非常欢迎初学者。"},
                {"speaker": "emma", "text": "You can also bring a friend if you like.", "translation_zh": "如果你愿意，也可以带一位朋友来。"},
                {"speaker": "leon", "text": "That sounds like a good idea. Shall we go to the desk now?", "translation_zh": "听起来不错。我们现在去接待台吧？"}
            ]
        ],
        "tasks": [
            {
                "id": "society-01-join",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "You are interested in the photography society. What is a natural reply?",
                "instruction_zh": "选择自然表达加入意愿的回答。",
                "options": [
                    {"id": "a", "text": "I'd love to find out more about it."},
                    {"id": "b", "text": "I am society yesterday."},
                    {"id": "c", "text": "The camera is Wednesday."}
                ],
                "answer": "a",
                "feedback_zh": "I'd love to find out more 是自然表达兴趣、希望了解更多的说法。"
            },
            {
                "id": "society-02-listen",
                "kind": "single_choice",
                "skill": "listening",
                "prompt": "When does the first photography society meeting start?",
                "instruction_zh": "先点击播放听力材料，再选择活动开始时间。",
                "audio_text": "The first photography society meeting starts on Wednesday at half past six in the evening.",
                "options": [
                    {"id": "a", "text": "6:30 p.m. on Wednesday"},
                    {"id": "b", "text": "6:30 p.m. on Thursday"},
                    {"id": "c", "text": "5:30 p.m. on Wednesday"}
                ],
                "answer": "a",
                "feedback_zh": "half past six 是六点半；Wednesday 是星期三。"
            },
            {
                "id": "society-03-vocabulary",
                "kind": "single_choice",
                "skill": "vocabulary",
                "prompt": "A membership form is used to _____.",
                "instruction_zh": "理解 membership form 在社团报名场景中的用途。",
                "options": [
                    {"id": "a", "text": "apply to join a group"},
                    {"id": "b", "text": "borrow a train"},
                    {"id": "c", "text": "reserve a restaurant table"}
                ],
                "answer": "a",
                "feedback_zh": "membership form 是会员申请表，用来申请加入组织或社团。"
            },
            {
                "id": "society-04-grammar",
                "kind": "single_choice",
                "skill": "grammar",
                "prompt": "The photography society _____ every Wednesday evening.",
                "instruction_zh": "society 是单数主语，选择正确的动词形式。",
                "options": [
                    {"id": "a", "text": "meet"},
                    {"id": "b", "text": "meets"},
                    {"id": "c", "text": "meeting"}
                ],
                "answer": "b",
                "feedback_zh": "一般现在时中，第三人称单数主语 society 后使用 meets。"
            },
            {
                "id": "society-05-reading",
                "kind": "single_choice",
                "skill": "reading",
                "prompt": "Read: “New members may borrow a camera for their first three meetings.” How long can they borrow one?",
                "instruction_zh": "阅读社团说明，找出可以借用相机的时间范围。",
                "options": [
                    {"id": "a", "text": "For the first three meetings"},
                    {"id": "b", "text": "For the whole academic year"},
                    {"id": "c", "text": "For one afternoon only"}
                ],
                "answer": "a",
                "feedback_zh": "first three meetings 指最初的三次活动。"
            },
            {
                "id": "society-06-writing",
                "kind": "short_text",
                "skill": "writing",
                "prompt": "Write one polite sentence to say you want to join the photography society.",
                "instruction_zh": "写一句礼貌的英文报名表达。可以使用 I'd like to join...。",
                "accepted_answers": [
                    "I'd like to join the photography society.",
                    "I would like to join the photography society."
                ],
                "answer": "I'd like to join the photography society.",
                "feedback_zh": "I'd like to join... 是礼貌表达加入意愿的常用句型。"
            }
        ]
    },
    {
        "id": "cambridge-careers-office-01",
        "title": "学院实习咨询日",
        "summary": "了解实习说明会、阅读申请要求，并练习询问岗位信息。",
        "estimated_minutes": 18,
        "skills": ["listening", "speaking", "vocabulary", "grammar", "reading", "writing"],
        "dialogues": [
            [
                {"speaker": "emma", "text": "Are you going to the internship information session?", "translation_zh": "你要去参加实习信息说明会吗？"},
                {"speaker": "leon", "text": "Yes. I'm interested in a placement this summer.", "translation_zh": "是的。我对今年夏天的实习岗位很感兴趣。"}
            ],
            [
                {"speaker": "emma", "text": "The session starts at half past ten in Room 204.", "translation_zh": "说明会十点半在204教室开始。"},
                {"speaker": "leon", "text": "Thanks. Should I bring anything?", "translation_zh": "谢谢。我需要带什么吗？"}
            ],
            [
                {"speaker": "emma", "text": "Bring a copy of your CV and a notebook.", "translation_zh": "带一份简历和一个笔记本。"},
                {"speaker": "leon", "text": "I have updated my CV this week.", "translation_zh": "我这周更新了简历。"}
            ],
            [
                {"speaker": "emma", "text": "The application deadline is Friday afternoon.", "translation_zh": "申请截止时间是星期五下午。"},
                {"speaker": "leon", "text": "Then I should prepare my documents today.", "translation_zh": "那我今天就应该准备好材料。"}
            ],
            [
                {"speaker": "emma", "text": "You can ask the careers adviser about the daily responsibilities.", "translation_zh": "你可以向职业顾问询问日常工作职责。"},
                {"speaker": "clara", "text": "Hi, I'm Clara. I'm in my final year, and I'm currently doing an internship.", "translation_zh": "你好，我是 Clara。我正在读最后一年，目前也在实习。"},
                {"speaker": "leon", "text": "It's nice to meet you. I'd also like to know how long the placement lasts.", "translation_zh": "很高兴认识你。我还想知道实习会持续多久。"}
            ],
            [
                {"speaker": "emma", "text": "Let's arrive ten minutes early so we can find good seats.", "translation_zh": "我们提前十分钟到，这样可以找到合适的座位。"},
                {"speaker": "leon", "text": "Good idea. I'll see you outside Room 204.", "translation_zh": "好主意。我们在204教室外见。"}
            ]
        ],
        "tasks": [
            {
                "id": "career-01-listen",
                "kind": "single_choice",
                "skill": "listening",
                "prompt": "Where and when does the internship information session take place?",
                "instruction_zh": "先播放听力材料，再选择正确的地点和时间。",
                "audio_text": "The internship information session begins at half past ten in Room two hundred and four.",
                "options": [
                    {"id": "a", "text": "10:30 in Room 204"},
                    {"id": "b", "text": "10:00 in Room 240"},
                    {"id": "c", "text": "11:30 in Room 204"}
                ],
                "answer": "a",
                "feedback_zh": "half past ten 是十点半；Room 204 是204教室。"
            },
            {
                "id": "career-02-reading",
                "kind": "single_choice",
                "skill": "reading",
                "prompt": "Read: “Please submit your application and CV by Friday at 4 p.m.” What is the deadline?",
                "instruction_zh": "阅读申请通知，判断最晚提交时间。",
                "options": [
                    {"id": "a", "text": "Friday at 4 p.m."},
                    {"id": "b", "text": "Saturday at 4 p.m."},
                    {"id": "c", "text": "Friday at 9 a.m."}
                ],
                "answer": "a",
                "feedback_zh": "by Friday at 4 p.m. 表示最迟星期五下午四点前提交。"
            },
            {
                "id": "career-03-vocabulary",
                "kind": "single_choice",
                "skill": "vocabulary",
                "prompt": "In a job application, what does “CV” mean?",
                "instruction_zh": "理解求职和实习场景中的常见词汇。",
                "options": [
                    {"id": "a", "text": "A document describing your education and experience"},
                    {"id": "b", "text": "A timetable for university buses"},
                    {"id": "c", "text": "A list of classroom rules"}
                ],
                "answer": "a",
                "feedback_zh": "CV 是个人简历，通常介绍教育经历、技能和工作经验。"
            },
            {
                "id": "career-04-grammar",
                "kind": "single_choice",
                "skill": "grammar",
                "prompt": "I _____ my CV this week.",
                "instruction_zh": "this week 表示从过去持续到现在的时间范围，选择自然的表达。",
                "options": [
                    {"id": "a", "text": "update"},
                    {"id": "b", "text": "have updated"},
                    {"id": "c", "text": "updating"}
                ],
                "answer": "b",
                "feedback_zh": "have updated 是现在完成时，强调本周已经完成的更新。"
            },
            {
                "id": "career-05-speaking",
                "kind": "single_choice",
                "skill": "speaking",
                "prompt": "You want to ask about the daily responsibilities of an internship. What should you say?",
                "instruction_zh": "选择礼貌、自然的询问方式。",
                "options": [
                    {"id": "a", "text": "Could you tell me more about the daily responsibilities, please?"},
                    {"id": "b", "text": "You responsibility yesterday?"},
                    {"id": "c", "text": "I am the daily."}
                ],
                "answer": "a",
                "feedback_zh": "Could you tell me more about... 是礼貌询问详细信息的常用句型。"
            },
            {
                "id": "career-06-writing",
                "kind": "short_text",
                "skill": "writing",
                "prompt": "Write one sentence to say you are interested in applying for the internship.",
                "instruction_zh": "写一句清楚、自然的英文表达。",
                "accepted_answers": [
                    "I am interested in applying for the internship.",
                    "I'm interested in applying for the internship."
                ],
                "answer": "I am interested in applying for the internship.",
                "feedback_zh": "be interested in 后面接名词或动词-ing 形式。"
            }
        ]
    }
]


def swap_character_names(text: str) -> str:
    """Swap the two protagonist names without cascading replacements."""
    return text.replace("Emma", "__PEER_NAME__").replace("Leon", "Emma").replace("__PEER_NAME__", "Leon").replace("艾玛", "__PEER_ZH__").replace("利昂", "艾玛").replace("__PEER_ZH__", "利昂")


def public_scenario(scenario: dict[str, Any], protagonist: str = "leon") -> dict[str, Any]:
    """Never send answer keys before submission; adapt peer roles to the saved protagonist."""
    female_route = protagonist == "emma"
    dialogues = []
    for turn in scenario["dialogues"]:
        public_turn = []
        for line in turn:
            item = dict(line)
            if female_route and item["speaker"] in {"emma", "leon"}:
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
        **{key: value for key, value in scenario.items() if key not in {"tasks", "dialogues"}},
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
    if task["kind"] == "short_text":
        normalized = " ".join(answer.casefold().strip().split())
        accepted = {" ".join(value.casefold().strip().split()) for value in task.get("accepted_answers", [task["answer"]])}
        if not normalized or len(normalized) > 300:
            raise ValueError("请输入不超过300个字符的英文表达")
        correct = normalized in accepted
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
