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
        "estimated_minutes": 24,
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
        ,
            [{"speaker":"emma","text":"Would you like me to bring the bill?","translation_zh":"需要我把账单拿过来吗？"},{"speaker":"leon","text":"Yes, could we have the bill, please?","translation_zh":"好的，可以麻烦你把账单拿来吗？"}],
            [{"speaker":"emma","text":"Would you like to take the rest of your coffee away?","translation_zh":"你想把剩下的咖啡打包带走吗？"},{"speaker":"leon","text":"No, thank you. I'll finish it here.","translation_zh":"不用了，谢谢。我就在这里喝完。"}]],
        "tasks": [
            {"id":"cafe-01-choice","kind":"spoken_response","skill":"speaking","prompt":"Reply to Emma's invitation to sit by the window.","instruction_zh":"Emma 邀请你坐在窗边。请开口回答，表达你愿意接受邀请。","accepted_answers":["Yes, that would be lovely.","Yes, please.","That sounds lovely.","Sure, I'd love to."],"answer":"Yes, that would be lovely.","feedback_zh":"你完成了接受邀请的口语表达。可以用 Yes, that would be lovely. 礼貌地表示愿意。"},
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
        ,
            {"id":"cafe-07-bill","kind":"spoken_response","skill":"speaking","prompt":"Ask Emma politely to bring the bill.","instruction_zh":"你已经喝完咖啡，请用英文礼貌地请服务员拿账单。","accepted_answers":["Could we have the bill, please?","Could I have the bill, please?","Can we have the bill, please?","May I have the bill, please?"],"answer":"Could we have the bill, please?","feedback_zh":"Could we have…? 可以礼貌地提出请求。"},
            {"id":"cafe-08-finish","kind":"short_text","skill":"writing","prompt":"Write a short sentence to say you will finish your coffee here.","instruction_zh":"服务员问你是否需要打包。请写一句英文，表示你会在这里喝完。","accepted_answers":["I'll finish it here.","I will finish my coffee here.","No, thank you. I'll finish it here."],"answer":"I'll finish it here.","feedback_zh":"I'll finish it here. 表示“我会在这里喝完”。"}]
    },
    {
        "id": "cambridge-library-01",
        "title": "在学院图书馆",
        "summary": "和同学寻找书籍、询问借阅规则，并安静地讨论学习安排。",
        "estimated_minutes": 22,
        "skills": ["reading", "speaking", "writing", "vocabulary", "grammar"],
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
        ,
            [{"speaker":"emma","text":"You can renew the book online before it is due.","translation_zh":"你可以在到期前在线续借这本书。"},{"speaker":"leon","text":"Can I renew it if I need another week?","translation_zh":"如果我还需要一周，可以续借吗？"}],
            [{"speaker":"emma","text":"Please return the book to the desk by Friday.","translation_zh":"请在星期五之前把书还到服务台。"},{"speaker":"leon","text":"All right. I'll bring it back before Friday.","translation_zh":"好的，我会在星期五之前还回来。"}]],
        "tasks": [
            {"id":"library-01-find","kind":"spoken_response","skill":"speaking","prompt":"Ask the librarian where the history section is.","instruction_zh":"你找不到历史书区。请直接开口向图书管理员询问，不要从选项中挑答案。可以先试着说完整句子。","accepted_answers":["Could you tell me where the history section is?","Where can I find the history books?","Excuse me, where is the history section?","Where is the history section?"],"answer":"Could you tell me where the history section is?","feedback_zh":"你完成了向图书管理员问路的口语表达。可以使用 Could you tell me where…? 礼貌地询问地点。"},
            {"id":"library-02-rule","kind":"single_choice","skill":"reading","prompt":"Books can be borrowed for two weeks. What does this mean?","instruction_zh":"理解图书馆规则：书可以借多久？","options":[{"id":"a","text":"Two days"},{"id":"b","text":"Two weeks"},{"id":"c","text":"Two months"}],"answer":"b","feedback_zh":"“for two weeks” 表示借阅期限为两周。"},
            {"id":"library-03-quiet","kind":"single_choice","skill":"vocabulary","prompt":"Please keep your voice _____ in the library.","instruction_zh":"图书馆需要保持安静，选择合适的词。","options":[{"id":"a","text":"quiet"},{"id":"b","text":"hungry"},{"id":"c","text":"expensive"}],"answer":"a","feedback_zh":"quiet 是“安静的”，常用于提醒大家保持安静。"},
            {"id":"library-04-plan","kind":"single_choice","skill":"grammar","prompt":"Emma usually _____ in the library after class.","instruction_zh":"usually 表示通常发生的习惯，选择正确形式。","options":[{"id":"a","text":"study"},{"id":"b","text":"studies"},{"id":"c","text":"studying"}],"answer":"b","feedback_zh":"主语 Emma 是第三人称单数，一般现在时动词通常加 -s。"},
            {"id":"library-05-writing","kind":"short_text","skill":"writing","prompt":"Write a polite sentence to tell the librarian what you would like to do.","instruction_zh":"你想告诉图书管理员：我想借这本书。试着用英文写出来。可以使用 I'd like to... 这个礼貌句型。","accepted_answers":["I'd like to borrow this book, please.","I would like to borrow this book, please."],"answer":"I'd like to borrow this book, please.","feedback_zh":"“I'd like to borrow this book, please.” 意思是“我想借这本书”，是礼貌、自然的表达。"},
        
            {"id":"library-06-renew","kind":"spoken_response","skill":"speaking","prompt":"Ask whether you can renew the book for another week.","instruction_zh":"你还需要多读一周。请用英文询问能否续借。","accepted_answers":["Can I renew it for another week?","Could I renew this book for another week?","Can I keep it for another week?"],"answer":"Can I renew it for another week?","feedback_zh":"Can I renew…? 可以询问能否续借。"},
            {"id":"library-07-return","kind":"short_text","skill":"writing","prompt":"Write a sentence saying when you will return the book.","instruction_zh":"请写一句英文，告诉图书管理员你会在星期五之前还书。","accepted_answers":["I'll return the book before Friday.","I will bring the book back before Friday.","I'll bring it back before Friday."],"answer":"I'll return the book before Friday.","feedback_zh":"before Friday 表示“星期五之前”。"}]
    },
    {
        "id": "cambridge-station-01",
        "title": "在火车站出行",
        "summary": "和 Emma 一起确认站台、发车时间，并处理简单的出行问题。",
        "estimated_minutes": 20,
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
        ,
            [{"speaker":"emma","text":"The departure board shows platform four.","translation_zh":"出发信息屏显示在四号站台。"},{"speaker":"leon","text":"Excuse me, could you confirm that this is platform four?","translation_zh":"不好意思，你能确认这里是四号站台吗？"}],
            [{"speaker":"emma","text":"The announcement says the train will arrive twenty minutes late.","translation_zh":"广播说火车会晚到二十分钟。"},{"speaker":"leon","text":"I'll send a message to let my friend know.","translation_zh":"我给朋友发条消息告诉他。"}]],
        "tasks": [
            {"id":"station-01-platform","kind":"single_choice","skill":"speaking","prompt":"You need the platform number. What should you ask?","instruction_zh":"你想知道火车在哪个站台出发，选择自然的问法。","options":[{"id":"a","text":"Which platform does the train leave from?"},{"id":"b","text":"Where train yesterday?"},{"id":"c","text":"I platform number."}],"answer":"a","feedback_zh":"“Which platform …?” 可以用来询问站台。"},
            {"id":"station-02-time","kind":"single_choice","skill":"listening","prompt":"Listen to the train announcement. What time does the train leave?","instruction_zh":"先点击“听一听”听清句子，再选择发车时间。","audio_text":"The next train is due to depart at nine fifteen.","options":[{"id":"a","text":"9:15"},{"id":"b","text":"9:45"},{"id":"c","text":"9:05"}],"answer":"a","feedback_zh":"quarter past nine 是九点一刻，也就是 9:15。"},
            {"id":"station-03-ticket","kind":"single_choice","skill":"vocabulary","prompt":"A return ticket lets you travel there and _____.","instruction_zh":"return ticket 是往返票，选择与 there 相对应的词。","options":[{"id":"a","text":"back"},{"id":"b","text":"quiet"},{"id":"c","text":"early"}],"answer":"a","feedback_zh":"there and back 表示往返。"},
            {"id":"station-04-delay","kind":"single_choice","skill":"reading","prompt":"“The train is delayed by 20 minutes.” What should passengers expect?","instruction_zh":"理解车站通知：列车会怎样？","options":[{"id":"a","text":"It will arrive or leave 20 minutes later."},{"id":"b","text":"It is cancelled."},{"id":"c","text":"It is 20 minutes early."}],"answer":"a","feedback_zh":"delayed by 20 minutes 表示延误 20 分钟。"}
        ,
            {"id":"station-05-confirm","kind":"spoken_response","skill":"speaking","prompt":"Ask a member of staff to confirm the platform number.","instruction_zh":"你不确定站台是否正确。请用英文礼貌地向工作人员确认。","accepted_answers":["Could you confirm the platform number, please?","Is this platform four?","Could you tell me if this is platform four?","Can you confirm that this is platform four?"],"answer":"Could you confirm the platform number, please?","feedback_zh":"Could you confirm…? 可以礼貌地请对方确认信息。"},
            {"id":"station-06-message","kind":"short_text","skill":"writing","prompt":"Write a short message telling your friend that the train is twenty minutes late.","instruction_zh":"请给朋友写一句英文，告诉他火车晚点二十分钟。","accepted_answers":["The train is twenty minutes late.","My train is delayed by twenty minutes.","The train has been delayed by twenty minutes."],"answer":"The train is delayed by twenty minutes.","feedback_zh":"be delayed by twenty minutes 表示“晚点二十分钟”。"}]
    },

    {
        "id": "cambridge-classroom-01",
        "title": "在学院教室",
        "summary": "和同学参与课堂活动，提问、确认任务并表达自己的想法。",
        "estimated_minutes": 22,
        "skills": ["listening", "speaking", "vocabulary", "grammar", "writing"],
        "dialogues": [
            [{"speaker":"emma","text":"Good morning. Are you ready for today's lesson?","translation_zh":"早上好，你准备好今天的课程了吗？"},{"speaker":"leon","text":"Yes, I'm ready. What are we learning today?","translation_zh":"准备好了。我们今天学什么？"}],
            [{"speaker":"emma","text":"Please open your books to page twelve.","translation_zh":"请把书翻到第十二页。"},{"speaker":"leon","text":"Sorry, could you say that again?","translation_zh":"不好意思，你能再说一遍吗？"}],
            [{"speaker":"emma","text":"Work with a partner and discuss the question.","translation_zh":"和一位同伴一起讨论这个问题。"},{"speaker":"leon","text":"Shall we work together?","translation_zh":"我们一起完成吧？"}],
            [{"speaker":"emma","text":"What do you think about this idea?","translation_zh":"你怎么看这个想法？"},{"speaker":"leon","text":"I think it's interesting because it is useful.","translation_zh":"我觉得很有趣，因为它很实用。"}],
            [{"speaker":"emma","text":"Would you like to share your answer with the class?","translation_zh":"你愿意和全班分享你的答案吗？"},{"speaker":"leon","text":"Yes. I can explain my idea.","translation_zh":"愿意。我可以解释我的想法。"}]
        ,
            [{"speaker":"emma","text":"I didn't understand the last part of the assignment.","translation_zh":"我没有理解作业的最后一部分。"},{"speaker":"leon","text":"Could you explain what we need to do next?","translation_zh":"你能解释一下我们接下来需要做什么吗？"}],
            [{"speaker":"emma","text":"Our group presentation is due on Friday.","translation_zh":"我们小组的展示需要在星期五前完成。"},{"speaker":"leon","text":"Let's finish the slides together after class.","translation_zh":"我们下课后一起完成幻灯片吧。"}]],
        "tasks": [
            {"id":"classroom-01-ready","kind":"spoken_response","skill":"speaking","prompt":"Tell your classmate that you are ready for today's lesson.","instruction_zh":"同学问你是否准备好上课。请开口回答，告诉对方你准备好了。","accepted_answers":["Yes, I'm ready.","Yes, I am ready.","I'm ready for today's lesson.","I'm ready."],"answer":"Yes, I'm ready.","feedback_zh":"你完成了课堂回应。Yes, I'm ready. 是简洁自然的回答。"},
            {"id":"classroom-02-repeat","kind":"single_choice","skill":"listening","prompt":"You didn't hear the teacher clearly. What should you say?","instruction_zh":"没听清老师的话，选择礼貌地请对方重复的表达。","options":[{"id":"a","text":"Could you say that again?"},{"id":"b","text":"You speak wrong."},{"id":"c","text":"I don't classroom."}],"answer":"a","feedback_zh":"“Could you say that again?” 是礼貌请求重复的常用表达。"},
            {"id":"classroom-03-partner","kind":"single_choice","skill":"vocabulary","prompt":"Work with a _____.","instruction_zh":"课堂上两人合作，选择合适的单词。","options":[{"id":"a","text":"partner"},{"id":"b","text":"window"},{"id":"c","text":"ticket"}],"answer":"a","feedback_zh":"partner 是“搭档、伙伴”。"},
            {"id":"classroom-04-think","kind":"single_choice","skill":"grammar","prompt":"I _____ this idea is useful.","instruction_zh":"表达自己的看法，选择正确的动词。","options":[{"id":"a","text":"thinking"},{"id":"b","text":"think"},{"id":"c","text":"thinks"}],"answer":"b","feedback_zh":"主语 I 搭配动词原形 think。"},
            {"id":"classroom-05-writing","kind":"short_text","skill":"writing","prompt":"Write one sentence to say you are ready for class.","instruction_zh":"请用英文写一句“我准备好上课了”。","accepted_answers":["I'm ready for class.","I am ready for class."],"answer":"I'm ready for class.","feedback_zh":"“I'm ready for class.” 表示“我准备好上课了”。"}
        ,
            {"id":"classroom-06-clarify","kind":"spoken_response","skill":"speaking","prompt":"Ask your classmate to explain the next step of the assignment.","instruction_zh":"你不清楚作业接下来要做什么。请用英文礼貌地请求对方解释。","accepted_answers":["Could you explain what we need to do next?","Can you explain the next step, please?","What do we need to do next?","Could you tell me what to do next?"],"answer":"Could you explain what we need to do next?","feedback_zh":"Could you explain…? 可以礼貌地请求对方解释。"},
            {"id":"classroom-07-deadline","kind":"short_text","skill":"writing","prompt":"Write a sentence saying the group presentation is due on Friday.","instruction_zh":"请写一句英文，说明小组展示需要在星期五前完成。","accepted_answers":["Our group presentation is due on Friday.","The group presentation is due on Friday.","We need to finish our group presentation by Friday."],"answer":"Our group presentation is due on Friday.","feedback_zh":"be due on Friday 表示“星期五到期/需要在星期五前完成”。"}]
    },
    {
        "id": "cambridge-campus-01",
        "title": "漫步剑桥校园",
        "summary": "在校园里问路、辨认建筑，并邀请同学一起探索校园。",
        "estimated_minutes": 45,
        "skills": ["speaking", "listening", "reading", "writing", "vocabulary", "grammar"],
        "dialogues": [
            [{"speaker":"emma","text":"Excuse me, where is the college library?","translation_zh":"打扰一下，学院图书馆在哪里？"},{"speaker":"leon","text":"Go straight ahead and turn left.","translation_zh":"一直往前走，然后左转。"}],
            [{"speaker":"emma","text":"Is it next to the old hall?","translation_zh":"它在旧礼堂旁边吗？"},{"speaker":"leon","text":"Yes, it's opposite the garden.","translation_zh":"是的，它在花园对面。"}],
            [{"speaker":"emma","text":"The campus is beautiful today.","translation_zh":"今天校园真漂亮。"},{"speaker":"leon","text":"I agree. The buildings are very old.","translation_zh":"我同意。这些建筑很古老。"}],
            [{"speaker":"emma","text":"Would you like to explore the riverside after class?","translation_zh":"下课后你想去河边逛逛吗？"},{"speaker":"leon","text":"That sounds lovely. Let's go together.","translation_zh":"听起来不错，我们一起去吧。"}],
            [{"speaker":"emma","text":"We should meet in front of the main gate.","translation_zh":"我们应该在正门前见面。"},{"speaker":"leon","text":"Great. I'll see you there at three.","translation_zh":"好，三点在那里见。"}]
        ],
        "tasks": [
            {"id":"campus-01-directions","kind":"spoken_response","skill":"speaking","prompt":"Give directions to the college library.","instruction_zh":"有人向你问路。请开口告诉对方：一直往前走，然后左转。","accepted_answers":["Go straight ahead and turn left.","Go straight and turn left.","Walk straight ahead and turn left.","Go straight, then turn left."],"answer":"Go straight ahead and turn left.","feedback_zh":"你完成了指路表达。Go straight ahead and turn left. 表示“一直往前走，然后左转”。"},
            {"id":"campus-02-opposite","kind":"single_choice","skill":"vocabulary","prompt":"The library is _____ the garden.","instruction_zh":"图书馆在花园对面，选择合适的方位词。","options":[{"id":"a","text":"opposite"},{"id":"b","text":"between"},{"id":"c","text":"yesterday"}],"answer":"a","feedback_zh":"opposite 表示“在……对面”。"},
            {"id":"campus-03-building","kind":"single_choice","skill":"reading","prompt":"“The buildings are very old.” What does this tell you?","instruction_zh":"理解句子：校园里的建筑有什么特点？","options":[{"id":"a","text":"They are not new."},{"id":"b","text":"They are very small."},{"id":"c","text":"They are closed."}],"answer":"a","feedback_zh":"old 在这里表示“古老的”，not new 就是“不新”。"},
            {"id":"campus-04-invite","kind":"single_choice","skill":"grammar","prompt":"Would you like _____ the riverside?","instruction_zh":"would like 后面表达“想做某事”，选择正确形式。","options":[{"id":"a","text":"to explore"},{"id":"b","text":"exploring"},{"id":"c","text":"explore"}],"answer":"a","feedback_zh":"would like 后面常接 to + 动词原形。"},
            {"id":"campus-05-meeting","kind":"short_text","skill":"writing","prompt":"Write a sentence to say where you will meet your friend.","instruction_zh":"请写一句“我们在正门前见面”。可以使用 Let's meet...","accepted_answers":["Let's meet in front of the main gate.","We can meet in front of the main gate."],"answer":"Let's meet in front of the main gate.","feedback_zh":"“Let's meet in front of the main gate.” 表示“我们在正门前见面”。"}
        ]
    },
]



