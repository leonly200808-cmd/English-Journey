"""Offline, context-aware vocabulary notes for the in-app tap-to-lookup experience."""

# phonetic, Chinese meaning, part of speech, usage note, example, example translation
WORDS = {
    "would": ("/wʊd/", "会；愿意", "情态动词", "常用于礼貌地提出请求或表达意愿。常见结构：Would you like + 名词 / to do...?；would 后接动词原形。", "Would you like to sit here?", "你愿意坐在这里吗？"),
    "like": ("/laɪk/", "喜欢；想要", "动词 / 介词", "表示“喜欢”时，后面可接名词或动词-ing；在 Would you like...? 中表示礼貌地询问“想要……吗”。", "I like reading. / Would you like some tea?", "我喜欢阅读。/ 你想喝点茶吗？"),
    "lovely": ("/ˈlʌvli/", "美好的；令人愉快的", "形容词", "用来描述人、事物或感受；可放在名词前，也可放在 be 动词后。", "That sounds lovely.", "听起来很不错。"),
    "window": ("/ˈwɪndoʊ/", "窗户", "名词", "可数名词，单数前通常需要 a / the；常见搭配：by the window（在窗边）。", "I'd like a seat by the window.", "我想要一个靠窗的座位。"),
    "please": ("/pliːz/", "请；劳驾", "礼貌用语", "可放在请求句句首或句末，让语气更礼貌。", "Please speak slowly.", "请说慢一点。"),
    "sit": ("/sɪt/", "坐；就座", "动词", "常用 sit down（坐下）；表示坐在某处可用 sit by / near / next to...。", "Please sit by the window.", "请坐在窗边。"),
    "by": ("/baɪ/", "在……旁边；通过", "介词", "表示位置时，by + 地点/物体，意思是“在……旁边”；后面通常接名词或代词。", "She is sitting by the window.", "她正坐在窗边。"),
    "coffee": ("/ˈkɔːfi/", "咖啡", "名词", "通常作不可数名词；点单时可说 a coffee，表示一杯咖啡。", "I'd like a hot coffee, please.", "请给我一杯热咖啡。"),
    "hot": ("/hɑːt/", "热的；烫的", "形容词", "描述温度，通常放在名词前；也可放在 be 动词后。", "I'd like a hot coffee.", "我想要一杯热咖啡。"),
    "water": ("/ˈwɔːtər/", "水", "名词", "通常是不可数名词；表达一杯水可说 a glass of water。", "Could I have a glass of water?", "我可以要一杯水吗？"),
    "glass": ("/ɡlæs/", "玻璃杯；玻璃", "名词", "表示饮用的杯子时是可数名词；a glass of + 不可数名词，表示“一杯……”。", "A glass of water, please.", "请给我一杯水。"),
    "people": ("/ˈpiːpəl/", "人；人们", "名词（复数意义）", "people 通常表示复数，作主语时动词用复数形式；一般不加 -s。", "People are waiting outside.", "人们正在外面等候。"),
    "waiting": ("/ˈweɪtɪŋ/", "正在等待", "动词现在分词", "常与 be 动词搭配构成现在进行时：am/is/are + waiting，表示此刻正在等。", "They are waiting outside.", "他们正在外面等候。"),
    "outside": ("/ˌaʊtˈsaɪd/", "在外面；外面", "副词 / 介词", "可表示动作发生的地点；作介词时后面可接名词。", "People are waiting outside.", "人们正在外面等候。"),
    "pay": ("/peɪ/", "付款；支付", "动词", "常见结构：pay by card（刷卡付款）、pay for something（为某物付款）。", "Can I pay by card?", "我可以刷卡付款吗？"),
    "card": ("/kɑːrd/", "卡；银行卡", "名词", "可数名词；pay by card 表示“用银行卡付款”，by 在这里表示方式。", "Can I pay by card?", "我可以刷卡付款吗？"),
    "anything": ("/ˈeniθɪŋ/", "任何东西；任何事", "代词", "常用于疑问句和否定句；Do you need anything else? 表示“你还需要别的吗？”", "Do you need anything else?", "你还需要别的吗？"),
    "else": ("/els/", "其他的；另外", "副词", "常放在疑问代词或不定代词之后，如 something else、anything else。", "Would you like anything else?", "你还想要别的吗？"),
    "usually": ("/ˈjuːʒuəli/", "通常；经常", "频率副词", "表示习惯或经常发生的事。一般放在实义动词前、be 动词后；常与一般现在时连用。", "Emma usually studies here.", "Emma 通常在这里学习。"),
    "quiet": ("/ˈkwaɪət/", "安静的", "形容词", "be quiet 表示“保持安静”；keep your voice quiet 表示“说话声音轻一些”。", "Please keep quiet in the library.", "请在图书馆保持安静。"),
    "noisy": ("/ˈnɔɪzi/", "吵闹的", "形容词", "描述环境或人发出的噪声；可放在 be 动词后或名词前。", "The room is noisy.", "这个房间很吵。"),
    "opposite": ("/ˈɑːpəzɪt/", "在……对面；相反的", "介词 / 形容词", "表示位置时，opposite + 地点，意为“在……对面”。", "The library is opposite the garden.", "图书馆在花园对面。"),
    "partner": ("/ˈpɑːrtnər/", "搭档；伙伴", "名词", "常见搭配：work with a partner（与搭档合作）。", "Work with a partner.", "和一位搭档合作。"),
    "think": ("/θɪŋk/", "认为；思考", "动词", "表达观点常用 I think + 句子；主语是 I 时用 think，不加 -s。", "I think this idea is useful.", "我认为这个想法很有用。"),
    "idea": ("/aɪˈdiːə/", "想法；主意", "名词", "可数名词，单数前通常用 an / the；常见搭配：a good idea。", "I have an idea.", "我有一个主意。"),
    "useful": ("/ˈjuːsfəl/", "有用的；实用的", "形容词", "描述某物有帮助；常用结构：be useful for + 名词 / doing。", "This book is useful for learning English.", "这本书对学英语很有用。"),
    "explore": ("/ɪkˈsplɔːr/", "探索；游览", "动词", "would like 后接 to + 动词原形，因此说 would like to explore。", "Would you like to explore the campus?", "你想逛逛校园吗？"),
    "should": ("/ʃʊd/", "应该", "情态动词", "should 后面直接接动词原形，不加 to，也不随主语变化。", "We should meet at the gate.", "我们应该在大门见面。"),
    "meet": ("/miːt/", "见面；遇见", "动词", "表示约见某人或在某地碰面；meet + 人/地点。", "Let's meet at three.", "我们三点见面吧。"),
    "straight": ("/streɪt/", "直地；笔直的", "副词 / 形容词", "问路时 go straight ahead 表示“一直往前走”。", "Go straight ahead.", "一直往前走。"),
    "turn": ("/tɜːrn/", "转弯；转动", "动词 / 名词", "问路指示中 turn left / right 表示左转 / 右转。", "Turn left at the library.", "在图书馆左转。"),
    "because": ("/bɪˈkɔːz/", "因为", "连词", "because 后面接一个完整句子，用来说明原因。", "I like it because it is useful.", "我喜欢它，因为它很实用。"),
    "agree": ("/əˈɡriː/", "同意", "动词", "表达赞同可说 I agree.；也可用 agree with + 人/观点。", "I agree with you.", "我同意你的看法。"),
    "sounds": ("/saʊndz/", "听起来", "系动词", "主语是第三人称单数时用 sounds；后面常接形容词，如 sounds lovely。", "That sounds great.", "那听起来很棒。"),
    "studies": ("/ˈstʌdiz/", "学习；研究（第三人称单数）", "动词", "一般现在时中，主语是 he / she / it 或单数人名时，study 要变为 studies：辅音字母+y 变 ies。", "Emma studies after class.", "Emma 下课后学习。"),
    "study": ("/ˈstʌdi/", "学习；研究", "动词 / 名词", "一般现在时主语是 I / you / we / they 时用 study；第三人称单数用 studies。", "I study English every day.", "我每天学习英语。"),
    "return": ("/rɪˈtɜːrn/", "返回；归还；往返的", "动词 / 形容词", "return ticket 表示往返票；return 作动词时可表示返回或归还。", "I need a return ticket.", "我需要一张往返票。"),
    "ticket": ("/ˈtɪkɪt/", "票；车票", "名词", "可数名词；常见搭配：train ticket（火车票）、return ticket（往返票）。", "I'd like a return ticket.", "我想要一张往返票。"),
    "class": ("/klæs/", "课；班级", "名词", "常见搭配：after class（下课后）、in class（在课堂上）。", "See you after class.", "下课后见。"),
    "library": ("/ˈlaɪbreri/", "图书馆", "名词", "可数名词；表示去图书馆学习常说 in the library。", "I study in the library.", "我在图书馆学习。"),
    "book": ("/bʊk/", "书；预订", "名词 / 动词", "作名词时是“书”；作动词时可表示预订。", "This is an interesting book.", "这是一本有趣的书。"),
    "read": ("/riːd/", "阅读；读", "动词", "表示阅读；常见结构 read a book / read about history。", "I read every evening.", "我每天晚上阅读。"),
    "borrow": ("/ˈbɑːroʊ/", "借入；借来", "动词", "borrow ... from ... 表示“从……借入……”；不要与 lend（借出）混淆。", "Can I borrow this book?", "我可以借这本书吗？"),
    "keep": ("/kiːp/", "保持；保留", "动词", "keep + 形容词表示保持某种状态，如 keep quiet（保持安静）。", "Please keep quiet.", "请保持安静。"),
    "voice": ("/vɔɪs/", "声音；嗓音", "名词", "常见搭配：keep your voice down（压低声音）。", "Please keep your voice down.", "请小声一点。"),
    "here": ("/hɪr/", "这里", "副词", "表示地点；常见搭配：come here（到这里来）、study here（在这里学习）。", "You can sit here.", "你可以坐在这里。"),
    "there": ("/ðer/", "那里；往那里", "副词", "there and back 表示“往返”；there is / there are 用于说明某处有某物。", "The station is over there.", "车站在那边。"),
    "every": ("/ˈevri/", "每个；每一", "限定词", "every 后接单数可数名词，谓语动词通常用单数形式。", "I study every day.", "我每天学习。"),
    "day": ("/deɪ/", "一天；白天", "名词", "every day 分开写表示“每天”；everyday 连写是形容词，表示“日常的”。", "I practise English every day.", "我每天练习英语。"),
    "can": ("/kæn/", "能；可以", "情态动词", "can 后面直接接动词原形；疑问句把 can 放在主语前。", "Can I pay by card?", "我可以刷卡吗？"),
    "could": ("/kʊd/", "可以；能（更委婉）", "情态动词", "Could you...? 常用于礼貌请求；could 后面接动词原形。", "Could you say that again?", "你能再说一遍吗？"),
    "again": ("/əˈɡen/", "再一次；又", "副词", "常放在句末，表示重复做某事。", "Could you say that again?", "你能再说一遍吗？"),
    "want": ("/wɑːnt/", "想要", "动词", "want + 名词表示想要某物；want to + 动词原形表示想做某事。", "I want to borrow this book.", "我想借这本书。"),
    "the": ("/ðə/；/ðiː/", "这；那（定冠词）", "冠词", "用于说话双方都知道或语境中明确的特定人或事物；放在名词前。", "The library is quiet.", "这间图书馆很安静。"),
    "a": ("/ə/", "一个；一（不定冠词）", "冠词", "放在以辅音音素开头的单数可数名词前；元音音素开头通常用 an。", "I have a book.", "我有一本书。"),
    "an": ("/æn/", "一个；一（不定冠词）", "冠词", "放在以元音音素开头的单数可数名词前，注意看发音而不只是字母。", "I have an idea.", "我有一个想法。"),
    "is": ("/ɪz/", "是；在（be 动词）", "be 动词", "用于 he / she / it 和单数名词；可连接身份、状态或地点。", "The library is quiet.", "图书馆很安静。"),
    "are": ("/ɑːr/", "是；在（be 动词）", "be 动词", "用于 you / we / they 和复数名词；也用于现在进行时。", "They are waiting.", "他们正在等候。"),
    "am": ("/æm/", "是；在（be 动词）", "be 动词", "只与 I 搭配；I am reading 表示“我正在阅读”。", "I am ready.", "我准备好了。"),
    "you": ("/juː/", "你；你们", "人称代词", "可作主语或宾语；you 作主语时 be 动词用 are。", "You are welcome.", "不客气。"),
    "we": ("/wiː/", "我们", "人称代词", "作主语时，动词通常用原形；be 动词用 are。", "We study together.", "我们一起学习。"),
    "i": ("/aɪ/", "我", "人称代词", "I 永远大写；作主语时一般现在时动词用原形，be 动词用 am。", "I like English.", "我喜欢英语。"),
    "and": ("/ænd/", "和；并且", "连词", "连接两个词、短语或句子；连接两个主语时，谓语通常用复数形式。", "Emma and Leon are students.", "Emma 和 Leon 是学生。"),
    "in": ("/ɪn/", "在……里面；在……期间", "介词", "表示在某个空间或较大的时间范围内；in the library 表示在图书馆里。", "I am in the library.", "我在图书馆里。"),
    "at": ("/æt/", "在（某地点/时刻）", "介词", "常用于具体地点或时间点，如 at the gate、at three。", "Meet me at three.", "三点和我见面。"),
    "to": ("/tuː/", "向；到；不定式标记", "介词 / 不定式符号", "表示方向时后接地点；作不定式符号时用 to + 动词原形，如 want to go。", "I'd like to read.", "我想阅读。"),
    "for": ("/fɔːr/", "为了；给；持续", "介词", "后接名词或动名词；for two weeks 表示持续两周。", "The book is for you.", "这本书是给你的。"),
    "after": ("/ˈæftər/", "在……之后", "介词 / 连词", "after class 表示下课后；after 后面可接名词，也可接句子。", "I read after class.", "我下课后阅读。"),
    "with": ("/wɪð/", "和；带有；用", "介词", "with + 人表示和某人一起；work with a partner 表示与搭档合作。", "I study with Emma.", "我和 Emma 一起学习。"),
    "from": ("/frʌm/", "来自；从", "介词", "表示来源或起点；borrow from 表示向某人/某处借入。", "I am from China.", "我来自中国。"),
    "this": ("/ðɪs/", "这个；这", "指示代词 / 限定词", "指距离说话人较近的单数人或物；可直接修饰单数名词。", "This book is useful.", "这本书很有用。"),
    "that": ("/ðæt/", "那个；那", "指示代词 / 连词", "作指示词时指较远的单数事物；也可引导宾语从句。", "That sounds lovely.", "那听起来很不错。"),
    "what": ("/wʌt/", "什么；……的事物", "疑问代词", "用于询问事物；常放在疑问句句首。", "What would you like?", "你想要什么？"),
    "where": ("/wer/", "哪里；在哪里", "疑问副词", "询问地点，常放在疑问句句首。", "Where is the library?", "图书馆在哪里？"),
    "how": ("/haʊ/", "怎样；如何", "疑问副词", "询问方式或状态；how about...? 可用于征求意见。", "How are you?", "你好吗？"),
    "your": ("/jʊr/", "你的；你们的", "形容词性物主代词", "放在名词前表示所属，后面必须跟名词或名词短语。", "What is your name?", "你叫什么名字？"),
    "my": ("/maɪ/", "我的", "形容词性物主代词", "放在名词前表示属于我。", "My book is here.", "我的书在这里。"),
}

def lookup(word: str) -> dict:
    normalized = word.strip().casefold()
    if not normalized or len(normalized) > 80 or not normalized.replace("-", "").replace("'", "").isalpha():
        raise ValueError("请输入一个有效的英文单词")
    entry = WORDS.get(normalized)
    if entry:
        phonetic, meaning, part_of_speech, usage, example, example_zh = entry
    else:
        phonetic, meaning = "", "这个词暂时没有专门词条。"
        part_of_speech = "待补充"
        usage = "先结合当前句子理解这个词。词义和用法会继续完善；你也可以先看下面的原句语境。"
        example, example_zh = "", ""
    return {
        "word": normalized,
        "phonetic": phonetic,
        "meaning": meaning,
        "part_of_speech": part_of_speech,
        "usage": usage,
        "example": example,
        "example_zh": example_zh,
    }
