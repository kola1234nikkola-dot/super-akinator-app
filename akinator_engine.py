# -*- coding: utf-8 -*-
GENIE_CONFUSED_PHRASES = [
    "✨ Простите, мой друг, дым из лампы застилает глаза — я не совсем понял вопрос. Не могли бы вы переспросить иначе?",
    "📜 В моих древних свитках нет ответа на такую загадку... Попробуйте, пожалуйста, задать другой вопрос!",
    "✨ Звёзды сегодня шепчут слишком тихо, и смысл ваших слов ускользнул от меня. Сформулируйте, пожалуйста, попроще?",
    "🔮 Хрустальный шар слегка затуманился от такого вопроса... Переспросите, пожалуйста, другими словами, я очень постараюсь понять!",
    "🌬 Ветер пустыни унёс половину ваших слов, путник. Будьте добры, повторите вопрос чуточку иначе!",
    "🕯 Моя магия здесь бессильна — я не уловил суть вопроса. Задайте, пожалуйста, другой или выберите номер из списка!",
    "🧞 Ох, даже тысячелетнему джинну иногда нужно уточнение! Перефразируйте, пожалуйста, ваш вопрос.",
    "🌙 Лунный свет отразился в лампе и сбил меня с толку... Подскажите иначе, о чём вы хотели спросить?",
    "📚 Я перелистал всю библиотеку Дворца Тайн, но не понял этот вопрос. Попробуем спросить о чём-то другом?",
    "💫 Прошу прощения за мою недогадливость! Не могли бы вы задать этот вопрос другими словами или выбрать номер?"
]

GENIE_YES_PHRASES = [
    "✨ Джинн тепло улыбается и кивает: «ДА! Вы зрите прямо в корень, путник!»",
    "🔮 Хрустальный шар вспыхивает изумрудным светом: «ДА, это чистая правда!»",
    "🧞‍♂️ Джинн восхищённо хлопает в ладоши: «ДА! Вы на верном следу, мой друг!»",
    "🌟 Звёзды над дворцом ярко подмигнули: «ДА, этот признак точно про него!»",
    "📜 Древний свиток мягко засветился: «ДА, ваше чутьё вас не подводит!»",
]

GENIE_NO_PHRASES = [
    "🌙 Джинн ласково качает головой: «НЕТ, мой друг, здесь мимо — попробуйте зайти с другой стороны!»",
    "🕯 Огонёк в лампе тихо качнулся: «НЕТ, к моему герою это не относится». ",
    "🌬 Ветер пустыни развеял эту догадку: «НЕТ, но не сдавайтесь — истина уже близко!»",
    "🔮 Шар подёрнулся лёгкой дымкой: «НЕТ, увы, это не про загаданного персонажа».",
    "🧞 Джинн добродушно усмехается: «НЕТ, путник! Но мне нравится ход ваших мыслей».",
]

GENIE_WRONG_GUESS_PHRASES = [
    "❌ Джинн мягко улыбается: «Нет, это не „{guess}“! Но вы уже ходите где-то совсем рядом...»",
    "🔮 Хрустальный шар тихо звенит: «Увы, не „{guess}“! Задайте ещё пару вопросов, и тайна раскроется».",
    "🧞‍♂️ Джинн качает тюрбаном: «Хорошая попытка, но я загадал не „{guess}“! Продолжаем беседу».",
]



def _normalize_ru(word: str) -> str:
    w = word.lower().replace("ё", "е")
    if len(w) <= 3:
        return w
    suffixes = (
        "иями", "ями", "ами", "ией", "иям", "ием", "иях", "ого", "его",
        "ому", "ему", "ыми", "ими", "ой", "ей", "ий", "ый", "ая", "яя",
        "ое", "ее", "ые", "ие", "ов", "ев", "ам", "ям", "ах", "ях",
        "ом", "ем", "ую", "юю", "ть", "ет", "ут", "ют", "ит", "ат", "ят",
        "ал", "ял", "ил", "ла", "ло", "ли", "а", "я", "о", "е", "у", "ю", "ы", "и", "ь"
    )
    for suf in suffixes:
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[:-len(suf)]
    return w