SCENE_METADATA: dict[str, dict[str, Any]] = {
    "cambridge-library-01": {
        "location_zh": "学院图书馆 · 历史阅览区",
        "episode_title": "为课程项目寻找资料",
        "story_goal_zh": "找到可靠的剑桥历史资料，向图书管理员确认借阅与续借方式。",
        "scene_image": "/assets/scenes/cambridge-library.svg",
        "story_arc_zh": "你正在准备一项课程小项目，需要自己寻找资料、判断信息并安排阅读。",
    },
    "cambridge-cafe-01": {
        "location_zh": "学院咖啡馆 · 柜台与窗边座位",
        "episode_title": "午后的咖啡时间",
        "story_goal_zh": "完成点单、选择座位，并自然地邀请同学安排下一次见面。",
        "scene_image": "/assets/scenes/cambridge-cafe.svg",
        "story_arc_zh": "咖啡馆里有同学、店员和不同的座位选择；你需要根据当下情况作出决定。",
    },
    "cambridge-classroom-01": {
        "location_zh": "学院教室 · 小组讨论区",
        "episode_title": "一起完成课堂项目",
        "story_goal_zh": "听懂课堂安排、表达个人观点，并与同学协商项目分工。",
        "scene_image": "/assets/scenes/cambridge-classroom.svg",
        "story_arc_zh": "课堂任务需要团队合作。你要提出自己的想法，也要听懂别人真正需要什么。",
    },
    "cambridge-campus-01": {
        "location_zh": "剑桥校园 · 学院庭院与活动公告栏",
        "episode_title": "校园里的新发现",
        "story_goal_zh": "帮助访客找到活动地点，并决定是否参加校园社团活动。",
        "scene_image": "/assets/scenes/cambridge-campus.svg",
        "story_arc_zh": "校园里不断遇见新的人和活动；路线、时间与个人选择都由你来决定。",
    },
}

