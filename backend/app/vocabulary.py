"""Offline starter vocabulary used by the in-app tap-to-lookup experience."""
WORDS = {
    "would": ("/wʊd/", "会；愿意（用于礼貌表达）"),
    "lovely": ("/ˈlʌvli/", "很棒的；令人愉快的"),
    "window": ("/ˈwɪndoʊ/", "窗户"),
    "please": ("/pliːz/", "请（用于礼貌表达）"),
    "like": ("/laɪk/", "喜欢；想要"),
    "sit": ("/sɪt/", "坐"),
    "by": ("/baɪ/", "在……旁边"),
    "yes": ("/jes/", "是；好的"),
    "that": ("/ðæt/", "那；那个"),
    "coffee": ("/ˈkɔːfi/", "咖啡"),
    "hot": ("/hɑːt/", "热的"),
    "water": ("/ˈwɔːtər/", "水"),
    "glass": ("/ɡlæs/", "玻璃杯"),
    "people": ("/ˈpiːpəl/", "人；人们"),
    "waiting": ("/ˈweɪtɪŋ/", "正在等待"),
    "outside": ("/ˌaʊtˈsaɪd/", "外面"),
    "pay": ("/peɪ/", "付款"),
    "card": ("/kɑːrd/", "卡；银行卡"),
    "open": ("/ˈoʊpən/", "打开；营业"),
    "close": ("/kloʊz/", "关闭"),
    "thank": ("/θæŋk/", "感谢"),
    "you": ("/juː/", "你；你们"),
    "anything": ("/ˈeniθɪŋ/", "任何东西"),
    "else": ("/els/", "其他的"),
    "all": ("/ɔːl/", "全部；所有"),
    "yesterday": ("/ˈjestərdeɪ/", "昨天"),
    "usually": ("/ˈjuːʒuəli/", "通常"),
    "quiet": ("/ˈkwaɪət/", "安静的"),
    "noisy": ("/ˈnɔɪzi/", "吵闹的"),
}


def lookup(word: str) -> dict:
    normalized = word.strip().casefold()
    if not normalized or len(normalized) > 80 or not normalized.replace("-", "").replace("'", "").isalpha():
        raise ValueError("请输入一个有效的英文单词")
    phonetic, meaning = WORDS.get(normalized, ("", "这个词暂未收录，之后会补充词义。"))
    return {"word": normalized, "phonetic": phonetic, "meaning": meaning}
