"""Offline Mongolian understanding for scene planning.

Handles Cyrillic, common Latinized Mongolian, quantities versus historical years,
process/contrast structure, mood, and visual subjects. No network calls.
"""
from __future__ import annotations

import re

LATIN_WORDS = {
    "sain": "сайн", "baina": "байна", "uu": "уу", "yu": "юу", "ve": "вэ",
    "mongol": "монгол", "uls": "улс", "hel": "хэл", "hun": "хүн",
    "coffee": "кофе", "kofe": "кофе", "tsai": "цай", "chai": "цай",
    "une": "үнэ", "huv": "хувь", "huvi": "хувь", "huvь": "хувь",
    "hyamdral": "хямдрал", "hungulult": "хөнгөлөлт", "zahialga": "захиалга",
    "hurgelt": "хүргэлт", "hurgene": "хүргэнэ", "mashin": "машин",
    "utas": "утас", "app": "апп", "program": "программ", "software": "программ",
    "business": "бизнес", "orlogo": "орлого", "ashig": "ашиг", "mongo": "мөнгө",
    "tuuh": "түүх", "haan": "хаан", "guren": "гүрэн", "on": "он", "ond": "онд",
    "shinjleh": "шинжлэх", "atom": "атом", "molekul": "молекул", "es": "эс",
    "surgalt": "сургалт", "hicheel": "хичээл", "bagsh": "багш", "surguuli": "сургууль",
    "omno": "өмнө", "daraa": "дараа", "harin": "харин", "ehleed": "эхлээд",
    "alham": "алхам", "yamar": "ямар", "unuudur": "өнөөдөр", "margash": "маргааш",
    "baigal": "байгаль", "mod": "мод", "us": "ус", "nar": "нар", "sar": "сар",
    "sansar": "сансар", "garag": "гараг", "od": "од", "puujin": "пуужин",
    "hot": "хот", "ger": "гэр", "tal": "тал", "uul": "уул", "govi": "говь",
    "shine": "шинэ", "huuchin": "хуучин", "ih": "их", "baga": "бага",
    "osolt": "өсөлт", "buuralt": "бууралт", "hariu": "харьцуулалт",
}

LATIN_MULTI = (
    ("sh", "ш"), ("ch", "ч"), ("kh", "х"), ("ts", "ц"), ("yu", "ю"), ("ya", "я"),
    ("yo", "ё"), ("ye", "е"), ("ii", "ий"), ("ee", "ээ"), ("oo", "оо"), ("uu", "үү"),
    ("ai", "ай"), ("oi", "ой"), ("ui", "уй"),
)
LATIN_SINGLE = str.maketrans({
    "a": "а", "b": "б", "c": "ц", "d": "д", "e": "э", "f": "ф", "g": "г",
    "h": "х", "i": "и", "j": "ж", "k": "к", "l": "л", "m": "м", "n": "н",
    "o": "о", "p": "п", "q": "к", "r": "р", "s": "с", "t": "т", "u": "у",
    "v": "в", "w": "в", "x": "кс", "y": "ы", "z": "з",
    "ö": "ө", "ü": "ү", "ő": "ө", "ű": "ү",
})