# Additional episodes extend the same places without locking a cast to a location.
# Each added dialogue turn remains paired by index with its task.
SCENE_EXTENSIONS: dict[str, dict[str, Any]] = {
    "cambridge-cafe-01": {
        "dialogues": [[
                {"speaker": "barista", "speaker_name": "Barista", "speaker_role_zh": "咖啡师", "text": "We have a quiet table outside if you'd prefer.", "translation_zh": "如果你愿意，外面还有一张比较安静的桌子。"},
                {"speaker": "leon", "text": "Could we take a look before we decide?", "translation_zh": "我们可以先去看看再决定吗？"},
                {"speaker": "barista", "speaker_name": "Barista", "speaker_role_zh": "咖啡师", "text": "Of course. It's just beside the garden.", "translation_zh": "当然可以，就在花园旁边。"},
            ],
            [
                {"speaker": "emma", "text": "I have a free afternoon on Friday.", "translation_zh": "我周五下午有空。"},
                {"speaker": "leon", "text": "Would you like to meet after class?", "translation_zh": "你想下课后见面吗？"},
                {"speaker": "emma", "text": "That sounds nice. What time works for you?", "translation_zh": "听起来不错。你觉得几点合适？"},
            ],[
    {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同学", "text": "I usually drink tea after class. What about you?", "translation_zh": "我通常下课后喝茶。你呢？"},
    {"speaker": "leon", "text": "I like coffee.", "translation_zh": "我喜欢咖啡。"},
    {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同学", "text": "Nice! I want to try something new next time.", "translation_zh": "不错！下次我想试试新东西。"}
  ]],
        "tasks": [{"id": "cafe-07-seating", "kind": "spoken_response", "skill": "speaking", "prompt": "Ask the barista if you can look at the outside table before deciding.", "instruction_zh": "你还不确定要不要坐外面。请礼貌地问咖啡师，能否先去看看那张桌子。", "accepted_answers": ["Could we take a look before we decide?", "Can we see the table outside first?", "Could I have a look at the outside table first?"], "answer": "Could we take a look before we decide?", "feedback_zh": "你在表达自己的决定前，先礼貌地请求查看座位。Could we…? 可以用来提出礼貌请求。"},
            {"id": "cafe-08-invitation", "kind": "short_text", "skill": "writing", "prompt": "Write a short invitation to meet a classmate after class on Friday.", "instruction_zh": "请写一句邀请同学周五下课后见面的英文。可以使用礼貌邀请句型，也可以用简单自然的表达。", "accepted_answers": ["Would you like to meet after class on Friday?", "Do you want to meet after class on Friday?", "Let's meet after class on Friday."], "answer": "Would you like to meet after class on Friday?", "feedback_zh": "邀请别人时可以使用 Would you like to…?；重点是把见面时间和计划说清楚。"},{"id": "cafe-09-venus-drink", "kind": "spoken_response", "skill": "speaking", "prompt": "Tell your classmate what you usually drink.", "instruction_zh": "Venus 想了解你的饮品习惯。请用英文说说你通常喝什么。", "accepted_answers": ["I usually drink tea.", "I usually drink coffee.", "I usually drink water."], "answer": "I usually drink tea.", "feedback_zh": "usually 表示“通常”，可以用来描述自己的日常习惯。"}],
    },
    "cambridge-library-01": {
        "dialogues": [[
                {"speaker": "librarian", "speaker_name": "Librarian", "speaker_role_zh": "图书管理员", "text": "Are you looking for a book for your project?", "translation_zh": "你是在为课程项目找书吗？"},
                {"speaker": "leon", "text": "Yes. Could you recommend a book about Cambridge history?", "translation_zh": "是的。你能推荐一本关于剑桥历史的书吗？"},
                {"speaker": "librarian", "speaker_name": "Librarian", "speaker_role_zh": "图书管理员", "text": "This one is a good place to start.", "translation_zh": "这本书很适合作为入门读物。"},
            ],
            [
                {"speaker": "librarian", "speaker_name": "Librarian", "speaker_role_zh": "图书管理员", "text": "You can renew the book online before it is due.", "translation_zh": "到期前，你可以在线续借这本书。"},
                {"speaker": "leon", "text": "That's helpful. I'll check the due date.", "translation_zh": "这很有帮助。我会查看归还日期。"},
            ],[
    {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "I would start with this one. It is clear and easy to read.", "translation_zh": "我会从这本开始。它内容清楚，也很容易读。"},
    {"speaker": "leon", "text": "Could I borrow this book?", "translation_zh": "我可以借这本书吗？"},
    {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "Of course. You can return it after class.", "translation_zh": "当然可以。你可以下课后归还。"}
  ]],
        "tasks": [{"id": "library-06-recommend", "kind": "spoken_response", "skill": "speaking", "prompt": "Ask the librarian to recommend a book about Cambridge history.", "instruction_zh": "你正在准备课程项目。请向图书管理员询问，能否推荐一本关于剑桥历史的书。", "accepted_answers": ["Could you recommend a book about Cambridge history?", "Can you recommend a book about Cambridge history?", "Do you have a book about Cambridge history?"], "answer": "Could you recommend a book about Cambridge history?", "feedback_zh": "你提出了清楚的资料需求。Could you recommend…? 是向别人征求推荐的礼貌表达。"},
            {"id": "library-07-renew", "kind": "single_choice", "skill": "reading", "prompt": "You can renew the book online before it is due. What can you do?", "instruction_zh": "理解图书馆的续借规则：书到期前，你可以怎样做？", "options": [{"id": "a", "text": "Renew it online"}, {"id": "b", "text": "Keep it forever"}, {"id": "c", "text": "Return it to the café"}], "answer": "a", "feedback_zh": "renew 是“续借、续期”；before it is due 表示“到期之前”。"},{"id": "library-08-clara-borrow", "kind": "short_text", "skill": "writing", "prompt": "Write a polite question asking to borrow a book.", "instruction_zh": "Clara 推荐了一本书。请写一句礼貌的英文，询问能否借阅。", "accepted_answers": ["Could I borrow this book?", "Can I borrow this book?", "May I borrow this book?"], "answer": "Could I borrow this book?", "feedback_zh": "Could I…? 是礼貌请求；borrow 表示“借入”，不要和 lend（借出）混淆。"}],
    },
    "cambridge-classroom-01": {
        "dialogues": [
            [
                {"speaker": "tutor", "speaker_name": "Tutor", "speaker_role_zh": "导师", "text": "Let's hear one idea from each group.", "translation_zh": "我们来听听每个小组的一个想法。"},
                {"speaker": "leon", "text": "I think we should start with a short survey.", "translation_zh": "我认为我们应该先做一个简短的调查。"},
                {"speaker": "tutor", "speaker_name": "Tutor", "speaker_role_zh": "导师", "text": "What makes that a useful first step?", "translation_zh": "为什么你认为这是一个有用的第一步？"},
            ],
            [
                {"speaker": "emma", "text": "We need to divide the project into three parts.", "translation_zh": "我们需要把项目分成三个部分。"},
                {"speaker": "leon", "text": "I can prepare the introduction. Which part would you like to do?", "translation_zh": "我可以准备开场介绍。你想负责哪一部分？"},
            ],
            [
                {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同班同学", "text": "I love the survey idea! What if we ask students over lunch? It could be fun.", "translation_zh": "我喜欢问卷这个主意！要不我们午餐时问问同学？这样会很有意思。"},
                {"speaker": "leon", "text": "That could work. We should keep the questions short.", "translation_zh": "这个办法不错。我们应该把问题设计得简短一些。"},
                {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同班同学", "text": "Exactly! Three good questions, not twenty. Let's make it easy for everyone.", "translation_zh": "没错！三个好问题就够了，不用二十个。让大家都能轻松回答。"}
            ],
            [
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "A clear plan will make the presentation easier. Shall we agree on who introduces each section?", "translation_zh": "清晰的计划会让展示更顺利。我们先确定每个人负责介绍哪一部分，好吗？"},
                {"speaker": "leon", "text": "Good idea. Could you review the slides after your seminar?", "translation_zh": "好主意。你研讨课结束后能帮我们看看幻灯片吗？"},
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "Of course. I'll give you a few suggestions, and you can decide what works best.", "translation_zh": "当然。我会给你几点建议，最后由你们决定哪些最合适。"}
            ]
        ],
        "tasks": [
            {"id": "classroom-06-reason", "kind": "spoken_response", "skill": "speaking", "prompt": "Give one reason why a short survey could help your group project.", "instruction_zh": "导师追问你的理由。请用自己的英文说出一个理由，不要求和示例完全相同。", "accepted_answers": ["It can help us understand people's opinions.", "We can learn what people think.", "It gives us useful information.", "We can collect information quickly."], "answer": "It can help us understand people's opinions.", "feedback_zh": "表达观点时，补充 because 或一个具体理由，会让意思更完整。"},
            {"id": "classroom-07-role", "kind": "short_text", "skill": "writing", "prompt": "Write one sentence to tell your group which part you can prepare.", "instruction_zh": "请自己写一句话，告诉小组你愿意负责项目的哪一部分。", "accepted_answers": ["I can prepare the introduction.", "I can prepare the conclusion.", "I can make the slides.", "I can collect the information."], "answer": "I can prepare the introduction.", "feedback_zh": "I can… 可以清楚表达你愿意承担的任务；你也可以替换成自己真正想负责的工作。"},
            {"id": "classroom-08-venus-survey", "kind": "spoken_response", "skill": "speaking", "prompt": "Suggest one short question for the student survey.", "instruction_zh": "Venus 想让问卷有趣又简短。请用英文提出一个你想问同学的问题。", "accepted_answers": ["What is your favourite subject?", "Which subject do you enjoy most?", "How do you usually study?", "What do you like doing after class?"], "answer": "What is your favourite subject?", "feedback_zh": "你正在为真实的小组项目提出问题。问题可以有不同答案，重点是清楚、简短。"},
            {"id": "classroom-09-clara-review", "kind": "short_text", "skill": "writing", "prompt": "Write a polite message asking your classmate to review your slides after her seminar.", "instruction_zh": "请写一句礼貌的英文，邀请 Clara 在研讨课后帮忙检查幻灯片。", "accepted_answers": ["Could you review our slides after your seminar?", "Would you mind looking at our slides after your seminar?", "Can you check our slides after your seminar?"], "answer": "Could you review our slides after your seminar?", "feedback_zh": "Could you…? 可以礼貌地请求同学帮忙；review 表示检查并提出修改建议。"},
        ],
    },
    "cambridge-campus-01": {
        "dialogues": [
            [
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "The society fair starts at noon. If you have time, it is worth having a look.", "translation_zh": "社团展览中午开始。如果你有时间，值得去看看。"},
                {"speaker": "leon", "text": "I'm not sure which society would suit me.", "translation_zh": "我还不确定哪个社团适合我。"},
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "Take your time. Think about what you enjoy, not just what looks impressive.", "translation_zh": "慢慢考虑。想想自己真正喜欢什么，而不只是哪个看起来更厉害。"}
            ],
            [
                {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同学", "text": "Come on, let's check the photography society! They sometimes organise walks by the river.", "translation_zh": "走吧，我们去看看摄影社团！他们有时会组织河边漫步活动。"},
                {"speaker": "leon", "text": "That sounds fun. Do we need to sign up today?", "translation_zh": "听起来很有趣。我们今天就需要报名吗？"},
                {"speaker": "venus", "speaker_name": "Venus", "speaker_role_zh": "同学", "text": "Let's ask them first. No pressure — we can decide afterwards.", "translation_zh": "我们先去问问吧。不用有压力，之后再决定也不迟。"}
            ]
        ,
            [
                {"speaker": "visitor", "speaker_name": "Visitor", "speaker_role_zh": "校园访客", "text": "Excuse me, how can I get to the college hall?", "translation_zh": "打扰一下，请问学院礼堂怎么走？"},
                {"speaker": "leon", "text": "Walk past the garden. The hall is on your right.", "translation_zh": "经过花园，礼堂就在你的右边。"},
                {"speaker": "visitor", "speaker_name": "Visitor", "speaker_role_zh": "校园访客", "text": "Thank you. That's very clear.", "translation_zh": "谢谢，你说得很清楚。"},
            ],
            [
                {"speaker": "society_member", "speaker_name": "Society member", "speaker_role_zh": "社团成员", "text": "We're holding a photography club meeting this Saturday.", "translation_zh": "我们这个星期六有摄影社团活动。"},
                {"speaker": "leon", "text": "That sounds interesting. What time does it start?", "translation_zh": "听起来很有意思。活动几点开始？"},
            ],
            [
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "I'm a final-year student, and I'm also working on my doctorate.", "translation_zh": "我是一名大四学生，同时也在进行博士阶段的研究工作。"},
                {"speaker": "leon", "text": "What is your research about?", "translation_zh": "你的研究是关于什么的？"},
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "I'm studying how green spaces on campus affect students' wellbeing.", "translation_zh": "我正在研究校园绿地如何影响学生的身心状态。"},
            ],
            [
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "I need to prepare a short presentation about my research after the seminar.", "translation_zh": "研讨课后，我需要准备一份关于研究内容的简短展示。"},
                {"speaker": "leon", "text": "Would you like me to review your slides?", "translation_zh": "你希望我帮你检查一下幻灯片吗？"},
                {"speaker": "clara", "speaker_name": "Clara", "speaker_role_zh": "高年级学生", "text": "That would be helpful. Please check whether the main findings are clear.", "translation_zh": "那就太有帮助了。请帮我看看主要研究发现是否表达清楚。"},
            ],
        ],
        "tasks": [
            {"id": "campus-06-hall", "kind": "spoken_response", "skill": "speaking", "prompt": "Tell the visitor to walk past the garden. The hall is on their right.", "instruction_zh": "一位访客向你问路。请用英文告诉对方：经过花园，礼堂在右边。", "accepted_answers": ["Walk past the garden. The hall is on your right.", "Go past the garden. The hall is on your right.", "Walk past the garden and the hall is on your right."], "answer": "Walk past the garden. The hall is on your right.", "feedback_zh": "你给出了两条实用路线信息。past 表示经过，on your right 表示在你的右边。"},
            {"id": "campus-07-event", "kind": "single_choice", "skill": "listening", "prompt": "Listen to the society member. When is the photography club meeting?", "instruction_zh": "先听社团成员介绍活动，再确认摄影社团活动的日期。", "audio_text": "The photography society’s first meeting will take place this Saturday afternoon.", "options": [{"id": "a", "text": "This Saturday"}, {"id": "b", "text": "Next Monday"}, {"id": "c", "text": "Every morning"}], "answer": "a", "feedback_zh": "this Saturday 表示“这个星期六”，要注意区分 this 和 next。"},
            {"id": "campus-08-clara-advice", "kind": "spoken_response", "skill": "speaking", "prompt": "Tell your classmate one thing you enjoy and explain which society might suit you.", "instruction_zh": "Clara 提醒你根据真正的兴趣选择社团。请用简单英文说出一个兴趣，以及你想参加的社团。", "accepted_answers": ["I enjoy taking photos, so the photography society might suit me.", "I like reading, so I might join the book society.", "I enjoy sports, so the sports society could be a good choice.", "I like music, so I might join the music society."], "answer": "I enjoy taking photos, so the photography society might suit me.", "feedback_zh": "你把个人兴趣和选择联系起来了。so 可以自然地引出结果或决定。"},
            {"id": "campus-09-venus-sign-up", "kind": "short_text", "skill": "writing", "prompt": "Write a short question asking a society member whether you need to sign up today.", "instruction_zh": "Venus 想先问清楚报名方式。请写一句英文，询问今天是否需要报名。", "accepted_answers": ["Do we need to sign up today?", "Do I need to sign up today?", "Should we sign up today?"], "answer": "Do we need to sign up today?", "feedback_zh": "Do we need to…? 可以自然地询问是否有必要做某事。"},
            {"id": "campus-10-clara-research", "kind": "spoken_response", "skill": "speaking", "prompt": "Ask Clara what her research is about.", "instruction_zh": "Clara 正在介绍她的博士研究。请用英文问她研究的主题是什么。", "accepted_answers": ["What is your research about?", "Could you tell me what your research is about?", "What are you studying?"], "answer": "What is your research about?", "feedback_zh": "What is your research about? 可以自然地询问一个研究项目的主题。"},
            {"id": "campus-11-clara-slides", "kind": "short_text", "skill": "writing", "prompt": "Write a polite message offering to review Clara's research slides.", "instruction_zh": "Clara 需要准备研究展示。请写一句礼貌的英文，表示你愿意帮她检查幻灯片。", "accepted_answers": ["Would you like me to review your slides?", "I can review your slides if you like.", "I'd be happy to review your slides."], "answer": "Would you like me to review your slides?", "feedback_zh": "review your slides 表示检查幻灯片并提出修改建议；用 Would you like me to…? 可以礼貌地提出帮助。"},
        ],
    },
}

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
        hidden_fields = {"answer", "feedback_zh", "accepted_answers", "transfer_tag"}
        # Listening scripts must stay on the server; sending audio_text to the
        # browser would expose the answer in the scenario JSON before playback.
        if task.get("skill") == "listening":
            hidden_fields.add("audio_text")
        public_task = {key: value for key, value in task.items() if key not in hidden_fields}
        if female_route:
            for field in ("prompt", "instruction_zh"):
                if isinstance(public_task.get(field), str):
                    public_task[field] = swap_character_names(public_task[field])
        tasks.append(public_task)
    return {
        **{key: value for key, value in scenario.items() if key not in {"tasks", "dialogue_task_ids"}},
        "dialogues": dialogues,
        "tasks": tasks,
        # Stable, explicit linkage consumed by the frontend.
        "dialogue_task_ids": [str(task["id"]) for task in scenario["tasks"]],
    }