SEMANTIC_MAP = {
    "полиц": ["полиция"], "коп": ["полиция"], "охран": ["полиция"],
    "пиксар": ["pixar"], "pixar": ["pixar"],
    "дисней": ["disney"], "disney": ["disney"],
    "дримворкс": ["dreamworks"], "dreamworks": ["dreamworks"],
    "юниверсал": ["universal"], "universal": ["universal"], "иллюмин": ["universal"], "сони": ["universal"],
    "человек": ["человек"], "люд": ["человек"], "парен": ["мужчина"], "мужчин": ["мужчина"],
    "животн": ["животное"], "звер": ["животное"], "птиц": ["животное", "не_млекопитающее"], "рыб": ["животное", "не_млекопитающее"], "рептил": ["не_млекопитающее"], "зме": ["не_млекопитающее"], "черепах": ["не_млекопитающее"],
    "насеком": ["насекомое", "не_млекопитающее"], "жук": ["насекомое", "не_млекопитающее"], "богомол": ["насекомое", "не_млекопитающее"], "паук": ["насекомое", "не_млекопитающее"],
    "миф": ["мифическое"], "сказоч": ["мифическое"], "сверхъестеств": ["мифическое"], "монстр": ["мифическое"], "вампир": ["мифическое"], "призрак": ["мифическое", "нежить"], "огр": ["мифическое"], "дракон": ["мифическое"], "джин": ["мифическое"], "эмоц": ["мифическое"],
    "предмет": ["предмет"], "игруш": ["предмет"], "робот": ["предмет"], "машин": ["предмет"], "снеговик": ["предмет"],
    "инопланет": ["инопланетянин"], "космос": ["инопланетянин"], "пришелец": ["инопланетянин"],
    "женщ": ["женщина"], "девуш": ["женщина"], "девоч": ["женщина", "ребенок"],
    "ребен": ["ребенок"], "малыш": ["ребенок"], "подрост": ["ребенок"], "дет": ["ребенок"],
    "стар": ["старик"], "пожил": ["старик"], "дед": ["старик"], "бабуш": ["старик"],
    "сирот": ["сирота"], "родител": ["сирота"],
    "злод": ["злодей"], "антагонист": ["злодей"], "враг": ["злодей"], "плох": ["злодей"],
    "друг": ["напарник"], "напарник": ["напарник"], "помощник": ["напарник"],
    "корол": ["король"], "принц": ["король"], "принцесс": ["король"], "правител": ["король"], "вожд": ["король"],
    "титул": ["титул"], "зван": ["титул"], "мастер": ["титул"], "доктор": ["титул"], "капитан": ["титул"], "лорд": ["титул"], "граф": ["титул"], "мистер": ["титул"],
    "лидер": ["босс"], "командир": ["босс"], "босс": ["босс"],
    "изобрет": ["изобретатель"], "учен": ["изобретатель"], "устройств": ["изобретатель"],
    "артист": ["артист"], "музык": ["артист", "гитара"], "певец": ["артист"], "поет": ["артист"], "сцен": ["артист"],
    "нестандарт": ["нестандарт_тело"], "щупальц": ["нестандарт_тело"], "одноглаз": ["один глаз", "нестандарт_тело"],
    "гигант": ["гигант"], "огромн": ["гигант"], "больш": ["гигант"], "крупн": ["гигант"],
    "маленьк": ["карлик", "маленький"], "ладон": ["карлик"], "мелк": ["карлик"], "карлик": ["карлик"],
    "четыр": ["четвероногий"], "лап": ["четвероногий"], "плавник": ["четвероногий", "вода"], "полз": ["четвероногий"],
    "зелен": ["зеленый"], "син": ["синий"], "фиолет": ["фиолетовый"], "красн": ["красный"], "желт": ["желтый", "миньон"], "цвет": ["цветное_тело"],
    "протез": ["киборг"], "киборг": ["киборг"], "механич": ["киборг"], "оружи": ["киборг"],
    "суперсил": ["суперсилы"], "маг": ["суперсилы"], "колд": ["суперсилы"], "способност": ["суперсилы"], "чар": ["суперсилы"],
    "крыл": ["крылья"], "лета": ["крылья"],
    "вод": ["вода"], "океан": ["вода"], "мор": ["вода"], "дыш": ["вода"],
    "немо": ["немой"], "молч": ["немой"], "рыч": ["немой"],
    "нежит": ["нежить"], "бессмерт": ["нежить"], "божеств": ["нежить"], "дух": ["нежить"], "мертв": ["нежить"],
    "оборот": ["оборотень"], "превращ": ["оборотень"], "облик": ["оборотень"],
    "путешеств": ["путешествие_миры"], "загробн": ["путешествие_миры"], "параллельн": ["путешествие_миры"], "времен": ["путешествие_миры"],
    "юмор": ["юмор"], "смешн": ["юмор"], "комич": ["юмор"],
    "миньон": ["миньон"],
    "гитар": ["гитара"], "брекет": ["брекеты"], "болт": ["болтливый"],
    "уборк": ["уборка", "фил_горничная"], "сирен": ["сирена", "карл_сирена"],
    "морожен": ["том_мороженое"], "пробор": ["джордж_пробор"], "мишк": ["мишка_тимми"],
}