SUBJECTS = (
    ("coffee", r"кофе|coffee|kofe|латте|капучино|цай|кафе"),
    ("device-mobile", r"апп|утас|гар ут|дэлгэц|цахим|saas|software|программ|систем|платформ"),
    ("cpu", r"технолог|оюун|компьютер|сервер|өгөгд|дата|код|алгоритм|хиймэл оюун|ai\b"),
    ("chart", r"тоо баримт|график|kpi|статистик|хувь|өсөлт|орлого|ашиг|борлуулалт"),
    ("coin", r"төлбөр|мөнгө|банк|орлого|төгрөг|үнэ|санхүү|хөрөнгө|төсөв"),
    ("briefcase", r"бизнес|компани|үйлчилгээ|зах зээл|харилцагч|ажил"),
    ("users", r"баг|хэрэглэгч|харилцагч|оюутан|сурагч|иргэн|хүн ам"),
    ("world", r"дэлхий|интернэт|олон улс|вэб|сүлжээ|улс орон"),
    ("rocket", r"пуужин|нээлт|эхэл|өсөлт|шинэ бүтээгдэхүүн|сансар"),
    ("leaf", r"байгаль|ногоон|цэцэг|мод|ой|эколог|уур амьсгал"),
    ("home", r"байр|орон сууц|гэрт|хаус|гэр бүл"),
    ("building-skyscraper", r"барилга|хот|оффис|нийслэл"),
    ("car", r"машин|такси|жолоо|\bавто\b"),
    ("truck", r"хүргэл|хүргэ|тээвэр|ачаа|delivery"),
    ("map-pin", r"хаяг|байршил|газрын зураг|аялал"),
    ("clock", r"цаг|минут|хугацаа|секунд|хуанли"),
    ("gift", r"бэлэг|урамшуул|хямдрал|хөнгөлөлт"),
    ("heart-handshake", r"эрүүл|хайр|эмнэл|хамтар|тусламж|зүрх"),
    ("camera", r"зураг|камер|кино|бичлэг|видео|баримтат"),
    ("music", r"дуу|хөгжим|тоглолт|аялгуу"),
    ("palette", r"дизайн|өнгө|бүтээл|урлаг|зураг төсөл"),
    ("shield-check", r"баталгаа|хамгаал|найдвартай|аюулгүй|нууцлал"),
    ("speakerphone", r"зар|сурталчил|мэдээ|уриалга"),
    ("bulb", r"санаа|шийдэл|боломж|сургамж|ойлголт"),
)

YEAR = re.compile(r"(?<!\d)((?:1[0-9]{3}|20[0-2][0-9]))\s*(?:он|оны|онд)?(?!\d)")
QUANTITY = re.compile(
    r"(?<!\w)(\d+(?:[.,]\d+)*)\s*(%|хувь|₮|төгрөг|мянга|сая|тэрбум|км|кг|°c|дахин|хүн|ширхэг)?",
    re.I,
)
DURATION = re.compile(r"(?<!\w)\d+(?:[.,]\d+)?\s*(?:минут|цаг|хоног|секунд|жил|сар)\b", re.I)
CTA = re.compile(r"холбогдоорой|бүртгүүл|захиалаарай|татаж аваарай|зочлоорой|нэгдээрэй|яг одоо|эхэлцгээе")
PROCESS = re.compile(r"эхлээд|дараа нь|алхам|дараал|нэгдүгээрт|хоёрдугаарт|гуравдугаарт|эцэст|→|дараалал")
CONTRAST = re.compile(r"өмнө|дараа нь|харин|эсрэг|харьцуул|ялгаа|өмнөх|одоогийн|before|after|\bvs\b")
TIMELINE = re.compile(r"онд|оны үед|зуунд|түүх|эзэнт|гүрэн|хаан|хувьсгал|байгуулагд")
SCIENCE = re.compile(r"атом|молекул|(?<![а-яөүё])эс(?![а-яөүё])|энерги|фотосинтез|таталцал|урвал|туршилт|шинжлэх ухаан")
EDU = re.compile(r"хичээл|сургалт|ойлголт|жишээ|дүрэм|томьёо|тодорхойлолт|багш|сурагч")
STORY = re.compile(r"нэгэн|тэр үед|амьдрал|түүх яриа|баримтат|аялал|дурсамж|малчин|үүрээр|гэрээс")
ORBIT = re.compile(r"сансар|одон орон|нарны аймаг|гар[аи]г|orbit|space|planet|од эрхэс")
NATURE = re.compile(r"уул|тал нутаг|говь|(?<![а-яөүё])ой(?![а-яөүё])|байгаль|далай|нуур|(?<![а-яөүё])гол(?![а-яөүё])|улирал|цас|бороо")
TECH = re.compile(r"апп|программ|систем|сервер|өгөгд|код|платформ|saas|api|үүлэн")
BUSINESS = re.compile(r"бизнес|орлого|ашиг|зах зээл|борлуулалт|хөрөнгө|kpi|санхүү")