TRANSFER_PATTERNS: dict[str, dict[str, str]] = {
    "writing-want-to-infinitive": {
        "prompt": "In this new situation, write one sentence about something you want to do. Use “want to + verb”.",
        "instruction_zh": "换一个故事场景，写一句你现在想做的事。请使用 want to + 动词原形，不要照抄上一题。",
        "feedback_zh": "这次成功把刚练习的 want to 结构带到了新的情境中。",
    },
    "writing-although-contrast": {
        "prompt": "In this new situation, write a complete sentence using “although” to connect a difficulty with a result.",
        "instruction_zh": "换一个故事场景，用 although 把一个困难和结果连接成完整句子。",
        "feedback_zh": "这次成功把 although 让步结构迁移到了新的情境中。",
    },
    "writing-whereas-contrast": {
        "prompt": "In this new situation, compare two details using “whereas” in one complete sentence.",
        "instruction_zh": "换一个故事场景，用 whereas 在一个完整句子中对比两个事实。",
        "feedback_zh": "这次成功把 whereas 对比结构迁移到了新的情境中。",
    },
}


def build_transfer_dialogue(tag: str) -> list[dict[str, str]]:
    """Return a complete, context-specific exchange for a transfer task."""
    exchanges = {
        "writing-want-to-infinitive": [
            {"speaker": "emma", "text": "We have some free time before the seminar.", "translation_zh": "研讨课开始前，我们还有一点空闲时间。"},
            {"speaker": "leon", "text": "What would you like to do?", "translation_zh": "你想做点什么？"},
        ],
        "writing-although-contrast": [
            {"speaker": "emma", "text": "The weather is poor, but the campus tour is still going ahead.", "translation_zh": "天气不太好，但校园参观仍会照常进行。"},
            {"speaker": "leon", "text": "How could you describe both ideas in one sentence?", "translation_zh": "你怎样用一个句子把这两层意思表达出来？"},
        ],
        "writing-whereas-contrast": [
            {"speaker": "emma", "text": "The library is quiet, while the café is busy.", "translation_zh": "图书馆很安静，而咖啡馆则很热闹。"},
            {"speaker": "leon", "text": "How could you compare the two places?", "translation_zh": "你怎样比较这两个地方？"},
        ],
    }
    return [dict(line) for line in exchanges.get(tag, [])]