def _try_answer_free_text(user_text: str, secret_tags: set, valid_questions: list):
    res = _try_answer_free_text_raw(user_text, secret_tags, valid_questions)
    if res in ("ДА", "НЕТ"):
        low_t = " " + user_text.lower() + " "
        if any(neg in low_t for neg in (" не ", " нет ", " без ", " неявляется ")):
            return "НЕТ" if res == "ДА" else "ДА"
    return res

def _try_answer_free_text_raw(user_text: str, secret_tags: set, valid_questions: list):
    clean_q = re.sub(r'[^а-яА-ЯёЁa-zA-Z0-9\s-]', ' ', user_text.lower()).strip()
    stop_words = {
        "это", "этот", "эта", "или", "для", "про", "как", "что", "кто", "где",
        "он", "она", "они", "оно", "его", "ее", "их", "ли", "ваш", "твой",
        "из", "на", "по", "со", "от", "до", "за", "у", "в", "с", "к",
        "персонаж", "герой", "скажи", "подскажи", "случайно", "вообще", "очень"
    }
    raw_words = [w for w in clean_q.split() if len(w) >= 2 and w not in stop_words]
    if not raw_words:
        return None

    stems = [_normalize_ru(w) for w in raw_words]
    secret_tags_low = {t.lower() for t in secret_tags}

    # Прямая логика для речи ("говорит" / "разговаривает" = не "немой")
    if any(s.startswith(("говор", "разговор", "болтов")) for s in stems):
        return "НЕТ" if "немой" in secret_tags_low else "ДА"

    matched_concepts = []
    for st in stems:
        for key_prefix, target_hints in SEMANTIC_MAP.items():
            if st.startswith(key_prefix) or (len(st) >= 4 and key_prefix.startswith(st)):
                matched_concepts.extend(target_hints)

    color_tags = {"красный", "синий", "зеленый", "фиолетовый"}
    if matched_concepts:
        if any(c in color_tags for c in matched_concepts):
            return "ДА" if any(c in secret_tags_low for c in matched_concepts) else "НЕТ"
        for hint in matched_concepts:
            if hint in secret_tags_low:
                return "ДА"
        for q_txt, q_tags in valid_questions:
            if any(hint in q_txt.lower() for hint in matched_concepts):
                return "ДА" if any(t.lower() in secret_tags_low for t in q_tags) else "НЕТ"
        return "НЕТ"

    best_q_match = None
    best_score = 0
    for q_txt, q_tags in valid_questions:
        q_words = [_normalize_ru(w) for w in re.sub(r'[^а-яА-ЯёЁa-zA-Z0-9\s]', ' ', q_txt.lower()).split() if len(w) >= 3 and w not in stop_words]
        overlap = sum(1 for s in stems if any(s == qw or (len(s) >= 4 and (s in qw or qw in s)) for qw in q_words))
        if overlap > best_score:
            best_score = overlap
            best_q_match = q_tags

    if best_q_match and best_score >= 1:
        return "ДА" if any(t.lower() in secret_tags_low for t in best_q_match) else "НЕТ"

    for st in stems:
        if len(st) >= 4 and any(st in tag for tag in secret_tags_low):
            return "ДА"

    return None



import json
import os
import re
import shutil
import random as _rnd