MOODS = (
    ("urgent", r"яг одоо|яаралтай|бүү алдаарай|өнөөдөр л"),
    ("warm", r"хайр|гэр бүл|дулаан|халамж|найз"),
    ("serious", r"аюул|хямрал|дайн|эрсдэл|алдаа|асуудал"),
    ("bright", r"баяр|амжилт|өсөлт|ялалт|шинэ боломж|гэрэл"),
    ("calm", r"тайван|удаан|намуун|амралт|шөнө"),
)


def _latin_heavy(text):
    latin = len(re.findall(r"[A-Za-zÖÜöü]", text))
    cyr = len(re.findall(r"[А-Яа-яӨөҮүЁё]", text))
    return latin >= 4 and latin > cyr


def _looks_latinized_mongolian(text):
    words = re.findall(r"[A-Za-zÖÜöü]+", text.casefold())
    if any(word in LATIN_WORDS for word in words):
        return True
    return bool(re.search(r"\b(?:kh|ts|uu|sain|baina|mongol|shine)\b", text.casefold()))


def latin_to_cyrillic(text):
    """Best-effort conversion of common Latinized Mongolian into Cyrillic."""
    if not text or "<" in text or ">" in text or not _latin_heavy(text) or not _looks_latinized_mongolian(text):
        return text

    def convert_word(word):
        key = word.casefold()
        if key in LATIN_WORDS:
            return LATIN_WORDS[key]
        out = key
        for src, dst in LATIN_MULTI:
            out = out.replace(src, dst)
        return out.translate(LATIN_SINGLE)

    return re.sub(r"[A-Za-zÖÜöüŐű]+", lambda m: convert_word(m.group()), text)


def fold(text):
    return latin_to_cyrillic(" ".join(str(text or "").split()))


def subjects(text):
    folded = fold(text).casefold()
    hits = [(m.start(), key) for key, pattern in SUBJECTS if (m := re.search(pattern, folded))]
    return [key for _, key in sorted(hits)]


def year_of(text):
    folded = fold(text)
    if QUANTITY.search(folded) and re.search(r"%|хувь|₮|сая|тэрбум", folded, re.I):
        return ""
    match = YEAR.search(folded)
    if not match:
        return ""
    value = int(match.group(1))
    if 1000 <= value <= 2029 and not re.search(rf"{value}\s*(?:%|хувь|₮|сая|мянга)", folded):
        if TIMELINE.search(folded) or re.search(rf"{value}\s*он", folded) or value < 1900 or "он" in folded:
            return str(value)
        if not DURATION.search(folded) and not re.search(r"%|хувь", folded):
            # Bare four-digit historical years in titles such as "1206 Их Монгол Улс".
            if value <= 2026 and not re.search(rf"{value}\s*(?:км|кг|хүн)", folded):
                return str(value)
    return ""


def quantity_of(text):
    folded = fold(text)
    year = year_of(folded)
    for match in QUANTITY.finditer(folded):
        raw, unit = match.group(1), (match.group(2) or "")
        if year and raw == year and not unit:
            continue
        if unit or re.search(r"%|хувь", folded):
            return (raw + ((" " + unit) if unit and unit != "%" else unit)).strip()
        if DURATION.search(folded):
            duration = DURATION.search(folded)
            return duration.group().strip()
        if ("." in raw or "," in raw) and not year:
            return raw
    if re.search(r"\d+\s*хувь", folded):
        return re.search(r"\d+\s*хувь", folded).group()
    return ""