def scenario_content_issues(scenario: dict[str, Any]) -> list[str]:
    """Validate the task/dialogue contract before content reaches a learner."""
    tasks = scenario.get("tasks")
    dialogues = scenario.get("dialogues")
    issues: list[str] = []
    if not isinstance(tasks, list) or not tasks:
        return ["情境没有可学习的任务"]
    if not isinstance(dialogues, list) or len(dialogues) != len(tasks):
        return ["任务数量与对话段落数量不一致"]
    task_ids = [str(task.get("id") or "") for task in tasks if isinstance(task, dict)]
    if len(task_ids) != len(tasks) or any(not task_id for task_id in task_ids):
        issues.append("存在缺少 ID 的学习任务")
    elif len(set(task_ids)) != len(task_ids):
        issues.append("学习任务 ID 重复")
    for index, (task, dialogue) in enumerate(zip(tasks, dialogues, strict=True)):
        task_id = str(task.get("id") or f"index-{index}") if isinstance(task, dict) else f"index-{index}"
        if not isinstance(task, dict):
            issues.append(f"第 {index + 1} 个任务格式无效")
            continue
        if not isinstance(dialogue, list) or len(dialogue) < 2:
            issues.append(f"任务 {task_id} 的人物对话不足两句")
            continue
        speakers = set()
        for line in dialogue:
            if not isinstance(line, dict):
                issues.append(f"任务 {task_id} 含有无效对话行")
                continue
            speaker = str(line.get("speaker") or "").strip()
            if speaker:
                speakers.add(speaker)
            if not str(line.get("text") or "").strip():
                issues.append(f"任务 {task_id} 有空白英文对话")
            if not str(line.get("translation_zh") or "").strip():
                issues.append(f"任务 {task_id} 有缺失的中文翻译")
        if len(speakers) < 2:
            issues.append(f"任务 {task_id} 的对话没有形成双向交流")
        if not ({"emma", "leon"} & speakers):
            issues.append(f"任务 {task_id} 的对话没有包含学习者主角")
    return issues


