import hashlib
import random
from datetime import date

ALPHABET = 'abcçdeəfgğhxıijkqlmnoöprsştuüvyz'
LENGTH = 5
MAX_TRIES = 6
LAUNCH = date(2026, 12, 2)

WORDS = """
kitab qələm bilik sinif sınaq ideya səfər dünya şəhər dəniz günəş ulduz robot model ekran
siçan fokus hədəf cəsur mövzu cavab fikir nəzər oxucu yazar tələbə şagird məzun diplom dekan
rektor qrant lider forum yarış qalib medal kubok dəyər zaman səhər axşam bahar payız çiçək
bulud külək yağış işıq qüvvə sürət rəsam sənət teatr nağıl qəzet xəbər sənəd bilet qatar
insan qonaq alman rəqəm hesab kimya tarix bazar addım körpü açar lampa kağız şəkil çanta
geyim çörək armud limon şəkər səhnə motor maşın təkər sükan radar lazer video audio qayda
hakim zəfər vətən xalça muğam kəlmə cümlə lüğət ifadə sübut dəlil səbəb nizam qayğı güvən
sevgi səbir müdir ustad təlim baqaj liman okean bulaq zirvə raket orbit beyin zehin xəyal
maraq həvəs istək qərar seçim imkan dəvət anket forma sorğu siyahı trend brend marka satış
norma qanun hüquq seçki körpə
""".split()

WORDS = [w for w in dict.fromkeys(WORDS) if len(w) == LENGTH and all(ch in ALPHABET for ch in w)]


def normalize(text):
    text = (text or '').strip().replace('I', 'ı').replace('İ', 'i')
    return text.lower()


def is_valid_word(word):
    return len(word) == LENGTH and all(ch in ALPHABET for ch in word)


def puzzle_number(day):
    return (day - LAUNCH).days + 1


def builtin_word(day):
    order = WORDS[:]
    random.Random(hashlib.sha256(b'aen-gunun-sozu').digest()).shuffle(order)
    return order[(day - LAUNCH).days % len(order)]


def word_for(day):
    from .models import DailyWord
    custom = DailyWord.objects.filter(day=day).first()
    if custom:
        return custom.word, custom.meaning
    return builtin_word(day), ''


def evaluate(guess, answer):
    result = ['absent'] * LENGTH
    remaining = {}
    for i, (g, a) in enumerate(zip(guess, answer)):
        if g == a:
            result[i] = 'correct'
        else:
            remaining[a] = remaining.get(a, 0) + 1
    for i, g in enumerate(guess):
        if result[i] != 'correct' and remaining.get(g, 0) > 0:
            result[i] = 'present'
            remaining[g] -= 1
    return result