class AkinatorEngine:
    def __init__(self, bundle_dir: str, storage_dir: str):
        self.bundle_dir = bundle_dir
        self.storage_dir = storage_dir
        os.makedirs(self.storage_dir, exist_ok=True)
        self.bundle_db_path = os.path.join(self.bundle_dir, "akinator_db.json")
        self.user_db_path = os.path.join(self.storage_dir, "akinator_db.json")
        self.stats_path = os.path.join(self.storage_dir, "genie_stats.json")
        self.ach_path = os.path.join(self.storage_dir, "achievements.json")
        self.characters = []
        self.questions = []
        self._ensure_user_db()
        self.reload_db()

    def _ensure_user_db(self):
        if not os.path.exists(self.user_db_path) and os.path.exists(self.bundle_db_path):
            shutil.copy2(self.bundle_db_path, self.user_db_path)

    def reload_db(self):
        self.characters.clear()
        self.questions.clear()
        target = self.user_db_path if os.path.exists(self.user_db_path) else self.bundle_db_path
        if not os.path.exists(target):
            return
        with open(target, "r", encoding="utf-8") as f:
            db_data = json.load(f)
        def _flat_str(val):
            while isinstance(val, list) and val:
                val = val[0]
            return str(val)
        def _flat_list(seq):
            res = []
            for x in (seq if isinstance(seq, list) else [seq]):
                if isinstance(x, list):
                    res.extend(_flat_list(x))
                elif x:
                    res.append(str(x))
            return res
        for ch in db_data.get("characters", []):
            self.characters.append({"name": _flat_str(ch["name"]), "tags": _flat_list(ch.get("tags", []))})
        for q_item in db_data.get("questions", []):
            if isinstance(q_item, (list, tuple)) and len(q_item) >= 2:
                self.questions.append([_flat_str(q_item[0]), _flat_list(q_item[1])])

    def save_db(self):
        with open(self.user_db_path, "w", encoding="utf-8") as f:
            json.dump({"characters": self.characters, "questions": self.questions}, f, ensure_ascii=False, indent=2)

    def load_stats(self):
        default = {"games_played": 0, "genie_wins": 0, "player_outsmarted": 0, "best_reverse_q": None}
        if os.path.exists(self.stats_path):
            try:
                with open(self.stats_path, "r", encoding="utf-8") as f:
                    default.update(json.load(f))
            except Exception:
                pass
        return default

    def update_stats(self, genie_won=None, reverse_q=None):
        st = self.load_stats()
        st["games_played"] += 1
        if genie_won is True:
            st["genie_wins"] += 1
        elif genie_won is False:
            st["player_outsmarted"] += 1
        if reverse_q is not None:
            if st["best_reverse_q"] is None or reverse_q < st["best_reverse_q"]:
                st["best_reverse_q"] = reverse_q
        with open(self.stats_path, "w", encoding="utf-8") as f:
            json.dump(st, f, ensure_ascii=False, indent=2)

    def load_achievements(self):
        if os.path.exists(self.ach_path):
            try:
                with open(self.ach_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def save_achievement(self, title: str) -> bool:
        unlocked = self.load_achievements()
        if title not in unlocked:
            unlocked.append(title)
            with open(self.ach_path, "w", encoding="utf-8") as f:
                json.dump(unlocked, f, ensure_ascii=False, indent=2)
            return True
        return False

    @staticmethod
    def get_achievement_for_questions(q_count: int) -> str:
        if q_count <= 10:
            return "🏆 Легенда Оракула (≤10 вопросов)"
        elif q_count <= 30:
            return "🥈 Мудрец Дворца (11–30 вопросов)"
        elif q_count < 100:
            return "🥉 Терпеливый Искатель (31–99 вопросов)"
        elif q_count < 300:
            return "🎖 Великий Марафонец Тайн (100–299 вопросов)"
        return "👑 Бессмертный Хранитель Дворца (300+ вопросов)"

    @staticmethod
    def genie_mood_line(cnt: int, step: int) -> str:
        if step == 1:
            return "🔮 Джинн потирает ладони: «Первый вопрос — самый важный. Прислушаемся к шёпоту судьбы...»"
        if cnt > 300:
            return "🌫 Джинн вглядывается в дымку: «Вариантов ещё целое море, но я уже ищу нить...»"
        elif cnt > 30:
            return "🔍 Джинн прищуривается: «Любопытно... Очертания образа начинают проступать!»"
        elif cnt > 4:
            return "🔥 Джинн оживляется: «Ого! Круг заметно сужается, я уже чувствую след!»"
        elif cnt > 1:
            return "⚡ Джинн хитро улыбается: «Ага! Осталось всего несколько претендентов — решающий момент!»"
        return "✨ Джинн торжествующе кивает: «Кажется, я уже вижу этого героя как наяву...»"

    def answer_free_text(self, user_text: str, secret_tags: set):
        valid_questions = [(q, tags) for q, tags in self.questions if tags]
        res = _try_answer_free_text_raw(user_text, secret_tags, valid_questions)
        if res in ("ДА", "НЕТ"):
            low_t = " " + user_text.lower() + " "
            if any(neg in low_t for neg in (" не ", " нет ", " без ", " неявляется ")):
                return "НЕТ" if res == "ДА" else "ДА"
        return res

    def check_collision(self, tags: list, ignore_index=None):
        sig = tuple(sorted(tags))
        for idx, ch in enumerate(self.characters):
            if idx == ignore_index:
                continue
            if tuple(sorted(ch.get("tags", []))) == sig:
                return ch["name"]
        return None

    def all_known_tags(self) -> list:
        return sorted({t for ch in self.characters for t in ch.get("tags", [])})