def build_transfer_task(scenario_id: str, tag: str) -> dict[str, Any] | None:
    scenario = find_scenario(scenario_id)
    pattern = TRANSFER_PATTERNS.get(tag)
    if scenario is None or pattern is None:
        return None
    return {
        "id": "transfer-" + tag,
        "kind": "short_text",
        "skill": "writing",
        "prompt": pattern["prompt"],
        "instruction_zh": pattern["instruction_zh"],
        "answer": "",
        "feedback_zh": pattern["feedback_zh"],
        "transfer_tag": tag,
    }


def evaluate_transfer(task: dict[str, Any], answer: str) -> dict[str, Any]:
    import re
    normalized = " ".join(answer.casefold().strip().split())
    if not normalized or len(normalized) > 300:
        raise ValueError("请输入不超过300个字符的英文表达")
    tag = str(task["transfer_tag"])
    if tag == "writing-want-to-infinitive":
        missing_to = bool(re.search(r"\bwant\s+(?!to\b)[a-z]+\b", normalized))
        has_target = bool(re.search(r"\bwant\s+to\s+[a-z]+\b", normalized))
        if missing_to:
            correct = False
        elif has_target:
            correct = True
        else:
            return {
                "correct": None, "needs_review": True, "correct_option_id": "",
                "feedback_zh": "这句话没有出现足够明确的 want to 结构，暂时无法验证迁移；这次不判错，也不计入评分。",
            }
    else:
        keyword = "although" if tag == "writing-although-contrast" else "whereas"
        if not re.search(r"\b" + keyword + r"\b", normalized):
            correct = False
        else:
            # Conservative check: only credit a transfer when both clauses have
            # an explicit subject and a recognisable finite verb.
            clause = re.compile(
                r"\b(?:i|you|we|they|he|she|it|there|this|that|these|those|"
                r"(?:the|a|an|my|our|their)\s+[a-z]+(?:\s+[a-z]+){0,2}|"
                r"students|people|books|weather|library|cafe|café|train|journey|class|teacher|friend)"
                r"\s+(?:am|is|are|was|were|be|been|being|have|has|had|do|does|did|"
                r"can|could|will|would|should|may|might|must|go|goes|went|work|works|worked|"
                r"learn|learns|learned|enjoy|enjoys|enjoyed|like|likes|liked|need|needs|needed|"
                r"cost|costs|prefer|prefers|preferred|take|takes|took|make|makes|made|"
                r"help|helps|helped|feel|feels|felt|seem|seems|seemed)\b",
                re.IGNORECASE,
            )
            before, after = normalized.split(keyword, 1)
            if keyword == "although" and not before.strip():
                if "," not in after:
                    correct = None
                else:
                    subordinate, main_clause = after.split(",", 1)
                    correct = bool(clause.search(subordinate) and clause.search(main_clause))
            else:
                correct = bool(clause.search(before) and clause.search(after))
            if correct is False:
                correct = None
    if correct is None:
        return {
            "correct": None, "needs_review": True, "correct_option_id": "",
            "feedback_zh": "我看到了目标连接词，但目前无法可靠确认两部分是否都构成完整句子。这次先不判对错，也不计入掌握度；可以补充主语和动词后再试。",
        }
    if not correct:
        return {
            "correct": False, "correct_option_id": "",
            "feedback_zh": "这次还没有在新情境中使用目标连接词。回想刚才的提示，再试着组织一个完整句子。",
            "error_tags": [tag],
        }
    return {
        "correct": True, "correct_option_id": "written-response",
        "feedback_zh": task["feedback_zh"],
    }