def steps_of(text):
    folded = fold(text)
    parts = re.split(r"\s*(?:→|;|эхлээд|дараа нь|дараагаар|эцэст нь)\s*", folded)
    labels = [p.strip(" .,!") for p in parts if len(p.strip(" .,!")) >= 3]
    if len(labels) >= 2:
        return labels[:4]
    numbered = re.findall(r"(?:^|\s)(?:\d+[\).]|алхам\s*\d+)\s*([^.]{3,40})", folded)
    return numbered[:4]


def mood_of(text):
    folded = fold(text).casefold()
    for name, pattern in MOODS:
        if re.search(pattern, folded):
            return name
    return "calm"


def understand(title, line, index=0, total=1):
    idea_raw = " ".join(str(title or "").split())
    text_raw = " ".join(str(line or "").split())
    idea = fold(idea_raw)
    text = fold(text_raw)
    blob = (idea + " " + text).casefold()
    line_fold = text.casefold()
    year = year_of(text) or year_of(idea)
    metric = quantity_of(text)
    steps = steps_of(text)
    keys = subjects(text) or subjects(idea)
    mood = mood_of(blob)
    layout = "story"
    effect = "particles"
    if CTA.search(line_fold):
        layout, effect = "action", "action"
    elif metric and not year:
        layout, effect = "metric", "chart"
    elif year or TIMELINE.search(blob):
        layout, effect = "timeline", "orbit" if ORBIT.search(blob) else "flow"
    elif CONTRAST.search(line_fold) and not PROCESS.search(line_fold):
        layout, effect = "compare", "product"
    elif PROCESS.search(line_fold) or len(steps) >= 2:
        layout, effect = "process", "flow"
    elif re.search(r"байршил|хаяг|хүргэ|аял|зам", line_fold):
        layout, effect = "route", "route"
    elif TECH.search(line_fold) or re.search(r"апп|утас|дэлгэц|цахим", line_fold):
        layout, effect = "phone", "phone"
    elif ORBIT.search(blob):
        layout, effect = "orbit", "orbit"
    elif re.search(r"кофе|coffee|латте|капучино", line_fold):
        layout, effect = "product", "coffee"
    elif re.search(r"хөгжим|дууны|далай|долгион|дуу чимээ", line_fold):
        layout, effect = "waves", "waves"
    elif re.search(r"цаасан онгоц|онгоц|нис|пуужин|сансар|бөмбөлөг|шувуу|гэрээс|морь|уул|тал нутаг|байгаль", line_fold):
        layout, effect = "story", "particles"
    elif SCIENCE.search(blob) or NATURE.search(blob):
        layout, effect = "diagram", "waves" if NATURE.search(line_fold) else "orbit"
    elif EDU.search(blob):
        layout, effect = "diagram", "flow"
    elif BUSINESS.search(blob) and metric:
        layout, effect = "metric", "chart"
    elif index == 0:
        layout, effect = "intro", "particles"
    elif keys:
        layout, effect = "product", "product"
    elif STORY.search(blob):
        layout, effect = "story", "particles"
    else:
        layout, effect = ("story", "waves") if index % 2 else ("product", "product")
    if year and layout == "metric":
        layout, effect = "timeline", "flow"
    icon = keys[0] if keys else ("chart" if effect == "chart" else "bulb")
    if icon == "chart":
        icon = "coin"
    title_text = idea_raw if index == 0 else " ".join(text_raw.split()[:4]).strip(".,!?")
    if effect == "chart" and metric:
        title_text = metric if metric.endswith("%") or metric[:1].isdigit() else title_text
        if re.search(r"\d", metric):
            title_text = re.search(r"\d+(?:[.,]\d+)?\s*%?", metric).group().strip()
    if year and layout == "timeline":
        title_text = year
    return dict(
        text=text, idea=idea, raw=text_raw, effect=effect, layout=layout, mood=mood, icon=icon,
        metric=metric, year=year, steps=steps, subjects=keys, title=title_text[:80],
        contrast=bool(CONTRAST.search(line_fold)), process=bool(PROCESS.search(line_fold) or steps),
    )