def evaluate(scenario_id: str, task_id: str, answer: str) -> dict[str, Any]:
    scenario = find_scenario(scenario_id)
    if scenario is None:
        raise KeyError("情境不存在")
    task = next((item for item in scenario["tasks"] if item["id"] == task_id), None)
    if task is None and task_id.startswith("transfer-"):
        tag = task_id.removeprefix("transfer-")
        task = build_transfer_task(scenario_id, tag)
        if task is not None:
            return evaluate_transfer(task, answer)
    if task is None:
        raise KeyError("任务不存在")
    if task["kind"] in {"short_text", "spoken_response"}:
        normalized = " ".join(answer.casefold().strip().split())
        accepted = {" ".join(value.casefold().strip().split()) for value in task.get("accepted_answers", [task["answer"]])}
        if not normalized or len(normalized) > 300:
            raise ValueError("请输入不超过300个字符的英文表达")
        correct = normalized in accepted
        if task["kind"] == "spoken_response" and not correct:
            return {
                "correct": None,
                "needs_review": True,
                "correct_option_id": "",
                "feedback_zh": "我听到了你的表达，但它和当前题目收录的示范说法不完全一致。自然口语可以有很多正确说法；在没有可靠语义判断前，这次先不判错，也不计入能力评分。你可以查看提示，或换一种说法再试。",
            }
        if task["kind"] == "short_text" and not correct:
            # Apply only a narrow, explicit grammar rule when the learner's
            # sentence contains a clearly detectable structure gap.
            if task_id == "library-05-writing":
                import re
                if re.search(r"\bwant\s+(?!to\b)[a-z]+", normalized):
                    return {
                        "correct": False,
                        "correct_option_id": "",
                        "feedback_zh": "这里表达“想做某事”时，want 后面需要接 to + 动词原形，例如：I want to borrow this book. 这次发现的是一个明确的句型问题。",
                        "error_tags": ["writing-want-to-infinitive"],
                    }
            return {
                "correct": None,
                "needs_review": True,
                "correct_option_id": "",
                "feedback_zh": "你的句子和示范句不完全一样，但写作可以有不同的正确表达。当前题目还不能可靠判断其他表达的语义，这次先不判错，也不计入能力评分。",
            }
        return {
            "correct": True,
            "correct_option_id": "spoken-response" if task["kind"] == "spoken_response" else "written-response",
            "feedback_zh": task["feedback_zh"],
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
    base = next((item for item in SCENARIOS if item["id"] == scenario_id), None)
    if base is None:
        return None
    scenario = {
        **base,
        **SCENE_METADATA.get(scenario_id, {}),
        "dialogues": [*base.get("dialogues", []), *SCENE_EXTENSIONS.get(scenario_id, {}).get("dialogues", [])],
        "tasks": [*base.get("tasks", []), *SCENE_EXTENSIONS.get(scenario_id, {}).get("tasks", [])],
    }
    return scenario
